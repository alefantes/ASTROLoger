from io import BytesIO

import numpy as np
from astropy.io import fits
from PIL import Image

from app.fits.image_type import bayer_pattern, classify_image


def preview_png(
    service,
    file_id: str,
    hdu_index: int,
    *,
    max_size: int = 2048,
    black: float | None = None,
    white: float | None = None,
    black_value: float | None = None,
    white_value: float | None = None,
    midtone: float = 0.5,
    mode: str = "asinh",
    invert: bool = False,
    debayer: bool = False,
) -> bytes:
    plane, output_mode = preview_data_array(
        service,
        file_id,
        hdu_index,
        max_size=max_size,
        debayer=debayer,
    )
    image = _stretch(
        plane,
        black=black,
        white=white,
        black_value=black_value,
        white_value=white_value,
        midtone=midtone,
        mode=mode,
        invert=invert,
    )
    output = BytesIO()
    Image.fromarray(image, mode=output_mode).save(output, format="PNG")
    return output.getvalue()


def preview_data(
    service,
    file_id: str,
    hdu_index: int,
    *,
    max_size: int = 2048,
    debayer: bool = False,
) -> tuple[bytes, int, int, int]:
    """Return a downsampled FITS preview as little-endian float32 pixels."""
    plane, _ = preview_data_array(
        service,
        file_id,
        hdu_index,
        max_size=max_size,
        debayer=debayer,
    )
    height, width = plane.shape[:2]
    channels = plane.shape[2] if plane.ndim == 3 else 1
    pixels = np.ascontiguousarray(plane, dtype=np.dtype("<f4"))
    return pixels.tobytes(), width, height, channels


