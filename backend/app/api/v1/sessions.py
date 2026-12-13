#ASTROLoger\backend\app\api\v1\sessions.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app import schemas, services
from app.database import get_db
from app.utils.moon_phase import get_moon_phase
from app.models.optical_train import OpticalTrain
from app.models.session import Session as SessionModel   # импортируем модель под другим именем, чтобы не путать с типом сессии

router = APIRouter(prefix="/sessions", tags=["sessions"])


def _with_moon_phase(db_session) -> schemas.SessionResponse:
    response = schemas.SessionResponse.model_validate(db_session)
    if db_session.start_time:
        try:
            response.moon_phase = get_moon_phase(db_session.start_time)
        except Exception:
            response.moon_phase = None
    return response


@router.get("/", response_model=list[schemas.SessionResponse])
def read_sessions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    sessions = services.session_service.get_sessions(db, skip, limit)
    return [_with_moon_phase(s) for s in sessions]


@router.post("/", response_model=schemas.SessionResponse, status_code=201)
def create_session(session: schemas.SessionCreate, db: Session = Depends(get_db)):
    db_session = services.session_service.create_session(db, session)
    return _with_moon_phase(db_session)


@router.get("/{session_id}", response_model=schemas.SessionResponse)
def read_session_by_id(session_id: int, db: Session = Depends(get_db)):
    db_session = services.session_service.get_session_by_id(db, session_id)
    if not db_session:
        raise HTTPException(404, "Session not found")
    return _with_moon_phase(db_session)


@router.put("/{session_id}", response_model=schemas.SessionResponse)
def update_session(session_id: int, session: schemas.SessionUpdate, db: Session = Depends(get_db)):
    db_session = services.session_service.update_session(db, session_id, session)
    if not db_session:
        raise HTTPException(404, "Session not found")
    return _with_moon_phase(db_session)


@router.delete("/{session_id}")
def delete_session(session_id: int, db: Session = Depends(get_db)):
    if not services.session_service.delete_session(db, session_id):
        raise HTTPException(404, "Session not found")
    return {"ok": True}


@router.patch("/{session_id}/favorite")
def toggle_favorite(session_id: int, db: Session = Depends(get_db)):
    db_session = services.session_service.get_session_by_id(db, session_id)
    if not db_session:
        raise HTTPException(404, "Session not found")

    db_session.is_favorite = not db_session.is_favorite
    db.commit()
    db.refresh(db_session)
    return {"id": db_session.id, "is_favorite": db_session.is_favorite}


@router.get("/search/")
def search_sessions(
    q: str,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """
    Поиск сессий по:
    - названию сессии (title)
    - названию объекта (object_name)
    - названию сетапа (train.name)
    - заметкам (notes)
    """

    search_pattern = f"%{q.casefold()}%"
    query = db.query(SessionModel).outerjoin(OpticalTrain, SessionModel.train_id == OpticalTrain.id)
    query = query.filter(
        func.CASEFOLD(func.coalesce(SessionModel.title, "")).like(search_pattern) |
        func.CASEFOLD(func.coalesce(SessionModel.object_name, "")).like(search_pattern) |
        func.CASEFOLD(func.coalesce(OpticalTrain.name, "")).like(search_pattern) |
        func.CASEFOLD(func.coalesce(SessionModel.notes, "")).like(search_pattern)
    )

    total = query.count()
    items = query.offset(skip).limit(limit).all()
    return {
        "total": total,
        "items": items,
        "skip": skip,
        "limit": limit
    }
