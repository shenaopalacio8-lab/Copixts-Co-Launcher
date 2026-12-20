# Copixts Co. - sube la página de descarga a Cloudflare Pages (gratis)
$ErrorActionPreference = 'Continue'
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $dir
$Proyecto = 'copixts-co'
if (-not (Get-Command npx -ErrorAction SilentlyContinue)) { Write-Host "Falta Node.js" -ForegroundColor Red; Read-Host; exit 1 }
$sitio = Join-Path $dir 'sitio'
if (Test-Path $sitio) { Remove-Item $sitio -Recurse -Force }
New-Item -ItemType Directory $sitio | Out-Null
Copy-Item (Join-Path $dir 'index.html') $sitio
# Archivos extra para buscadores y redes: robots.txt, sitemap.xml, portada.jpg (imagen al compartir),
# ads.txt (anuncios), _headers (cabeceras de seguridad) y los archivos de verificación de Google (googleXXXX.html) o Bing (BingSiteAuth.xml)
foreach ($pat in '_headers', 'ads.txt', 'robots.txt', 'sitemap.xml', 'portada.jpg', 'google*.html', 'BingSiteAuth.xml') {
    Get-ChildItem $dir -Filter $pat -File -ErrorAction SilentlyContinue | ForEach-Object { Copy-Item $_.FullName $sitio }
}
cmd /c "npx --yes wrangler pages project create $Proyecto --production-branch main >nul 2>&1"
npx --yes wrangler pages deploy $sitio --project-name $Proyecto --branch main --commit-dirty=true
$lista = (cmd /c "npx --yes wrangler pages project list 2>&1" | Out-String)
$m = [regex]::Match($lista, "($Proyecto[a-z0-9\-]*\.pages\.dev)")
Write-Host ""
if ($m.Success) { Write-Host "LISTO: https://$($m.Groups[1].Value)" -ForegroundColor Green }
Read-Host "Enter para cerrar"
