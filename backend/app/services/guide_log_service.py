import csv
import math
import os
import re
import shutil
from datetime import datetime
from pathlib import Path

from fastapi import UploadFile

from app.config import GUIDE_LOG_DIR

GUIDE_LOG_EXTENSIONS = {".txt", ".log"}
SECTION_GAP_SECONDS = 60.0


def get_session_guide_log_dir(session_id: int) -> Path:
    return Path(GUIDE_LOG_DIR) / f"session_{session_id}"


def ensure_session_guide_log_dir(session_id: int) -> Path:
    session_dir = get_session_guide_log_dir(session_id)
    session_dir.mkdir(parents=True, exist_ok=True)
    return session_dir


def save_session_guide_log(session_id: int, file: UploadFile) -> dict:
    session_dir = ensure_session_guide_log_dir(session_id)
    filename = _unique_filename(session_dir, file.filename or "guide-log.txt")
    if not _is_supported_guide_log_name(filename):
        raise ValueError("Only visible .txt and .log guide files are supported")

    file_path = session_dir / filename

    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return _guide_log_file_response(session_id, file_path)


def list_session_guide_logs(session_id: int) -> list[dict]:
    session_dir = get_session_guide_log_dir(session_id)
    if not session_dir.exists():
        return []

    files = []
    for path in sorted(session_dir.iterdir(), key=lambda item: item.stat().st_mtime, reverse=True):
        if _is_guide_log_file(path):
            files.append(_guide_log_file_response(session_id, path))
    return files


def analyze_session_guide_log(session_id: int, filename: str | None = None) -> dict:
    log_path = resolve_session_guide_log_path(session_id, filename)
    if not log_path:
        return {
            "log": None,
            "calibration": {},
            "rms": {},
            "star": {},
            "dither": {},
            "losses": {},
            "chart": [],
            "drops": [],
            "loss_events": [],
            "diagnostic_events": [],
        }

    parsed = _parse_phd2_log(log_path)
    parsed["log"] = _guide_log_file_response(session_id, log_path)
    return parsed


def _guide_log_file_response(session_id: int, path: Path) -> dict:
    stat = path.stat()
    return {
        "name": path.stem,
        "filename": path.name,
        "size_bytes": stat.st_size,
        "created_at": datetime.fromtimestamp(stat.st_ctime),
        "modified_at": datetime.fromtimestamp(stat.st_mtime),
        "url": _guide_log_url(session_id, path.name),
    }


def resolve_session_guide_log_path(session_id: int, filename: str | None) -> Path | None:
    session_dir = get_session_guide_log_dir(session_id)
    if not session_dir.exists():
        return None

    if filename:
        path = session_dir / os.path.basename(filename)
        return path if _is_guide_log_file(path) else None

    files = [path for path in session_dir.iterdir() if _is_guide_log_file(path)]
    return max(files, key=lambda item: item.stat().st_mtime) if files else None


def _parse_phd2_log(path: Path) -> dict:
    calibration = {}
    sections = []
    current_section = None
    header = None
    last_time = None
    settling_started_at = None

    with path.open("r", encoding="utf-8", errors="replace", newline="") as handle:
        for raw_line in handle:
            line = raw_line.strip()
            if not line:
                continue

            _parse_calibration_line(line, calibration)

            if line.startswith("Guiding Begins"):
                section_label = line.replace("Guiding Begins at ", "", 1)
                current_section = {
                    "label": section_label,
                    "started_at": _parse_physical_time(section_label),
                    "end_label": "",
                    "rows": [],
                    "loss_rows": [],
                    "dither_events": [],
                    "settling_durations": [],
                    "diagnostic_events": [],
                }
                sections.append(current_section)
                header = None
                last_time = None
                settling_started_at = None
                continue

            if line.startswith("Guiding Ends"):
                if current_section:
                    current_section["end_label"] = line.replace("Guiding Ends at ", "", 1)
                current_section = None
                header = None
                last_time = None
                settling_started_at = None
                continue

            if line.startswith("INFO:"):
                if not current_section:
                    continue
                current_section["diagnostic_events"].append(_diagnostic_event(last_time, line))
                if "DITHER by" in line:
                    current_section["dither_events"].append(_diagnostic_event(last_time, line))
                elif "SETTLING STATE CHANGE, Settling started" in line:
                    settling_started_at = last_time
                elif "SETTLING STATE CHANGE, Settling complete" in line and settling_started_at is not None and last_time is not None:
                    current_section["settling_durations"].append(max(0, last_time - settling_started_at))
                    settling_started_at = None
                continue

            if line.startswith("Frame,Time,"):
                header = next(csv.reader([line]))
                continue

            if not current_section or not header or not line[0].isdigit():
                continue

            try:
                values = next(csv.reader([line]))
            except csv.Error:
                continue

            if len(values) < len(header):
                values += [""] * (len(header) - len(values))

            item = dict(zip(header, values))
            item_time = _float_or_none(item.get("Time"))
            if item_time is not None:
                last_time = item_time

            mount_state = (item.get("mount") or "").strip().strip('"')
            if mount_state == "Mount":
                row = _mount_row(item)
                if row:
                    current_section["rows"].append(row)
            elif mount_state == "DROP":
                current_section["loss_rows"].append(_drop_row(item, values))

    active_sections = [section for section in sections if section["rows"]]
    timeline = _build_guiding_timeline(active_sections)

    pixel_scale = calibration.get("pixel_scale_arcsec_per_px") or 1.0
    rows = timeline["rows"]
    loss_rows = timeline["loss_rows"]
    normal_rows = [row for row in rows if row["error_code"] == 0]
    loss_events = _cluster_losses(loss_rows)

    return {
        "section": {
            "label": "all",
            "index": None,
            "count": len(active_sections),
        },
        "sections": timeline["sections"],
        "calibration": calibration,
        "rms": _rms(normal_rows, pixel_scale),
        "star": _star_stats(normal_rows),
        "dither": _dither_stats(timeline["dither_events"], timeline["settling_durations"]),
        "losses": {
            "clusters": len(loss_events),
            "frames": len(loss_rows),
            "by_reason": _count_by_reason(loss_rows),
        },
        "chart": _sample_chart_rows(rows, pixel_scale),
        "drops": _drop_chart_rows(loss_rows),
        "loss_events": loss_events,
        "diagnostic_events": timeline["diagnostic_events"][-120:],
    }


