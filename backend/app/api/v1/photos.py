#ASTROLoger\backend\app\api\v1\photos.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import os
from app.database import get_db
from app.models.photo import Photo
from app.schemas.photo import PhotoResponse

router = APIRouter(prefix="/photos", tags=["photos"])

def photo_response(photo: Photo):
    return PhotoResponse.model_validate(photo)

@router.patch("/{photo_id}/map-preview")
def toggle_map_preview(photo_id: int, db: Session = Depends(get_db)):
    photo = db.query(Photo).filter(Photo.id == photo_id).first()
    if not photo:
        raise HTTPException(404, "Photo not found")

    next_value = not bool(photo.use_as_map_preview)
    if next_value:
        db.query(Photo).filter(
            Photo.session_id == photo.session_id,
            Photo.id != photo.id,
        ).update({Photo.use_as_map_preview: False}, synchronize_session=False)
    photo.use_as_map_preview = next_value
    db.commit()

    photos = db.query(Photo).filter(Photo.session_id == photo.session_id).order_by(Photo.id).all()
    return {
        "session_id": photo.session_id,
        "photos": [photo_response(item) for item in photos],
    }

@router.delete("/{photo_id}")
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
