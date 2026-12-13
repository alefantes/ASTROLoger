from sqlalchemy import Column, ForeignKey, Integer, String, UniqueConstraint

from app.database import Base


class NinaEquipmentImport(Base):
    __tablename__ = "nina_equipment_imports"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String(512), nullable=False)
    device_id = Column(String(512), nullable=False)
    equipment_id = Column(
        Integer,
        ForeignKey("equipment.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )

    __table_args__ = (
        UniqueConstraint("source", "device_id", name="uq_nina_equipment_source_device"),
    )
