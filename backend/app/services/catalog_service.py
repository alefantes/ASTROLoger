import csv
import math
import re
from datetime import datetime
from io import StringIO

from sqlalchemy import or_
from sqlalchemy.orm import Session, selectinload

from app.models.catalog import (
    CatalogSource,
    CelestialObject,
    ObjectDesignation,
    ObjectName,
)


REQUIRED_COLUMNS = [
    "catalog",
    "number",
    "common_name",
    "ra",
    "dec",
    "object_type",
    "magnitude",
]

CATALOG_PRIORITY = {
    "M": 600,
    "NGC": 500,
    "IC": 400,
}

# Common names are strong identifiers, but they are not guaranteed to be unique.
# Require matching coordinates as well before attaching a new designation.
CATALOG_MATCH_TOLERANCE_ARCMIN = 2.0


class CatalogObjectsAlreadyExistError(ValueError):
    def __init__(self, objects):
        self.objects = sorted(objects)
        super().__init__(f"Catalog objects already exist: {', '.join(self.objects)}")


class CatalogFileDuplicateNumbersError(ValueError):
    def __init__(self, objects):
        self.objects = sorted(objects)
        super().__init__(f"CSV contains duplicate catalog numbers: {', '.join(self.objects)}")


def parse_ra(ra_str: str):
    """Convert hh:mm:ss or hh mm ss to decimal hours."""
    if not ra_str:
        return None
    parts = ra_str.replace(":", " ").split()
    if len(parts) != 3:
        return None
    hours, minutes, seconds = map(float, parts)
    if not 0 <= hours < 24 or not 0 <= minutes < 60 or not 0 <= seconds < 60:
        raise ValueError("RA is outside the valid range")
    return hours + minutes / 60 + seconds / 3600


def parse_dec(dec_str: str):
    """Convert dd:mm:ss or dd mm ss to decimal degrees."""
    if not dec_str:
        return None
    value = dec_str.strip()
    sign = -1 if value.startswith("-") else 1
    value = value.lstrip("+-")
    parts = value.replace(":", " ").split()
    if len(parts) != 3:
        return None
    degrees, minutes, seconds = map(float, parts)
    if not 0 <= degrees <= 90 or not 0 <= minutes < 60 or not 0 <= seconds < 60:
        raise ValueError("Dec is outside the valid range")
    result = sign * (degrees + minutes / 60 + seconds / 3600)
    if not -90 <= result <= 90:
        raise ValueError("Dec is outside the valid range")
    return result


def normalize_designation(value: str) -> str:
    return re.sub(r"[^0-9A-Z]+", "", (value or "").upper())


def normalize_name(value: str) -> str:
    return " ".join((value or "").casefold().split())


def angular_separation_arcmin(ra1_deg, dec1_deg, ra2_deg, dec2_deg):
    """Return the great-circle distance between two positions in arcminutes."""
    ra1, dec1, ra2, dec2 = map(math.radians, (ra1_deg, dec1_deg, ra2_deg, dec2_deg))
    cosine = (
        math.sin(dec1) * math.sin(dec2)
        + math.cos(dec1) * math.cos(dec2) * math.cos(ra1 - ra2)
    )
    return math.degrees(math.acos(max(-1.0, min(1.0, cosine)))) * 60.0


def object_catalog_codes(obj):
    return {
        item.source.code.upper()
        for item in obj.designations
        if item.source and item.source.code
    }


def is_messier_cross_catalog_match(obj, catalog_code):
    codes = object_catalog_codes(obj)
    return (catalog_code == "M") != ("M" in codes)


def index_catalog_object(objects_by_name, obj):
    bucket = "M" if "M" in object_catalog_codes(obj) else None
    if obj not in objects_by_name.setdefault(bucket, []):
        objects_by_name[bucket].append(obj)
    for name in obj.names:
        if name.name_type != "common":
            continue
        normalized = normalize_name(name.name)
        if obj not in objects_by_name.setdefault(normalized, []):
            objects_by_name[normalized].append(obj)


