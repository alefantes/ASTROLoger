import io
import subprocess
import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from app.services import update_service


def test_windows_updater_runs_from_data_folder(monkeypatch, tmp_path):
    app_folder = tmp_path / "installed app" / "ASTROLoger"
    app_folder.mkdir(parents=True)
    bundled_root = app_folder / "_internal"
    updater = bundled_root / "updaters" / "update_windows.bat"
    updater.parent.mkdir(parents=True)
    updater.write_text("@echo off\n", encoding="utf-8")
    data_folder = tmp_path / "app data"

    def fake_download(_url: str, target: Path, _expected_size: int | None) -> None:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b"archive")

    popen = MagicMock()
    popen.return_value.poll.return_value = None
    thread = MagicMock()
    monkeypatch.setattr(update_service, "windows_app_path", lambda: app_folder)
    monkeypatch.setattr(update_service, "resource_root", lambda: bundled_root)
    monkeypatch.setattr(update_service, "data_root", lambda: data_folder)
    monkeypatch.setattr(update_service, "download_windows_file_with_progress", fake_download)
    monkeypatch.setattr(update_service, "sha256_file", lambda _path: "expected")
    monkeypatch.setattr(update_service.subprocess, "Popen", popen)
    monkeypatch.setattr(update_service.threading, "Thread", thread)
    monkeypatch.setattr(update_service.time, "sleep", lambda _seconds: None)

    result = update_service.install_windows_update_from_status(
        {"latest_version": "2.0.0"}, "https://example.com/update.zip", "expected"
    )

    runner = data_folder / "updates" / "update_windows_runner.bat"
    assert runner.read_bytes() == updater.read_bytes()
    command = popen.call_args.args[0]
    assert command.startswith('cmd.exe /d /s /c "')
    assert str(runner) in command
    assert str(app_folder) in command
    assert popen.call_args.kwargs["cwd"] == str(runner.parent)
    assert popen.call_args.kwargs["stderr"] == subprocess.STDOUT
    assert result["platform"] == "windows"
    thread.return_value.start.assert_called_once()

    thread.reset_mock()
    popen.return_value.poll.return_value = 1
    with pytest.raises(update_service.HTTPException, match="exited before the app closed"):
        update_service.install_windows_update_from_status(
            {"latest_version": "2.0.0"}, "https://example.com/update.zip", "expected"
        )
    thread.return_value.start.assert_not_called()


def test_windows_download_reports_bytes_and_console_progress(monkeypatch, tmp_path, capsys):
    payload = b"x" * (2 * 1024 * 1024)
    response = io.BytesIO(payload)
    response.headers = {}
    monkeypatch.setattr(
        update_service.urllib.request, "urlopen", lambda *_args, **_kwargs: response
    )
    monkeypatch.setattr(update_service, "ssl_context", lambda: None)
    monkeypatch.setattr(update_service, "_windows_update_progress", {
        "active": True, "phase": "preparing", "downloaded_bytes": 0,
        "total_bytes": None, "error": None,
    })

    macos_progress_before = update_service.get_macos_update_progress()
    target = tmp_path / "update.zip"
    update_service.download_windows_file_with_progress(
        "https://example.com/update.zip", target, len(payload)
    )

    progress = update_service.get_windows_update_progress()
    assert target.read_bytes() == payload
    assert progress["phase"] == "downloading"
    assert progress["downloaded_bytes"] == len(payload)
    assert progress["total_bytes"] == len(payload)
    assert update_service.get_macos_update_progress() == macos_progress_before
    output = capsys.readouterr().out
    assert "Downloading Windows update: 50%" in output
    assert "Downloading Windows update: 100%" in output


def test_windows_update_starts_in_background_and_routes_progress(monkeypatch):
    monkeypatch.setattr(update_service, "_windows_update_progress", {
        "active": False, "phase": "idle", "downloaded_bytes": 0,
        "total_bytes": None, "error": None,
    })
    thread = MagicMock()
    monkeypatch.setattr(update_service.threading, "Thread", thread)
    monkeypatch.setattr(update_service.sys, "platform", "win32")

    result = update_service.install_macos_update()

    assert result == {"started": True, "platform": "windows"}
    assert update_service.get_update_progress()["phase"] == "preparing"
    assert thread.call_args.kwargs["target"] is update_service.install_windows_update_in_background
    thread.return_value.start.assert_called_once()


def test_macos_progress_still_uses_macos_state(monkeypatch):
    monkeypatch.setattr(update_service.sys, "platform", "darwin")
    monkeypatch.setattr(
        update_service, "get_macos_update_progress", lambda: {"phase": "verifying"}
    )

    assert update_service.get_update_progress() == {"phase": "verifying"}


@pytest.mark.skipif(sys.platform != "win32", reason="Windows batch updater")
def test_windows_updater_logs_a_failed_archive(tmp_path):
    work_folder = tmp_path / "with spaces"
    work_folder.mkdir()
    log_path = work_folder / "update_windows.log"
    script = Path(__file__).resolve().parents[2] / "scripts" / "win" / "update_windows.bat"

    arguments = [
        str(script),
        "--zip", str(work_folder / "missing.zip"),
        "--app", str(work_folder / "ASTROLoger"),
        "--pid", "999999999",
    ]
    command = f'cmd.exe /d /s /c "{subprocess.list2cmdline(arguments)}"'
    with log_path.open("wb") as log_file:
        result = subprocess.run(
            command,
            cwd=work_folder,
            stdin=subprocess.DEVNULL,
            stdout=log_file,
            stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS,
            timeout=30,
        )

    assert result.returncode == 1
    assert "ASTROLoger Windows updater started" in log_path.read_text(errors="replace")
