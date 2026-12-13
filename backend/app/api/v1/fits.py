from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import Response

from app.fits.models import (
    FitsHeaderCard,
    FitsHeaderPatch,
    FitsHeaderPatchResult,
    FitsHistogram,
    FitsImportRequest,
    FitsPixelSample,
    FitsSummary,
)
from app.fits.preview import aberration_inspector_data, preview_data, preview_png
from app.fits.service import FitsError, FitsNotFoundError, fits_service


router = APIRouter(prefix="/fits", tags=["fits"])


def _handle_fits_error(exc: FitsError):
    if isinstance(exc, FitsNotFoundError):
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/import", response_model=FitsSummary)
def import_fits(request: FitsImportRequest):
    try:
        return fits_service.import_file(request.path, request.session_id)
    except FitsError as exc:
        _handle_fits_error(exc)


@router.get("/{file_id}", response_model=FitsSummary)
def read_fits(file_id: str):
    try:
        return fits_service.summary(file_id)
    except FitsError as exc:
        _handle_fits_error(exc)


@router.get("/{file_id}/hdus/{hdu_index}/header", response_model=list[FitsHeaderCard])
def read_header(file_id: str, hdu_index: int):
    try:
        return fits_service.header(file_id, hdu_index)
    except FitsError as exc:
        _handle_fits_error(exc)


@router.patch("/{file_id}/hdus/{hdu_index}/header", response_model=FitsHeaderPatchResult)
def patch_header(file_id: str, hdu_index: int, patch: FitsHeaderPatch):
    try:
        return fits_service.update_header(file_id, hdu_index, patch)
    except FitsError as exc:
        _handle_fits_error(exc)


@router.get("/{file_id}/hdus/{hdu_index}/histogram", response_model=FitsHistogram)
def read_histogram(file_id: str, hdu_index: int, bins: int = Query(default=1024, ge=2, le=4096)):
    try:
        return fits_service.histogram(file_id, hdu_index, bins)
    except FitsError as exc:
        _handle_fits_error(exc)


@router.get("/{file_id}/hdus/{hdu_index}/pixel", response_model=FitsPixelSample)
def read_pixel(file_id: str, hdu_index: int, x: int = Query(ge=0), y: int = Query(ge=0)):
    try:
        return fits_service.pixel(file_id, hdu_index, x, y)
    except FitsError as exc:
        _handle_fits_error(exc)


@router.get("/{file_id}/hdus/{hdu_index}/tilt-analysis")
def read_tilt_analysis(file_id: str, hdu_index: int):
    try:
        return fits_service.tilt_analysis(file_id, hdu_index)
    except FitsError as exc:
        _handle_fits_error(exc)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/{file_id}/hdus/{hdu_index}/star-detection")
def read_star_detection(file_id: str, hdu_index: int):
    try:
        return fits_service.star_detection(file_id, hdu_index)
    except FitsError as exc:
        _handle_fits_error(exc)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/{file_id}/hdus/{hdu_index}/preview")
def read_preview(
    file_id: str,
    hdu_index: int,
    max_size: int = Query(default=2048, ge=64, le=8192),
    black: float | None = None,
    white: float | None = None,
    black_value: float | None = None,
    white_value: float | None = None,
    midtone: float = Query(default=0.5, gt=0, lt=1),
    mode: str = Query(default="asinh", pattern="^(linear|log|asinh)$"),
    invert: bool = False,
    debayer: bool = False,
):
    try:
        content = preview_png(
            fits_service,
            file_id,
            hdu_index,
            max_size=max_size,
            black=black,
            white=white,
            black_value=black_value,
            white_value=white_value,
            midtone=midtone,
            mode=mode,
            invert=invert,
            debayer=debayer,
        )
        return Response(content=content, media_type="image/png")
    except FitsError as exc:
        _handle_fits_error(exc)


@router.get("/{file_id}/hdus/{hdu_index}/preview-data")
def read_preview_data(
    file_id: str,
    hdu_index: int,
    max_size: int = Query(default=2048, ge=64, le=8192),
    debayer: bool = False,
):
    try:
        content, width, height, channels = preview_data(
            fits_service,
            file_id,
            hdu_index,
            max_size=max_size,
            debayer=debayer,
        )
        return Response(
            content,
            media_type="application/octet-stream",
            headers={
                "X-FITS-Preview-Width": str(width),
                "X-FITS-Preview-Height": str(height),
                "X-FITS-Preview-Channels": str(channels),
                "X-FITS-Preview-Dtype": "float32",
            },
        )
    except FitsError as exc:
        _handle_fits_error(exc)


@router.get("/{file_id}/hdus/{hdu_index}/aberration-inspector-data")
def read_aberration_inspector_data(file_id: str, hdu_index: int, debayer: bool = False):
    try:
        content, width, height, channels = aberration_inspector_data(
            fits_service, file_id, hdu_index, debayer=debayer,
        )
        return Response(
            content,
            media_type="application/octet-stream",
            headers={
                "X-FITS-Preview-Width": str(width),
                "X-FITS-Preview-Height": str(height),
                "X-FITS-Preview-Channels": str(channels),
                "X-FITS-Preview-Dtype": "float32",
            },
        )
    except FitsError as exc:
        _handle_fits_error(exc)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
