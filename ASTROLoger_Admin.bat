@echo off
setlocal

set "APP_DIR=%~dp0"
set "PYTHON=%APP_DIR%venv\Scripts\python.exe"
set "REQUIRED_PYTHON=3.13.12"

if not exist "%PYTHON%" (
  echo Local Python environment was not found.
  echo.
  echo Run this once from the project folder:
  echo C:\Users\V\AppData\Local\Programs\Python\Python313\python.exe -m venv venv
  echo venv\Scripts\python.exe -m pip install --upgrade pip
  echo scripts\win\install_release_windows_deps.bat
  echo.
  pause
  exit /b 1
)

"%PYTHON%" -c "import sys; print('.'.join(map(str, sys.version_info[:3])))" > "%TEMP%\astrologer-python-version.txt"
if errorlevel 1 (
  echo Could not run local Python environment.
  echo.
  pause
  exit /b 1
)
set /p CURRENT_PYTHON=<"%TEMP%\astrologer-python-version.txt"

if not "%CURRENT_PYTHON%"=="%REQUIRED_PYTHON%" (
  echo Wrong Python version in local environment.
  echo Required: Python %REQUIRED_PYTHON%
  echo Current:  Python %CURRENT_PYTHON%
  echo.
  echo Recreate venv with Python %REQUIRED_PYTHON%, then install dependencies again.
  echo.
  pause
  exit /b 1
)

cd /d "%APP_DIR%"
"%PYTHON%" "%APP_DIR%\exec\ASTROLoger_Admin.py"
exit /b %errorlevel%
