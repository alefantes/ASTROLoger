import hashlib
import json
import os
import platform
import re
import shutil
import ssl
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

from fastapi import HTTPException

from app.version import BACKEND_VERSION


DEFAULT_UPDATE_RELEASES_URL = (
    "https://api.github.com/repos/alefantes/ASTROLoger_Releases/releases"
)

_macos_update_lock = threading.Lock()
_macos_update_progress = {
    "active": False,
    "phase": "idle",
    "downloaded_bytes": 0,
    "total_bytes": None,
    "error": None,
}
_windows_update_lock = threading.Lock()
_windows_update_progress = {
    "active": False,
    "phase": "idle",
    "downloaded_bytes": 0,
    "total_bytes": None,
    "error": None,
}


def data_root() -> Path:
    configured = os.environ.get("ASTROLOGER_DATA_DIR")
    if configured:
        return Path(configured).expanduser()
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "ASTROLoger"
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA")
        if appdata:
            return Path(appdata) / "ASTROLoger"
    return Path.home() / ".astrologer"


def build_number(version: str) -> int:
    match = re.match(r"^(\d+)\.(\d+)\.(\d+)(?:[-_ ]?(.*))?$", version or "")
    if not match:
        return 0

    major, minor, patch, suffix = match.groups()
    build = int(major) * 1_000_000 + int(minor) * 1_000 + int(patch)
    suffix_text = suffix or ""
    beta_match = re.search(r"beta[_-]?(\d+)", suffix_text, re.IGNORECASE)
    if beta_match:
        return build * 100 + int(beta_match.group(1))
    return build * 100 + 99


def resource_root() -> Path:
    bundled_root = getattr(sys, "_MEIPASS", None)
    if bundled_root:
        return Path(bundled_root)
    return Path(__file__).resolve().parents[3]


def app_bundle_path() -> Path | None:
    if sys.platform != "darwin":
        return None
    executable = Path(sys.executable).resolve()
    for parent in executable.parents:
        if parent.suffix == ".app":
            return parent
    return None


def windows_app_path() -> Path | None:
    if sys.platform != "win32":
        return None
    executable = Path(sys.executable).resolve()
    if executable.name.lower() != "astrologer.exe":
        return None
    return executable.parent


def update_releases_url() -> str:
    return os.environ.get("ASTROLOGER_UPDATE_RELEASES_URL", DEFAULT_UPDATE_RELEASES_URL)


def ssl_context() -> ssl.SSLContext:
    try:
        import certifi

        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def read_remote_json(url: str) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": "ASTROLoger-Updater"})
    with urllib.request.urlopen(request, timeout=12, context=ssl_context()) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        return json.loads(response.read().decode(charset))


