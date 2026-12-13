import math

import numpy as np


MAX_STARS = 120
MIN_PEAK_SIGNAL_TO_NOISE = 12.0
MIN_SUPPORTING_PIXELS = 4
MIN_SUPPORTING_PIXEL_SIGNAL_TO_NOISE = 2.0
GRID_COLUMNS = 12
GRID_ROWS = 8
MAX_STARS_PER_CELL = 2


def _find_stars(data):
    """Find a sparse set of bright, unsaturated stars across the image."""
    source = np.asarray(data)
    plane = np.asarray(source, dtype=np.float32)
    if plane.ndim != 2 or min(plane.shape) < 32:
        raise ValueError("Image is too small for star detection.")

    height, width = plane.shape
    finite = np.isfinite(plane)
    finite_values = plane[finite]
    if finite_values.size < 1000:
        raise ValueError("Not enough valid image pixels for star detection.")

    sample = finite_values[:: max(1, finite_values.size // 500_000)]
    background = float(np.median(sample))
    mad = float(np.median(np.abs(sample - background)))
    noise_estimates = [1.4826 * mad]
    step = max(1, int(math.ceil(math.sqrt((height * width) / 500_000))))
    left = plane[::step, :-1:step]
    right = plane[::step, 1::step]
    shared_width = min(left.shape[1], right.shape[1])
    differences = (right[:, :shared_width] - left[:, :shared_width]).ravel()
    differences = differences[np.isfinite(differences)]
    if differences.size:
        difference_median = float(np.median(differences))
        noise_estimates.append(1.048 * float(np.median(np.abs(differences - difference_median))))
    if np.issubdtype(source.dtype, np.integer):
        noise_estimates.append(0.5)
    noise = max(*noise_estimates, float(np.finfo(np.float32).eps))
    threshold = background + 5.0 * noise

    core = plane[1:-1, 1:-1]
    candidate_mask = finite[1:-1, 1:-1] & (core > threshold)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            neighbor = plane[1 + dy : height - 1 + dy, 1 + dx : width - 1 + dx]
            candidate_mask &= core > neighbor

    candidates = np.argwhere(candidate_mask)
    if candidates.size == 0:
        raise ValueError("No stars were detected. Check focus and image signal.")

    candidate_y = candidates[:, 0] + 1
    candidate_x = candidates[:, 1] + 1
    candidate_signal = plane[candidate_y, candidate_x] - background
    if candidates.shape[0] > 12000:
        strongest = np.argpartition(candidate_signal, -12000)[-12000:]
        candidate_x = candidate_x[strongest]
        candidate_y = candidate_y[strongest]

    accepted = []
    radius = 4
    yy, xx = np.mgrid[-radius : radius + 1, -radius : radius + 1]
    for x, y in zip(candidate_x.tolist(), candidate_y.tolist()):
        patch = plane[y - radius : y + radius + 1, x - radius : x + radius + 1]
        if patch.shape != xx.shape or not np.all(np.isfinite(patch)):
            continue
        edge = np.concatenate((patch[0], patch[-1], patch[1:-1, 0], patch[1:-1, -1]))
        local_background = float(np.median(edge))
        weights = np.maximum(patch - local_background - 0.4 * noise, 0)
        total = float(weights.sum())
        peak = float(patch[radius, radius] - local_background)
        if total <= 0 or peak < MIN_PEAK_SIGNAL_TO_NOISE * noise:
            continue

        neighbors = patch[radius - 1 : radius + 2, radius - 1 : radius + 2].copy()
        neighbors[1, 1] = local_background
        supporting_pixels = neighbors > (
            local_background + MIN_SUPPORTING_PIXEL_SIGNAL_TO_NOISE * noise
        )
        if np.count_nonzero(supporting_pixels) < MIN_SUPPORTING_PIXELS:
            continue

        # Reject saturated or clipped cores, which make a star appear too wide.
        if np.issubdtype(source.dtype, np.integer) and peak >= np.iinfo(source.dtype).max - local_background - noise:
            continue

        centroid_x = float((weights * xx).sum() / total)
        centroid_y = float((weights * yy).sum() / total)
        variance_x = float((weights * (xx - centroid_x) ** 2).sum() / total)
        variance_y = float((weights * (yy - centroid_y) ** 2).sum() / total)
        covariance = float((weights * (xx - centroid_x) * (yy - centroid_y)).sum() / total)
        eigenvalues = np.linalg.eigvalsh([[variance_x, covariance], [covariance, variance_y]])
        minor, major = (float(value) for value in eigenvalues)
        if minor <= 0 or major / minor > 3.0:
            continue
        fwhm = 2.35482 * math.sqrt((minor + major) / 2.0)
        if 0.8 <= fwhm <= 10.0:
            accepted.append((x + centroid_x, y + centroid_y, fwhm, peak))

    # Limit each part of the frame before applying the global cap. Otherwise a
    # bright star cluster can crowd out useful stars elsewhere in the image.
    accepted.sort(key=lambda star: (-star[3], star[1], star[0]))
    selected = []
    cell_counts = {}
    for star in accepted:
        column = min(GRID_COLUMNS - 1, int(star[0] * GRID_COLUMNS / width))
        row = min(GRID_ROWS - 1, int(star[1] * GRID_ROWS / height))
        cell = (column, row)
        if cell_counts.get(cell, 0) >= MAX_STARS_PER_CELL:
            continue
        selected.append(star[:3])
        cell_counts[cell] = cell_counts.get(cell, 0) + 1
        if len(selected) == MAX_STARS:
            break

    return width, height, selected


def detect_stars(data):
    width, height, stars = _find_stars(data)
    return {
        "width": int(width),
        "height": int(height),
        "stars_count": len(stars),
        "median_fwhm_px": float(np.median([star[2] for star in stars])) if stars else None,
        "stars": [
            {"x": float(x), "y": float(y), "fwhm_px": float(fwhm)}
            for x, y, fwhm in stars
        ],
    }
