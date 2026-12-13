import importlib.util
import queue
from pathlib import Path
from unittest.mock import MagicMock


ENTRYPOINT_PATH = Path(__file__).resolve().parents[2] / "packaging" / "entrypoint.py"
SPEC = importlib.util.spec_from_file_location("astrologer_packaging_entrypoint", ENTRYPOINT_PATH)
entrypoint = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(entrypoint)


def test_browser_launch_url_forces_a_unique_navigation(monkeypatch):
    monkeypatch.setattr(entrypoint.time, "time_ns", lambda: 123456789)

    assert (
        entrypoint.browser_launch_url("http://127.0.0.1:8000")
        == "http://127.0.0.1:8000?_astrologer_launch=123456789"
    )


def test_windows_runtime_installs_only_english_without_overwriting_user_locales(monkeypatch, tmp_path):
    resources = tmp_path / "resources"
    bundled_locales = resources / "locales"
    bundled_locales.mkdir(parents=True)
    (bundled_locales / "en.json").write_text('{"name":"English"}', encoding="utf-8")
    (bundled_locales / "ru.json").write_text('{"name":"Russian"}', encoding="utf-8")

    data = tmp_path / "data"
    installed_locales = data / "locales"
    installed_locales.mkdir(parents=True)
    (installed_locales / "de.json").write_text('{"name":"Custom"}', encoding="utf-8")

    monkeypatch.setattr(entrypoint, "IS_WINDOWS", True)
    monkeypatch.setattr(entrypoint, "IS_MACOS", False)
    monkeypatch.setattr(entrypoint, "resource_root", lambda: resources)
    monkeypatch.setattr(entrypoint, "data_root", lambda: data)
    monkeypatch.delenv("ASTROLOGER_LOCALES_DIR", raising=False)
    monkeypatch.chdir(tmp_path)

    entrypoint.configure_runtime()

    assert (installed_locales / "en.json").read_text(encoding="utf-8") == '{"name":"English"}'
    assert not (installed_locales / "ru.json").exists()
    assert (installed_locales / "de.json").read_text(encoding="utf-8") == '{"name":"Custom"}'
    assert entrypoint.os.environ["ASTROLOGER_LOCALES_DIR"] == str(installed_locales)


def test_open_browser_when_ready_uses_launch_url(monkeypatch):
    response = MagicMock()
    response.__enter__.return_value = response
    monkeypatch.setattr(entrypoint.urllib.request, "urlopen", MagicMock(return_value=response))
    monkeypatch.setattr(entrypoint.time, "time_ns", lambda: 987654321)
    browser_open = MagicMock()
    monkeypatch.setattr(entrypoint.webbrowser, "open", browser_open)
    monkeypatch.setenv("ASTROLOGER_OPEN_BROWSER", "1")

    entrypoint.open_browser_when_ready("http://127.0.0.1:8000")

    entrypoint.urllib.request.urlopen.assert_called_once_with(
        "http://127.0.0.1:8000/api/v1/version/", timeout=0.5
    )
    browser_open.assert_called_once_with(
        "http://127.0.0.1:8000?_astrologer_launch=987654321"
    )


def launcher_stub(*, thread_alive=True):
    launcher = entrypoint.ServerLauncher.__new__(entrypoint.ServerLauncher)
    launcher.root = MagicMock()
    launcher.server = MagicMock(started=True)
    launcher.server_thread = MagicMock()
    launcher.server_thread.is_alive.return_value = thread_alive
    launcher.shutdown_requested = False
    launcher.close_after_stop = False
    launcher.running_announced = True
    launcher.browser_button = MagicMock()
    launcher.server_control_button = MagicMock()
    launcher.stop_button = MagicMock()
    launcher.set_status = MagicMock()
    launcher.output_queue = queue.Queue()
    return launcher


def test_stop_keeps_window_protected_until_stop_and_close():
    launcher = launcher_stub()

    launcher.stop_server(close_window=False)

    assert launcher.shutdown_requested is True
    launcher.set_status.assert_called_with(
        entrypoint.CLOSE_WINDOW_MESSAGE, launcher.MUTED
    )
    launcher.stop_button.configure.assert_called_with(state="normal")
    assert launcher.server.should_exit is True

    launcher.server_thread.is_alive.return_value = False
    launcher.request_window_close()
    launcher.root.destroy.assert_not_called()

    launcher.request_shutdown()
    launcher.root.destroy.assert_called_once_with()


def test_finished_stop_keeps_stop_and_close_available():
    launcher = launcher_stub(thread_alive=False)
    launcher.shutdown_requested = True

    launcher.poll_state()

    launcher.set_status.assert_called_with(
        entrypoint.CLOSE_WINDOW_MESSAGE, launcher.MUTED
    )
    launcher.stop_button.configure.assert_called_with(state="normal")
    launcher.root.destroy.assert_not_called()
