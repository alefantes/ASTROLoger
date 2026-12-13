#ASTROLoger/backend/app/services/light_pollution_service.py
import math
import os
import threading
from collections import OrderedDict
from io import BytesIO

import numpy as np
import rasterio
from PIL import Image
from affine import Affine
from rasterio.enums import Resampling
from rasterio.transform import from_bounds, rowcol
from rasterio.warp import reproject, transform
try:
    from global_land_mask import globe
    HAS_LAND_MASK = True
except Exception:
    HAS_LAND_MASK = False

_raster = None
_raster_scale = None
_raster_lock = threading.Lock()
_tile_cache = OrderedDict()
_tile_cache_lock = threading.Lock()
_tile_cache_max_items = int(os.getenv("LP_TILE_CACHE_MAX_ITEMS", "512"))
_tile_algorithm_version = 3
_raster_path = os.environ.get("ASTROLOGER_LIGHT_POLLUTION_FILE") or os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "data",
    "lightpollution.tif",
)
WEB_MERCATOR_BOUNDS = 20037508.342789244
# Empirical geocalibration for current raster:
# query shifts are applied to input lat/lon before sampling.
# They can be tuned at runtime via env without code edits.
LP_QUERY_SHIFT_LAT_DEG = float(os.getenv("LP_QUERY_SHIFT_LAT_DEG", "0.0"))
LP_QUERY_SHIFT_LON_DEG = float(os.getenv("LP_QUERY_SHIFT_LON_DEG", "0.0"))
LP_WATER_MASK_ENABLED = os.getenv("LP_WATER_MASK_ENABLED", "1") == "1"


def get_raster_path():
    return _raster_path


def get_raster_status():
    exists = os.path.exists(_raster_path)
    status = {
        "exists": exists,
        "filename": os.path.basename(_raster_path),
        "path": _raster_path,
        "size": 0,
        "updated_at": None,
    }
    if exists:
        stat = os.stat(_raster_path)
        status["size"] = stat.st_size
        status["updated_at"] = stat.st_mtime
    return status


def reset_raster_cache():
    global _raster, _raster_scale
    with _raster_lock:
        if _raster is not None:
            try:
                _raster.close()
            except Exception:
                pass
            _raster = None
        _raster_scale = None
    clear_tile_cache()


def clear_tile_cache():
    with _tile_cache_lock:
        _tile_cache.clear()


def _tile_cache_key(x: int, y: int, z: int, tile_size: int):
    try:
        raster_mtime = os.path.getmtime(_raster_path)
    except OSError:
        raster_mtime = 0
    return (
        _tile_algorithm_version,
        z,
        x,
        y,
        tile_size,
        raster_mtime,
        LP_QUERY_SHIFT_LAT_DEG,
        LP_QUERY_SHIFT_LON_DEG,
        LP_WATER_MASK_ENABLED,
    )


def _get_cached_tile(key):
    with _tile_cache_lock:
        tile = _tile_cache.get(key)
        if tile is None:
            return None
        _tile_cache.move_to_end(key)
        return tile


def _set_cached_tile(key, tile_png: bytes):
    if _tile_cache_max_items <= 0:
        return
    with _tile_cache_lock:
        _tile_cache[key] = tile_png
        _tile_cache.move_to_end(key)
        while len(_tile_cache) > _tile_cache_max_items:
            _tile_cache.popitem(last=False)


def validate_raster_file(path):
    with rasterio.open(path) as raster:
        raster.read(1, out_shape=(1, 1), resampling=Resampling.nearest)


def load_raster():
    global _raster
    if _raster is not None:
        return _raster
    with _raster_lock:
        if _raster is None:
            if not os.path.exists(_raster_path):
                print(f"[WARN] Raster file not found: {_raster_path}")
                return None
            try:
                _raster = rasterio.open(_raster_path)
                print("[OK] Raster loaded successfully")
                print(f"   Bounds: {_raster.bounds}")
                print(f"   CRS: {_raster.crs}")
            except Exception as e:
                print(f"[ERROR] Error loading raster: {e}")
                _raster = None
    return _raster


