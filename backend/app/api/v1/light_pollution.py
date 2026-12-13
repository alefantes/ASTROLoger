#ASTROLoger/backend/app/api/v1/light_pollution.py
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import Response
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel
from typing import Optional
from app.services import light_pollution_service

router = APIRouter(prefix="/light-pollution", tags=["light-pollution"])

class Coordinates(BaseModel):
    lat: float
    lon: float

class LightPollutionResponse(BaseModel):
    value: Optional[float] = None
    bortle: Optional[float] = None

@router.get("/status")
async def get_light_pollution_status():
    return light_pollution_service.get_raster_status()


@router.post("/map-file")
async def upload_light_pollution_map(file: UploadFile = File(...)):
    filename = (file.filename or "").lower()
    if not filename.endswith((".tif", ".tiff")):
        raise HTTPException(status_code=400, detail="Only TIF/TIFF files are supported")

    target_path = Path(light_pollution_service.get_raster_path())
    target_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = target_path.with_suffix(f"{target_path.suffix}.upload")

    try:
        with tmp_path.open("wb") as output:
            while chunk := await file.read(1024 * 1024):
                output.write(chunk)

        try:
            light_pollution_service.validate_raster_file(tmp_path)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid raster file: {e}") from e

        light_pollution_service.reset_raster_cache()
        tmp_path.replace(target_path)
        return light_pollution_service.get_raster_status()
    except HTTPException:
        raise
    except Exception as e:
        try:
            tmp_path.unlink(missing_ok=True)
        except Exception:
            pass
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        await file.close()


@router.post("/", response_model=LightPollutionResponse)
async def get_light_pollution(coords: Coordinates):
    try:
        value, bortle = light_pollution_service.get_light_pollution_value(coords.lat, coords.lon)
        return LightPollutionResponse(value=value, bortle=bortle)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tiles/{z}/{x}/{y}.png")
async def get_light_pollution_tile(z: int, x: int, y: int):
    try:
        if z < 0 or x < 0 or y < 0 or x >= (2 ** z) or y >= (2 ** z):
            raise HTTPException(status_code=400, detail="Invalid tile coordinates")
        tile_png = await run_in_threadpool(light_pollution_service.generate_bortle_tile_png, x=x, y=y, z=z)
        return Response(
            content=tile_png,
            media_type="image/png",
            headers={"Cache-Control": "public, max-age=86400"},
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