def find_catalog_match(objects_by_name, row):
    """Find the same physical object without merging merely nearby objects."""
    matches = []
    normalized_name = normalize_name(row["common_name"])
    candidates = list(objects_by_name.get(normalized_name, []))
    if row["catalog"] == "M":
        candidates.extend(objects_by_name.get(None, []))
    else:
        candidates.extend(objects_by_name.get("M", []))

    seen_ids = set()
    for obj in candidates:
        if obj.id in seen_ids:
            continue
        seen_ids.add(obj.id)
        if obj.object_class != row["object_class"]:
            continue
        if row["catalog"] in object_catalog_codes(obj):
            continue
        names_match = normalized_name and any(
            name.name_type == "common" and normalize_name(name.name) == normalized_name
            for name in obj.names
        )
        if not names_match and not is_messier_cross_catalog_match(obj, row["catalog"]):
            continue
        separation = angular_separation_arcmin(
            obj.ra_deg,
            obj.dec_deg,
            row["ra_deg"],
            row["dec_deg"],
        )
        if separation <= CATALOG_MATCH_TOLERANCE_ARCMIN:
            matches.append((separation, obj))
    return min(matches, key=lambda item: item[0])[1] if matches else None


def designation_priority(designation):
    code = designation.source.code if designation.source else ""
    return CATALOG_PRIORITY.get(code.upper(), 0)


def attach_catalog_designation(obj, source, row):
    """Attach an alias and keep the highest-priority catalog as primary."""
    current_primary = primary_designation(obj)
    new_priority = CATALOG_PRIORITY.get(row["catalog"], 0)
    make_primary = current_primary is None or new_priority > designation_priority(current_primary)
    if make_primary and current_primary is not None:
        current_primary.is_primary = False

    obj.designations.append(ObjectDesignation(
        source=source,
        catalog_number=row["number"],
        designation=row["designation"],
        normalized_designation=row["normalized_designation"],
        is_primary=make_primary,
    ))

    if make_primary:
        obj.primary_name = row["common_name"] or row["designation"]
        if row["subtype"]:
            obj.object_subtype = row["subtype"]
        if row["magnitude"] is not None:
            obj.magnitude = row["magnitude"]
            obj.magnitude_band = "V"


def add_common_name(obj, common_name):
    if not common_name:
        return
    normalized = normalize_name(common_name)
    if any(normalize_name(item.name) == normalized for item in obj.names):
        return
    obj.names.append(ObjectName(
        name=common_name,
        normalized_name=normalized,
        language="und",
        name_type="common",
    ))


def duplicate_catalog_object_groups(db: Session):
    """Return confidently matching physical objects grouped for consolidation."""
    objects = _catalog_query(db).all()
    objects_by_name = {}
    for obj in objects:
        index_catalog_object(objects_by_name, obj)

    parent = {obj.id: obj.id for obj in objects}

    def find(object_id):
        while parent[object_id] != object_id:
            parent[object_id] = parent[parent[object_id]]
            object_id = parent[object_id]
        return object_id

    def union(left_id, right_id):
        left_root = find(left_id)
        right_root = find(right_id)
        if left_root != right_root:
            parent[right_root] = left_root

    objects_by_id = {obj.id: obj for obj in objects}
    candidate_pairs = set()
    for key, candidates in objects_by_name.items():
        if key in {None, "M"}:
            continue
        for index, left in enumerate(candidates):
            for right in candidates[index + 1:]:
                candidate_pairs.add((min(left.id, right.id), max(left.id, right.id)))
    for messier in objects_by_name.get("M", []):
        nearest = None
        for other in objects_by_name.get(None, []):
            if messier.object_class != other.object_class:
                continue
            if object_catalog_codes(messier) & object_catalog_codes(other):
                continue
            if abs(messier.dec_deg - other.dec_deg) > CATALOG_MATCH_TOLERANCE_ARCMIN / 60:
                continue
            separation = angular_separation_arcmin(
                messier.ra_deg, messier.dec_deg, other.ra_deg, other.dec_deg
            )
            if separation > CATALOG_MATCH_TOLERANCE_ARCMIN:
                continue
            if nearest is None or separation < nearest[0]:
                nearest = (separation, other)
        if nearest:
            other = nearest[1]
            candidate_pairs.add((min(messier.id, other.id), max(messier.id, other.id)))

    for left_id, right_id in candidate_pairs:
        left = objects_by_id[left_id]
        right = objects_by_id[right_id]
        if left.object_class != right.object_class:
            continue
        left_catalogs = object_catalog_codes(left)
        right_catalogs = object_catalog_codes(right)
        if left_catalogs & right_catalogs:
            continue
        shared_name = any(
            normalize_name(left_name.name) == normalize_name(right_name.name)
            for left_name in left.names if left_name.name_type == "common"
            for right_name in right.names if right_name.name_type == "common"
        )
        messier_match = ("M" in left_catalogs) != ("M" in right_catalogs)
        if not shared_name and not messier_match:
            continue
        if angular_separation_arcmin(
            left.ra_deg, left.dec_deg, right.ra_deg, right.dec_deg
        ) <= CATALOG_MATCH_TOLERANCE_ARCMIN:
            union(left.id, right.id)

    grouped = {}
    for object_id in parent:
        grouped.setdefault(find(object_id), []).append(objects_by_id[object_id])
    return [group for group in grouped.values() if len(group) > 1]