def _is_class_raster(raster) -> bool:
    global _raster_scale
    if _raster_scale is not None:
        return _raster_scale == "class"

    document_name = str(raster.tags().get("TIFFTAG_DOCUMENTNAME", "")).lower()
    if "vnl_" in document_name or "vcmslcfg" in document_name:
        _raster_scale = "radiance"
        return False

    sample = raster.read(
        1,
        out_shape=(min(512, raster.height), min(1024, raster.width)),
        resampling=Resampling.nearest,
    ).astype(np.float32)
    valid = np.isfinite(sample) & (sample >= 0)
    if not np.any(valid):
        _raster_scale = "radiance"
        return False

    values = sample[valid]
    max_value = float(np.nanmax(values))
    p999 = float(np.percentile(values, 99.9))
    has_fractional_values = bool(np.any(np.abs(values - np.rint(values)) > 0.01))

    _raster_scale = "class" if max_value <= 21 and p999 <= 21 and not has_fractional_values else "radiance"
    return _raster_scale == "class"


def _transform_wgs84_to_raster(raster, lon, lat):
    # Apply empirical coordinate correction first (in WGS84 space).
    lon = lon + LP_QUERY_SHIFT_LON_DEG
    lat = lat + LP_QUERY_SHIFT_LAT_DEG
    if raster.crs is None:
        return lon, lat
    if str(raster.crs).upper() in ("EPSG:4326", "WGS84"):
        return lon, lat
    x_vals, y_vals = transform("EPSG:4326", raster.crs, [lon], [lat])
    return x_vals[0], y_vals[0]


def _xyz_to_web_mercator_bounds(x, y, z):
    n = 2 ** z
    tile_size = (2 * WEB_MERCATOR_BOUNDS) / n
    min_x = -WEB_MERCATOR_BOUNDS + x * tile_size
    max_x = min_x + tile_size
    max_y = WEB_MERCATOR_BOUNDS - y * tile_size
    min_y = max_y - tile_size
    return min_x, min_y, max_x, max_y


def _bortle_to_rgba(bortle):
    # Tile palette tuned for visual readability:
    # low classes are near-transparent, high classes are saturated.
    color_map = {
        1: (70, 110, 180, 0),
        2: (90, 135, 210, 24),
        3: (105, 165, 225, 38),
        4: (95, 190, 150, 56),
        5: (165, 210, 110, 76),
        6: (235, 215, 110, 98),
        7: (245, 165, 95, 124),
        8: (235, 110, 115, 150),
        9: (210, 85, 145, 170),
    }
    return color_map.get(int(bortle), (0, 0, 0, 0))


def _value_to_bortle(value: float) -> float:
    # This project uses a discrete class raster (0..21).
    # A single pixel can be noisy in urban areas, so we map class values
    # through a smooth curve to get a stable Bortle estimate close to
    # user-facing online maps.
    if value <= 0:
        return 1.0
    if value <= 21:
        return 1.0 + 8.0 / (1.0 + math.exp(-(value - 3.0) / 1.1))
    return float(radiance_to_bortle(value))


def _class_to_tile_bortle(value: np.ndarray) -> np.ndarray:
    # Color normalization for class rasters (0..21).
    # Keep this mapping less aggressive than popup mapping so the map
    # remains visually informative instead of saturating to class 9.
    classes = np.rint(np.clip(value, 0, 21)).astype(np.int16)
    out = np.zeros_like(classes, dtype=np.uint8)
    # Conservative visualization scale: avoids painting huge regions as "high".
    out[(classes >= 0) & (classes <= 4)] = 1
    out[(classes >= 5) & (classes <= 6)] = 2
    out[(classes >= 7) & (classes <= 8)] = 3
    out[(classes >= 9) & (classes <= 10)] = 4
    out[(classes >= 11) & (classes <= 12)] = 5
    out[(classes >= 13) & (classes <= 14)] = 6
    out[(classes >= 15) & (classes <= 16)] = 7
    out[(classes >= 17) & (classes <= 18)] = 8
    out[classes >= 19] = 9
    return out


