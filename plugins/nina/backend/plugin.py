"""Read N.I.N.A. Connector snapshots from a user-configured HTTP address."""

import ipaddress
import json
from datetime import datetime, timezone
from math import floor, isfinite
from typing import Any, Literal
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

from fastapi import Depends, HTTPException
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.equipment import Equipment
from app.models.nina_equipment_import import NinaEquipmentImport as NinaEquipmentImportModel
from app.models.plugin import Plugin as PluginModel
from app.plugins.base import BasePlugin


SESSION_PATH = "/api/v1/session/current"
EQUIPMENT_PATH = "/api/v1/equipment"
EQUIPMENT_CURRENT_PATH = f"{EQUIPMENT_PATH}/current"
DEFAULT_ADDRESS = "http://127.0.0.1:1889"
MAX_RESPONSE_BYTES = 2 * 1024 * 1024

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        return None


OPENER = build_opener(ProxyHandler({}), NoRedirect())


class ConnectorSettings(BaseModel):
    address: str


class NinaEquipmentImport(BaseModel):
    group: str
    device_id: str
    name: str
    display_name: str | None = None
    category: Literal[
        "telescope", "camera", "mount", "filter", "accessory", "guide", "pc",
        "filter_wheel", "focuser", "rotator", "flat", "corrector"
    ]


class SequencerStatus(BaseModel):
    is_present: bool
    is_running: bool
    target_count: int = Field(ge=0)


class Exposure(BaseModel):
    planned_count: int | None = Field(default=None, ge=0)
    captured_count: int = Field(ge=0)
    exposure_seconds: float | None = None
    filter: str | None = None
    gain: int | None = None
    camera_temperature_setpoint_c: float | None = None
    image_type: str | None = None


class ObjectSession(BaseModel):
    sequence_type: Literal["simple", "advanced"]
    is_running: bool
    session_name: str | None = None
    object_name: str | None = None
    ra_hours: float | None = None
    dec_degrees: float | None = None
    ra: str | None = None
    dec: str | None = None
    latitude_degrees: float | None = None
    longitude_degrees: float | None = None
    elevation_m: float | None = None
    ambient_temperature_c: float | None = None
    humidity_percent: float | None = None
    optical_train: str | None = None
    exposures: list[Exposure]
    planned_frames: int | None = Field(default=None, ge=0)
    captured_frames: int = Field(ge=0)
    started_at_utc: datetime | None = None
    ended_at_utc: datetime | None = None


class SessionStatusPayload(BaseModel):
    has_session: bool
    simple: SequencerStatus
    advanced: SequencerStatus
    sessions: list[ObjectSession]


def _normalize_address(raw: str) -> str:
    try:
        parsed = urlsplit(raw.strip())
        host = parsed.hostname
        port = parsed.port
        # Accept prior saved route suffixes for migration, but persist only the base URL.
        allowed_paths = ("", "/", SESSION_PATH, EQUIPMENT_PATH, EQUIPMENT_CURRENT_PATH)
        if (parsed.scheme.lower() != "http" or not host or port is None or port == 0
                or parsed.username or parsed.password or parsed.query or parsed.fragment
                or parsed.path not in allowed_paths):
            raise ValueError
        if host.lower() != "localhost":
            address = ipaddress.ip_address(host)
            if address.is_unspecified or address.is_multicast:
                raise ValueError
            host = f"[{address}]" if address.version == 6 else str(address)
        else:
            host = "localhost"
        return f"http://{host}:{port}"
    except (ValueError, TypeError, AttributeError) as exc:
        raise HTTPException(status_code=422, detail="nina_connector_invalid_address") from exc


def _normalize_equipment_address(raw: str, path: str = EQUIPMENT_PATH) -> str:
    try:
        parsed = urlsplit(raw.strip())
        host = parsed.hostname
        port = parsed.port
        if (parsed.scheme.lower() != "http" or not host or port is None or port == 0
                or parsed.username or parsed.password or parsed.query or parsed.fragment
                or parsed.path not in ("", "/", EQUIPMENT_PATH, EQUIPMENT_CURRENT_PATH)):
            raise ValueError
        if host.lower() != "localhost":
            address = ipaddress.ip_address(host)
            if address.is_unspecified or address.is_multicast:
                raise ValueError
            host = f"[{address}]" if address.version == 6 else str(address)
        else:
            host = "localhost"
        return f"http://{host}:{port}{path}"
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=422, detail="nina_connector_invalid_equipment_address") from exc


def _equipment_import_source(address: str) -> str:
    normalized = _normalize_equipment_address(address)
    parsed = urlsplit(normalized)
    host = (parsed.hostname or "").lower()
    try:
        if host == "localhost" or ipaddress.ip_address(host).is_loopback:
            host = "loopback"
    except ValueError:
        pass
    return f"{parsed.scheme.lower()}://{host}:{parsed.port}"