def object_catalog_priority(obj):
    return max((designation_priority(item) for item in obj.designations), default=0)


def merge_duplicate_catalog_objects(db: Session, dry_run=True):
    """Merge duplicate catalog objects while preserving their aliases and references."""
    from app.models.catalog import FavoriteObject
    from app.models.session import Session as ObservationSession

    groups = duplicate_catalog_object_groups(db)
    details = []
    merged_count = 0

    for group in groups:
        canonical = min(group, key=lambda obj: (-object_catalog_priority(obj), obj.id))
        duplicates = [obj for obj in group if obj.id != canonical.id]
        details.append({
            "canonical_id": canonical.id,
            "merged_ids": [obj.id for obj in duplicates],
            "designations": sorted(
                item.designation for obj in group for item in obj.designations
            ),
        })
        merged_count += len(duplicates)
        if dry_run:
            continue

        all_designations = [item for obj in group for item in obj.designations]
        primary = min(
            all_designations,
            key=lambda item: (-designation_priority(item), item.id),
        )
        for designation in all_designations:
            designation.is_primary = False
        db.flush()

        existing_names = {
            (normalize_name(item.name), item.language, item.name_type)
            for item in canonical.names
        }
        canonical_favorite = db.query(FavoriteObject).filter_by(object_id=canonical.id).first()

        for duplicate in duplicates:
            db.query(ObservationSession).filter(
                ObservationSession.celestial_object_id == duplicate.id
            ).update(
                {ObservationSession.celestial_object_id: canonical.id},
                synchronize_session=False,
            )

            duplicate_favorite = db.query(FavoriteObject).filter_by(object_id=duplicate.id).first()
            if duplicate_favorite and canonical_favorite:
                notes = [value for value in (canonical_favorite.notes, duplicate_favorite.notes) if value]
                canonical_favorite.notes = "\n\n".join(dict.fromkeys(notes)) or None
                db.delete(duplicate_favorite)
            elif duplicate_favorite:
                duplicate_favorite.object_id = canonical.id
                canonical_favorite = duplicate_favorite

            for name in list(duplicate.names):
                key = (normalize_name(name.name), name.language, name.name_type)
                if key in existing_names:
                    duplicate.names.remove(name)
                else:
                    name.object = canonical
                    existing_names.add(key)
            for designation in list(duplicate.designations):
                designation.object = canonical

            db.flush()
            db.delete(duplicate)

        db.flush()
        primary.is_primary = True
        primary_name = next(
            (name.name for name in canonical.names if name.name_type == "common"),
            None,
        )
        canonical.primary_name = primary_name or primary.designation
        db.flush()

    return {
        "groups": len(groups),
        "merged": merged_count,
        "details": details,
        "dry_run": dry_run,
    }


def normalize_search_query(value: str) -> str:
    normalized = " ".join((value or "").strip().upper().split())
    normalized = re.sub(r"^М(?=\s*\d)", "M", normalized)
    if re.fullmatch(r"(?:[A-Z]+\s*)?\d+\.", normalized):
        normalized = normalized[:-1]
    return normalized


def split_catalog_query(value: str):
    compact = normalize_designation(normalize_search_query(value))
    match = re.fullmatch(r"([A-Z]+)?(\d+)", compact)
    if not match:
        return None, None
    return match.group(1), match.group(2)


