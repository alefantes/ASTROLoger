import hashlib
import math
import shutil
from pathlib import Path
from typing import Any

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from astropy.wcs.utils import proj_plane_pixel_scales

from app.fits.header import header_cards, is_editable_keyword, is_structural_keyword
from app.fits.image_type import classify_image
from app.fits.stars_analize import detect_stars
from app.fits.tilt import analyze_tilt


SUPPORTED_EXTENSIONS = {".fit", ".fits", ".fts"}

METADATA_ALIASES = {
    "object_name": ("OBJECT",),
    "date_obs": ("DATE-OBS",),
    "exposure_seconds": ("EXPTIME", "EXPOSURE"),
    "filter": ("FILTER",),
    "gain": ("GAIN",),
    "offset": ("OFFSET",),
    "temperature_c": ("CCD-TEMP",),
    "set_temperature_c": ("SET-TEMP",),
    "x_binning": ("XBINNING",),
    "y_binning": ("YBINNING",),
    "ra": ("RA", "OBJCTRA"),
    "dec": ("DEC", "OBJCTDEC"),
    "focal_length": ("FOCALLEN",),
    "camera": ("INSTRUME",),
    "telescope": ("TELESCOP",),
    "observer": ("OBSERVER",),
    "bayer_pattern": ("BAYERPAT",),
    "image_type": ("IMAGETYP",),
}

WCS_FIELDS = (
    "CRVAL1",
    "CRVAL2",
    "CRPIX1",
    "CRPIX2",
    "CTYPE1",
    "CTYPE2",
    "CD1_1",
    "CD1_2",
    "CD2_1",
    "CD2_2",
    "PC1_1",
    "PC1_2",
    "PC2_1",
    "PC2_2",
    "CDELT1",
    "CDELT2",
    "CROTA1",
    "CROTA2",
)


class FitsError(ValueError):
    pass


class FitsNotFoundError(FitsError):
    pass


