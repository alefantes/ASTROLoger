from io import BytesIO
import os
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from PIL import Image, UnidentifiedImageError


router = APIRouter(prefix="/wallpapers", tags=["wallpapers"])

PROJECT_ROOT = Path(__file__).resolve().parents[4]
if os.environ.get("ASTROLOGER_WALLPAPERS_DIR"):
    WALLPAPERS_DIR = Path(os.environ["ASTROLOGER_WALLPAPERS_DIR"])
elif os.environ.get("ASTROLOGER_DATA_DIR"):
    WALLPAPERS_DIR = Path(os.environ["ASTROLOGER_DATA_DIR"]) / "wallpapers"
else:
    WALLPAPERS_DIR = PROJECT_ROOT / "frontend" / "public" / "wallpapers"
MAX_WALLPAPER_SIZE = 15 * 1024 * 1024


@router.get("/exists")
def wallpaper_exists(filename: str = Query(...)):
    safe_filename = Path(filename).name
    if safe_filename != filename or not safe_filename.lower().endswith((".jpg", ".jpeg")):
        return {"exists": False}
    return {"exists": (WALLPAPERS_DIR / safe_filename).is_file()}


@router.get("/file/{filename}")
def get_wallpaper(filename: str):
    safe_filename = Path(filename).name
    if safe_filename != filename or not safe_filename.lower().endswith((".jpg", ".jpeg")):
        raise HTTPException(404, "Wallpaper not found")
    wallpaper_path = WALLPAPERS_DIR / safe_filename
    if not wallpaper_path.is_file():
        raise HTTPException(404, "Wallpaper not found")
    return FileResponse(
        wallpaper_path,
        media_type="image/jpeg",
        headers={"Cache-Control": "no-cache"},
    )


@router.post("")
async def upload_wallpaper(
    theme: str = Form(...),
    file: UploadFile = File(...),
):
    if theme not in {"light", "dark"}:
        raise HTTPException(400, "Unknown theme")

    content = await file.read(MAX_WALLPAPER_SIZE + 1)
    if len(content) > MAX_WALLPAPER_SIZE:
        raise HTTPException(413, "Wallpaper is too large")

    try:
        with Image.open(BytesIO(content)) as image:
            if image.format != "JPEG":
                raise HTTPException(400, "Only JPEG files are allowed")
            image.verify()
    except HTTPException:
        raise
    except (UnidentifiedImageError, OSError):
        raise HTTPException(400, "Invalid JPEG file")

    WALLPAPERS_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"{theme}.jpeg"
    wallpaper_path = WALLPAPERS_DIR / filename
    wallpaper_path.write_bytes(content)

    # Remove files created by older versions that used UUID-based names.
    for previous_wallpaper in WALLPAPERS_DIR.glob(f"{theme}-*.jpeg"):
        previous_wallpaper.unlink(missing_ok=True)

    version = wallpaper_path.stat().st_mtime_ns
    return {
        "filename": filename,
        "version": version,
        "url": f"/api/v1/wallpapers/file/{filename}?v={version}",
    }
