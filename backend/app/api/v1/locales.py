import json
import os
import re
from pathlib import Path

from fastapi import APIRouter


router = APIRouter(prefix="/locales", tags=["locales"])
LOCALE_CODE_PATTERN = re.compile(r"^[A-Za-z0-9_-]+$")


def locales_directory() -> Path:
    configured_dir = os.environ.get("ASTROLOGER_LOCALES_DIR")
    if configured_dir:
        return Path(configured_dir).expanduser()
    data_dir = os.environ.get("ASTROLOGER_DATA_DIR")
    if data_dir:
        return Path(data_dir).expanduser() / "locales"
    return Path.home() / "Library" / "Application Support" / "ASTROLoger" / "locales"


@router.get("")
def get_locales() -> dict[str, dict]:
    result = {}
    for locale_file in sorted(locales_directory().glob("*.json")):
        locale = locale_file.stem
        if not LOCALE_CODE_PATTERN.fullmatch(locale):
            continue
        try:
            with locale_file.open("r", encoding="utf-8") as file:
                messages = json.load(file)
        except (OSError, json.JSONDecodeError):
            continue
        if isinstance(messages, dict):
            result[locale] = messages
    return result
