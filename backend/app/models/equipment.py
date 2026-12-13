#ASTROLoger/backend/app/models/equipment.py
from sqlalchemy import Column, Integer, String, Text, UniqueConstraint
from app.database import Base

class Equipment(Base):
    __tablename__ = "equipment"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)          # просто текст
    brand = Column(String, nullable=True)
    model = Column(String, nullable=True)
    notes = Column(Text, nullable=True)

    __table_args__ = (UniqueConstraint('name', 'category', name='uq_equipment_name_category'),)