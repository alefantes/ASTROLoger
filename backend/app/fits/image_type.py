from typing import Literal

import numpy as np


FitsImageType = Literal["mono", "bayer", "rgb", "other"]


def classify_image(data, header) -> FitsImageType:
    shape = np.shape(data)
    if len(shape) == 2:
        return "bayer" if bayer_pattern(header) else "mono"
    if len(shape) == 3 and shape[0] == 3:
        axis_type = str(header.get("CTYPE3", "")).upper().strip()
        if axis_type in {"", "RGB", "COLOR"}:
            return "rgb"
    return "other"


def bayer_pattern(header) -> str | None:
    for key in ("BAYERPAT", "BAYER", "COLORTYP", "CFAPAT", "CFA"):
        pattern = str(header.get(key, "")).upper().strip()
        if pattern in {"RGGB", "BGGR", "GRBG", "GBRG"}:
            return pattern
    if str(header.get("CFAIMAGE", "")).upper().strip() in {"NO", "FALSE", "F", "0"}:
        return None
    return "RGGB" if _looks_like_color_camera(header.get("INSTRUME")) else None


def _looks_like_color_camera(camera) -> bool:
    name = str(camera or "").upper().replace("-", "").replace("_", "").replace(" ", "")
    return name.endswith("MC") or name.endswith("COLOR") or (name.endswith("C") and not name.endswith("MM"))
