# Copixts Co. — publica el servidor del launcher en Cloudflare (gratis).
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $MyInvocation.MyCommand.Path)
function Paso($t) { Write-Host ""; Write-Host "==> $t" -ForegroundColor Cyan }

if (-not (Get-Command npx -ErrorAction SilentlyContinue)) {
    Write-Host "Falta Node.js. Instálalo desde https://nodejs.org (versión LTS) y vuelve a abrir este archivo." -ForegroundColor Red
    exit 1
}

Paso "Iniciando sesión en Cloudflare (se abre el navegador; pulsa Allow)..."
npx --yes wrangler login

$toml = Get-Content 'wrangler.toml' -Raw
if ($toml -match 'PEGA-AQUI-EL-ID-DEL-KV') {
    Paso "Creando el espacio de datos (noticias, configuración y skins)..."
    $out = (npx --yes wrangler kv namespace create DATOS 2>&1 | Out-String)
    Write-Host $out
    $m = [regex]::Match($out, '"?id"?\s*[=:]\s*"([0-9a-f]{32})"')
    if (-not $m.Success) { Write-Host "No pude leer el id. Cópialo de arriba en wrangler.toml y vuelve a abrir este archivo." -ForegroundColor Red; exit 1 }
    $toml = $toml -replace 'PEGA-AQUI-EL-ID-DEL-KV', $m.Groups[1].Value
    Set-Content 'wrangler.toml' $toml -Encoding ASCII
}

Paso "Clave del panel de administración"
Write-Host "Inventa una clave larga (la usarás para entrar al panel de noticias). Wrangler te la pedirá ahora:" -ForegroundColor Yellow
npx --yes wrangler secret put ADMIN_KEY

Paso "Publicando..."
$deploy = (npx --yes wrangler deploy 2>&1 | Out-String)
Write-Host $deploy
$u = [regex]::Match($deploy, 'https://[a-z0-9\-\.]+\.workers\.dev')
if ($u.Success) {
    Write-Host ""
    Write-Host "=============================================" -ForegroundColor Green
    Write-Host " Listo. Tu servidor del launcher es:" -ForegroundColor Green
    Write-Host "   $($u.Value)" -ForegroundColor White
    Write-Host " Panel de noticias:  $($u.Value)/admin" -ForegroundColor White
    Write-Host " Pásale esa dirección a Claude para conectar el launcher." -ForegroundColor Green
    Write-Host "=============================================" -ForegroundColor Green
}
