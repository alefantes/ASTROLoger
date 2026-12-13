#ASTROLoger/backend/app/schemas/equipment.py
from pydantic import BaseModel, field_validator
from typing import Optional

class EquipmentBase(BaseModel):
    name: str
    category: str
    brand: Optional[str] = None
    model: Optional[str] = None
    notes: Optional[str] = None

    @field_validator('name')
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError('Equipment name cannot be empty')

        return value

class EquipmentCreate(EquipmentBase):
    pass

class EquipmentUpdate(EquipmentBase):
    pass

class EquipmentResponse(EquipmentBase):
    id: int

    class Config:
        from_attributes = True