def _build_guiding_timeline(sections: list[dict]) -> dict:
    rows = []
    loss_rows = []
    dither_events = []
    settling_durations = []
    diagnostic_events = []
    section_summaries = []
    offset = 0.0

    for section_index, section in enumerate(sections):
        section_end_time = _section_end_time(section)
        section_rows = [
            _timeline_row(row, offset, section_index, section["label"], section.get("started_at"))
            for row in section["rows"]
        ]
        section_loss_rows = [
            _timeline_row(row, offset, section_index, section["label"], section.get("started_at"))
            for row in section["loss_rows"]
        ]
        section_dither_events = [
            _timeline_event(event, offset, section_index, section["label"], section.get("started_at"))
            for event in section["dither_events"]
        ]
        for event_index, event in enumerate(section_dither_events):
            settling = section["settling_durations"][event_index] if event_index < len(section["settling_durations"]) else None
            event["settle_sec"] = round(settling, 1) if settling is not None else None
        section_diagnostic_events = [
            _timeline_event(event, offset, section_index, section["label"], section.get("started_at"))
            for event in section["diagnostic_events"]
        ]

        rows.extend(section_rows)
        loss_rows.extend(section_loss_rows)
        dither_events.extend(section_dither_events)
        diagnostic_events.extend(section_diagnostic_events)
        settling_durations.extend(section["settling_durations"])
        section_summaries.append({
            "index": section_index,
            "label": section["label"],
            "end_label": section.get("end_label") or "",
            "start_time": round(offset, 3),
            "end_time": round(offset + section_end_time, 3),
            "rows": len(section["rows"]),
            "loss_rows": len(section["loss_rows"]),
        })
        offset += section_end_time + SECTION_GAP_SECONDS

    return {
        "rows": rows,
        "loss_rows": loss_rows,
        "dither_events": dither_events,
        "settling_durations": settling_durations,
        "diagnostic_events": diagnostic_events,
        "sections": section_summaries,
    }


def _section_end_time(section: dict) -> float:
    times = [
        row["time"]
        for row in [*section["rows"], *section["loss_rows"], *section["diagnostic_events"]]
        if row.get("time") is not None
    ]
    return max(times, default=0.0)


def _timeline_row(row: dict, offset: float, section_index: int, section_label: str, section_started_at: datetime | None = None) -> dict:
    timeline_row = dict(row)
    timeline_row["local_time"] = row["time"]
    timeline_row["time"] = row["time"] + offset
    timeline_row["section_index"] = section_index
    timeline_row["section_label"] = section_label
    timeline_row["physical_time_label"] = _format_physical_time(section_started_at, row["time"])
    return timeline_row


def _timeline_event(event: dict, offset: float, section_index: int, section_label: str, section_started_at: datetime | None = None) -> dict:
    timeline_event = dict(event)
    timeline_event["local_time"] = event["time"]
    if event["time"] is not None:
        timeline_event["time"] = event["time"] + offset
        timeline_event["time_label"] = _format_elapsed_time(timeline_event["time"])
        timeline_event["physical_time_label"] = _format_physical_time(section_started_at, event["time"])
    timeline_event["section_index"] = section_index
    timeline_event["section_label"] = section_label
    return timeline_event


