import os
import shutil
import subprocess
import sys

from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.guide_log import GuideLogFileResponse
from app.services import guide_log_service, session_service

router = APIRouter(prefix="/guide-logs", tags=["guide-logs"])


def _require_local_client(request: Request) -> None:
    host = request.client.host if request.client else None
    if host not in {"127.0.0.1", "::1"}:
        raise HTTPException(403, "Guide log file operations are local-only")


@router.get("/session/{session_id}", response_model=list[GuideLogFileResponse])
def read_session_guide_logs(session_id: int, db: Session = Depends(get_db)):
    session = session_service.get_session_by_id(db, session_id)
    if not session:
        raise HTTPException(404, "Session not found")

    return guide_log_service.list_session_guide_logs(session_id)


@router.get("/session/{session_id}/analysis")
def read_session_guide_log_analysis(
    session_id: int,
    filename: str | None = Query(None),
    db: Session = Depends(get_db),
):
    session = session_service.get_session_by_id(db, session_id)
    if not session:
        raise HTTPException(404, "Session not found")

    return guide_log_service.analyze_session_guide_log(session_id, filename)


@router.post("/session/{session_id}/open")
def open_session_guide_log(
    session_id: int,
    request: Request,
    filename: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
):
    _require_local_client(request)
    session = session_service.get_session_by_id(db, session_id)
    if not session:
        raise HTTPException(404, "Session not found")

    path = guide_log_service.resolve_session_guide_log_path(session_id, filename)
    if not path:
        raise HTTPException(404, "Guide log not found")

    try:
        if sys.platform == "darwin":
            subprocess.Popen(["open", str(path)])
        elif os.name == "nt":
            os.startfile(str(path))
        elif shutil.which("xdg-open"):
            subprocess.Popen(["xdg-open", str(path)])
        else:
            raise HTTPException(501, "Opening files is not supported on this system")
    except OSError as exc:
        raise HTTPException(500, "Unable to open the guide log") from exc

    return {"ok": True}


@router.post("/session/{session_id}", response_model=GuideLogFileResponse, status_code=201)
async def upload_session_guide_log(
    session_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    session = session_service.get_session_by_id(db, session_id)
    if not session:
        raise HTTPException(404, "Session not found")

    try:
        return guide_log_service.save_session_guide_log(session_id, file)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
