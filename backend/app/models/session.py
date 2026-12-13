#ASTROLoger/backend/app/models/session.py
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, Table, Boolean
from sqlalchemy import JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

session_equipment = Table(
    "session_equipment",
    Base.metadata,
    Column("session_id", Integer, ForeignKey("sessions.id")),
    Column("equipment_id", Integer, ForeignKey("equipment.id")),
)

class Session(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    #title_search = Column(String, nullable=False, index=True)
    object_name = Column(String, nullable=True)
    celestial_object_id = Column(
        Integer,
        ForeignKey("celestial_objects.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    celestial_object = relationship("CelestialObject")

    # The API keeps the established field names while the database uses the
    # generalized celestial-object relation.
    @property
    def catalog_object_id(self):
        return self.celestial_object_id

    @catalog_object_id.setter
    def catalog_object_id(self, value):
        self.celestial_object_id = value

    @property
    def catalog_object(self):
        return self.celestial_object
    #object_name_search = Column(String, nullable=True, index=True)
    ra = Column(String, nullable=True)
    dec = Column(String, nullable=True)
    start_time = Column(DateTime, nullable=True)
    end_time = Column(DateTime, nullable=True)
    location_name = Column(String, nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    elevation = Column(Float, nullable=True)
    weather_temp = Column(Float, nullable=True)
    weather_humidity = Column(Integer, nullable=True)
    weather_clouds = Column(String, nullable=True)
    seeing = Column(String, nullable=True)
    notes = Column(Text, nullable=True)
    source_folder_path = Column(String, nullable=True)
    #notes_search = Column(Text, nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    train_id = Column(Integer, ForeignKey("optical_trains.id"), nullable=True)
    train = relationship("OpticalTrain", backref="sessions")
    equipment = relationship("Equipment", secondary=session_equipment, backref="sessions")
    photos = relationship("Photo", back_populates="session", cascade="all, delete-orphan")
    frame_count = Column(Integer, nullable=True)
    exposures = Column(JSON, nullable=True)
    is_favorite = Column(Boolean, default=False)
