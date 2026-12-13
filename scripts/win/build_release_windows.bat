@echo off
setlocal enabledelayedexpansion

set "ROOT_DIR=%~dp0..\.."
for %%I in ("%ROOT_DIR%") do set "ROOT_DIR=%%~fI"
set "PYTHON=%ROOT_DIR%\venv\Scripts\python.exe"
set "PYTHON_VERSION=3.13.12"
set "PYINSTALLER_VERSION=6.21.0"
set "REQUIREMENTS_LOCK=%ROOT_DIR%\backend\requirements.lock.txt"
set "BUILD_ROOT=%ROOT_DIR%\build\windows-release"
set "PYINSTALLER_WORK=%BUILD_ROOT%\work"
set "PYINSTALLER_DIST=%BUILD_ROOT%\dist"
set "DEPENDENCIES_FILE=%BUILD_ROOT%\dependencies.json"
set "BUILD_LICENSES_DIR=%BUILD_ROOT%\Licenses"
set "STAR_CATALOGS_SOURCE=%ROOT_DIR%\object_catalogs"
set "WALLPAPERS_SOURCE=%ROOT_DIR%\frontend\public\wallpapers"
set "RELEASES_DIR=%ROOT_DIR%\releases"

if not defined TCL_LIBRARY if exist "C:\Python314\tcl\tcl8.6\init.tcl" set "TCL_LIBRARY=C:\Python314\tcl\tcl8.6"
if not defined TK_LIBRARY if exist "C:\Python314\tcl\tk8.6\pkgIndex.tcl" set "TK_LIBRARY=C:\Python314\tcl\tk8.6"

if not "%OS%"=="Windows_NT" (
  echo This script can only build the Windows release on Windows.
  goto fail
)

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

for /f "delims=" %%V in ('""%PYTHON%" "%ROOT_DIR%\packaging\windows\release_metadata.py" --root-dir "%ROOT_DIR%" backend-version"') do set "VERSION=%%V"
if "%VERSION%"=="" (
  echo BACKEND_VERSION was not found in backend\app\version.py.
  goto fail
)

for /f "delims=" %%V in ('""%PYTHON%" "%ROOT_DIR%\packaging\windows\release_metadata.py" --root-dir "%ROOT_DIR%" safe-version"') do set "SAFE_VERSION=%%V"
for /f "delims=" %%V in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd-HHmmss"') do set "STAMP=%%V"
set "RELEASE_NAME=ASTROLoger-%SAFE_VERSION%-windows-x64-%STAMP%"
set "STAGE_DIR=%RELEASES_DIR%\%RELEASE_NAME%"
set "ZIP_PATH=%RELEASES_DIR%\%RELEASE_NAME%.zip"

echo Cleaning previous Windows build workspace...
if exist "%BUILD_ROOT%" rmdir /s /q "%BUILD_ROOT%"
mkdir "%BUILD_ROOT%" 2>nul
mkdir "%RELEASES_DIR%" 2>nul

echo Checking the locked Python environment without installing packages...
"%PYTHON%" "%ROOT_DIR%\packaging\windows\check_release_env.py" --requirements-lock "%REQUIREMENTS_LOCK%" --pyinstaller-version "%PYINSTALLER_VERSION%"
if errorlevel 1 goto fail

"%PYTHON%" -m pip check
if errorlevel 1 goto fail

echo Building the frontend...
if not exist "%ROOT_DIR%\frontend\node_modules" (
  echo frontend\node_modules was not found.
  echo Run: npm --prefix frontend ci
  goto fail
)
set "VITE_EXTERNAL_LOCALES=1"
call npm --prefix "%ROOT_DIR%\frontend" run build
if errorlevel 1 goto fail

if exist "%BUILD_LICENSES_DIR%" rmdir /s /q "%BUILD_LICENSES_DIR%"
xcopy "%ROOT_DIR%\Licenses" "%BUILD_LICENSES_DIR%\" /e /i /q >nul
if errorlevel 1 goto fail

