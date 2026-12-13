#ASTROLoger/backend/app/schemas/catalog.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CatalogObjectBase(BaseModel):
    catalog: str
    number: str
    name: Optional[str] = None
    common_name: Optional[str] = None
    ra: Optional[str] = None
    dec: Optional[str] = None
    ra_decimal: Optional[float] = None
    dec_decimal: Optional[float] = None
    object_type: Optional[str] = None
    magnitude: Optional[float] = None

class CatalogObjectCreate(CatalogObjectBase):
    pass

class CatalogObjectResponse(CatalogObjectBase):
    id: int

    class Config:
        from_attributes = True


class CatalogSourceResponse(BaseModel):
    id: int
    code: str
    display_name: str
    source_filename: Optional[str] = None
    object_count: int
    imported_at: datetime
    enabled: bool

    class Config:
        from_attributes = True
