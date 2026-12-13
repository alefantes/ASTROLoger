#ASTROLoger\backend\app\api\v1\upload.py
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from sqlalchemy.orm import Session
from datetime import datetime
import os
import re
import shutil
from pathlib import Path
from PIL import Image
from app.database import get_db
from app.models.photo import Photo
from app.services import session_service
from app.config import UPLOAD_DIR, PREVIEW_SIZE

router = APIRouter(prefix="/upload", tags=["upload"])


def _get_session_photo_dir(session_id: int) -> Path:
    return Path(UPLOAD_DIR) / "sessions" / f"session_{session_id}"


def _safe_extension(filename: str | None) -> str:
    suffix = Path(filename or "").suffix.lower()
    if not suffix or not re.fullmatch(r"\.[a-z0-9]{1,12}", suffix):
        return ""
    return suffix


def _session_date_label(session) -> str:
    session_date = session.start_time or session.created_at or datetime.utcnow()
    return session_date.strftime("%Y-%m-%d")


def _next_photo_paths(db: Session, session_id: int, date_label: str, extension: str) -> tuple[Path, Path, str]:
    session_dir = _get_session_photo_dir(session_id)
    session_dir.mkdir(parents=True, exist_ok=True)

    photo_index = db.query(Photo).filter(Photo.session_id == session_id).count() + 1
    while True:
        original_filename = f"{date_label}_{photo_index}{extension}"
        preview_filename = f"preview_{date_label}_{photo_index}.jpg"
        original_path = session_dir / original_filename
        preview_path = session_dir / preview_filename
        if not original_path.exists() and not preview_path.exists():
            return original_path, preview_path, original_filename
        photo_index += 1


@router.post("/session/{session_id}")
async def upload_session_photo(
    session_id: int,
    file: UploadFile = File(...),
    description: str = Form(""),
    db: Session = Depends(get_db)
):
    session = session_service.get_session_by_id(db, session_id)
    if not session:
        raise HTTPException(404, "Session not found")

    # Сохраняем оригинальный файл (с исходным расширением)
    original_path, preview_path, stored_filename = _next_photo_paths(
        db,
        session_id,
        _session_date_label(session),
        _safe_extension(file.filename),
    )
    with original_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Создаём JPG-превью (всегда в формате JPG)
    try:
        with Image.open(original_path) as img:
            # Конвертируем в RGB, если изображение в RGBA или другом режиме
            if img.mode in ('RGBA', 'LA', 'P'):
                # Создаём белый фон для прозрачности
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = background
            elif img.mode != 'RGB':
                img = img.convert('RGB')
            img.thumbnail(PREVIEW_SIZE)
            img.save(preview_path, "JPEG", quality=85)
    except Exception as e:
        print(f"Error creating preview: {e}")
        preview_path = None

    has_map_preview = db.query(Photo).filter(
        Photo.session_id == session_id,
        Photo.use_as_map_preview.is_(True),
    ).first() is not None

    db_photo = Photo(
        filename=stored_filename,
        filepath=str(original_path),
        preview_path=str(preview_path) if preview_path else None,
        description=description,
        use_as_map_preview=not has_map_preview,
        session_id=session_id
    )
    db.add(db_photo)
    db.commit()
    db.refresh(db_photo)

    return {"id": db_photo.id, "preview_url": db_photo.preview_url}


@router.delete("/photos/{photo_id}")
def delete_photo(photo_id: int, db: Session = Depends(get_db)):
    photo = db.query(Photo).filter(Photo.id == photo_id).first()
    if not photo:
        raise HTTPException(404, "Photo not found")
    if photo.filepath and os.path.exists(photo.filepath):
        os.remove(photo.filepath)
    if photo.preview_path and os.path.exists(photo.preview_path):
        os.remove(photo.preview_path)
    db.delete(photo)
    db.commit()
    return {"ok": True}
