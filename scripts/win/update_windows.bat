@echo off
setlocal

set "ZIP_PATH="
set "APP_PATH="
set "APP_PID="

:parse
if "%~1"=="" goto parsed
if "%~1"=="--zip" (
  set "ZIP_PATH=%~2"
  shift
  shift
  goto parse
)
if "%~1"=="--app" (
  set "APP_PATH=%~2"
  shift
  shift
  goto parse
)
if "%~1"=="--pid" (
  set "APP_PID=%~2"
  shift
  shift
  goto parse
)
echo Unknown argument: %~1
exit /b 2

:parsed
if "%ZIP_PATH%"=="" goto usage
if "%APP_PATH%"=="" goto usage
if "%APP_PID%"=="" goto usage
goto start

:usage
echo Usage: update_windows.bat --zip file.zip --app ASTROLoger --pid PID
exit /b 2

:start
echo ASTROLoger Windows updater started at %date% %time%
echo Zip: %ZIP_PATH%
echo App: %APP_PATH%
echo PID: %APP_PID%

powershell -NoProfile -Command "try { $app = [Diagnostics.Process]::GetProcessById(%APP_PID%) } catch [ArgumentException] { exit 0 }; if (-not $app.WaitForExit(120000)) { exit 1 }"
if errorlevel 1 (
  echo Timed out or failed waiting for ASTROLoger to exit.
  exit /b 1
)

set "WORK_DIR=%TEMP%\astrologer-update-%RANDOM%-%RANDOM%"
set "BACKUP_PATH=%APP_PATH%.previous-update"
mkdir "%WORK_DIR%" 2>nul
if errorlevel 1 exit /b 1

powershell -NoProfile -Command "$ErrorActionPreference='Stop'; Expand-Archive -LiteralPath '%ZIP_PATH%' -DestinationPath '%WORK_DIR%' -Force"
if errorlevel 1 goto fail

set "NEW_APP="
for /d %%D in ("%WORK_DIR%\*") do (
  if exist "%%~fD\ASTROLoger\ASTROLoger.exe" (
    set "NEW_APP=%%~fD\ASTROLoger"
    goto found_app
  )
)

:found_app
if "%NEW_APP%"=="" (
  echo ASTROLoger.exe was not found inside the update archive.
  goto fail
)

if exist "%BACKUP_PATH%" rmdir /s /q "%BACKUP_PATH%"
if exist "%APP_PATH%" move "%APP_PATH%" "%BACKUP_PATH%" >nul
if errorlevel 1 goto fail

xcopy "%NEW_APP%" "%APP_PATH%\" /e /i /q >nul
if errorlevel 1 (
  echo Failed to copy new app folder; restoring previous version.
  if exist "%APP_PATH%" rmdir /s /q "%APP_PATH%"
  if exist "%BACKUP_PATH%" move "%BACKUP_PATH%" "%APP_PATH%" >nul
  goto fail
)

if exist "%BACKUP_PATH%" rmdir /s /q "%BACKUP_PATH%"
if exist "%WORK_DIR%" rmdir /s /q "%WORK_DIR%"
del /f /q "%ZIP_PATH%" >nul 2>&1
if exist "%ZIP_PATH%" (
  echo Warning: could not remove downloaded update archive: %ZIP_PATH%
) else (
  echo Removed downloaded update archive.
)
start "" "%APP_PATH%\ASTROLoger.exe"
echo ASTROLoger update finished at %date% %time%
exit /b 0

:fail
if exist "%WORK_DIR%" rmdir /s /q "%WORK_DIR%"
exit /b 1