def _mark_imported_equipment(payload: dict[str, Any], address: str, db: Session) -> None:
    source = _equipment_import_source(address)
    imports = (
        db.query(NinaEquipmentImportModel, Equipment)
        .join(Equipment, NinaEquipmentImportModel.equipment_id == Equipment.id)
        .filter(NinaEquipmentImportModel.source == source)
        .all()
    )
    imported_by_device_id = {link.device_id: equipment for link, equipment in imports}
    for group in payload.values():
        for device in group.get("devices", []):
            device_id = device.get("id")
            existing = imported_by_device_id.get(device_id) if isinstance(device_id, str) else None
            if existing:
                device["astrologer_imported"] = {
                    "equipment_id": existing.id,
                    "name": existing.name,
                    "category": existing.category,
                }


def _finite_number(value: float | None) -> float | None:
    return value if value is not None and isfinite(value) else None


def _formatted_coordinate(value: float | None, *, ra: bool) -> str | None:
    value = _finite_number(value)
    if value is None or (not 0 <= value <= 24 if ra else not -90 <= value <= 90):
        return None
    tenths = floor(abs(value) * 36000 + 0.5)
    if ra:
        tenths %= 24 * 36000
    major, remainder = divmod(tenths, 36000)
    minutes, seconds = divmod(remainder, 600)
    sign = "-" if not ra and value < 0 and tenths else ""
    return f"{sign}{major:02d} {minutes:02d} {seconds / 10:04.1f}"


def _session_draft(item: ObjectSession, index: int) -> dict[str, Any]:
    name = item.session_name or item.object_name or f"N.I.N.A. object {index + 1}"
    humidity = _finite_number(item.humidity_percent)
    exposures = [
        {
            "frame_count": exposure.planned_count,
            "exposure": exposure.exposure_seconds,
            "filter": exposure.filter,
            "gain": exposure.gain,
            "temperature": _finite_number(exposure.camera_temperature_setpoint_c),
        }
        for exposure in item.exposures
        if exposure.planned_count is not None
        and exposure.planned_count > 0
        and _finite_number(exposure.exposure_seconds) is not None
        and exposure.exposure_seconds > 0
        and (exposure.image_type or "LIGHT").upper() in ("LIGHT", "SNAPSHOT")
    ]
    return {
        "title": name,
        "object_name": item.object_name,
        "ra": item.ra or _formatted_coordinate(item.ra_hours, ra=True),
        "dec": item.dec or _formatted_coordinate(item.dec_degrees, ra=False),
        "latitude": _finite_number(item.latitude_degrees),
        "longitude": _finite_number(item.longitude_degrees),
        "elevation": _finite_number(item.elevation_m),
        "weather_temp": _finite_number(item.ambient_temperature_c),
        "weather_humidity": round(humidity) if humidity is not None and 0 <= humidity <= 100 else None,
        "start_time": item.started_at_utc,
        "end_time": item.ended_at_utc,
        "frame_count": sum(exposure["frame_count"] for exposure in exposures) if exposures else None,
        "exposures": exposures,
        "notes": None,
    }


def _session_entry(item: ObjectSession, index: int) -> dict[str, Any]:
    draft = _session_draft(item, index)
    return {
        "sequence_type": item.sequence_type,
        "is_running": item.is_running,
        "planned_frames": item.planned_frames,
        "captured_frames": item.captured_frames,
        "has_unmapped_exposures": len(draft["exposures"]) != len(item.exposures),
        "session": draft,
    }


def _read_snapshot(address: str) -> SessionStatusPayload:
    request = Request(address, headers={"Accept": "application/json"})
    try:
        with OPENER.open(request, timeout=3) as response:
            content = response.read(MAX_RESPONSE_BYTES + 1)
    except HTTPError as exc:
        detail = "nina_connector_not_ready" if exc.code == 503 else "nina_connector_upstream_error"
        raise HTTPException(status_code=503 if exc.code == 503 else 502, detail=detail) from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise HTTPException(status_code=502, detail="nina_connector_unreachable") from exc
    if len(content) > MAX_RESPONSE_BYTES:
        raise HTTPException(status_code=502, detail="nina_connector_invalid_payload")
    try:
        return SessionStatusPayload.model_validate(json.loads(content))
    except (ValueError, ValidationError) as exc:
        raise HTTPException(status_code=502, detail="nina_connector_invalid_payload") from exc


def _read_equipment(address: str) -> dict[str, Any]:
    request = Request(address, headers={"Accept": "application/json"})
    try:
        with OPENER.open(request, timeout=3) as response:
            content = response.read(MAX_RESPONSE_BYTES + 1)
    except HTTPError as exc:
        detail = "nina_connector_not_ready" if exc.code == 503 else "nina_connector_upstream_error"
        raise HTTPException(status_code=503 if exc.code == 503 else 502, detail=detail) from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise HTTPException(status_code=502, detail="nina_connector_unreachable") from exc
    if len(content) > MAX_RESPONSE_BYTES:
        raise HTTPException(status_code=502, detail="nina_connector_invalid_payload")
    try:
        payload = json.loads(content)
        if not isinstance(payload, dict) or not isinstance(payload.get("camera"), dict):
            raise ValueError("equipment payload must contain camera group")
        for group in payload.values():
            if not isinstance(group, dict):
                raise ValueError("equipment group must be an object")
            if "devices" in group and not isinstance(group["devices"], list):
                raise ValueError("equipment devices must be a list")
            if "filters" in group and not isinstance(group["filters"], list):
                raise ValueError("equipment filters must be a list")
        return payload
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=502, detail="nina_connector_invalid_payload") from exc


