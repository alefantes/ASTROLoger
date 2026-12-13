import os
from pathlib import Path
import shutil
import subprocess
import sys

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field


router = APIRouter(prefix="/system", tags=["system"])


class DirectoryRequest(BaseModel):
    path: str = Field(..., min_length=1, max_length=4096)


def _require_local_client(request: Request) -> None:
    host = request.client.host if request.client else None
    if host not in {"127.0.0.1", "::1"}:
        raise HTTPException(403, "System directory operations are local-only")


def _run_dialog(command: list[str]) -> str | None:
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=300,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise HTTPException(500, "Unable to open the system folder dialog") from exc

    if result.returncode != 0:
        raise HTTPException(500, "Unable to open the system dialog")
    selected = result.stdout.strip()
    return selected or None


def _select_directory() -> str | None:
    if sys.platform == "darwin":
        return _run_dialog([
            "osascript",
            "-e",
            'POSIX path of (choose folder with prompt "Select source files folder")',
        ])

    if os.name == "nt":
        script = (
            "Add-Type -AssemblyName System.Windows.Forms; "
            "$dialog = New-Object System.Windows.Forms.FolderBrowserDialog; "
            "$dialog.Description = 'Select source files folder'; "
            "if ($dialog.ShowDialog() -eq 'OK') { $dialog.SelectedPath }"
        )
        return _run_dialog(["powershell.exe", "-NoProfile", "-STA", "-Command", script])

    if shutil.which("zenity"):
        return _run_dialog([
            "zenity",
            "--file-selection",
            "--directory",
            "--title=Select source files folder",
        ])
    if shutil.which("kdialog"):
        return _run_dialog(["kdialog", "--getexistingdirectory", str(Path.home())])

    raise HTTPException(501, "No supported system folder dialog is available")


def _select_file() -> str | None:
    if sys.platform == "darwin":
        return _run_dialog([
            "osascript",
            "-e",
            'POSIX path of (choose file with prompt "Select FITS file" of type {"fit", "fits", "fts"})',
        ])

    if os.name == "nt":
        script = (
            "Add-Type -AssemblyName System.Windows.Forms; "
            "$dialog = New-Object System.Windows.Forms.OpenFileDialog; "
            "$dialog.Title = 'Select FITS file'; "
            "$dialog.Filter = 'FITS files (*.fit;*.fits;*.fts)|*.fit;*.fits;*.fts|All files (*.*)|*.*'; "
            "if ($dialog.ShowDialog() -eq 'OK') { $dialog.FileName }"
        )
        return _run_dialog(["powershell.exe", "-NoProfile", "-STA", "-Command", script])

    if shutil.which("zenity"):
        return _run_dialog([
            "zenity",
            "--file-selection",
            "--title=Select FITS file",
            "--file-filter=FITS files | *.fit *.fits *.fts",
        ])
    if shutil.which("kdialog"):
        return _run_dialog(["kdialog", "--getopenfilename", str(Path.home()), "*.fit *.fits *.fts"])

    raise HTTPException(501, "No supported system file dialog is available")


@router.post("/select-directory")
def select_directory(request: Request):
    _require_local_client(request)
    selected = _select_directory()
    if not selected:
        return {"path": None}

    path = Path(selected).expanduser().resolve()
    if not path.is_dir():
        raise HTTPException(400, "Selected path is not a directory")
    return {"path": str(path)}


@router.post("/select-file")
def select_file(request: Request):
    _require_local_client(request)
    selected = _select_file()
    if not selected:
        return {"path": None}

    path = Path(selected).expanduser().resolve()
    if not path.is_file():
        raise HTTPException(400, "Selected path is not a file")
    return {"path": str(path)}


@router.post("/open-directory")
def open_directory(payload: DirectoryRequest, request: Request):
    _require_local_client(request)
    path = Path(payload.path).expanduser().resolve()
    if not path.is_dir():
        raise HTTPException(404, "Directory does not exist")

    try:
        if sys.platform == "darwin":
            subprocess.Popen(["open", str(path)])
        elif os.name == "nt":
            os.startfile(str(path))
        elif shutil.which("xdg-open"):
            subprocess.Popen(["xdg-open", str(path)])
        else:
            raise HTTPException(501, "Opening directories is not supported on this system")
    except OSError as exc:
        raise HTTPException(500, "Unable to open the directory") from exc

    return {"ok": True}
