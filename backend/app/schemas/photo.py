#ASTROLoger/backend/app/schemas/photo.py
from pydantic import BaseModel
from typing import Optional

class PhotoBase(BaseModel):
    filename: str
    description: Optional[str] = None

class PhotoCreate(PhotoBase):
    session_id: int

class PhotoResponse(PhotoBase):
    id: int
    preview_url: Optional[str] = None
    original_url: Optional[str] = None
    use_as_map_preview: bool = False

    class Config:
        from_attributes = True