class FitsService:
    def __init__(self):
        self._paths: dict[str, Path] = {}
        self._session_ids: dict[str, int | None] = {}

    def import_file(self, path: str, session_id: int | None = None) -> dict[str, Any]:
        resolved = self._validate_path(path)
        file_id = self._file_id(resolved)
        self._paths[file_id] = resolved
        self._session_ids[file_id] = session_id
        return self.summary(file_id)

    def summary(self, file_id: str) -> dict[str, Any]:
        path = self._path_for(file_id)
        warnings = []
        with fits.open(path, memmap=False) as hdul:
            hdus = [self._hdu_summary(index, hdu) for index, hdu in enumerate(hdul)]
            selected_hdu = self._first_image_hdu(hdul)
            metadata = {}
            statistics = None
            wcs = {"has_wcs": False, "fields": {}}
            if selected_hdu is None:
                warnings.append("No image HDU found.")
            else:
                header = hdul[selected_hdu].header
                metadata = self._metadata(header)
                statistics = self._statistics(hdul[selected_hdu].data, hdus[selected_hdu]["image_type"])
                wcs = self._wcs_summary(header, hdul[selected_hdu].data)
            return {
                "file_id": file_id,
                "path": str(path),
                "session_id": self._session_ids.get(file_id),
                "hdus": hdus,
                "selected_hdu": selected_hdu,
                "metadata": metadata,
                "statistics": statistics,
                "wcs": wcs,
                "warnings": warnings,
            }

    def header(self, file_id: str, hdu_index: int) -> list[dict[str, Any]]:
        path = self._path_for(file_id)
        with fits.open(path, memmap=False) as hdul:
            self._validate_hdu_index(hdul, hdu_index)
            return header_cards(hdul[hdu_index].header)

    def histogram(self, file_id: str, hdu_index: int, bins: int = 1024) -> dict[str, Any]:
        path = self._path_for(file_id)
        bins = max(2, min(int(bins), 4096))
        with fits.open(path, memmap=False) as hdul:
            data = self._image_data(hdul, hdu_index)
            image_type = classify_image(data, hdul[hdu_index].header)
            values = self._finite_values(data, image_type)
            if values.size == 0:
                return {"bins": bins, "counts": [], "edges": []}
            histogram_range = self._histogram_range(data, values)
            values = self._sample_values(values)
            counts, edges = np.histogram(values, bins=bins, range=histogram_range)
            return {
                "bins": bins,
                "counts": counts.astype(int).tolist(),
                "edges": edges.astype(float).tolist(),
            }

    def pixel(self, file_id: str, hdu_index: int, x: int, y: int) -> dict[str, Any]:
        path = self._path_for(file_id)
        with fits.open(path, memmap=False) as hdul:
            data = self._image_data(hdul, hdu_index)
            plane = self._display_plane(data)
            height, width = plane.shape[:2]
            if x < 0 or y < 0 or x >= width or y >= height:
                raise FitsError("Pixel coordinates are outside the image.")

            raw = data
            if raw.ndim == 2:
                value = self._json_scalar(raw[y, x])
                channels = [value]
            elif raw.ndim == 3:
                pixel = raw[:, y, x] if raw.shape[0] in {3, 4} else raw[y, x, :]
                channels = [self._json_scalar(item) for item in np.asarray(pixel).ravel().tolist()]
                value = channels[0] if len(channels) == 1 else None
            else:
                value = self._json_scalar(plane[y, x])
                channels = [value]

            return {
                "x": x,
                "y": y,
                "value": value,
                "channels": channels,
                "ra_dec": self._pixel_ra_dec(hdul[hdu_index].header, x, y),
            }

    def tilt_analysis(self, file_id: str, hdu_index: int) -> dict[str, Any]:
        path = self._path_for(file_id)
        with fits.open(path, memmap=False) as hdul:
            data = self._display_plane(self._image_data(hdul, hdu_index))
            return analyze_tilt(data)

    def star_detection(self, file_id: str, hdu_index: int) -> dict[str, Any]:
        path = self._path_for(file_id)
        with fits.open(path, memmap=False) as hdul:
            data = self._display_plane(self._image_data(hdul, hdu_index))
            return detect_stars(data)

    def update_header(self, file_id: str, hdu_index: int, patch) -> dict[str, Any]:
        path = self._path_for(file_id)
        warnings = []
        normalized_updates = self._validate_header_updates(patch.updates)
        normalized_deletes = self._validate_header_deletes(patch.deletes)
        if patch.mode == "overwrite":
            if not patch.confirm_overwrite:
                raise FitsError("Overwrite mode requires confirm_overwrite=true.")
            target = path
            backup = path.with_suffix(path.suffix + ".bak")
            shutil.copy2(path, backup)
            warnings.append(f"Backup created: {backup}")
        else:
            target = Path(patch.output_path).expanduser() if patch.output_path else self._copy_path(path)
            if target.exists():
                raise FitsError("Output path already exists.")
            shutil.copy2(path, target)

        updated = []
        deleted = []
        with fits.open(target, mode="update", memmap=False) as hdul:
            self._validate_hdu_index(hdul, hdu_index)
            header = hdul[hdu_index].header
            for keyword, update in normalized_updates:
                value = update.get("value")
                comment = update.get("comment")
                header[keyword] = (value, comment) if comment is not None else value
                updated.append(keyword)

            for keyword in normalized_deletes:
                if keyword in header:
                    del header[keyword]
                    deleted.append(keyword)

            for item in patch.history:
                header.add_history(item)
            for item in patch.comments:
                header.add_comment(item)
            hdul.flush()

        return {
            "ok": True,
            "path": str(path),
            "edited_path": str(target),
            "hdu_index": hdu_index,
            "updated": updated,
            "deleted": deleted,
            "history_added": len(patch.history),
            "comments_added": len(patch.comments),
            "warnings": warnings,
        }

    def _validate_header_updates(self, updates: list[dict[str, Any]]):
        normalized = []
        for update in updates:
            keyword = str(update.get("keyword", "")).strip().upper()
            if not keyword:
                raise FitsError("Header update keyword is required.")
            if not is_editable_keyword(keyword):
                raise FitsError(f"{keyword} is read-only.")
            normalized.append((keyword, update))
        return normalized

    def _validate_header_deletes(self, deletes: list[str]):
        normalized = []
        for keyword in deletes:
            normalized_keyword = keyword.strip().upper()
            if is_structural_keyword(normalized_keyword):
                raise FitsError(f"{normalized_keyword} is read-only.")
            normalized.append(normalized_keyword)
        return normalized

    def _validate_path(self, path: str) -> Path:
        resolved = Path(path).expanduser().resolve()
        if not resolved.exists() or not resolved.is_file():
            raise FitsNotFoundError("FITS file not found.")
        if resolved.suffix.lower() not in SUPPORTED_EXTENSIONS:
            raise FitsError("Unsupported FITS extension.")
        return resolved

    def _path_for(self, file_id: str) -> Path:
        path = self._paths.get(file_id)
        if not path:
            raise FitsNotFoundError("FITS file_id is not registered. Import the file first.")
        return path

    def _file_id(self, path: Path) -> str:
        stat = path.stat()
        payload = f"{path}:{stat.st_size}:{stat.st_mtime_ns}".encode("utf-8")
        return "fits_" + hashlib.sha256(payload).hexdigest()[:16]

    def _hdu_summary(self, index: int, hdu) -> dict[str, Any]:
        data = getattr(hdu, "data", None)
        has_data = data is not None
        hdu_type = "image" if has_data and np.asarray(data).ndim >= 2 else "table" if has_data else "unknown"
        return {
            "index": index,
            "name": hdu.name or ("PRIMARY" if index == 0 else ""),
            "type": hdu_type,
            "shape": list(data.shape) if has_data and hasattr(data, "shape") else None,
            "dtype": str(data.dtype) if has_data and hasattr(data, "dtype") else None,
            "has_data": has_data,
            "image_type": classify_image(data, hdu.header) if hdu_type == "image" else None,
        }

    def _first_image_hdu(self, hdul) -> int | None:
        for index, hdu in enumerate(hdul):
            data = getattr(hdu, "data", None)
            if data is not None and np.asarray(data).ndim >= 2:
                return index
        return None

    def _validate_hdu_index(self, hdul, hdu_index: int) -> None:
        if hdu_index < 0 or hdu_index >= len(hdul):
            raise FitsError("HDU index is outside the FITS file.")

    def _image_data(self, hdul, hdu_index: int):
        self._validate_hdu_index(hdul, hdu_index)
        data = hdul[hdu_index].data
        if data is None or np.asarray(data).ndim < 2:
            raise FitsError("Selected HDU does not contain image data.")
        return data

    def _metadata(self, header) -> dict[str, Any]:
        metadata = {}
        for key, aliases in METADATA_ALIASES.items():
            for alias in aliases:
                if alias in header:
                    metadata[key] = self._json_scalar(header[alias])
                    break
        return metadata

    def _statistics(self, data, image_type: str) -> dict[str, Any]:
        values = self._finite_values(data, image_type)
        if values.size == 0:
            return {"finite_pixels": 0}
        values = self._sample_values(values)
        return {
            "min": float(np.min(values)),
            "max": float(np.max(values)),
            "mean": float(np.mean(values)),
            "median": float(np.median(values)),
            "std": float(np.std(values)),
            "finite_pixels": int(values.size),
        }

    def _finite_values(self, data, image_type: str):
        values = np.asarray(data)
        if values.ndim > 2 and image_type != "rgb":
            values = self._display_plane(values)
        values = values.ravel()
        if image_type == "rgb":
            values = self._sample_values(values)
        return values[np.isfinite(values)]

    def _sample_values(self, values, max_values: int = 2_000_000):
        if values.size <= max_values:
            return values
        stride = math.ceil(values.size / max_values)
        return values[::stride]

    def _histogram_range(self, data, values):
        dtype = np.asarray(data).dtype
        if np.issubdtype(dtype, np.integer):
            info = np.iinfo(dtype)
            return float(info.min), float(info.max)
        return float(np.min(values)), float(np.max(values))

    def _display_plane(self, data):
        values = np.asarray(data)
        if values.ndim == 2:
            return values
        if values.ndim == 3 and values.shape[0] in {3, 4}:
            return values[0]
        if values.ndim == 3 and values.shape[-1] in {3, 4}:
            return values[..., 0]
        while values.ndim > 2:
            values = values[0]
        return values

    def _wcs_summary(self, header, data) -> dict[str, Any]:
        fields = {key: self._json_scalar(header[key]) for key in WCS_FIELDS if key in header}
        if not fields:
            return {"has_wcs": False, "fields": fields}

        try:
            wcs = WCS(header)
            if not wcs.has_celestial:
                return {"has_wcs": False, "fields": fields}
            plane = self._display_plane(data)
            height, width = plane.shape[:2]
            center = wcs.pixel_to_world_values(width / 2, height / 2)
            footprint = wcs.calc_footprint(header=header)
            scales = proj_plane_pixel_scales(wcs.celestial) * 3600
            pixel_scale = float(np.mean(np.abs(scales))) if len(scales) else None
            rotation = None
            if "CD1_1" in header and "CD2_1" in header:
                rotation = math.degrees(math.atan2(header["CD2_1"], header["CD1_1"]))
            elif "CROTA2" in header:
                rotation = float(header["CROTA2"])
            return {
                "has_wcs": True,
                "center_ra_deg": float(center[0]),
                "center_dec_deg": float(center[1]),
                "pixel_scale_arcsec": pixel_scale,
                "rotation_deg": rotation,
                "footprint": [[float(ra), float(dec)] for ra, dec in footprint],
                "fields": fields,
            }
        except Exception:
            return {"has_wcs": False, "fields": fields}

    def _pixel_ra_dec(self, header, x: int, y: int) -> list[float] | None:
        try:
            wcs = WCS(header)
            if not wcs.has_celestial:
                return None
            ra, dec = wcs.pixel_to_world_values(x, y)
            return [float(ra), float(dec)]
        except Exception:
            return None

    def _copy_path(self, path: Path) -> Path:
        return path.with_name(f"{path.stem}_astrologer{path.suffix}")

    def _json_scalar(self, value):
        if isinstance(value, np.generic):
            return value.item()
        if isinstance(value, complex):
            return {"real": value.real, "imag": value.imag}
        return value


fits_service = FitsService()
