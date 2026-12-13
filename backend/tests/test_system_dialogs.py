from app.api.v1 import system


def test_windows_file_dialog_runs_powershell_in_sta_mode(monkeypatch):
    commands = []

    monkeypatch.setattr(system.sys, "platform", "win32")
    monkeypatch.setattr(system.os, "name", "nt")
    monkeypatch.setattr(system, "_run_dialog", lambda command: commands.append(command) or None)

    system._select_file()

    assert commands[0][:4] == ["powershell.exe", "-NoProfile", "-STA", "-Command"]


def test_windows_directory_dialog_runs_powershell_in_sta_mode(monkeypatch):
    commands = []

    monkeypatch.setattr(system.sys, "platform", "win32")
    monkeypatch.setattr(system.os, "name", "nt")
    monkeypatch.setattr(system, "_run_dialog", lambda command: commands.append(command) or None)

    system._select_directory()

    assert commands[0][:4] == ["powershell.exe", "-NoProfile", "-STA", "-Command"]