def read_update_manifest() -> dict:
    direct_manifest_url = os.environ.get("ASTROLOGER_UPDATE_MANIFEST_URL")
    if direct_manifest_url:
        return read_remote_json(direct_manifest_url)

    request = urllib.request.Request(
        update_releases_url(),
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "ASTROLoger-Updater",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    with urllib.request.urlopen(request, timeout=12, context=ssl_context()) as response:
        releases = json.loads(response.read().decode("utf-8"))

    if not isinstance(releases, list):
        raise RuntimeError("GitHub releases response is not a list.")

    for release in releases:
        if release.get("draft"):
            continue
        for asset in release.get("assets") or []:
            if asset.get("name") == update_manifest_name():
                download_url = asset.get("browser_download_url")
                if not download_url:
                    continue
                manifest = read_remote_json(download_url)
                manifest["_release_asset_sizes"] = {
                    str(release_asset.get("name") or ""): int(release_asset.get("size") or 0)
                    for release_asset in release.get("assets") or []
                }
                return manifest

    raise RuntimeError(f"No published release contains {update_manifest_name()}.")


def update_manifest_name() -> str:
    if sys.platform == "win32":
        return "update_windows.json"
    return "update_mac.json"


def macos_asset_key() -> str:
    arch = platform.machine().lower()
    if arch in {"arm64", "aarch64"}:
        return "macos_arm64"
    if arch in {"x86_64", "amd64"}:
        return "macos_x64"
    return f"macos_{arch}"


def windows_asset_key() -> str:
    arch = platform.machine().lower()
    if arch in {"amd64", "x86_64"}:
        return "windows_x64"
    if arch in {"arm64", "aarch64"}:
        return "windows_arm64"
    return f"windows_{arch}"


def select_asset(manifest: dict) -> dict | None:
    if sys.platform == "darwin":
        asset = manifest.get(macos_asset_key())
        if isinstance(asset, dict):
            return asset
        return None
    if sys.platform == "win32":
        asset = manifest.get(windows_asset_key())
        if isinstance(asset, dict):
            return asset
        return None
    return None


def check_for_update() -> dict:
    if sys.platform not in {"darwin", "win32"}:
        return {
            "supported": False,
            "current_version": BACKEND_VERSION,
            "update_available": False,
            "message": "Updates are currently enabled only for macOS and Windows.",
        }

    try:
        manifest = read_update_manifest()
    except Exception as exc:
        return {
            "supported": True,
            **({"platform": "windows"} if sys.platform == "win32" else {}),
            "current_version": BACKEND_VERSION,
            "update_available": False,
            "error": f"Failed to check for updates: {exc}",
        }

    latest_version = str(manifest.get("version") or "")
    latest_build = int(manifest.get("build") or build_number(latest_version))
    current_build = build_number(BACKEND_VERSION)
    asset = select_asset(manifest)
    if isinstance(asset, dict):
        asset = dict(asset)
        asset_size = (manifest.get("_release_asset_sizes") or {}).get(Path(str(asset.get("url") or "")).name)
        if asset_size:
            asset["size_bytes"] = asset_size
        elif asset.get("size_bytes"):
            asset["size_bytes"] = int(asset["size_bytes"])
    update_available = bool(latest_version and latest_build > current_build and asset)

    return {
        "supported": True,
        **({"platform": "windows"} if sys.platform == "win32" else {}),
        "current_version": BACKEND_VERSION,
        "current_build": current_build,
        "latest_version": latest_version,
        "latest_build": latest_build,
        "release_url": manifest.get("release_url"),
        "asset": asset if update_available else None,
        "update_available": update_available,
        "message": "Update available" if update_available else "Up to date",
    }


def download_file(url: str, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": "ASTROLoger-Updater"})
    with urllib.request.urlopen(request, timeout=60, context=ssl_context()) as response:
        with target.open("wb") as output:
            shutil.copyfileobj(response, output)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def install_macos_update() -> dict:
    if sys.platform == "darwin":
        return start_macos_update()
    if sys.platform == "win32":
        return start_windows_update()
    return install_update()


def get_update_progress() -> dict:
    if sys.platform == "win32":
        return get_windows_update_progress()
    return get_macos_update_progress()


def get_windows_update_progress() -> dict:
    with _windows_update_lock:
        return dict(_windows_update_progress)


def set_windows_update_progress(**values) -> None:
    with _windows_update_lock:
        _windows_update_progress.update(values)


def start_windows_update() -> dict:
    with _windows_update_lock:
        if _windows_update_progress["active"]:
            return {"started": True, "platform": "windows"}
        _windows_update_progress.update({
            "active": True,
            "phase": "preparing",
            "downloaded_bytes": 0,
            "total_bytes": None,
            "error": None,
        })

    print("[UPDATE] Checking for a Windows update...", flush=True)
    threading.Thread(target=install_windows_update_in_background, daemon=True).start()
    return {"started": True, "platform": "windows"}


def install_windows_update_in_background() -> None:
    try:
        status = check_for_update()
        if not status.get("update_available"):
            raise RuntimeError(status.get("error") or "No update is available.")

        asset = status["asset"]
        url = asset.get("url")
        expected_sha256 = str(asset.get("sha256") or "").lower()
        if not url or not expected_sha256:
            raise RuntimeError("Update manifest is missing url or sha256.")

        install_windows_update_from_status(status, url, expected_sha256)
    except Exception as exc:
        print(f"[UPDATE] Windows update failed: {exc}", flush=True)
        set_windows_update_progress(active=False, phase="error", error=str(exc))


def get_macos_update_progress() -> dict:
    with _macos_update_lock:
        return dict(_macos_update_progress)


def set_macos_update_progress(**values) -> None:
    with _macos_update_lock:
        _macos_update_progress.update(values)


def start_macos_update() -> dict:
    with _macos_update_lock:
        if _macos_update_progress["active"]:
            return {"started": True, "message": "Update is already in progress."}
        _macos_update_progress.update({
            "active": True,
            "phase": "preparing",
            "downloaded_bytes": 0,
            "total_bytes": None,
            "error": None,
        })

    threading.Thread(target=install_macos_update_in_background, daemon=True).start()
    return {"started": True, "message": "Update download started."}


def install_macos_update_in_background() -> None:
    try:
        status = check_for_update()
        if not status.get("update_available"):
            raise RuntimeError(status.get("error") or "No update is available.")

        asset = status["asset"]
        url = asset.get("url")
        expected_sha256 = str(asset.get("sha256") or "").lower()
        if not url or not expected_sha256:
            raise RuntimeError("Update manifest is missing url or sha256.")

        bundle = app_bundle_path()
        if bundle is None:
            raise RuntimeError("macOS app bundle was not found. Updates work only from ASTROLoger.app.")

        updater = resource_root() / "updaters" / "update_macos.sh"
        if not updater.is_file():
            raise RuntimeError("macOS updater script is missing.")

        updates_dir = data_root() / "updates"
        zip_path = updates_dir / Path(url).name
        download_file_with_progress(url, zip_path, asset.get("size_bytes"))

        set_macos_update_progress(phase="verifying")
        actual_sha256 = sha256_file(zip_path)
        if actual_sha256.lower() != expected_sha256:
            zip_path.unlink(missing_ok=True)
            raise RuntimeError("Downloaded update checksum does not match.")

        set_macos_update_progress(phase="installing")
        log_path = updates_dir / "update_macos.log"
        command = [
            "/bin/bash", str(updater), "--zip", str(zip_path), "--app", str(bundle),
            "--pid", str(os.getpid()), "--log", str(log_path),
        ]
        subprocess.Popen(command, start_new_session=True)

        set_macos_update_progress(phase="restarting")

        def exit_soon() -> None:
            time.sleep(1.0)
            os._exit(0)

        threading.Thread(target=exit_soon, daemon=True).start()
    except Exception as exc:
        set_macos_update_progress(active=False, phase="error", error=str(exc))


def download_file_with_progress(url: str, target: Path, expected_size: int | None = None) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": "ASTROLoger-Updater"})
    with urllib.request.urlopen(request, timeout=60, context=ssl_context()) as response:
        total_bytes = int(response.headers.get("Content-Length") or expected_size or 0) or None
        set_macos_update_progress(phase="downloading", downloaded_bytes=0, total_bytes=total_bytes)
        downloaded_bytes = 0
        with target.open("wb") as output:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                output.write(chunk)
                downloaded_bytes += len(chunk)
                set_macos_update_progress(downloaded_bytes=downloaded_bytes)


def download_windows_file_with_progress(
    url: str, target: Path, expected_size: int | None = None
) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": "ASTROLoger-Updater"})
    with urllib.request.urlopen(request, timeout=60, context=ssl_context()) as response:
        total_bytes = int(response.headers.get("Content-Length") or expected_size or 0) or None
        set_windows_update_progress(
            phase="downloading", downloaded_bytes=0, total_bytes=total_bytes
        )
        if total_bytes:
            print("[UPDATE] Downloading Windows update: 0%", flush=True)
        else:
            print("[UPDATE] Downloading Windows update...", flush=True)
        downloaded_bytes = 0
        last_logged_percent = 0
        last_logged_megabytes = 0
        with target.open("wb") as output:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                output.write(chunk)
                downloaded_bytes += len(chunk)
                set_windows_update_progress(downloaded_bytes=downloaded_bytes)
                if total_bytes:
                    percent = min(100, downloaded_bytes * 100 // total_bytes)
                    if percent >= last_logged_percent + 5 or (
                        percent == 100 and last_logged_percent != 100
                    ):
                        print(f"[UPDATE] Downloading Windows update: {percent}%", flush=True)
                        last_logged_percent = percent
                else:
                    megabytes = downloaded_bytes // (1024 * 1024)
                    if megabytes >= last_logged_megabytes + 10:
                        print(f"[UPDATE] Downloaded {megabytes} MB...", flush=True)
                        last_logged_megabytes = megabytes


def install_update() -> dict:
    status = check_for_update()
    if not status.get("supported"):
        raise HTTPException(status_code=400, detail=status.get("message"))
    if not status.get("update_available"):
        if status.get("error"):
            raise HTTPException(status_code=502, detail=status["error"])
        raise HTTPException(status_code=409, detail="No update is available.")

    asset = status["asset"]
    url = asset.get("url")
    expected_sha256 = str(asset.get("sha256") or "").lower()
    if not url or not expected_sha256:
        raise HTTPException(status_code=502, detail="Update manifest is missing url or sha256.")

    if sys.platform == "win32":
        return install_windows_update_from_status(status, url, expected_sha256)
    if sys.platform != "darwin":
        raise HTTPException(status_code=400, detail="Updates are not supported on this platform.")

    bundle = app_bundle_path()
    if bundle is None:
        raise HTTPException(
            status_code=400,
            detail="macOS app bundle was not found. Updates work only from ASTROLoger.app.",
        )

    updater = resource_root() / "updaters" / "update_macos.sh"
    if not updater.is_file():
        raise HTTPException(status_code=500, detail="macOS updater script is missing.")

    updates_dir = data_root() / "updates"
    zip_path = updates_dir / Path(url).name
    download_file(url, zip_path)

    actual_sha256 = sha256_file(zip_path)
    if actual_sha256.lower() != expected_sha256:
        zip_path.unlink(missing_ok=True)
        raise HTTPException(status_code=502, detail="Downloaded update checksum does not match.")

    log_path = updates_dir / "update_macos.log"
    command = [
        "/bin/bash",
        str(updater),
        "--zip",
        str(zip_path),
        "--app",
        str(bundle),
        "--pid",
        str(os.getpid()),
        "--log",
        str(log_path),
    ]
    subprocess.Popen(command, start_new_session=True)

    def exit_soon() -> None:
        time.sleep(1.0)
        os._exit(0)

    threading.Thread(target=exit_soon, daemon=True).start()

    return {
        "started": True,
        "version": status.get("latest_version"),
        "log_path": str(log_path),
        "message": "Updater started. ASTROLoger will close and install the update.",
    }


def install_windows_update_from_status(
    status: dict,
    url: str,
    expected_sha256: str,
) -> dict:
    app_path = windows_app_path()
    if app_path is None:
        raise HTTPException(
            status_code=400,
            detail="Windows app folder was not found. Updates work only from ASTROLoger.exe.",
        )

    updater = resource_root() / "updaters" / "update_windows.bat"
    if not updater.is_file():
        raise HTTPException(status_code=500, detail="Windows updater script is missing.")

    updates_dir = data_root() / "updates"
    zip_path = updates_dir / Path(url).name
    download_windows_file_with_progress(
        url, zip_path, (status.get("asset") or {}).get("size_bytes")
    )

    set_windows_update_progress(phase="verifying")
    print("[UPDATE] Checking the downloaded Windows archive...", flush=True)
    actual_sha256 = sha256_file(zip_path)
    if actual_sha256.lower() != expected_sha256:
        zip_path.unlink(missing_ok=True)
        raise HTTPException(status_code=502, detail="Downloaded update checksum does not match.")

    set_windows_update_progress(phase="installing")
    print("[UPDATE] Starting the Windows installer...", flush=True)
    # Run the updater outside the app folder, which it must rename after we exit.
    updater_copy = updates_dir / "update_windows_runner.bat"
    shutil.copy2(updater, updater_copy)
    log_path = updates_dir / "update_windows.log"
    updater_arguments = [
        str(updater_copy),
        "--zip",
        str(zip_path),
        "--app",
        str(app_path),
        "--pid",
        str(os.getpid()),
    ]
    command = f'cmd.exe /d /s /c "{subprocess.list2cmdline(updater_arguments)}"'
    creationflags = 0
    if hasattr(subprocess, "CREATE_NEW_PROCESS_GROUP"):
        creationflags |= subprocess.CREATE_NEW_PROCESS_GROUP
    if hasattr(subprocess, "DETACHED_PROCESS"):
        creationflags |= subprocess.DETACHED_PROCESS
    with log_path.open("wb") as log_file:
        updater_process = subprocess.Popen(
            command,
            cwd=str(updates_dir),
            creationflags=creationflags,
            stdin=subprocess.DEVNULL,
            stdout=log_file,
            stderr=subprocess.STDOUT,
        )
    time.sleep(0.2)
    if updater_process.poll() is not None:
        raise HTTPException(
            status_code=500,
            detail=f"Windows updater exited before the app closed. See {log_path}.",
        )

    set_windows_update_progress(phase="restarting")
    print("[UPDATE] Installer started. ASTROLoger will close and restart.", flush=True)

    def exit_soon() -> None:
        time.sleep(1.0)
        os._exit(0)

    threading.Thread(target=exit_soon, daemon=True).start()

    return {
        "started": True,
        "platform": "windows",
        "version": status.get("latest_version"),
        "log_path": str(log_path),
        "message": "Updater started. ASTROLoger will close and install the update.",
    }
