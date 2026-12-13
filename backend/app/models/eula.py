from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, Integer, String

from app.database import Base


class EulaAcceptance(Base):
    __tablename__ = "eula_acceptances"

    id = Column(Integer, primary_key=True, index=True)
    eula_version = Column(String, unique=True, nullable=False)
    accepted = Column(Boolean, default=False, nullable=False)
    accepted_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    source = Column(String, nullable=True)