def aberration_inspector_data(
    service,
    file_id: str,
    hdu_index: int,
    *,
    debayer: bool = False,
) -> tuple[bytes, int, int, int]:
    """Return nine full-resolution crops as one float32 preview image."""
    path = service._path_for(file_id)
    with fits.open(path, memmap=False) as hdul:
        data = service._image_data(hdul, hdu_index)
        header = hdul[hdu_index].header
        image_type = classify_image(data, header)
        plane = service._display_plane(data)
        height, width = plane.shape
        if min(width, height) < 3:
            raise ValueError("Image is too small for aberration inspection.")

        tile_size = min(256, width // 3, height // 3)
        gap = max(2, round(tile_size * 0.03))
        channels = 3 if image_type == "rgb" or (image_type == "bayer" and debayer) else 1
        side = 3 * tile_size + 2 * gap
        shape = (side, side, channels) if channels == 3 else (side, side)
        mosaic = np.full(shape, np.nan, dtype=np.float32)
        x_starts = (0, (width - tile_size) // 2, width - tile_size)
        y_starts = (0, (height - tile_size) // 2, height - tile_size)

        for row, y in enumerate(y_starts):
            for column, x in enumerate(x_starts):
                if image_type == "rgb":
                    tile = np.moveaxis(data[:, y:y + tile_size, x:x + tile_size], 0, -1)
                elif image_type == "bayer" and debayer:
                    # Keep one raw-pixel border for interpolation at crop edges.
                    left, top = max(0, x - 1), max(0, y - 1)
                    right = min(width, x + tile_size + 1)
                    bottom = min(height, y + tile_size + 1)
                    pattern = bayer_pattern(header)
                    shifted_pattern = "".join(
                        pattern[((dy + top) % 2) * 2 + (dx + left) % 2]
                        for dy in range(2) for dx in range(2)
                    )
                    crop = np.asarray(plane[top:bottom, left:right], dtype=np.float32)
                    tile = _debayer(crop, shifted_pattern)[
                        y - top:y - top + tile_size, x - left:x - left + tile_size
                    ]
                else:
                    tile = plane[y:y + tile_size, x:x + tile_size]

                target_y = row * (tile_size + gap)
                target_x = column * (tile_size + gap)
                mosaic[target_y:target_y + tile_size, target_x:target_x + tile_size] = tile

    pixels = np.ascontiguousarray(mosaic, dtype=np.dtype("<f4"))
    return pixels.tobytes(), side, side, channels


def preview_data_array(
    service,
    file_id: str,
    hdu_index: int,
    *,
    max_size: int = 2048,
    debayer: bool = False,
) -> tuple[np.ndarray, str]:
    path = service._path_for(file_id)
    with fits.open(path, memmap=False) as hdul:
        data = service._image_data(hdul, hdu_index)
        header = hdul[hdu_index].header
        image_type = classify_image(data, header)
        if image_type == "rgb":
            largest = max(data.shape[1:])
            stride = max(1, int(np.ceil(largest / max_size)))
            channels = data[:, ::stride, ::stride]
            return np.moveaxis(channels, 0, -1).astype(np.float32, copy=False), "RGB"

        plane = service._display_plane(data).astype(np.float32, copy=False)
        output_mode = "L"
        if image_type == "bayer" and debayer:
            plane = _debayer(plane, bayer_pattern(header))
            output_mode = "RGB"
        plane = _downsample(plane, max_size)
        return plane, output_mode


def _debayer(data, pattern: str):
    height, width = data.shape[:2]
    masks = {channel: np.zeros((height, width), dtype=bool) for channel in "RGB"}
    for index, channel in enumerate(pattern):
        row_offset = index // 2
        col_offset = index % 2
        masks[channel][row_offset::2, col_offset::2] = True

    channels = [_interpolate_bayer_channel(data, masks[channel]) for channel in "RGB"]
    return np.stack(channels, axis=-1)


def _interpolate_bayer_channel(data, mask):
    values = np.where(mask, data, 0)
    weights = mask.astype(np.float32)
    value_sum = _box_sum(values)
    weight_sum = _box_sum(weights)
    channel = np.divide(value_sum, weight_sum, out=np.zeros_like(data, dtype=np.float32), where=weight_sum > 0)
    channel[mask] = data[mask]
    return channel


def _box_sum(values):
    padded = np.pad(values, ((1, 1), (1, 1)), mode="constant", constant_values=0)
    total = np.zeros(values.shape, dtype=np.float32)
    for row_offset in range(3):
        for col_offset in range(3):
            total += padded[row_offset : row_offset + values.shape[0], col_offset : col_offset + values.shape[1]]
    return total


def _downsample(data, max_size: int):
    height, width = data.shape[:2]
    largest = max(height, width)
    if largest <= max_size:
        return data
    stride = int(np.ceil(largest / max_size))
    return data[::stride, ::stride]


def _stretch(
    data,
    *,
    black: float | None,
    white: float | None,
    black_value: float | None,
    white_value: float | None,
    midtone: float,
    mode: str,
    invert: bool,
):
    finite = data[np.isfinite(data)]
    if finite.size == 0:
        return np.zeros(data.shape, dtype=np.uint8)

    if black_value is not None or white_value is not None:
        black = float(black_value) if black_value is not None else float(np.percentile(finite, 0.5))
        white = float(white_value) if white_value is not None else float(np.percentile(finite, 99.5))
    elif black is not None and white is not None and 0 <= black <= 1 and 0 <= white <= 1:
        black = float(np.percentile(finite, black * 100))
        white = float(np.percentile(finite, white * 100))
    elif black is None:
        black = float(np.percentile(finite, 0.5))
    if white is None:
        white = float(np.percentile(finite, 99.5))
    if white <= black:
        white = black + 1

    normalized = np.clip((data - black) / (white - black), 0, 1)
    normalized[~np.isfinite(normalized)] = 0
    normalized = _midtone(normalized, midtone)

    if mode == "log":
        normalized = np.log1p(9 * normalized) / np.log(10)
    elif mode == "asinh":
        normalized = np.arcsinh(10 * normalized) / np.arcsinh(10)

    if invert:
        normalized = 1 - normalized
    return np.round(normalized * 255).astype(np.uint8)


def _midtone(values, midtone: float):
    if abs(midtone - 0.5) < 0.001:
        return values
    m = np.clip(midtone, 0.001, 0.999)
    denominator = ((2 * m - 1) * values) - m
    return np.clip(((m - 1) * values) / denominator, 0, 1)
