@echo off
rem Copixts Co. - arrastra una imagen (PNG/JPG) encima de este archivo para ponerla en una pared del juego
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0poner-imagen.ps1" -Imagen "%~1"
if errorlevel 1 pause
