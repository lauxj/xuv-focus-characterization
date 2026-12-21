"""Figures, in the style of the 2024 report."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .beam import beam_radius

BLUE, ORANGE, RED = "tab:blue", "tab:orange", "tab:red"
DPI = 180


def _save(fig, path):
    fig.savefig(path, dpi=DPI)
    plt.close(fig)


def plot_spots(path, crops, offsets_um):
    """Beam profiles in one row (report Figure 7)."""
    vmax = max(np.percentile(c, 99.5) for c in crops)
    fig, axes = plt.subplots(1, len(crops), figsize=(14, 1.75), layout="constrained")
    for ax, crop, offset in zip(axes, crops, offsets_um):
        ax.imshow(crop, vmin=0, vmax=vmax)
        ax.set_title(f"{round(offset, -2):+.0f}", fontsize=11)
        ax.set_xticks([])
        ax.set_yticks([])
    fig.supxlabel("Offset to focal plane (µm)", fontsize=11)
    _save(fig, path)


def plot_overlay(path, images):
    """Maximum projection of all runs (report Figure 8)."""
    top, bottom, left, right = 150, 435, 110, 750
    overlay = np.max(images, axis=0)[top:bottom, left:right]
    fig, ax = plt.subplots(figsize=(10, 4.6), layout="constrained")
    im = ax.imshow(overlay, vmin=1500, vmax=np.percentile(overlay, 99.8),
                   extent=(left, right, bottom, top))
    ax.set_title("Overlay of XUV beam profiles", fontsize=14)
    ax.set_xlabel("Camera column (px)")
    ax.set_ylabel("Camera row (px)")
    fig.colorbar(im, ax=ax, shrink=0.85, label="Counts above background")
    _save(fig, path)


def _draw_fit(ax, z, signals, used, fit, title):
    offset = (z - fit.z0) * 1e3
    y = np.sqrt(signals)
    grid = np.linspace(z.min(), z.max(), 300)
    ax.plot((grid - fit.z0) * 1e3, beam_radius(grid, fit.amplitude, fit.z0, fit.zr), ":", color=ORANGE, lw=2.2,
            label="Fit curve")
    ax.plot(offset[~used], y[~used], "x", color=RED, ms=7, mew=1.6, label="Excluded points")
    ax.plot(offset[used], y[used], "o", color=BLUE, ms=6, label="Fitting points")
    ax.text(0.5, 0.95, f"Rayleigh length: ({fit.zr:.2f} ± {fit.zr_err:.2f}) mm", transform=ax.transAxes,
            ha="center", va="top", bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="black"))
    ax.set_title(title)
    ax.set_xlabel("Offset to focal plane (µm)")
    ax.set_ylabel(r"$\sqrt{\mathrm{Integrated\,signal}}$ (arb. u.)")
    ax.grid(linestyle="--", linewidth=0.5)


def plot_fit(path, z, signals, used, fit):
    """Integrated intensity with fit (report Figure 10)."""
    fig, ax = plt.subplots(figsize=(10, 5.6), layout="constrained")
    _draw_fit(ax, z, signals, used, fit, "Integrated Intensity")
    ax.legend(loc="lower right")
    _save(fig, path)


def plot_comparison(path, z, used, report, report_fit, box_pixels, corrected, corrected_fit):
    """Report method next to the corrected one."""
    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 5), layout="constrained")
    _draw_fit(a, z, report, used, report_fit, "Report (2024)")
    scale = np.sqrt(report[used]).mean() / np.sqrt(box_pixels[used]).mean()
    a.plot((z - report_fit.z0) * 1e3, scale * np.sqrt(box_pixels), "s", ms=11, mfc="none", mec="0.35",
           label="Box size only, no image data")
    _draw_fit(b, z, corrected, used, corrected_fit, "Background subtracted")
    for ax in (a, b):
        low, high = ax.get_ylim()
        ax.set_ylim(low - 0.28 * (high - low), high)
        ax.legend(loc="lower center", ncol=2, fontsize=9)
    _save(fig, path)


def plot_beam_profile(path, fit):
    """Gaussian beam with Rayleigh length and waist (report Figure 12)."""
    zr, w0 = fit.zr * 1e3, fit.waist
    z = np.linspace(-3 * zr, 3 * zr, 400)
    w = beam_radius(z, w0, 0, zr)
    fig, ax = plt.subplots(figsize=(10, 5), layout="constrained")
    ax.fill_between(z, -w, w, color=BLUE, alpha=0.25, lw=0)
    ax.plot(z, w, color=BLUE, lw=2, label="Beam radius $w(z)$")
    ax.plot(z, -w, color=BLUE, lw=2)
    ax.axvline(-zr, color="grey", ls="--", label="Rayleigh length")
    ax.axvline(zr, color="grey", ls="--")
    arrow = dict(arrowstyle="<->", shrinkA=0, shrinkB=0, lw=1.5)
    ax.annotate("", (0, 0), (0, w0), arrowprops=dict(arrow, color="black"))
    ax.annotate("", (-zr, 0), (-zr, np.sqrt(2) * w0), arrowprops=dict(arrow, color="black"))
    ax.annotate("", (-zr, 0), (0, 0), arrowprops=dict(arrow, color=RED))
    ax.text(0.04 * zr, w0 / 2, f"$w_0$ = {w0:.1f} µm", va="center")
    ax.text(-1.04 * zr, w0 / 2, r"$\sqrt{2}\,w_0$", ha="right", va="center")
    ax.text(-zr / 2, -0.35, f"$z_R$ = {fit.zr:.2f} mm", color=RED, ha="center", va="top")
    ax.set_title("Gaussian Beam Profile with Rayleigh Length")
    ax.set_xlabel("Offset to focal plane (µm)")
    ax.set_ylabel("1/e$^2$ beam radius (µm)")
    ax.grid(linestyle="--", linewidth=0.5)
    ax.legend(loc="upper center")
    _save(fig, path)
