from typing import Any, Literal

from pydantic import BaseModel, Field

from app.fits.image_type import FitsImageType


class FitsImportRequest(BaseModel):
    path: str
    session_id: int | None = None


class FitsHduSummary(BaseModel):
    index: int
    name: str
    type: Literal["image", "table", "unknown"]
    shape: list[int] | None = None
    dtype: str | None = None
    has_data: bool
    image_type: FitsImageType | None = None


class FitsHeaderCard(BaseModel):
    keyword: str
    value: Any = None
    comment: str | None = None
    type: str
    editable: bool
    changed: bool = False


class FitsImageStatistics(BaseModel):
    min: float | None = None
    max: float | None = None
    mean: float | None = None
    median: float | None = None
    std: float | None = None
    finite_pixels: int


class FitsWcsSummary(BaseModel):
    has_wcs: bool
    center_ra_deg: float | None = None
    center_dec_deg: float | None = None
    pixel_scale_arcsec: float | None = None
    rotation_deg: float | None = None
    footprint: list[list[float]] | None = None
    fields: dict[str, Any] = Field(default_factory=dict)


class FitsSummary(BaseModel):
    file_id: str
    path: str
    session_id: int | None = None
    hdus: list[FitsHduSummary]
    selected_hdu: int | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    statistics: FitsImageStatistics | None = None
    wcs: FitsWcsSummary
    warnings: list[str] = Field(default_factory=list)


class FitsHistogram(BaseModel):
    bins: int
    counts: list[int]
    edges: list[float]


class FitsPixelSample(BaseModel):
    x: int
    y: int
    value: Any = None
    channels: list[Any] = Field(default_factory=list)
    ra_dec: list[float] | None = None


class FitsHeaderPatch(BaseModel):
    mode: Literal["copy", "overwrite"] = "copy"
    output_path: str | None = None
    confirm_overwrite: bool = False
    updates: list[dict[str, Any]] = Field(default_factory=list)
    deletes: list[str] = Field(default_factory=list)
    history: list[str] = Field(default_factory=list)
    comments: list[str] = Field(default_factory=list)


class FitsHeaderPatchResult(BaseModel):
    ok: bool
    path: str
    edited_path: str
    hdu_index: int
    updated: list[str] = Field(default_factory=list)
    deleted: list[str] = Field(default_factory=list)
    history_added: int = 0
    comments_added: int = 0
    warnings: list[str] = Field(default_factory=list)

