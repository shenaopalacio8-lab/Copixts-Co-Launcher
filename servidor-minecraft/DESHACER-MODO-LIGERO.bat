@echo off
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0aplicar-modo-ligero.ps1" -Deshacer
if errorlevel 1 pause