def _parse_physical_time(value: str) -> datetime | None:
    try:
        return datetime.strptime(value.strip(), "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None


def _format_physical_time(started_at: datetime | None, seconds: float | None) -> str:
    if started_at is None or seconds is None:
        return ""
    return datetime.fromtimestamp(started_at.timestamp() + seconds).strftime("%Y-%m-%d %H:%M:%S")


def _parse_calibration_line(line: str, calibration: dict):
    pixel_scale = re.search(r"Pixel scale = ([\d.]+) arc-sec/px", line)
    if pixel_scale:
        calibration["pixel_scale_arcsec_per_px"] = float(pixel_scale.group(1))

    ra = re.search(r"West calibration complete\. Angle = ([\d.-]+) deg, Rate = ([\d.]+) px/sec", line)
    if ra:
        calibration["ra_angle_deg"] = float(ra.group(1))
        calibration["ra_rate_px_sec"] = float(ra.group(2))

    dec = re.search(r"North calibration complete\. Angle = ([\d.-]+) deg, Rate = ([\d.]+) px/sec", line)
    if dec:
        calibration["dec_angle_deg"] = float(dec.group(1))
        calibration["dec_rate_px_sec"] = float(dec.group(2))

    if "ra_angle_deg" in calibration and "dec_angle_deg" in calibration:
        calibration["orthogonality_deg"] = abs(calibration["dec_angle_deg"] - calibration["ra_angle_deg"])


def _mount_row(item: dict) -> dict | None:
    time_value = _float_or_none(item.get("Time"))
    if time_value is None:
        return None

    return {
        "frame": int(_float_or_none(item.get("Frame")) or 0),
        "time": time_value,
        "ra_px": _float_or_none(item.get("RARawDistance")) or 0,
        "dec_px": _float_or_none(item.get("DECRawDistance")) or 0,
        "ra_pulse_ms": _signed_duration(item.get("RADuration"), item.get("RADirection"), "ra"),
        "dec_pulse_ms": _signed_duration(item.get("DECDuration"), item.get("DECDirection"), "dec"),
        "star_mass": _float_or_none(item.get("StarMass")),
        "snr": _float_or_none(item.get("SNR")),
        "error_code": int(_float_or_none(item.get("ErrorCode")) or 0),
    }


def _drop_row(item: dict, values: list[str]) -> dict:
    return {
        "time": _float_or_none(item.get("Time")) or 0,
        "frame": int(_float_or_none(item.get("Frame")) or 0),
        "star_mass": _float_or_none(item.get("StarMass")),
        "snr": _float_or_none(item.get("SNR")),
        "error_code": int(_float_or_none(item.get("ErrorCode")) or 0),
        "reason": _drop_reason(values),
    }


def _drop_reason(values: list[str]) -> str:
    if values:
        reason = values[-1].strip().strip('"')
        if reason and not re.fullmatch(r"-?\d+(?:\.\d+)?", reason):
            return reason
    return "Star lost"


def _signed_duration(value: str | None, direction: str | None, axis: str) -> float:
    duration = _float_or_none(value) or 0
    direction = (direction or "").strip()
    if not duration or not direction:
        return 0
    if axis == "ra":
        return duration if direction == "W" else -duration
    return duration if direction == "N" else -duration


def _sample_chart_rows(rows: list[dict], pixel_scale: float) -> list[dict]:
    if not rows:
        return []

    return [
        {
            "kind": "mount",
            "frame": row["frame"],
            "time": round(row["time"], 3),
            "local_time": round(row.get("local_time", row["time"]), 3),
            "ra_arcsec": round(row["ra_px"] * pixel_scale, 4),
            "dec_arcsec": round(row["dec_px"] * pixel_scale, 4),
            "ra_pulse_ms": row["ra_pulse_ms"],
            "dec_pulse_ms": row["dec_pulse_ms"],
            "snr": row["snr"],
            "star_mass": row["star_mass"],
            "section_index": row["section_index"],
            "section_label": row["section_label"],
            "physical_time_label": row.get("physical_time_label", ""),
        }
        for row in rows
    ]


def _drop_chart_rows(rows: list[dict]) -> list[dict]:
    return [
        {
            "kind": "drop",
            "time": round(row["time"], 3),
            "local_time": round(row.get("local_time", row["time"]), 3),
            "frame": row["frame"],
            "snr": row["snr"],
            "star_mass": row["star_mass"],
            "error_code": row["error_code"],
            "reason": row["reason"],
            "section_index": row["section_index"],
            "section_label": row["section_label"],
        }
        for row in rows
    ]


def _rms(rows: list[dict], pixel_scale: float) -> dict:
    if not rows:
        return {"ra_arcsec": None, "dec_arcsec": None, "total_arcsec": None}

    ra = math.sqrt(sum((row["ra_px"] * pixel_scale) ** 2 for row in rows) / len(rows))
    dec = math.sqrt(sum((row["dec_px"] * pixel_scale) ** 2 for row in rows) / len(rows))
    return {
        "ra_arcsec": round(ra, 3),
        "dec_arcsec": round(dec, 3),
        "total_arcsec": round(math.sqrt(ra**2 + dec**2), 3),
    }


def _star_stats(rows: list[dict]) -> dict:
    snr_values = [row["snr"] for row in rows if row["snr"] is not None]
    mass_values = [row["star_mass"] for row in rows if row["star_mass"] is not None]
    low_snr_values = [value for value in snr_values if value < 10]
    return {
        "snr_avg": round(sum(snr_values) / len(snr_values), 2) if snr_values else None,
        "mass_avg": round(sum(mass_values) / len(mass_values), 1) if mass_values else None,
        "low_snr_percent": round(len(low_snr_values) / len(snr_values) * 100, 2) if snr_values else None,
    }


def _dither_stats(dither_events: list[dict], settling_durations: list[float]) -> dict:
    return {
        "events": len(dither_events),
        "settle_min_sec": round(min(settling_durations), 1) if settling_durations else None,
        "settle_max_sec": round(max(settling_durations), 1) if settling_durations else None,
        "settle_avg_sec": round(sum(settling_durations) / len(settling_durations), 1) if settling_durations else None,
        "settling": [round(value, 1) for value in settling_durations],
        "markers": [
            {
                "time": round(event["time"], 3) if event.get("time") is not None else None,
                "local_time": round(event["local_time"], 3) if event.get("local_time") is not None else None,
                "time_label": event.get("time_label", ""),
                "physical_time_label": event.get("physical_time_label", ""),
                "section_index": event.get("section_index"),
                "section_label": event.get("section_label", ""),
                "settle_sec": event.get("settle_sec"),
            }
            for event in dither_events
            if event.get("time") is not None
        ],
    }


def _cluster_losses(rows: list[dict]) -> list[dict]:
    clusters = []
    current = None
    for row in rows:
        if current is None or row["time"] - current["end_time"] > 120.0:
            if current:
                clusters.append(current)
            current = {
                "start_time": row["time"],
                "end_time": row["time"],
                "frames": 1,
                "reasons": {row["reason"]: 1},
            }
            continue

        current["end_time"] = row["time"]
        current["frames"] += 1
        current["reasons"][row["reason"]] = current["reasons"].get(row["reason"], 0) + 1

    if current:
        clusters.append(current)

    for cluster in clusters:
        cluster["time_label"] = _format_elapsed_time(cluster["start_time"])
        cluster["reason"] = max(cluster["reasons"].items(), key=lambda item: item[1])[0]
        cluster["duration_sec"] = round(cluster["end_time"] - cluster["start_time"], 1)
    return clusters


def _count_by_reason(rows: list[dict]) -> dict:
    counts = {}
    for row in rows:
        counts[row["reason"]] = counts.get(row["reason"], 0) + 1
    return counts


def _diagnostic_event(time_value: float | None, line: str) -> dict:
    return {
        "time": time_value,
        "time_label": _format_elapsed_time(time_value) if time_value is not None else "",
        "message": line.replace("INFO: ", "", 1),
    }


def _format_elapsed_time(seconds: float | None) -> str:
    if seconds is None:
        return ""
    total = int(seconds)
    return f"{total // 3600:02d}:{(total % 3600) // 60:02d}"


def _float_or_none(value: str | None) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _unique_filename(directory: Path, filename: str) -> str:
    safe_name = _safe_filename(filename)
    candidate = safe_name
    stem = Path(safe_name).stem
    suffix = Path(safe_name).suffix
    counter = 1

    while (directory / candidate).exists():
        candidate = f"{stem}_{counter}{suffix}"
        counter += 1

    return candidate


def _safe_filename(filename: str) -> str:
    name = os.path.basename(filename).strip()
    name = re.sub(r"[^A-Za-z0-9._ -]+", "_", name)
    name = name.replace("/", "_").replace("\\", "_")
    return name or "guide-log.txt"


def _is_guide_log_file(path: Path) -> bool:
    return path.exists() and path.is_file() and _is_supported_guide_log_name(path.name)


def _is_supported_guide_log_name(filename: str) -> bool:
    path = Path(filename)
    return bool(path.name) and not path.name.startswith(".") and path.suffix.lower() in GUIDE_LOG_EXTENSIONS


def _guide_log_url(session_id: int, filename: str) -> str:
    safe_filename = os.path.basename(filename)
    return f"/uploads/guide_logs/session_{session_id}/{safe_filename}"
