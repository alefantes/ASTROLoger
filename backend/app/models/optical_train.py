#ASTROLoger/backend/app/models/optical_train.py
from sqlalchemy import Column, Integer, String, Text, ForeignKey, Table, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

train_equipment = Table(
    "train_equipment",
    Base.metadata,
    Column("train_id", Integer, ForeignKey("optical_trains.id")),
    Column("equipment_id", Integer, ForeignKey("equipment.id")),
    Column("position", Integer, default=0)
)

class OpticalTrain(Base):
    __tablename__ = "optical_trains"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True)   # уникальное название
    #name_search = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    equipment = relationship("Equipment", secondary=train_equipment, backref="trains")