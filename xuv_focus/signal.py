"""Integrate a phosphor spot using the 2024 or 2026 method."""
import numpy as np
from scipy.ndimage import gaussian_filter, median_filter
from skimage.feature import blob_log
from skimage.filters import threshold_otsu

REPORT_OFFSET = 3000
REPORT_UPPER_CUT = 33000
REPORT_PADDING = 20


def report_signal(image):
    """Return the 2024 signal and the area of the box fitted to the spot."""
    img = np.clip(image.astype(np.int64) - REPORT_OFFSET, 0, None)
    img[img > REPORT_UPPER_CUT] = 0
    binary = (img > threshold_otsu(img)).astype(np.uint8) * 255
    blobs = blob_log(binary, max_sigma=30, num_sigma=10, threshold=0.1)
    if len(blobs) == 0:
        raise ValueError("no spot detected")
    row, col, sigma = blobs[np.argmax(blobs[:, 2])]
    top = max(0, int(row - sigma) - REPORT_PADDING)
    left = max(0, int(col - sigma) - REPORT_PADDING)
    bottom = min(img.shape[0] - 1, int(row + sigma) + REPORT_PADDING)
    right = min(img.shape[1] - 1, int(col + sigma) + REPORT_PADDING)
    box = img[top:bottom, left:right]
    return float(box.sum()), box.size


def clean(image):
    """Remove isolated defective pixels with a 3x3 median filter."""
    return median_filter(np.asarray(image, dtype=float), size=3)


def find_spot(image, smoothing=8):
    """Locate the spot after removing broad background variations."""
    contrast = gaussian_filter(image, smoothing) - gaussian_filter(image, 5 * smoothing)
    return np.unravel_index(contrast.argmax(), image.shape)


def corrected_signal(image, centre, half_width=40, ring=15):
    """Background-subtracted sum in a fixed box around `centre`.

    The background is the median of a frame `ring` pixels wide around the box.
    """
    row, col = centre
    outer = half_width + ring
    if min(row, col) < outer or row + outer > image.shape[0] or col + outer > image.shape[1]:
        raise ValueError(f"box around {centre} leaves the image")
    patch = image[row - outer:row + outer, col - outer:col + outer]
    inside = np.zeros(patch.shape, dtype=bool)
    inside[ring:-ring, ring:-ring] = True
    return float((patch[inside] - np.median(patch[~inside])).sum())
