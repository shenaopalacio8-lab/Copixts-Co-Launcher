@echo off
cd /d "%~dp0"
title Cambiar la clave del panel - Copixts Co.
echo.
echo  CAMBIAR LA CLAVE DEL PANEL (ADMIN_KEY)
echo  Escribe la clave nueva cuando la pida y pulsa Enter (no se ve mientras escribes).
echo  Usa una clave larga que no uses en otro sitio. Apuntala en un lugar seguro.
echo.
call npx --yes wrangler secret put ADMIN_KEY
if errorlevel 1 (echo. & echo  No se pudo cambiar. Si pide iniciar sesion en Cloudflare, hazlo y vuelve a abrir esto.) else (echo. & echo  LISTO. La clave nueva ya funciona: vuelve a entrar al panel con ella.)
echo.
pause
