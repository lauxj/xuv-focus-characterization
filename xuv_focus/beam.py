"""Gaussian beam fit with axial distances in mm and radii in µm."""
from dataclasses import dataclass

import numpy as np
from scipy.optimize import curve_fit

WAVELENGTH_NM = 62.0  # 13th harmonic of 800 nm, assumed to dominate


def beam_radius(z, w0, z0, zr):
    return w0 * np.sqrt(1 + ((np.asarray(z, dtype=float) - z0) / zr) ** 2)


def waist_um(zr_mm, wavelength_nm=WAVELENGTH_NM):
    """Waist of an ideal (M^2 = 1) Gaussian beam with Rayleigh length zr."""
    return float(np.sqrt(zr_mm * 1e-3 * wavelength_nm * 1e-9 / np.pi) * 1e6)


@dataclass
class FocusFit:
    amplitude: float  # sqrt(signal) at the focus, arbitrary units
    z0: float
    zr: float
    zr_err: float  # 1 sigma, from the scatter of the points around the fit

    @property
    def waist(self):
        return waist_um(self.zr)


def fit_focus(positions_mm, signals):
    """Fit the radius model to sqrt(signal), assuming signal scales with spot area."""
    z = np.asarray(positions_mm, dtype=float)
    signals = np.asarray(signals, dtype=float)
    if np.any(signals <= 0):
        raise ValueError("signals must be positive")
    y = np.sqrt(signals)
    span = np.ptp(z)
    guess = (y.min(), z.mean(), span / 2)
    bounds = ([0, z.min() - span, 1e-3], [np.inf, z.max() + span, np.inf])
    # A scan centred on zero still needs a positive scale for z0.
    scale = (y.min(), max(abs(z.mean()), span), span / 2)
    p, cov = curve_fit(beam_radius, z, y, p0=guess, bounds=bounds, x_scale=scale)
    return FocusFit(*(float(v) for v in p), zr_err=float(np.sqrt(cov[2, 2])))
