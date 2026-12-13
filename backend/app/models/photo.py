#ASTROLoger/backend/app/models/photo.py
from sqlalchemy import Boolean, Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
from app.config import UPLOAD_DIR
import os
from pathlib import Path
from urllib.parse import quote


def _upload_url(path: str | None):
    if not path:
        return None

    normalized_path = Path(path)
    try:
        relative_path = normalized_path.resolve().relative_to(Path(UPLOAD_DIR).resolve())
    except (OSError, ValueError):
        normalized = str(path).replace('\\', '/')
        marker = '/uploads/'
        if marker not in normalized:
            return None
        relative_path = Path(normalized.split(marker, 1)[1])

    encoded_parts = [quote(part) for part in relative_path.parts if part not in {'', os.curdir}]
    return '/uploads/' + '/'.join(encoded_parts)

class Photo(Base):
    __tablename__ = "photos"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    filepath = Column(String, nullable=False)
    preview_path = Column(String, nullable=True)
    description = Column(String, nullable=True)
    use_as_map_preview = Column(Boolean, default=False, nullable=False)
    session_id = Column(Integer, ForeignKey("sessions.id"))
    session = relationship("Session", back_populates="photos")

    @property
    def preview_url(self):
        return _upload_url(self.preview_path)

    @property
    def original_url(self):
        """Возвращает URL для доступа к оригинальному файлу."""
        return _upload_url(self.filepath)