def _effective_class_value(raster, lat: float, lon: float, radius_px: int = 12):
    x, y = _transform_wgs84_to_raster(raster, lon, lat)
    if not (
        raster.bounds.left <= x <= raster.bounds.right
        and raster.bounds.bottom <= y <= raster.bounds.top
    ):
        return None

    row, col = rowcol(raster.transform, x, y)
    if not (0 <= row < raster.height and 0 <= col < raster.width):
        return None

    row_min = max(0, row - radius_px)
    row_max = min(raster.height, row + radius_px + 1)
    col_min = max(0, col - radius_px)
    col_max = min(raster.width, col + radius_px + 1)

    window = ((row_min, row_max), (col_min, col_max))
    patch = raster.read(1, window=window).astype(np.float32)
    valid = np.isfinite(patch) & (patch >= 0)
    if not np.any(valid):
        return None

    center_value = float(patch[row - row_min, col - col_min])
    p85 = float(np.percentile(patch[valid], 85))
    # Center-weighted estimate prevents nearby city cores from leaking
    # into water/empty areas while still stabilizing noisy urban pixels.
    value = 0.75 * center_value + 0.25 * p85
    if center_value <= 4.0:
        value = min(value, center_value + 2.0)
    return float(value)


def _is_land_wgs84(lat: float, lon: float) -> bool:
    if not (HAS_LAND_MASK and LP_WATER_MASK_ENABLED):
        return True
    try:
        return bool(globe.is_land(lat, lon))
    except Exception:
        return True


def get_light_pollution_value(lat: float, lon: float):
    raster = load_raster()

    if raster is not None:
        try:
            if not _is_land_wgs84(lat, lon):
                # Prevent obvious false positives over open water when the
                # source raster has coastal/registration artifacts.
                print(f"[INFO] Water point detected at ({lat}, {lon}); applying sea cap")
                return (1.5, 2.0)
            value = _effective_class_value(raster, lat, lon, radius_px=12)
            if value is not None:
                bortle = _value_to_bortle(value)
                print(f"[INFO] Raster: ({lat}, {lon}) -> {value:.2f}, Bortle {bortle:.1f}")
                return (float(value), round(float(bortle), 1))
            print(f"[WARN] No raster data at ({lat}, {lon})")
        except Exception as e:
            print(f"[ERROR] Error reading raster: {e}")

    # If raster is available but we cannot read value, avoid faking city-based values.
    # This prevents confusing shifts and unexpected high classes in empty areas.
    if raster is not None:
        return (0.0, 1.0)

    return fallback_value(lat, lon)


def radiance_to_bortle(radiance):
    if radiance < 0.1:
        return 1
    if radiance < 0.2:
        return 2
    if radiance < 0.5:
        return 3
    if radiance < 1.0:
        return 4
    if radiance < 2.0:
        return 5
    if radiance < 5.0:
        return 6
    if radiance < 10.0:
        return 7
    if radiance < 20.0:
        return 8
    return 9


