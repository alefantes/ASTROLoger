@echo off
setlocal

for %%I in ("%~dp0..\..") do set "ROOT_DIR=%%~fI"
set "PYTHON=%ROOT_DIR%\venv\Scripts\python.exe"

if not defined TCL_LIBRARY if exist "C:\Python314\tcl\tcl8.6\init.tcl" set "TCL_LIBRARY=C:\Python314\tcl\tcl8.6"
if not defined TK_LIBRARY if exist "C:\Python314\tcl\tk8.6\pkgIndex.tcl" set "TK_LIBRARY=C:\Python314\tcl\tk8.6"

if not exist "%PYTHON%" (
  echo Project Python was not found: %PYTHON%
  echo Create the project venv first.
  pause
  exit /b 1
)

cd /d "%ROOT_DIR%"
"%PYTHON%" "%ROOT_DIR%\exec\build_plugin_selector.py"
set "EXIT_CODE=%ERRORLEVEL%"

if not "%EXIT_CODE%"=="0" pause
exit /b %EXIT_CODE%