class Plugin(BasePlugin):
    def _saved_address(self, db: Session) -> str:
        record = db.query(PluginModel).filter(PluginModel.name == self.name).first()
        settings = record.settings if record and isinstance(record.settings, dict) else {}
        saved_address = settings.get("connector_address")
        return _normalize_address(saved_address) if saved_address else DEFAULT_ADDRESS

    def get_routes(self):
        @self.router.get("/config")
        def get_config(db: Session = Depends(get_db)):
            return {"address": self._saved_address(db)}

        @self.router.put("/config")
        def save_config(config: ConnectorSettings, db: Session = Depends(get_db)):
            address = _normalize_address(config.address)
            record = db.query(PluginModel).filter(PluginModel.name == self.name).first()
            if record is None:
                record = PluginModel(name=self.name, enabled=True, version=self.manifest.get("version", ""))
                db.add(record)
            record.settings = {**(record.settings or {}), "connector_address": address}
            db.commit()
            return {"address": address}

        @self.router.get("/session/current")
        def get_current_session(db: Session = Depends(get_db)):
            payload = _read_snapshot(f"{self._saved_address(db)}{SESSION_PATH}")
            return {
                "received_at_utc": datetime.now(timezone.utc),
                "has_session": payload.has_session,
                "simple": payload.simple,
                "advanced": payload.advanced,
                "sessions": [_session_entry(item, index) for index, item in enumerate(payload.sessions)],
            }

        @self.router.get("/equipment")
        def get_equipment(db: Session = Depends(get_db)):
            equipment_address = _normalize_equipment_address(
                f"{self._saved_address(db)}{EQUIPMENT_PATH}", EQUIPMENT_PATH
            )
            payload = _read_equipment(equipment_address)
            _mark_imported_equipment(payload, equipment_address, db)
            return payload

        @self.router.get("/equipment/current")
        def get_current_equipment(db: Session = Depends(get_db)):
            equipment_address = _normalize_equipment_address(
                f"{self._saved_address(db)}{EQUIPMENT_CURRENT_PATH}", EQUIPMENT_CURRENT_PATH
            )
            payload = _read_equipment(equipment_address)
            _mark_imported_equipment(payload, equipment_address, db)
            return payload

        @self.router.post("/equipment/import")
        def import_equipment(payload: NinaEquipmentImport, db: Session = Depends(get_db)):
            equipment_address = _normalize_equipment_address(
                f"{self._saved_address(db)}{EQUIPMENT_PATH}", EQUIPMENT_PATH
            )
            device_id = payload.device_id.strip()
            name = payload.name.strip()
            if not device_id or not name:
                raise HTTPException(status_code=422, detail="nina_equipment_invalid_device")

            source = _equipment_import_source(equipment_address)
            existing = (
                db.query(NinaEquipmentImportModel, Equipment)
                .join(Equipment, NinaEquipmentImportModel.equipment_id == Equipment.id)
                .filter(
                    NinaEquipmentImportModel.source == source,
                    NinaEquipmentImportModel.device_id == device_id,
                )
                .first()
            )
            if existing:
                _, existing_equipment = existing
                raise HTTPException(status_code=409, detail={
                    "code": "nina_equipment_already_imported",
                    "equipment_id": existing_equipment.id,
                    "name": existing_equipment.name,
                    "category": existing_equipment.category,
                })

            equipment = Equipment(
                name=name,
                category=payload.category,
                brand="",
                model=payload.display_name or "",
                notes="",
            )
            db.add(equipment)
            try:
                db.flush()
                db.add(NinaEquipmentImportModel(
                    source=source,
                    device_id=device_id,
                    equipment_id=equipment.id,
                ))
                db.commit()
                db.refresh(equipment)
            except IntegrityError as exc:
                db.rollback()
                duplicate = (
                    db.query(NinaEquipmentImportModel, Equipment)
                    .join(Equipment, NinaEquipmentImportModel.equipment_id == Equipment.id)
                    .filter(
                        NinaEquipmentImportModel.source == source,
                        NinaEquipmentImportModel.device_id == device_id,
                    )
                    .first()
                )
                if duplicate:
                    _, duplicate_equipment = duplicate
                    raise HTTPException(status_code=409, detail={
                        "code": "nina_equipment_already_imported",
                        "equipment_id": duplicate_equipment.id,
                        "name": duplicate_equipment.name,
                        "category": duplicate_equipment.category,
                    }) from exc
                raise HTTPException(status_code=409, detail="nina_equipment_name_category_exists") from exc
            return {"id": equipment.id, "name": equipment.name, "category": equipment.category}

        return self.router
