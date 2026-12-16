@echo off
cd /d "%~dp0"
echo Subiendo el panel y el servidor del launcher a Cloudflare...
call npx --yes wrangler deploy --var "ARCHIVOS_URL:https://copixts-archivos.pages.dev"
echo.
echo Listo. Panel: https://copixts-launcher.shenaopalacio8.workers.dev/admin
pause
