#ASTROLoger/backend/app/api/v1/plugins.py
from fastapi import APIRouter, Body, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.plugin import Plugin
from app.plugins.loader import discover_plugins, find_plugin_asset, get_plugin_runtime_enabled

router = APIRouter(prefix="/plugins", tags=["plugins"])


def _plugin_record_to_payload(record):
    return {
        "id": record["id"],
        "name": record["name"],
        "folder_name": record["folder_name"],
        "display_name": record["display_name"],
        "description": record["description"],
        "version": record["version"],
        "minimum_astrologer_version": record.get("minimum_astrologer_version"),
        "minimum_frontend_version": record.get("minimum_frontend_version"),
        "enabled": record["enabled"],
        "runtime_enabled": record["runtime_enabled"],
        "restart_required": record["restart_required"],
        "frontend": record["frontend"],
        "settings": record.get("settings"),
    }

@router.get("/")
def list_plugins(db: Session = Depends(get_db)):
    discovered = discover_plugins()

    result = []
    for p in discovered:
        db_plugin = db.query(Plugin).filter(Plugin.name == p["name"]).first()
        if db_plugin:
            p["enabled"] = db_plugin.enabled
            p["version"] = db_plugin.version or p["version"]
        p["runtime_enabled"] = get_plugin_runtime_enabled(p["name"], p["enabled"])
        p["restart_required"] = p["enabled"] != p["runtime_enabled"]
        result.append(_plugin_record_to_payload(p))

    return result


def _plugin_with_settings(plugin_name: str):
    plugin = next((item for item in discover_plugins() if item["name"] == plugin_name), None)
    if plugin is None or not plugin.get("settings"):
        raise HTTPException(status_code=404, detail="Plugin settings not found")
    return plugin


@router.get("/{plugin_name}/settings")
def get_plugin_settings(plugin_name: str, db: Session = Depends(get_db)):
    _plugin_with_settings(plugin_name)
    record = db.query(Plugin).filter(Plugin.name == plugin_name).first()
    return {"settings": record.settings if record and isinstance(record.settings, dict) else {}}


@router.patch("/{plugin_name}/settings")
def update_plugin_settings(plugin_name: str, payload: dict = Body(...), db: Session = Depends(get_db)):
    plugin = _plugin_with_settings(plugin_name)
    record = db.query(Plugin).filter(Plugin.name == plugin_name).first()
    if record is None:
        record = Plugin(name=plugin_name, enabled=True, version=plugin["version"] or "")
        db.add(record)
    current_settings = record.settings if isinstance(record.settings, dict) else {}
    record.settings = {**current_settings, **payload}
    db.commit()
    return {"settings": record.settings}


@router.delete("/{plugin_name}/settings")
def reset_plugin_settings(plugin_name: str, db: Session = Depends(get_db)):
    _plugin_with_settings(plugin_name)
    record = db.query(Plugin).filter(Plugin.name == plugin_name).first()
    if record is not None:
        record.settings = {}
        db.commit()
    return {"settings": {}}


@router.patch("/{plugin_name}/enabled")
def set_plugin_enabled(plugin_name: str, payload: dict = Body(...), db: Session = Depends(get_db)):
    enabled = payload.get("enabled")
    if not isinstance(enabled, bool):
        raise HTTPException(status_code=422, detail="Plugin enabled must be a boolean")

    discovered = discover_plugins()
    plugin = next((item for item in discovered if item["name"] == plugin_name), None)
    if plugin is None:
        raise HTTPException(status_code=404, detail="Plugin not found")

    db_plugin = db.query(Plugin).filter(Plugin.name == plugin_name).first()
    if db_plugin is None:
        db_plugin = Plugin(name=plugin_name, enabled=enabled, version=plugin["version"] or "")
        db.add(db_plugin)
    else:
        db_plugin.enabled = enabled
        db_plugin.version = plugin["version"] or db_plugin.version

    db.commit()
    runtime_enabled = get_plugin_runtime_enabled(plugin_name, plugin["enabled"])
    return {
        "name": plugin_name,
        "enabled": enabled,
        "runtime_enabled": runtime_enabled,
        "restart_required": enabled != runtime_enabled,
    }


@router.post("/diagnostics", include_in_schema=False)
def plugin_diagnostic(payload: dict = Body(...)):
    message = " ".join(str(payload.get("message", "")).split())
    if not message:
        raise HTTPException(status_code=422, detail="Plugin diagnostic message is required")

    print(f"[PLUGINS][ERROR] {message[:1000]}")
    return {"logged": True}


@router.get("/assets/{plugin_name}/{asset_path:path}", include_in_schema=False)
def plugin_asset(plugin_name: str, asset_path: str):
    asset = find_plugin_asset(plugin_name, asset_path)
    if asset is None:
        raise HTTPException(status_code=404, detail="Plugin asset not found")
    return FileResponse(asset)
