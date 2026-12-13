from datetime import datetime, timezone
import os
from pathlib import Path

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import EulaAcceptance


router = APIRouter(prefix="/eula", tags=["eula"])

EULA_VERSION = "ASTROLOGER-EULA-1.0"


def eula_required() -> bool:
    return os.environ.get("ASTROLOGER_REQUIRE_EULA", "0") == "1"


def licenses_dir() -> Path:
    configured = os.environ.get("ASTROLOGER_LICENSES_DIR")
    if configured:
        return Path(configured).expanduser()
    return Path(__file__).resolve().parents[4] / "Licenses"


def read_eula_text(locale: str | None) -> str:
    lang = (locale or "en").split("-")[0].lower()
    filename = "EULA_RU.md" if lang == "ru" else "EULA.md"
    path = licenses_dir() / filename
    if path.is_file():
        return path.read_text(encoding="utf-8")
    return ""


def acceptance_record(db: Session) -> EulaAcceptance | None:
    return (
        db.query(EulaAcceptance)
        .filter(
            EulaAcceptance.eula_version == EULA_VERSION,
            EulaAcceptance.accepted.is_(True),
        )
        .first()
    )


@router.get("/")
def get_eula_status(locale: str | None = None, db: Session = Depends(get_db)):
    accepted = acceptance_record(db)
    required = eula_required()
    return {
        "required": required,
        "accepted": bool(accepted),
        "must_accept": required and not accepted,
        "version": EULA_VERSION,
        "accepted_at": accepted.accepted_at.isoformat() if accepted else None,
        "text": read_eula_text(locale) if required and not accepted else "",
    }


@router.post("/accept")
def accept_eula(db: Session = Depends(get_db)):
    accepted_at = datetime.now(timezone.utc)
    record = db.query(EulaAcceptance).filter(EulaAcceptance.eula_version == EULA_VERSION).first()
    if record:
        record.accepted = True
        record.accepted_at = accepted_at
        record.source = "app"
    else:
        record = EulaAcceptance(
            eula_version=EULA_VERSION,
            accepted=True,
            accepted_at=accepted_at,
            source="app",
        )
        db.add(record)
    db.commit()
    db.refresh(record)
    return {
        "required": eula_required(),
        "accepted": True,
        "must_accept": False,
        "version": EULA_VERSION,
        "accepted_at": record.accepted_at.isoformat(),
    }
