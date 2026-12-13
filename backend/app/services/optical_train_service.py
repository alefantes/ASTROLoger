#ASTROLoger/backend/app/services/optical_train_service.py
from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException
from app.models.session import Session as ObservationSession
from app.models.optical_train import OpticalTrain
from app.models.equipment import Equipment
from app.schemas.optical_train import OpticalTrainCreate, OpticalTrainUpdate

def get_trains(db: Session, skip: int = 0, limit: int = 100):
    return db.query(OpticalTrain).options(joinedload(OpticalTrain.equipment)).offset(skip).limit(limit).all()

def get_train_by_id(db: Session, train_id: int):
    return db.query(OpticalTrain).options(joinedload(OpticalTrain.equipment)).filter(OpticalTrain.id == train_id).first()

def get_train_by_name(db: Session, name: str):
    return db.query(OpticalTrain).filter(OpticalTrain.name == name).first()

def create_train(db: Session, train: OpticalTrainCreate):
    # Проверка уникальности названия
    existing = get_train_by_name(db, train.name)
    if existing:
        raise HTTPException(status_code=400, detail="Optical train with this name already exists")
    db_train = OpticalTrain(name=train.name, description=train.description)
    if train.equipment_ids:
        equipment_list = db.query(Equipment).filter(Equipment.id.in_(train.equipment_ids)).all()
        db_train.equipment = equipment_list
    db.add(db_train)
    db.commit()
    db.refresh(db_train)
    return db_train

def update_train(db: Session, train_id: int, train_update: OpticalTrainUpdate):
    db_train = get_train_by_id(db, train_id)
    if not db_train:
        return None
    if train_update.name and train_update.name != db_train.name:
        existing = get_train_by_name(db, train_update.name)
        if existing:
            raise HTTPException(status_code=400, detail="Optical train with this name already exists")
        db_train.name = train_update.name
    if train_update.description is not None:
        db_train.description = train_update.description
    if train_update.equipment_ids is not None:
        equipment_list = db.query(Equipment).filter(Equipment.id.in_(train_update.equipment_ids)).all()
        db_train.equipment = equipment_list
    db.commit()
    db.refresh(db_train)
    return db_train

def delete_train(db: Session, train_id: int):
    db_train = get_train_by_id(db, train_id)
    if db_train:
        used_session = db.query(ObservationSession.id).filter(ObservationSession.train_id == train_id).first()
        if used_session:
            raise HTTPException(
                status_code=409,
                detail="Optical train cannot be deleted because it is used in sessions"
            )
        db.delete(db_train)
        db.commit()
        return True
    return False
