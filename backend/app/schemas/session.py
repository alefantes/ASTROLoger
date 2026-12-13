#ASTROLoger/backend/app/schemas/session.py
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List, Dict, Any
from .equipment import EquipmentResponse
from .photo import PhotoResponse
from .optical_train import OpticalTrainResponse
from .catalog import CatalogObjectResponse

class SessionBase(BaseModel):
    title: str
    object_name: Optional[str] = None
    catalog_object_id: Optional[int] = None
    ra: Optional[str] = None
    dec: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    location_name: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    elevation: Optional[float] = None
    weather_temp: Optional[float] = None
    weather_humidity: Optional[int] = None
    weather_clouds: Optional[str] = None
    seeing: Optional[str] = None
    notes: Optional[str] = None
    source_folder_path: Optional[str] = None
    train_id: Optional[int] = None
    frame_count: Optional[int] = None
    exposures: Optional[List[Dict[str, Any]]] = None
    is_favorite: Optional[bool] = False

class SessionCreate(SessionBase):
    equipment_ids: Optional[List[int]] = []

class SessionUpdate(SessionBase):
    equipment_ids: Optional[List[int]] = None

class SessionResponse(SessionBase):
    id: int
    created_at: datetime
    equipment: List[EquipmentResponse] = []
    photos: List[PhotoResponse] = []
    train: Optional[OpticalTrainResponse] = None
    catalog_object: Optional[CatalogObjectResponse] = None
    moon_phase: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True

class SessionSearchResponse(BaseModel):
    total: int
    skip: int
    limit: int
    items: List[SessionResponse]
