@echo off
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install_desktop.ps1"
if errorlevel 1 (
  echo Desktop installation failed.
  exit /b 1
)
echo Desktop launcher installed.
