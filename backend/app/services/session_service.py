#ASTROLoger/backend/app/services/session_service.py
from sqlalchemy.orm import Session, joinedload
from app.models.session import Session
from app.models.equipment import Equipment
from app.models.optical_train import OpticalTrain
from app.schemas.session import SessionCreate, SessionUpdate
import os


def _canonicalize_exposure_filters(db: Session, exposures):
    if not isinstance(exposures, list):
        return exposures

    filter_names = [
        name for (name,) in db.query(Equipment.name)
        .filter(Equipment.category == "filter")
        .order_by(Equipment.id)
        .all()
        if isinstance(name, str)
    ]
    exact_names = set(filter_names)
    names_by_normalized_value = {}
    for name in filter_names:
        normalized_name = name.strip().casefold()
        if normalized_name:
            names_by_normalized_value.setdefault(normalized_name, name)

    canonical_exposures = []
    for exposure in exposures:
        if not isinstance(exposure, dict):
            canonical_exposures.append(exposure)
            continue

        filter_name = exposure.get("filter")
        if isinstance(filter_name, str):
            trimmed_name = filter_name.strip()
            if not trimmed_name:
                canonical_filter = None
            elif filter_name in exact_names:
                canonical_filter = filter_name
            else:
                canonical_filter = names_by_normalized_value.get(
                    trimmed_name.casefold(), trimmed_name
                )
            canonical_exposures.append({**exposure, "filter": canonical_filter})
        else:
            canonical_exposures.append(exposure)

    return canonical_exposures


def get_sessions(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Session).options(
        joinedload(Session.equipment),
        joinedload(Session.photos),
        joinedload(Session.celestial_object),
        joinedload(Session.train).joinedload(OpticalTrain.equipment)
    ).offset(skip).limit(limit).all()

def get_session_by_id(db: Session, session_id: int):
    return db.query(Session).options(
        joinedload(Session.equipment),
        joinedload(Session.photos),
        joinedload(Session.celestial_object),
        joinedload(Session.train).joinedload(OpticalTrain.equipment)
    ).filter(Session.id == session_id).first()

def create_session(db: Session, session: SessionCreate):
    session_data = session.dict(exclude={'equipment_ids'})
    session_data['exposures'] = _canonicalize_exposure_filters(db, session_data.get('exposures'))
    db_session = Session(**session_data)
    if session.equipment_ids:
        equipment_list = db.query(Equipment).filter(Equipment.id.in_(session.equipment_ids)).all()
        db_session.equipment = equipment_list
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    return db_session

def update_session(db: Session, session_id: int, session_update: SessionUpdate):
    db_session = get_session_by_id(db, session_id)
    if not db_session:
        return None
    update_data = session_update.dict(exclude_unset=True, exclude={'equipment_ids'})
    if 'exposures' in update_data:
        update_data['exposures'] = _canonicalize_exposure_filters(db, update_data['exposures'])
    for key, value in update_data.items():
        setattr(db_session, key, value)
    if session_update.equipment_ids is not None:
        equipment_list = db.query(Equipment).filter(Equipment.id.in_(session_update.equipment_ids)).all()
        db_session.equipment = equipment_list
    db.commit()
    db.refresh(db_session)
    return db_session

def delete_session(db: Session, session_id: int):
    db_session = get_session_by_id(db, session_id)
    if db_session:
        # Удаляем файлы фото с диска
        for photo in db_session.photos:
            if photo.filepath and os.path.exists(photo.filepath):
                try:
                    os.remove(photo.filepath)
                except Exception as e:
                    print(f"Error deleting file {photo.filepath}: {e}")
            if photo.preview_path and os.path.exists(photo.preview_path):
                try:
                    os.remove(photo.preview_path)
                except Exception as e:
                    print(f"Error deleting preview {photo.preview_path}: {e}")
        # Удаляем сессию (каскадное удаление фото из БД)
        db.delete(db_session)
        db.commit()
        return True
    return False