def generate_bortle_tile_png(x: int, y: int, z: int, tile_size: int = 256) -> bytes:
    try:
        cache_key = _tile_cache_key(x, y, z, tile_size)
        cached_tile = _get_cached_tile(cache_key)
        if cached_tile is not None:
            return cached_tile

        raster = load_raster()
        if raster is None:
            return _empty_tile(tile_size)

        min_x, min_y, max_x, max_y = _xyz_to_web_mercator_bounds(x, y, z)
        dst_transform = from_bounds(min_x, min_y, max_x, max_y, tile_size, tile_size)
        data = np.full((tile_size, tile_size), np.nan, dtype=np.float32)

        src_transform = raster.transform
        # Keep tile rendering consistent with point sampling correction.
        # For EPSG:4326 rasters, query shift in lon/lat corresponds to
        # opposite shift of source geotransform.
        if raster.crs is not None and str(raster.crs).upper() in ("EPSG:4326", "WGS84"):
            src_transform = Affine(
                raster.transform.a,
                raster.transform.b,
                raster.transform.c - LP_QUERY_SHIFT_LON_DEG,
                raster.transform.d,
                raster.transform.e,
                raster.transform.f - LP_QUERY_SHIFT_LAT_DEG,
            )

        with _raster_lock:
            reproject(
                source=rasterio.band(raster, 1),
                destination=data,
                src_transform=src_transform,
                src_crs=raster.crs,
                dst_transform=dst_transform,
                dst_crs="EPSG:3857",
                resampling=Resampling.bilinear,
                dst_nodata=np.nan,
            )

        valid = np.isfinite(data) & (data >= 0)
        if not np.any(valid):
            tile_png = _empty_tile(tile_size)
            _set_cached_tile(cache_key, tile_png)
            return tile_png

        bortle = np.zeros_like(data, dtype=np.uint8)
        # Detect raster scale once per source file. Per-tile detection breaks
        # dark radiance tiles because their local maximum can be below 20.
        if _is_class_raster(raster):
            bortle = _class_to_tile_bortle(data)
            bortle[~valid] = 0
        else:
            bortle[(data < 0.1) & valid] = 1
            bortle[(data >= 0.1) & (data < 0.2) & valid] = 2
            bortle[(data >= 0.2) & (data < 0.5) & valid] = 3
            bortle[(data >= 0.5) & (data < 1.0) & valid] = 4
            bortle[(data >= 1.0) & (data < 2.0) & valid] = 5
            bortle[(data >= 2.0) & (data < 5.0) & valid] = 6
            bortle[(data >= 5.0) & (data < 10.0) & valid] = 7
            bortle[(data >= 10.0) & (data < 20.0) & valid] = 8
            bortle[(data >= 20.0) & valid] = 9

        if HAS_LAND_MASK and LP_WATER_MASK_ENABLED:
            # Dampen open-water artifacts in the heatmap overlay.
            rows, cols = np.indices((tile_size, tile_size))
            x = dst_transform.c + (cols + 0.5) * dst_transform.a
            y = dst_transform.f + (rows + 0.5) * dst_transform.e
            lon_arr, lat_arr = transform(
                "EPSG:3857",
                "EPSG:4326",
                x.ravel().tolist(),
                y.ravel().tolist(),
            )
            land_mask = globe.is_land(np.array(lat_arr), np.array(lon_arr)).reshape(tile_size, tile_size)
            water = valid & (~land_mask)
            bortle[water] = np.minimum(bortle[water], 2)

        rgba = np.zeros((tile_size, tile_size, 4), dtype=np.uint8)
        for class_id in range(1, 10):
            class_mask = bortle == class_id
            if np.any(class_mask):
                rgba[class_mask] = _bortle_to_rgba(class_id)

        tile_png = _rgba_to_png_bytes(rgba)
        _set_cached_tile(cache_key, tile_png)
        return tile_png
    except Exception as e:
        print(f"[ERROR] Failed to generate tile z={z} x={x} y={y}: {e}")
        return _empty_tile(tile_size)


def _empty_tile(tile_size: int) -> bytes:
    rgba = np.zeros((tile_size, tile_size, 4), dtype=np.uint8)
    return _rgba_to_png_bytes(rgba)


def _rgba_to_png_bytes(rgba: np.ndarray) -> bytes:
    image = Image.fromarray(rgba, mode="RGBA")
    output = BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()


def fallback_value(lat, lon):
    cities = [
        (55.751244, 37.618423, 9),  # Moscow
        (59.934, 30.335, 8),  # Saint Petersburg
        (48.8566, 2.3522, 9),  # Paris
        (40.7128, -74.0060, 9),  # New York
        (35.6895, 139.6917, 8),  # Tokyo
        (51.5074, -0.1278, 8),  # London
        (34.0522, -118.2437, 8),  # Los Angeles
        (41.9028, 12.4964, 8),  # Rome
        (52.5200, 13.4050, 8),  # Berlin
    ]
    for clat, clon, bortle in cities:
        dist = math.hypot(lat - clat, lon - clon)
        if dist < 0.5:
            value = bortle * 2
            print(f"[INFO] Fallback (city): ({lat}, {lon}) -> {value:.2f} (est), Bortle {bortle}")
            return (value, bortle)

    if abs(lat) < 30 and 60 < lon < 100:
        print(f"[INFO] Fallback (Indian Ocean): ({lat}, {lon}) -> 0.05, Bortle 1")
        return (0.05, 1)

    value = 1.5
    bortle = 4
    print(f"[INFO] Fallback (default): ({lat}, {lon}) -> {value}, Bortle {bortle}")
    return (value, bortle)
