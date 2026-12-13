from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    Index,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import text as sa_text

from app.database import Base


class CelestialObject(Base):
    __tablename__ = "celestial_objects"
    __table_args__ = (
        CheckConstraint("ra_deg >= 0 AND ra_deg < 360", name="ck_celestial_objects_ra"),
        CheckConstraint("dec_deg >= -90 AND dec_deg <= 90", name="ck_celestial_objects_dec"),
        CheckConstraint(
            "distance_pc IS NULL OR distance_pc >= 0", name="ck_celestial_objects_distance"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    primary_name = Column(String, nullable=True)
    object_class = Column(
        String, ForeignKey("object_classes.code", ondelete="RESTRICT"), nullable=False, index=True
    )
    object_subtype = Column(String, nullable=True, index=True)
    ra_deg = Column(Float, nullable=False, index=True)
    dec_deg = Column(Float, nullable=False, index=True)
    coordinate_frame = Column(String, nullable=False, default="ICRS")
    coordinate_epoch = Column(Float, nullable=False, default=2000.0)
    constellation = Column(String, nullable=True, index=True)
    magnitude = Column(Float, nullable=True, index=True)
    magnitude_band = Column(String, nullable=True)
    distance_pc = Column(Float, nullable=True)
    redshift = Column(Float, nullable=True)
    metadata_json = Column(JSON, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    designations = relationship(
        "ObjectDesignation", back_populates="object", cascade="all, delete-orphan"
    )
    names = relationship("ObjectName", back_populates="object", cascade="all, delete-orphan")

    def _primary_designation(self):
        if not self.designations:
            return None
        return next((item for item in self.designations if item.is_primary), self.designations[0])

    @property
    def catalog(self):
        designation = self._primary_designation()
        return designation.source.code if designation and designation.source else ""

    @property
    def number(self):
        designation = self._primary_designation()
        return designation.catalog_number if designation else ""

    @property
    def name(self):
        designation = self._primary_designation()
        return designation.designation if designation else self.primary_name

    @property
    def common_name(self):
        return next((item.name for item in self.names if item.name_type == "common"), None)

    @property
    def ra(self):
        metadata = self.metadata_json or {}
        if metadata.get("ra"):
            return metadata["ra"]
        total_seconds = round((self.ra_deg / 15.0) * 3600, 2)
        return f"{int(total_seconds // 3600) % 24:02d}:{int(total_seconds % 3600 // 60):02d}:{total_seconds % 60:05.2f}"

    @property
    def dec(self):
        metadata = self.metadata_json or {}
        if metadata.get("dec"):
            return metadata["dec"]
        total_seconds = round(abs(self.dec_deg) * 3600, 1)
        sign = "+" if self.dec_deg >= 0 else "-"
        return f"{sign}{int(total_seconds // 3600):02d}:{int(total_seconds % 3600 // 60):02d}:{total_seconds % 60:04.1f}"

    @property
    def ra_decimal(self):
        return self.ra_deg / 15.0

    @property
    def dec_decimal(self):
        return self.dec_deg

    @property
    def object_type(self):
        return self.object_subtype or self.object_class


class ObjectClass(Base):
    __tablename__ = "object_classes"

    code = Column(String, primary_key=True)
    display_name = Column(String, nullable=False)
    description = Column(Text, nullable=True)


class CatalogSource(Base):
    __tablename__ = "catalog_sources"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, nullable=False, unique=True, index=True)
    display_name = Column(String, nullable=False)
    source_filename = Column(String, nullable=True)
    source_url = Column(String, nullable=True)
    version = Column(String, nullable=True)
    object_class = Column(String, nullable=True, index=True)
    object_count = Column(Integer, nullable=False, default=0)
    imported_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    enabled = Column(Boolean, nullable=False, default=True)
    metadata_json = Column(JSON, nullable=True)

    designations = relationship("ObjectDesignation", back_populates="source")


class ObjectDesignation(Base):
    __tablename__ = "object_designations"
    __table_args__ = (
        UniqueConstraint("source_id", "catalog_number", name="uq_designation_source_number"),
        UniqueConstraint(
            "source_id", "normalized_designation", name="uq_designation_source_normalized"
        ),
        Index(
            "uq_object_primary_designation",
            "object_id",
            unique=True,
            sqlite_where=sa_text("is_primary = 1"),
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    object_id = Column(
        Integer, ForeignKey("celestial_objects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    source_id = Column(
        Integer, ForeignKey("catalog_sources.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    catalog_number = Column(String, nullable=False)
    designation = Column(String, nullable=False, index=True)
    normalized_designation = Column(String, nullable=False, index=True)
    is_primary = Column(Boolean, nullable=False, default=False)

    object = relationship("CelestialObject", back_populates="designations")
    source = relationship("CatalogSource", back_populates="designations")


class ObjectName(Base):
    __tablename__ = "object_names"
    __table_args__ = (
        UniqueConstraint("object_id", "name", "language", name="uq_object_name_language"),
    )

    id = Column(Integer, primary_key=True, index=True)
    object_id = Column(
        Integer, ForeignKey("celestial_objects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name = Column(String, nullable=False, index=True)
    normalized_name = Column(String, nullable=False, index=True)
    language = Column(String, nullable=False, default="und")
    name_type = Column(String, nullable=False, default="common")

    object = relationship("CelestialObject", back_populates="names")


class FavoriteObject(Base):
    __tablename__ = "favorite_objects"

    id = Column(Integer, primary_key=True, index=True)
    object_id = Column(
        Integer,
        ForeignKey("celestial_objects.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    object = relationship("CelestialObject")