def classify_object(object_type: str) -> str:
    value = (object_type or "").strip().casefold()
    if value in {"*", "**", "nova", "supernova", "double star", "star"}:
        return "star"
    if value in {"g", "gpair", "gtrpl", "ggroup", "galaxy"} or "gal" in value:
        return "galaxy"
    if value in {"qso", "quasar"}:
        return "quasar"
    if "black hole" in value:
        return "black_hole"
    if value in {"pn", "hii", "cl+n", "rfn", "emn", "snr", "neb"} or "neb" in value:
        return "nebula"
    if value in {"ocl", "gcl", "*ass"} or "cluster" in value:
        return "cluster"
    return "other"


def format_ra(ra_deg):
    if ra_deg is None:
        return None
    total_seconds = round((ra_deg / 15.0) * 3600, 2)
    hours = int(total_seconds // 3600) % 24
    minutes = int(total_seconds % 3600 // 60)
    seconds = total_seconds % 60
    return f"{hours:02d}:{minutes:02d}:{seconds:05.2f}"


def format_dec(dec_deg):
    if dec_deg is None:
        return None
    sign = "+" if dec_deg >= 0 else "-"
    total_seconds = round(abs(dec_deg) * 3600, 1)
    degrees = int(total_seconds // 3600)
    minutes = int(total_seconds % 3600 // 60)
    seconds = total_seconds % 60
    return f"{sign}{degrees:02d}:{minutes:02d}:{seconds:04.1f}"


def primary_designation(obj: CelestialObject):
    if not obj.designations:
        return None
    return next((item for item in obj.designations if item.is_primary), obj.designations[0])


def catalog_object_response(obj: CelestialObject):
    designation = primary_designation(obj)
    source = designation.source if designation else None
    common_name = next((name.name for name in obj.names if name.name_type == "common"), None)
    metadata = obj.metadata_json or {}
    display_name = designation.designation if designation else obj.primary_name
    return {
        "id": obj.id,
        "catalog": source.code if source else "",
        "number": designation.catalog_number if designation else "",
        "name": display_name,
        "common_name": common_name,
        "ra": metadata.get("ra") or format_ra(obj.ra_deg),
        "dec": metadata.get("dec") or format_dec(obj.dec_deg),
        "ra_decimal": obj.ra_deg / 15.0,
        "dec_decimal": obj.dec_deg,
        "object_type": obj.object_subtype or obj.object_class,
        "magnitude": obj.magnitude,
    }


def _catalog_query(db: Session):
    return db.query(CelestialObject).options(
        selectinload(CelestialObject.designations).selectinload(ObjectDesignation.source),
        selectinload(CelestialObject.names),
    )


def catalog_search_score(obj: CelestialObject, query: str) -> int:
    normalized = normalize_search_query(query)
    compact = normalize_designation(normalized)
    catalog, number = split_catalog_query(normalized)
    response = catalog_object_response(obj)
    obj_catalog = response["catalog"].upper()
    obj_number = str(response["number"]).upper()
    designation = normalize_designation(response["name"])
    common_name = str(response["common_name"] or "").upper()
    priority = CATALOG_PRIORITY.get(obj_catalog, 300)

    if catalog and obj_catalog == catalog and obj_number == number:
        return 3000 + priority
    if not catalog and number and obj_number == number:
        return 2400 + priority
    if compact == designation:
        return 2000 + priority
    if compact and designation.startswith(compact):
        return 1400 + priority
    if normalized and common_name.startswith(normalized):
        return 1200 + priority
    if compact and compact in designation:
        return 700 + priority
    if normalized and normalized in common_name:
        return 500 + priority
    return 0


def search_catalog_objects(db: Session, query: str, limit: int = 10):
    normalized = normalize_search_query(query)
    compact = normalize_designation(normalized)
    catalog, number = split_catalog_query(normalized)
    pattern = f"%{normalized}%"
    filters = [CelestialObject.primary_name.ilike(pattern), ObjectName.name.ilike(pattern)]
    if compact:
        filters.extend([
            ObjectDesignation.normalized_designation.ilike(f"%{compact}%"),
            ObjectDesignation.catalog_number.ilike(f"%{number or normalized}%"),
        ])
    candidates = (
        _catalog_query(db)
        .join(ObjectDesignation)
        .join(CatalogSource)
        .outerjoin(ObjectName)
        .filter(CatalogSource.enabled.is_(True), or_(*filters))
        .distinct()
        .limit(500)
        .all()
    )
    ranked = [(catalog_search_score(obj, normalized), obj) for obj in candidates]
    ranked = [item for item in ranked if item[0] > 0]
    ranked.sort(key=lambda item: (-item[0], catalog_object_response(item[1])["name"]))
    return [obj for _, obj in ranked[:limit]]


def list_catalog_objects(db: Session, catalog: str = None, skip: int = 0, limit: int = 100):
    query = _catalog_query(db)
    if catalog:
        query = query.join(ObjectDesignation).join(CatalogSource).filter(
            CatalogSource.code == catalog.upper()
        )
    return query.order_by(CelestialObject.id).offset(skip).limit(limit).all()


def catalog_map_features(db: Session, max_magnitude: float = 6.0, catalogs: list[str] | None = None):
    if catalogs is not None and len(catalogs) == 0:
        return {
            "type": "FeatureCollection",
            "features": [],
        }

    query = (
        _catalog_query(db)
        .join(ObjectDesignation)
        .join(CatalogSource)
        .filter(
            CatalogSource.enabled.is_(True),
            CelestialObject.magnitude.is_not(None),
            CelestialObject.magnitude <= max_magnitude,
        )
    )
    if catalogs is not None:
        query = query.filter(CatalogSource.code.in_(catalogs))

    objects = query.distinct().all()
    return {
        "type": "FeatureCollection",
        "features": [catalog_object_to_feature(obj) for obj in objects],
    }


def catalog_object_to_feature(obj: CelestialObject):
    response = catalog_object_response(obj)
    designation = response["name"] or obj.primary_name
    return {
        "type": "Feature",
        "id": designation,
        "properties": {
            "catalog_id": obj.id,
            "catalog": response["catalog"],
            "catalog_number": response["number"],
            "desig": designation,
            "name": response["common_name"] or designation,
            "common_name": response["common_name"],
            "type": celestial_dso_type(response["object_type"]),
            "mag": obj.magnitude,
        },
        "geometry": {
            "type": "Point",
            "coordinates": [obj.ra_deg, obj.dec_deg],
        },
    }


def celestial_dso_type(object_type: str) -> str:
    value = (object_type or "").strip().lower()
    exact = {
        "g": "g", "galaxy": "g", "gc": "gc", "gcl": "gc",
        "globular cluster": "gc", "oc": "oc", "ocl": "oc",
        "open cluster": "oc", "pn": "pn", "planetary nebula": "pn",
        "snr": "snr", "supernova remnant": "snr", "cl+n": "bn",
        "star cluster/nebula": "bn", "neb": "bn", "nebula": "bn",
        "diffuse nebula": "bn", "emission nebula": "bn",
        "reflection nebula": "bn", "hii": "bn", "rfn": "rn",
        "*": "pos", "**": "pos", "nova": "nova", "supernova": "sn",
        "sn": "sn", "star cloud": "bn",
        "*ass": "oc", "other": "pos",
    }
    if value in exact:
        return exact[value]
    if "gal" in value:
        return "g"
    if "cluster" in value:
        return "oc"
    if "nebula" in value:
        return "bn"
    return "g"


def import_csv(db: Session, file_content: bytes, source_filename: str = None):
    """Import the existing M/NGC/IC CSV format into the normalized catalog."""
    try:
        content = file_content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("CSV file must use UTF-8 encoding") from exc

    reader = csv.DictReader(StringIO(content))
    if not reader.fieldnames:
        raise ValueError("CSV file is empty or has no header")
    reader.fieldnames = [column.strip().lower() for column in reader.fieldnames]
    if reader.fieldnames[0] != "catalog":
        raise ValueError("The first CSV column must be 'catalog'")
    missing = [column for column in REQUIRED_COLUMNS if column not in reader.fieldnames]
    if missing:
        raise ValueError(f"Missing required CSV columns: {', '.join(missing)}")

    rows = []
    skipped_rows = []
    seen = set()
    duplicates = set()
    try:
        for row_number, row in enumerate(reader, start=2):
            catalog = (row.get("catalog") or "").strip().upper()
            number = (row.get("number") or "").strip()
            if not catalog or not number:
                raise ValueError(f"Row {row_number}: catalog and number are required")
            key = (catalog, number)
            if key in seen:
                duplicates.add(f"{catalog}{number}")
            seen.add(key)

            ra_text = (row.get("ra") or "").strip()
            dec_text = (row.get("dec") or "").strip()
            subtype = (row.get("object_type") or "").strip()
            try:
                ra_hours = parse_ra(ra_text)
                dec_deg = parse_dec(dec_text)
            except ValueError as exc:
                raise ValueError(f"Row {row_number}: {exc}") from exc
            if ra_hours is None or dec_deg is None:
                if subtype.casefold() == "nonex":
                    skipped_rows.append(f"{catalog}{number}")
                    continue
                raise ValueError(f"Row {row_number}: valid RA and Dec are required")
            magnitude_text = (row.get("magnitude") or "").strip()
            try:
                magnitude = float(magnitude_text) if magnitude_text else None
            except ValueError as exc:
                raise ValueError(f"Row {row_number}: invalid magnitude") from exc

            designation = f"{catalog} {number}"
            common_name = (row.get("common_name") or "").strip()
            rows.append({
                "catalog": catalog,
                "number": number,
                "designation": designation,
                "normalized_designation": normalize_designation(designation),
                "common_name": common_name,
                "ra": ra_text,
                "dec": dec_text,
                "ra_deg": ra_hours * 15.0,
                "dec_deg": dec_deg,
                "subtype": subtype,
                "object_class": classify_object(subtype),
                "magnitude": magnitude,
            })

        if not rows:
            raise ValueError("CSV file contains no catalog objects")
        if duplicates:
            raise CatalogFileDuplicateNumbersError(duplicates)

        sources = {}
        now = datetime.utcnow()
        for code in sorted({row["catalog"] for row in rows}):
            source = db.query(CatalogSource).filter_by(code=code).first()
            if source is None:
                source = CatalogSource(code=code, display_name=code, imported_at=now)
                db.add(source)
                db.flush()
            sources[code] = source

        existing = set()
        for code, source in sources.items():
            numbers = [row["number"] for row in rows if row["catalog"] == code]
            for offset in range(0, len(numbers), 500):
                found = db.query(ObjectDesignation.catalog_number).filter(
                    ObjectDesignation.source_id == source.id,
                    ObjectDesignation.catalog_number.in_(numbers[offset:offset + 500]),
                ).all()
                existing.update(f"{code}{number}" for (number,) in found)
        if existing:
            raise CatalogObjectsAlreadyExistError(existing)

        objects_by_name = {}
        for obj in _catalog_query(db).all():
            index_catalog_object(objects_by_name, obj)

        created = 0
        linked = 0
        for row in rows:
            obj = find_catalog_match(objects_by_name, row)
            if obj is None:
                obj = CelestialObject(
                    primary_name=row["common_name"] or row["designation"],
                    object_class=row["object_class"],
                    object_subtype=row["subtype"] or None,
                    ra_deg=row["ra_deg"],
                    dec_deg=row["dec_deg"],
                    coordinate_frame="ICRS",
                    coordinate_epoch=2000.0,
                    magnitude=row["magnitude"],
                    magnitude_band="V" if row["magnitude"] is not None else None,
                    metadata_json={"ra": row["ra"], "dec": row["dec"]},
                )
                db.add(obj)
                created += 1
            else:
                linked += 1

            attach_catalog_designation(obj, sources[row["catalog"]], row)
            add_common_name(obj, row["common_name"])
            index_catalog_object(objects_by_name, obj)

        db.flush()
        for code, source in sources.items():
            source.source_filename = source_filename
            source.object_count = db.query(ObjectDesignation).filter_by(source_id=source.id).count()
            source.imported_at = now
            source.enabled = True
            source.metadata_json = {
                **(source.metadata_json or {}),
                "skipped_nonexistent": [
                    designation for designation in skipped_rows if designation.startswith(code)
                ],
            }
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {
        "count": len(rows),
        "created": created,
        "linked": linked,
        "skipped": len(skipped_rows),
        "skipped_objects": skipped_rows,
        "catalogs": sorted(sources),
    }
