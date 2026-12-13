@echo off
setlocal

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0build_plugins_external.ps1" %*
set "BUILD_EXIT_CODE=%ERRORLEVEL%"

if not "%ASTROLOGER_RELEASE_NO_PAUSE%"=="1" pause
exit /b %BUILD_EXIT_CODE%