for /f "delims=" %%L in ('""%PYTHON%" "%ROOT_DIR%\packaging\windows\package_license_path.py" pyinstaller licenses/COPYING.txt"') do set "PYINSTALLER_LICENSE=%%L"
for /f "delims=" %%L in ('""%PYTHON%" "%ROOT_DIR%\packaging\windows\package_license_path.py" pyinstaller-hooks-contrib licenses/LICENSE"') do set "PYINSTALLER_HOOKS_LICENSE=%%L"
copy "%PYINSTALLER_LICENSE%" "%BUILD_LICENSES_DIR%\PYINSTALLER_COPYING.txt" >nul
if errorlevel 1 goto fail
copy "%PYINSTALLER_HOOKS_LICENSE%" "%BUILD_LICENSES_DIR%\PYINSTALLER_HOOKS_CONTRIB_LICENSE.txt" >nul
if errorlevel 1 goto fail

echo Generating the dependency manifest...
set "ASTROLOGER_DEPENDENCIES_OUT=%DEPENDENCIES_FILE%"
set "PYTHONPATH=%ROOT_DIR%\backend"
"%PYTHON%" -c "import os; from pathlib import Path; from app.services.dependency_manifest_service import write_dependency_manifest; write_dependency_manifest(Path(os.environ['ASTROLOGER_DEPENDENCIES_OUT']))"
if errorlevel 1 goto fail

if exist "%PYINSTALLER_WORK%" rmdir /s /q "%PYINSTALLER_WORK%"
if exist "%PYINSTALLER_DIST%" rmdir /s /q "%PYINSTALLER_DIST%"

echo Building ASTROLoger.exe...
set "ASTROLOGER_BUILD_VERSION=%VERSION%"
set "ASTROLOGER_DEPENDENCIES_MANIFEST=%DEPENDENCIES_FILE%"
set "ASTROLOGER_LICENSES_DIR=%BUILD_LICENSES_DIR%"
if "%PYINSTALLER_CONFIG_DIR%"=="" set "PYINSTALLER_CONFIG_DIR=%BUILD_ROOT%\pyinstaller-config"
"%PYTHON%" -m PyInstaller --noconfirm --clean --workpath "%PYINSTALLER_WORK%" --distpath "%PYINSTALLER_DIST%" "%ROOT_DIR%\packaging\windows\ASTROLoger.spec"
if errorlevel 1 goto fail

set "APP_PATH=%PYINSTALLER_DIST%\ASTROLoger"
if not exist "%APP_PATH%\ASTROLoger.exe" (
  echo PyInstaller did not create %APP_PATH%\ASTROLoger.exe.
  goto fail
)

powershell -NoProfile -Command ^
  "$ErrorActionPreference='Stop';" ^
  "$selectionPath=Join-Path $env:ROOT_DIR 'plugins\plugins.json';" ^
  "$selectionText=if (Test-Path -LiteralPath $selectionPath -PathType Leaf) { [IO.File]::ReadAllText($selectionPath) } else { '' };" ^
  "$selected=if ($selectionText.Trim()) {" ^
    "if (-not $selectionText.TrimStart().StartsWith('[')) { throw 'plugins/plugins.json must contain a JSON array of plugin folder names' };" ^
    "@(ConvertFrom-Json -InputObject $selectionText)" ^
  "} else { @() };" ^
  "foreach ($pluginName in $selected) {" ^
    "if ($pluginName -isnot [string]) { throw 'plugins/plugins.json must contain a JSON array of plugin folder names' };" ^
    "foreach ($requiredFile in @('manifest.json', 'backend\plugin.py', 'frontend\PluginComponent.vue')) {" ^
      "$bundleFile=Join-Path $env:APP_PATH ('_internal\plugins\' + $pluginName + '\' + $requiredFile);" ^
      "if (-not (Test-Path -LiteralPath $bundleFile -PathType Leaf)) { throw ('Plugin ' + $pluginName + ' is missing from the app bundle: ' + $requiredFile) }" ^
    "}" ^
  "}"
if errorlevel 1 goto fail


