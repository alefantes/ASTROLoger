#ASTROLoger/backend/app/services/equipment_service.py
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException
from app.models.equipment import Equipment
from app.models.optical_train import train_equipment
from app.models.session import Session as ObservationSession
from app.models.session import session_equipment
from app.schemas.equipment import EquipmentCreate, EquipmentUpdate

def get_equipment(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Equipment).offset(skip).limit(limit).all()

def get_equipment_by_id(db: Session, equipment_id: int):
    return db.query(Equipment).filter(Equipment.id == equipment_id).first()

def get_equipment_by_name_and_category(db: Session, name: str, category: str):
    return db.query(Equipment).filter(Equipment.name == name, Equipment.category == category).first()

def create_equipment(db: Session, equipment: EquipmentCreate):
    existing = get_equipment_by_name_and_category(db, equipment.name, equipment.category)
    if existing:
        raise HTTPException(400, "Equipment with this name and category already exists")
    db_equip = Equipment(**equipment.dict())
    db.add(db_equip)
    try:
        db.commit()
        db.refresh(db_equip)
        return db_equip
    except IntegrityError:
        db.rollback()
        raise HTTPException(400, "Duplicate name within the same category")

def update_equipment(db: Session, equipment_id: int, equipment_update: EquipmentUpdate):
    db_equip = get_equipment_by_id(db, equipment_id)
    if not db_equip:
        return None
    new_name = equipment_update.name if equipment_update.name is not None else db_equip.name
    new_category = equipment_update.category if equipment_update.category is not None else db_equip.category
    if (new_name != db_equip.name or new_category != db_equip.category):
        existing = get_equipment_by_name_and_category(db, new_name, new_category)
        if existing and existing.id != equipment_id:
            raise HTTPException(400, "Equipment with this name and category already exists")
    for key, value in equipment_update.dict(exclude_unset=True).items():
        setattr(db_equip, key, value)
    try:
        db.commit()
        db.refresh(db_equip)
        return db_equip
    except IntegrityError:
        db.rollback()
        raise HTTPException(400, "Duplicate name within the same category")

def delete_equipment(db: Session, equipment_id: int):
    db_equip = get_equipment_by_id(db, equipment_id)
    if db_equip:
        used_train = (
            db.query(train_equipment.c.train_id)
            .filter(train_equipment.c.equipment_id == equipment_id)
            .first()
        )
        if used_train:
            raise HTTPException(
                status_code=409,
                detail="Equipment cannot be deleted because it is used in optical trains"
            )

        direct_session = (
            db.query(ObservationSession.id)
            .join(session_equipment, ObservationSession.id == session_equipment.c.session_id)
            .filter(session_equipment.c.equipment_id == equipment_id)
            .first()
        )
        if direct_session:
            raise HTTPException(
                status_code=409,
                detail="Equipment cannot be deleted because it is used in sessions"
            )

        db.delete(db_equip)
        db.commit()
        return True
    return False
