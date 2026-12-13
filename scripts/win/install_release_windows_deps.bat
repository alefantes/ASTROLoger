@echo off
setlocal

set "ROOT_DIR=%~dp0..\.."
for %%I in ("%ROOT_DIR%") do set "ROOT_DIR=%%~fI"
set "PYTHON=%ROOT_DIR%\venv\Scripts\python.exe"
set "PYTHON_VERSION=3.13.12"
set "PYINSTALLER_VERSION=6.21.0"
set "REQUIREMENTS_LOCK=%ROOT_DIR%\backend\requirements.lock.txt"
set "WINDOWS_REQUIREMENTS=%ROOT_DIR%\build\windows-release-requirements.txt"

if not exist "%PYTHON%" (
  echo Project Python was not found: %PYTHON%
  echo Create the project venv with Python %PYTHON_VERSION% first.
  goto fail
)

for /f "delims=" %%V in ('""%PYTHON%" "%ROOT_DIR%\packaging\windows\release_metadata.py" python-version"') do set "ACTUAL_PYTHON_VERSION=%%V"
if not "%ACTUAL_PYTHON_VERSION%"=="%PYTHON_VERSION%" (
  echo Python %PYTHON_VERSION% is required; found %ACTUAL_PYTHON_VERSION%.
  goto fail
)

mkdir "%ROOT_DIR%\build" 2>nul
"%PYTHON%" -c "from pathlib import Path; src=Path(r'%REQUIREMENTS_LOCK%'); dst=Path(r'%WINDOWS_REQUIREMENTS%'); dst.write_text(''.join(line for line in src.read_text(encoding='utf-8').splitlines(True) if not line.strip().lower().startswith('uvloop==')), encoding='utf-8')"
if errorlevel 1 goto fail

echo Installing Windows-compatible locked Python dependencies...
"%PYTHON%" -m pip install -r "%WINDOWS_REQUIREMENTS%"
if errorlevel 1 goto fail

echo Installing PyInstaller...
"%PYTHON%" -m pip install "pyinstaller==%PYINSTALLER_VERSION%"
if errorlevel 1 goto fail

"%PYTHON%" -m pip check
if errorlevel 1 goto fail

echo.
echo Windows release dependencies are ready.
if not "%ASTROLOGER_RELEASE_NO_PAUSE%"=="1" pause
exit /b 0

:fail
echo.
echo Windows release dependency installation failed.
if not "%ASTROLOGER_RELEASE_NO_PAUSE%"=="1" pause
exit /b 1
