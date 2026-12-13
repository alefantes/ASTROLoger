#ASTROLoger/backend/app/api/v1/equipment.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import schemas, services
from app.database import get_db
router = APIRouter(prefix="/equipment", tags=["equipment"])
@router.get("/", response_model=list[schemas.EquipmentResponse])
def read_equipment(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return services.equipment_service.get_equipment(db, skip, limit)
@router.post("/", response_model=schemas.EquipmentResponse, status_code=201)
def create_equipment(equipment: schemas.EquipmentCreate, db: Session = Depends(get_db)):
    return services.equipment_service.create_equipment(db, equipment)
@router.get("/{equipment_id}", response_model=schemas.EquipmentResponse)
def read_equipment_by_id(equipment_id: int, db: Session = Depends(get_db)):
    db_equip = services.equipment_service.get_equipment_by_id(db, equipment_id)
    if not db_equip: raise HTTPException(404, "Equipment not found")
    return db_equip
@router.put("/{equipment_id}", response_model=schemas.EquipmentResponse)
def update_equipment(equipment_id: int, equipment: schemas.EquipmentUpdate, db: Session = Depends(get_db)):
    db_equip = services.equipment_service.update_equipment(db, equipment_id, equipment)
    if not db_equip: raise HTTPException(404, "Equipment not found")
    return db_equip
@router.delete("/{equipment_id}")
def delete_equipment(equipment_id: int, db: Session = Depends(get_db)):
    if not services.equipment_service.delete_equipment(db, equipment_id):
        raise HTTPException(404, "Equipment not found")
    return {"ok": True}