mkdir "%STAGE_DIR%" 2>nul
xcopy "%APP_PATH%" "%STAGE_DIR%\ASTROLoger\" /e /i /q >nul
if errorlevel 1 goto fail
if not exist "%STAGE_DIR%\ASTROLoger\plugins" mkdir "%STAGE_DIR%\ASTROLoger\plugins"
if errorlevel 1 goto fail
copy "%ROOT_DIR%\README.md" "%STAGE_DIR%\README.md" >nul
copy "%ROOT_DIR%\README_RU.md" "%STAGE_DIR%\README_RU.md" >nul
xcopy "%BUILD_LICENSES_DIR%" "%STAGE_DIR%\Licenses\" /e /i /q >nul
if errorlevel 1 goto fail

if exist "%STAR_CATALOGS_SOURCE%" (
  xcopy "%STAR_CATALOGS_SOURCE%" "%STAGE_DIR%\object_catalogs\" /e /i /q >nul
  if errorlevel 1 goto fail
)

if exist "%WALLPAPERS_SOURCE%" (
  xcopy "%WALLPAPERS_SOURCE%" "%STAGE_DIR%\wallpapers\" /e /i /q >nul
  if errorlevel 1 goto fail
)

if exist "%ZIP_PATH%" del "%ZIP_PATH%"
powershell -NoProfile -Command "$ErrorActionPreference='Stop'; $stage=[IO.Path]::GetFullPath('%STAGE_DIR%'); $locked=Get-Process | Where-Object { $_.Path -and [IO.Path]::GetFullPath($_.Path).StartsWith($stage, [StringComparison]::OrdinalIgnoreCase) }; if ($locked) { $locked | ForEach-Object { Write-Error ('Release app is still running and locks archive files: ' + $_.Path) }; exit 1 }"
if errorlevel 1 goto fail

echo Creating release archive...
for /l %%A in (1,1,10) do (
  powershell -NoProfile -Command "$ErrorActionPreference='Stop'; Compress-Archive -LiteralPath '%STAGE_DIR%' -DestinationPath '%ZIP_PATH%' -Force"
  if not errorlevel 1 goto zip_done
  echo Archive attempt %%A failed. Waiting before retry...
  timeout /t 3 /nobreak >nul
)
goto fail

:zip_done

if not exist "%ZIP_PATH%" goto fail
for /f "delims=" %%H in ('powershell -NoProfile -Command "$ErrorActionPreference='Stop'; (Get-FileHash -Algorithm SHA256 -LiteralPath '%ZIP_PATH%').Hash.ToLower()"') do set "CHECKSUM=%%H"
if "%CHECKSUM%"=="" goto fail
echo %CHECKSUM%  %RELEASE_NAME%.zip>"%ZIP_PATH%.sha256"
set "UPDATE_MANIFEST=%RELEASES_DIR%\update_windows.json"
set "RELEASE_TAG=v%SAFE_VERSION%"
if "%ASTROLOGER_RELEASE_BASE_URL%"=="" (
  set "RELEASE_BASE_URL=https://github.com/alefantes/ASTROLoger_Releases/releases"
) else (
  set "RELEASE_BASE_URL=%ASTROLOGER_RELEASE_BASE_URL%"
)
set "ZIP_BASENAME=%RELEASE_NAME%.zip"

"%PYTHON%" "%ROOT_DIR%\packaging\windows\update_manifest.py" --version "%VERSION%" --release-base-url "%RELEASE_BASE_URL%" --release-tag "%RELEASE_TAG%" --zip-name "%ZIP_BASENAME%" --sha256 "%CHECKSUM%" --output "%UPDATE_MANIFEST%"
if errorlevel 1 goto fail
if not exist "%UPDATE_MANIFEST%" goto fail

echo.
echo Release folder:
echo %STAGE_DIR%
echo.
echo Release archive:
echo %ZIP_PATH%
echo.
echo SHA-256:
echo %CHECKSUM%
echo.
echo Update manifest:
echo %UPDATE_MANIFEST%
echo.

echo Cleaning successful Windows build workspace...
if exist "%BUILD_ROOT%" rmdir /s /q "%BUILD_ROOT%"

if not "%ASTROLOGER_RELEASE_NO_PAUSE%"=="1" pause
exit /b 0

:fail
echo.
echo Windows release build failed.
if not "%ASTROLOGER_RELEASE_NO_PAUSE%"=="1" pause
exit /b 1
