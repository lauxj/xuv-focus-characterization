"""Tests on synthetic images with a known Rayleigh length."""
import numpy as np
import pytest

from xuv_focus.beam import beam_radius, fit_focus, waist_um
from xuv_focus.signal import clean, corrected_signal, find_spot, report_signal

TRUE_ZR, TRUE_Z0 = 0.9, 7.5
POSITIONS = np.linspace(6.5, 8.8, 12)


def synthetic_image(radius_px, rng, centre=(150, 160), background=15000, defects=80):
    """Saturated phosphor: a disc of constant brightness on a noisy background."""
    rows, cols = np.indices((300, 320))
    distance = np.hypot(rows - centre[0], cols - centre[1])
    image = background + rng.normal(0, 300, rows.shape)
    image += 8000 * np.clip(radius_px - distance + 0.5, 0, 1)
    dead, hot = rng.integers(0, rows.size, (2, defects))
    image.flat[dead], image.flat[hot] = 0, 65520
    return image.astype(np.uint16)


@pytest.fixture(scope="module")
def images():
    rng = np.random.default_rng(1)
    return [synthetic_image(r, rng) for r in beam_radius(POSITIONS, 9, TRUE_Z0, TRUE_ZR)]


def test_waist_matches_report():
    assert waist_um(1.683) == pytest.approx(5.76, abs=0.01)


def test_fit_recovers_exact_parameters():
    fit = fit_focus(POSITIONS, beam_radius(POSITIONS, 1500, TRUE_Z0, TRUE_ZR) ** 2)
    assert (fit.amplitude, fit.z0, fit.zr) == pytest.approx((1500, TRUE_Z0, TRUE_ZR), rel=1e-3)


def test_fit_with_positions_relative_to_focus():
    z = np.arange(-2, 3)
    fit = fit_focus(z, beam_radius(z, 1500, 0, TRUE_ZR) ** 2)
    assert fit.zr == pytest.approx(TRUE_ZR)


def test_spot_is_found_despite_hot_pixels(images):
    for image in images:
        assert np.allclose(find_spot(clean(image)), (150, 160), atol=3)


def test_corrected_method_recovers_rayleigh_length(images):
    cleaned = [clean(i) for i in images]
    signals = [corrected_signal(i, find_spot(i)) for i in cleaned]
    assert fit_focus(POSITIONS, signals).zr == pytest.approx(TRUE_ZR, rel=0.1)


def test_report_signal_contains_the_background():
    """The 2024 sum includes the background in every pixel of the box."""
    image = synthetic_image(15, np.random.default_rng(2), defects=0)
    signal, pixels = report_signal(image)
    brighter, same_pixels = report_signal(image + 1000)
    assert same_pixels == pixels
    assert brighter - signal == pytest.approx(1000 * pixels)


def test_corrected_signal_ignores_uniform_background(images):
    image = clean(images[0])
    assert corrected_signal(image + 5000, (150, 160)) == pytest.approx(corrected_signal(image, (150, 160)))


def test_box_outside_image_is_rejected(images):
    with pytest.raises(ValueError, match="leaves the image"):
        corrected_signal(clean(images[0]), (10, 160))
