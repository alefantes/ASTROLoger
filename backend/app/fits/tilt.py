import math

import numpy as np


def analyze_tilt(data):
    """Estimate a focus-size gradient from unsaturated stellar profiles."""
    source = np.asarray(data)
    plane = np.asarray(source, dtype=np.float32)
    if plane.ndim != 2 or min(plane.shape) < 32:
        raise ValueError("Image is too small for tilt analysis.")

    height, width = plane.shape
    finite = np.isfinite(plane)
    finite_values = plane[finite]
    if finite_values.size < 1000:
        raise ValueError("Not enough valid image pixels for tilt analysis.")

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
        if total <= 0 or peak < 5.0 * noise:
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
            accepted.append((x + centroid_x, y + centroid_y, fwhm))

    if len(accepted) < 12:
        raise ValueError("Too few usable stars were detected for a reliable tilt estimate.")

    stars = np.asarray(accepted, dtype=np.float64)
    roi_side = min(width, height) * 0.5
    center_x = width / 2
    center_y = height / 2
    corner_offset = roi_side / 2
    corner_window = roi_side * 0.18
    center_window = roi_side * 0.20
    zone_centers = {
        "top_left": (center_x - corner_offset, center_y - corner_offset, corner_window),
        "top_right": (center_x + corner_offset, center_y - corner_offset, corner_window),
        "bottom_left": (center_x - corner_offset, center_y + corner_offset, corner_window),
        "bottom_right": (center_x + corner_offset, center_y + corner_offset, corner_window),
        "center": (center_x, center_y, center_window),
    }
    zones = {}
    for name, (zone_x, zone_y, window_size) in zone_centers.items():
        half_window = window_size / 2
        mask = (
            (stars[:, 0] >= zone_x - half_window)
            & (stars[:, 0] < zone_x + half_window)
            & (stars[:, 1] >= zone_y - half_window)
            & (stars[:, 1] < zone_y + half_window)
        )
        regional = stars[mask]
        zones[name] = {
            "fwhm_px": float(np.median(regional[:, 2])) if len(regional) >= 3 else None,
            "stars": int(len(regional)),
        }

    corner_names = ("top_left", "top_right", "bottom_left", "bottom_right")
    available = [name for name in corner_names if zones[name]["fwhm_px"] is not None]
    if len(available) < 4:
        raise ValueError("Not enough stars in the corner regions to estimate sensor tilt.")

    # Fit the corner FWHM values to a plane using normalized sensor coordinates.
    positions = {
        "top_left": (-1.0, -1.0),
        "top_right": (1.0, -1.0),
        "bottom_left": (-1.0, 1.0),
        "bottom_right": (1.0, 1.0),
    }
    design = np.asarray([[positions[name][0], positions[name][1], 1.0] for name in available])
    values = np.asarray([zones[name]["fwhm_px"] for name in available], dtype=np.float64)
    slope_x, slope_y, _ = np.linalg.lstsq(design, values, rcond=None)[0]
    predicted = {
        name: float(slope_x * x + slope_y * y)
        for name, (x, y) in positions.items()
    }
    highest = max(predicted, key=predicted.get)
    lowest = min(predicted, key=predicted.get)
    spread = max(predicted.values()) - min(predicted.values())
    mean_fwhm = float(np.median(values))
    has_gradient = spread >= 0.03
    return {
        "width": int(width),
        "height": int(height),
        "stars_used": int(len(accepted)),
        "zones": zones,
        "tilt": {
            "spread_px": float(spread),
            "spread_percent": float(spread / mean_fwhm * 100.0) if mean_fwhm else None,
            "high_side": highest if has_gradient else None,
            "low_side": lowest if has_gradient else None,
            "slope_x": float(slope_x),
            "slope_y": float(slope_y),
        },
        "warnings": [],
    }
