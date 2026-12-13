#ASTROLoger/backend/app/plugins/loader.py
from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, Iterable
from urllib.parse import quote

from fastapi import FastAPI
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.plugin import Plugin as PluginModel
from app.plugins.base import BasePlugin

PROJECT_ROOT = Path(__file__).resolve().parents[3]
#CORE_PLUGINS_DIR = PROJECT_ROOT / "plugins" / "core"
#USER_PLUGINS_DIR = PROJECT_ROOT / "plugins" / "public"
#ROOT_PLUGINS_DIR = PROJECT_ROOT / "plugins"
PLUGINS_DIR = Path(os.environ.get("ASTROLOGER_PLUGINS_DIR", PROJECT_ROOT / "plugins"))
_runtime_plugin_states: dict[str, bool] = {}


def get_plugin_runtime_enabled(plugin_name: str, fallback: bool = False) -> bool:
    return _runtime_plugin_states.get(plugin_name, fallback)


def _plugin_roots() -> list[Path]:
    roots = [PLUGINS_DIR]
    external_dir = os.environ.get("ASTROLOGER_EXTERNAL_PLUGINS_DIR")
    if external_dir:
        external_root = Path(external_dir).expanduser()
        if external_root not in roots:
            roots.append(external_root)
    return roots

def _iter_plugin_dirs() -> Iterable[tuple[str, Path]]:
    """Yield plugins in registry order, bundled before ready-to-use external packages."""
    seen_names: set[str] = set()
    for plugins_dir in _plugin_roots():
        if not plugins_dir.exists():
            print(f"[PLUGINS] Directory does not exist: {plugins_dir}")
            continue

        print(f"[PLUGINS] Scanning: {plugins_dir}")
        plugin_paths = {
            path.name: path
            for path in plugins_dir.iterdir()
            if path.is_dir()
            and path.name not in {"__pycache__", ".git", ".idea", ".vscode"}
            and (path / "manifest.json").is_file()
        }
        try:
            registry = json.loads((plugins_dir / "plugins.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            registry = []
        registered_folders = list(dict.fromkeys(
            name for name in registry if isinstance(name, str) and name in plugin_paths
        )) if isinstance(registry, list) else []
        ordered_folders = registered_folders + sorted(set(plugin_paths) - set(registered_folders))

        for folder_name in ordered_folders:
            plugin_path = plugin_paths[folder_name]
            try:
                manifest = _load_manifest(plugin_path)
            except Exception as exc:
                print(f"[PLUGINS] Invalid manifest in {plugin_path.name}: {exc}")
                continue

            plugin_name = str(manifest["name"])
            if plugin_name in seen_names:
                print(f"[PLUGINS] Duplicate plugin {plugin_name} at {plugin_path}; keeping earlier package")
                continue
            seen_names.add(plugin_name)
            yield plugin_path.name, plugin_path


def _resolve_frontend_asset(plugin_path: Path, relative_path: str) -> Path | None:
    requested = Path(relative_path)
    if requested.is_absolute() or ".." in requested.parts:
        return None
    if requested.parts and requested.parts[0] == "frontend":
        requested = Path(*requested.parts[1:])
    if not requested.parts:
        return None

    frontend_root = (plugin_path / "frontend").resolve()
    candidate = (frontend_root / requested).resolve()
    if frontend_root not in candidate.parents or not candidate.is_file():
        return None
    return candidate


def find_plugin_asset(plugin_name: str, relative_path: str) -> Path | None:
    for _, plugin_path in _iter_plugin_dirs():
        try:
            manifest = _load_manifest(plugin_path)
        except Exception:
            continue
        if manifest.get("name") == plugin_name:
            return _resolve_frontend_asset(plugin_path, relative_path)
    return None


def _load_manifest(plugin_path: Path) -> Dict[str, Any]:
    manifest_file = plugin_path / "manifest.json"
    with open(manifest_file, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    if "name" not in manifest or "version" not in manifest:
        raise ValueError("Manifest missing required fields: name/version")

    return manifest


def _normalize_frontend_zone_list(frontend_cfg: Dict[str, Any], manifest: Dict[str, Any]) -> list[Dict[str, Any]]:
    zones_raw = frontend_cfg.get("zones", [])
    if not zones_raw:
        zones_raw = [
            {
                "zone": "settings",
                "order": 100,
                "title": manifest.get("display_name") or manifest.get("name"),
                "id": "default",
            }
        ]
    elif isinstance(zones_raw, dict):
        zones_raw = [zones_raw]
    elif not isinstance(zones_raw, list):
        zones_raw = [str(zones_raw)]

    normalized = []
    for item in zones_raw:
        if isinstance(item, str):
            normalized.append(
                {
                    "zone": item,
                    "order": 100,
                    "id": f"zone-{len(normalized)}",
                    "title": manifest.get("display_name") or manifest.get("name"),
                }
            )
            continue
        if not isinstance(item, dict) or "zone" not in item:
            continue

        zone_name = str(item["zone"]).strip().lower()
        normalized.append(
            {
                "zone": zone_name,
                "order": item.get("order", 100),
                "id": item.get("id") or f"zone-{len(normalized)}",
                "title": item.get("title") or manifest.get("display_name") or manifest.get("name"),
                "description": item.get("description"),
                "anchor": item.get("anchor"),
            }
        )

    return normalized


def _normalize_frontend_mounts(frontend_cfg: Dict[str, Any], manifest: Dict[str, Any]) -> list[Dict[str, Any]]:
    mounts_raw = frontend_cfg.get("mounts")

    if mounts_raw is None:
        return []

    if isinstance(mounts_raw, dict):
        mounts_raw = [mounts_raw]

    if not isinstance(mounts_raw, list):
        return []

    normalized = []

    for index, item in enumerate(mounts_raw):
        if not isinstance(item, dict) or "zone" not in item:
            continue

        zone_name = str(item["zone"]).strip().lower()

        normalized.append({
            **item,
            "zone": zone_name,
            "order": item.get("order", 100),
            "id": item.get("id") or f"mount-{index}",
            "title": item.get("title") or manifest.get("display_name") or manifest.get("name"),
        })

    return normalized


def _normalize_frontend_config(manifest: Dict[str, Any]) -> Dict[str, Any]:
    frontend_cfg = manifest.get("frontend", {}) or {}
    bundle = frontend_cfg.get("js") or frontend_cfg.get("script") or frontend_cfg.get("bundle")
    component_file = frontend_cfg.get("component")
    styles = frontend_cfg.get("css", frontend_cfg.get("styles", frontend_cfg.get("style", [])))

    if not isinstance(component_file, str) or not component_file:
        component_file = None if bundle else "PluginComponent.vue"

    return {
        "component": component_file,
        "zones": _normalize_frontend_zone_list(frontend_cfg, manifest),
        "mounts": _normalize_frontend_mounts(frontend_cfg, manifest),
        "bundle": bundle,
        "component_tag": frontend_cfg.get("component_tag"),
        "component_global": frontend_cfg.get("component_global"),
        "styles": styles,
    }


def _normalize_plugin_settings(manifest: Dict[str, Any], plugin_path: Path) -> Dict[str, Any] | None:
    settings = manifest.get("settings")
    if not isinstance(settings, dict):
        return None

    if settings.get("use_frontend_component") is True:
        return {"use_frontend_component": True}

    component = settings.get("component")
    if isinstance(component, str) and _resolve_frontend_asset(plugin_path, component):
        return {"component": component}

    bundle = settings.get("bundle")
    component_global = settings.get("component_global")
    if not isinstance(bundle, str) or not isinstance(component_global, str):
        return None
    if not _resolve_frontend_asset(plugin_path, bundle):
        return None

    module_name = manifest.get("name")
    version = manifest.get("version") or ""
    normalized = {
        "bundle": bundle,
        "component_global": component_global,
        "component_url": (
            f"/api/v1/plugins/assets/{quote(str(module_name), safe='')}/"
            f"{quote(bundle.removeprefix('frontend/'), safe='/')}"
            f"?v={quote(str(version), safe='')}"
        ),
    }
    styles = settings.get("styles", [])
    if isinstance(styles, str):
        styles = [styles]
    if isinstance(styles, list):
        normalized["style_urls"] = [
            f"/api/v1/plugins/assets/{quote(str(module_name), safe='')}/"
            f"{quote(style.removeprefix('frontend/'), safe='/')}"
            f"?v={quote(str(version), safe='')}"
            for style in styles
            if isinstance(style, str) and _resolve_frontend_asset(plugin_path, style)
        ]
    return normalized


def _load_plugins_from_db() -> dict[str, PluginModel]:
    db: Session = SessionLocal()
    try:
        # The primary key is the time a plugin was first registered. Use it as
        # the persistent FIFO order for mounts whose manifest has no explicit order.
        rows = db.query(PluginModel).order_by(PluginModel.id.asc()).all()
        return {row.name: row for row in rows}
    finally:
        db.close()


def discover_plugins() -> list[dict[str, Any]]:
    plugins = []
    db_state = _load_plugins_from_db()
    discovery_order: dict[str, int] = {}

    for folder_name, plugin_path in _iter_plugin_dirs():
        try:
            manifest = _load_manifest(plugin_path)
        except Exception as e:
            print(f"[PLUGINS] Failed to load manifest for {folder_name}: {e}")
            continue

        module_name = manifest["name"]
        discovery_order[module_name] = len(discovery_order)
        db_plugin = db_state.get(module_name)
        enabled = db_plugin.enabled if db_plugin else True
        version = manifest.get("version")

        frontend_config = _normalize_frontend_config(manifest)
        bundle_value = frontend_config.get("bundle")
        if (
            isinstance(bundle_value, str)
            and _resolve_frontend_asset(plugin_path, bundle_value)
        ):
            frontend_config["component_url"] = (
                f"/api/v1/plugins/assets/{quote(module_name, safe='')}/"
                f"{quote(bundle_value.removeprefix('frontend/'), safe='/')}"
                f"?v={quote(str(version or ''), safe='')}"
            )

        styles = frontend_config.get("styles")
        if isinstance(styles, str):
            styles = [styles]
        if isinstance(styles, list):
            frontend_config["style_urls"] = [
                f"/api/v1/plugins/assets/{quote(module_name, safe='')}/"
                f"{quote(style.removeprefix('frontend/'), safe='/')}"
                f"?v={quote(str(version or ''), safe='')}"
                for style in styles
                if isinstance(style, str) and _resolve_frontend_asset(plugin_path, style)
            ]

        plugins.append(
            {
                "id": manifest.get("id") or module_name,
                "name": module_name,
                "display_name": manifest.get("display_name") or module_name,
                "description": manifest.get("description"),
                "version": version,
                "minimum_astrologer_version": (
                    manifest.get("minimum_astrologer_version")
                    or manifest.get("minimal_astrologer_version")
                ),
                "minimum_frontend_version": (
                    manifest.get("minimum_frontend_version")
                    or manifest.get("minimal_frontend_version")
                    or manifest.get("minimum_frontend_vesrion")
                    or manifest.get("minimal_frontend_vesrion")
                ),
                "enabled": bool(enabled),
                "folder_name": folder_name,
                "frontend": frontend_config,
                "settings": _normalize_plugin_settings(manifest, plugin_path),
            }
        )

    registered_order = {name: index for index, name in enumerate(db_state)}
    plugins.sort(key=lambda item: (
        0 if item["name"] in registered_order else 1,
        registered_order.get(item["name"], discovery_order[item["name"]]),
    ))
    return plugins


def _load_plugin_backend(app: FastAPI, plugin_path: Path, plugin_name: str, manifest: Dict[str, Any]):
    db = SessionLocal()
    try:
        db_plugin = db.query(PluginModel).filter(PluginModel.name == plugin_name).first()
        if not db_plugin:
            db_plugin = PluginModel(name=plugin_name, enabled=True, version=manifest["version"])
            db.add(db_plugin)
            db.commit()
            db.refresh(db_plugin)
            print(f"[PLUGINS] Added plugin to DB: {plugin_name}")

        _runtime_plugin_states[plugin_name] = bool(db_plugin.enabled)

        if not db_plugin.enabled:
            print(f"Plugin {plugin_name} disabled, skipping")
            return

        if db_plugin.version != manifest["version"]:
            db_plugin.version = manifest["version"]
            db.commit()

        backend_dir = plugin_path / "backend"
        if not backend_dir.exists():
            print(f"[PLUGINS] No backend directory for {plugin_name}")
            return

        plugin_py = backend_dir / "plugin.py"
        if not plugin_py.exists():
            print(f"[PLUGINS] No plugin.py in {plugin_name}/backend/")
            return

        if str(backend_dir.parent) not in sys.path:
            sys.path.insert(0, str(backend_dir.parent))

        spec = importlib.util.spec_from_file_location(f"plugin_{plugin_name}", plugin_py)
        if spec is None or spec.loader is None:
            print(f"Plugin {plugin_name}: cannot build import spec")
            return

        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        if not hasattr(module, "Plugin"):
            print(f"Plugin {plugin_name}: no Plugin class")
            return

        plugin_instance: BasePlugin = module.Plugin(plugin_name, manifest)
        app.include_router(plugin_instance.get_routes(), prefix="/api/v1")
        plugin_instance.on_load()
        print(f"Loaded plugin: {plugin_name} v{manifest['version']}")
    finally:
        db.close()


def load_plugins(app: FastAPI):
    _runtime_plugin_states.clear()
    print(f"[PLUGINS] Project root: {PROJECT_ROOT}")
    #print(f"[PLUGINS] Core plugins dir: {CORE_PLUGINS_DIR}")
    #print(f"[PLUGINS] User plugins dir: {USER_PLUGINS_DIR}")
    print(f"[PLUGINS] Project root: {PROJECT_ROOT}")
    print(f"[PLUGINS] Plugin directories: {_plugin_roots()}")

    for plugin_path in [p for _, p in _iter_plugin_dirs()]:
        manifest_file = plugin_path / "manifest.json"
        if not manifest_file.exists():
            print(f"[PLUGINS] No manifest.json in {plugin_path.name}, skipping")
            continue

        try:
            manifest = _load_manifest(plugin_path)
        except Exception as e:
            print(f"[PLUGINS] Invalid manifest in {plugin_path.name}: {e}")
            continue

        plugin_name = manifest["name"]
        print(f"[PLUGINS] Found plugin: {plugin_name} v{manifest['version']} at {plugin_path}")
        _load_plugin_backend(app, plugin_path, plugin_name, manifest)
