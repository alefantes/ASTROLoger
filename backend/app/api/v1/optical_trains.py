#ASTROLoger\backend\app\api\v1\optical_trains.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import schemas, services
from app.database import get_db

router = APIRouter(prefix="/optical_trains", tags=["optical_trains"])

@router.get("/", response_model=list[schemas.OpticalTrainResponse])
def read_trains(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return services.optical_train_service.get_trains(db, skip, limit)

@router.post("/", response_model=schemas.OpticalTrainResponse, status_code=201)
def create_train(train: schemas.OpticalTrainCreate, db: Session = Depends(get_db)):
    return services.optical_train_service.create_train(db, train)

@router.get("/{train_id}", response_model=schemas.OpticalTrainResponse)
def read_train_by_id(train_id: int, db: Session = Depends(get_db)):
    db_train = services.optical_train_service.get_train_by_id(db, train_id)
    if not db_train:
        raise HTTPException(404, "Optical train not found")
    return db_train

@router.put("/{train_id}", response_model=schemas.OpticalTrainResponse)
def update_train(train_id: int, train: schemas.OpticalTrainUpdate, db: Session = Depends(get_db)):
    db_train = services.optical_train_service.update_train(db, train_id, train)
    if not db_train:
        raise HTTPException(404, "Optical train not found")
    return db_train

@router.delete("/{train_id}")
def delete_train(train_id: int, db: Session = Depends(get_db)):
    if not services.optical_train_service.delete_train(db, train_id):
        raise HTTPException(404, "Optical train not found")
    return {"ok": True}