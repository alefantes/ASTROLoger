import json
import os
from pathlib import Path

from PyInstaller.utils.hooks import collect_all, collect_submodules


ROOT_DIR = Path(SPECPATH).resolve().parents[1]
FRONTEND_DIST = ROOT_DIR / "frontend" / "dist"
DEPENDENCIES_FILE = Path(os.environ["ASTROLOGER_DEPENDENCIES_MANIFEST"])
LICENSES_DIR = Path(os.environ["ASTROLOGER_LICENSES_DIR"])
APP_VERSION = os.environ.get("ASTROLOGER_BUILD_VERSION", "0.0.0")
ICON_FILE = ROOT_DIR / "packaging" / "icons" / "astrologer.icns"
PLUGINS_DIR = ROOT_DIR / "plugins"
PLUGIN_SELECTION_FILE = PLUGINS_DIR / "plugins.json"


def selected_plugin_names():
    try:
        selection_text = PLUGIN_SELECTION_FILE.read_text(encoding="utf-8")
    except FileNotFoundError:
        return []
    if not selection_text.strip():
        return []

    try:
        selection = json.loads(selection_text)
    except json.JSONDecodeError as error:
        raise RuntimeError(f"Invalid plugin selection file {PLUGIN_SELECTION_FILE}: {error}") from error
    if not isinstance(selection, list):
        raise RuntimeError(f"Plugin selection in {PLUGIN_SELECTION_FILE} must be a JSON array")

    names = []
    for name in selection:
        if (
            not isinstance(name, str)
            or not name.strip()
            or name in {".", ".."}
            or "/" in name
            or "\\" in name
            or "\n" in name
            or "\r" in name
        ):
            raise RuntimeError(f"Invalid plugin folder name in {PLUGIN_SELECTION_FILE}: {name!r}")
        if name not in names:
            names.append(name)
    return names


def collect_plugin_files():
    plugin_files = []

    for plugin_name in selected_plugin_names():
        plugin_dir = PLUGINS_DIR / plugin_name
        if not plugin_dir.is_dir():
            raise RuntimeError(f"Selected plugin directory does not exist: {plugin_dir}")
        for required_file in (
            Path("manifest.json"),
            Path("backend") / "plugin.py",
            Path("frontend") / "PluginComponent.vue",
        ):
            if not (plugin_dir / required_file).is_file():
                raise RuntimeError(
                    f"Plugin '{plugin_dir.name}' is missing required file: {required_file}"
                )

        for source in sorted(plugin_dir.rglob("*")):
            if not source.is_file():
                continue
            relative_path = source.relative_to(PLUGINS_DIR)
            if (
                "__pycache__" in relative_path.parts
                or source.suffix == ".pyc"
                or source.name == ".DS_Store"
                or source.name.startswith("._")
            ):
                continue
            destination = Path("plugins") / relative_path.parent
            plugin_files.append((str(source), str(destination)))
    return plugin_files

datas = [
    (str(FRONTEND_DIST), "frontend_dist"),
    (str(ROOT_DIR / "frontend" / "src" / "locales" / "en.json"), "locales"),
    (str(ROOT_DIR / "backend" / "migrations"), "migrations"),
    (str(ROOT_DIR / "backend" / "alembic.ini"), "."),
    (str(DEPENDENCIES_FILE), "."),
    (str(LICENSES_DIR), "Licenses"),
    (str(ROOT_DIR / "scripts" / "mac" / "update_macos.sh"), "updaters"),
    *collect_plugin_files(),
]
binaries = []
hiddenimports = collect_submodules("uvicorn")

for package_name in ("alembic", "certifi", "global_land_mask", "rasterio"):
    package_datas, package_binaries, package_hiddenimports = collect_all(package_name)
    datas += package_datas
    binaries += package_binaries
    hiddenimports += package_hiddenimports

a = Analysis(
    [str(ROOT_DIR / "packaging" / "entrypoint.py")],
    pathex=[str(ROOT_DIR / "backend"), str(ROOT_DIR)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="ASTROLoger",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

collection = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="ASTROLoger",
)

app = BUNDLE(
    collection,
    name="ASTROLoger.app",
    icon=str(ICON_FILE),
    bundle_identifier="com.alefantes.astrologer",
    version=APP_VERSION,
    info_plist={
        "CFBundleDisplayName": "ASTROLoger",
        "CFBundleName": "ASTROLoger",
        "CFBundleShortVersionString": APP_VERSION,
        "NSHighResolutionCapable": True,
    },
)
