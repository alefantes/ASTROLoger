#ASTROLoger/backend/app/models/plugin.py
from sqlalchemy import Column, Integer, String, Boolean, JSON, DateTime
from datetime import datetime, timezone
from app.database import Base

class Plugin(Base):
    __tablename__ = "plugins"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)   # идентификатор плагина
    enabled = Column(Boolean, default=True)
    settings = Column(JSON, default={})
    version = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))