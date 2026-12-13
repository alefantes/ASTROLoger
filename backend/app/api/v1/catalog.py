#ASTROLoger/backend/app/api/v1/catalog.py
from collections import OrderedDict

import httpx
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from typing import Literal, Optional, List
from app.database import get_db
from app.models.catalog import CatalogSource
from app.schemas.catalog import CatalogObjectResponse, CatalogSourceResponse
from app.services import catalog_service

router = APIRouter(prefix="/catalog", tags=["catalog"])

SKYVIEW_IMAGE_URL = "https://skyview.gsfc.nasa.gov/current/cgi/runquery.pl"
SKYVIEW_SURVEYS = {
    "tess": "TESS",
    "mellinger_red": "Mellinger Red",
}
IMAGE_CACHE_MAX_ITEMS = 64
_image_cache = OrderedDict()


def cache_image(key, image):
    _image_cache[key] = image
    _image_cache.move_to_end(key)
    while len(_image_cache) > IMAGE_CACHE_MAX_ITEMS:
        _image_cache.popitem(last=False)

@router.post("/upload")
async def upload_catalog(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename or not file.filename.lower().endswith('.csv'):
        raise HTTPException(400, "Only CSV files are allowed")
    content = await file.read()
    try:
        result = catalog_service.import_csv(db, content, file.filename)
        message = f"Imported {result['count']} objects"
        if result.get("skipped"):
            message += f", skipped {result['skipped']} nonexistent objects"
        return {"message": message, **result}
    except catalog_service.CatalogFileDuplicateNumbersError as e:
        raise HTTPException(
            400,
            {
                "code": "catalog_file_duplicate_numbers",
                "objects": e.objects,
            },
        )
    except catalog_service.CatalogObjectsAlreadyExistError as e:
        raise HTTPException(
            409,
            {
                "code": "catalog_objects_already_exist",
                "objects": e.objects,
            },
        )
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(500, str(e))


@router.get("/sources", response_model=List[CatalogSourceResponse])
def get_catalog_sources(db: Session = Depends(get_db)):
    return db.query(CatalogSource).order_by(CatalogSource.code).all()

@router.get("/", response_model=List[CatalogObjectResponse])
def get_catalog_objects(
    catalog: Optional[str] = Query(None, description="Filter by catalog: M, NGC, IC"),
    limit: int = Query(100, ge=1, le=1000),
    skip: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    objects = catalog_service.list_catalog_objects(db, catalog, skip, limit)
    return [catalog_service.catalog_object_response(obj) for obj in objects]

@router.get("/search")
def search_catalog(
    q: str = Query(..., min_length=1, description="Search query"),
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """Поиск по обозначениям и обычным именам небесных объектов."""
    results = catalog_service.search_catalog_objects(db, q, limit)
    return [catalog_service.catalog_object_response(obj) for obj in results]


@router.get("/map")
def get_catalog_map(
    max_magnitude: float = Query(8.0, ge=-10, le=30),
    catalogs: Optional[str] = Query(None, description="Comma-separated catalog source codes to show"),
    db: Session = Depends(get_db),
):
    """Каталожные объекты из БД в GeoJSON для карты Celestial."""
    catalog_codes = None
    if catalogs is not None:
        catalog_codes = [
            code.strip().upper()
            for code in catalogs.split(",")
            if code.strip()
        ]
    return catalog_service.catalog_map_features(db, max_magnitude, catalog_codes)


@router.get("/image")
async def get_catalog_image(
    ra: float = Query(..., ge=0, lt=360),
    dec: float = Query(..., ge=-90, le=90),
    size: float = Query(240, ge=1, le=360, description="Field size in arcminutes"),
    survey: Literal["tess", "mellinger_red"] = Query("tess"),
):
    """Proxy a reprojected SkyView cutout by coordinates so the browser avoids CORS."""
    selected_survey = SKYVIEW_SURVEYS[survey]
    cache_key = (round(ra, 5), round(dec, 5), round(size, 1), selected_survey)
    cached = _image_cache.get(cache_key)
    if cached:
        _image_cache.move_to_end(cache_key)
        content, media_type = cached
        return Response(
            content=content,
            media_type=media_type,
            headers={"Cache-Control": "public, max-age=86400", "X-SkyView-Cache": "HIT"},
        )

    params = {
        "Position": f"{ra},{dec}",
        "Survey": selected_survey,
        "Return": "JPEG",
        "Pixels": "700",
        "Size": str(size / 60.0),
        "Projection": "Tan",
        "Coordinates": "J2000",
    }
    try:
        timeout = httpx.Timeout(20.0, connect=8.0)
        async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
            upstream = await client.get(SKYVIEW_IMAGE_URL, params=params)
        upstream.raise_for_status()
    except httpx.TimeoutException as exc:
        raise HTTPException(504, "SkyView image service timed out") from exc
    except httpx.HTTPError as exc:
        raise HTTPException(502, "SkyView image service is unavailable") from exc

    media_type = upstream.headers.get("content-type", "").split(";", 1)[0]
    if upstream.content.startswith(b"\xff\xd8\xff"):
        media_type = "image/jpeg"
    if not media_type.startswith("image/") or not upstream.content:
        raise HTTPException(404, "SkyView image is not available for these coordinates")
    if len(upstream.content) > 10 * 1024 * 1024:
        raise HTTPException(502, "SkyView image response is too large")

    cache_image(cache_key, (upstream.content, media_type))
    return Response(
        content=upstream.content,
        media_type=media_type,
        headers={"Cache-Control": "public, max-age=86400", "X-SkyView-Cache": "MISS"},
    )
