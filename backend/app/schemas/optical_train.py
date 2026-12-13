#ASTROLoger/backend/app/schemas/optical_train.py
from pydantic import BaseModel, field_validator
from datetime import datetime
from typing import Optional, List
from .equipment import EquipmentResponse


class OpticalTrainBase(BaseModel):
    name: str
    description: Optional[str] = None

    @field_validator('name')
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError('Train name cannot be empty')

        return value


class OpticalTrainCreate(OpticalTrainBase):
    equipment_ids: List[int]

    @field_validator('equipment_ids')
    @classmethod
    def validate_equipment_ids(cls, value: List[int]) -> List[int]:
        if len(value) == 0:
            raise ValueError('At least one equipment item is required')

        return value


class OpticalTrainUpdate(OpticalTrainBase):
    equipment_ids: Optional[List[int]] = None

    @field_validator('equipment_ids')
    @classmethod
    def validate_equipment_ids(cls, value):
        if value is not None and len(value) == 0:
            raise ValueError('At least one equipment item is required')

        return value


class OpticalTrainResponse(OpticalTrainBase):
    id: int
    created_at: datetime
    equipment: List[EquipmentResponse] = []

    class Config:
        from_attributes = True