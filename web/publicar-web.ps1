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
# web.css y web.js (diseño y funcionamiento), 404.html (página no encontrada), hero.mp4 (fondo de la portada) y las carpetas img y fuentes
foreach ($carpeta in 'img', 'fuentes') {
    if (Test-Path (Join-Path $dir $carpeta)) { Copy-Item (Join-Path $dir $carpeta) $sitio -Recurse -Force }
}
# Si falta algo imprescindible no se publica: la página saldría rota
$faltan = @('index.html', 'web.css', 'web.js', 'legal.html', 'img\hero.webp', 'img\logo.webp', 'fuentes\montserrat.woff2') | Where-Object { -not (Test-Path (Join-Path $dir $_)) }
if ($faltan) { Write-Host "NO SE PUBLICA. Faltan archivos en la carpeta Pagina Web: $($faltan -join ', ')" -ForegroundColor Red; Read-Host "Enter para cerrar"; exit 1 }
# Archivos extra para buscadores y redes: robots.txt, sitemap.xml, portada.jpg (imagen al compartir), favicon.ico e icono-*.png (icono en Google y pestañas),
# ads.txt (anuncios), _headers (cabeceras de seguridad) y los archivos de verificación de Google (googleXXXX.html) o Bing (BingSiteAuth.xml)
foreach ($pat in 'web.css', 'web.js', '404.html', 'hero.mp4', '_headers', 'ads.txt', 'robots.txt', 'sitemap.xml', 'portada.jpg', 'teaser.jpg', 'teaser.mp4', 'favicon.ico', 'icono-*.png', 'apple-touch-icon.png', 'site.webmanifest', 'google*.html', 'BingSiteAuth.xml') {
    Get-ChildItem $dir -Filter $pat -File -ErrorAction SilentlyContinue | ForEach-Object { Copy-Item $_.FullName $sitio }
}
# Página legal: Mojang y la ley de datos piden un correo de contacto. Se pregunta una sola vez y queda en contacto.txt
$contacto = Join-Path $dir 'contacto.txt'
if (-not (Test-Path $contacto)) {
    Write-Host "La pagina legal necesita quien responde por el evento y un correo (SE VERAN EN PUBLICO)." -ForegroundColor Yellow
    Write-Host "Mejor un correo creado solo para esto, no el personal." -ForegroundColor Yellow
    do { $correo = (Read-Host "Correo de contacto").Trim() } until ($correo -match '^[^@\s<>"]+@[^@\s<>"]+\.[^@\s<>"]+$')
    $nombre = (Read-Host "Nombre del responsable (Enter = Copixts)").Trim() -replace '[<>&"]', ''
    if (-not $nombre) { $nombre = 'Copixts' }
    [IO.File]::WriteAllLines($contacto, [string[]]@($correo, $nombre), (New-Object Text.UTF8Encoding $false))
}
$datos = [IO.File]::ReadAllLines($contacto)
$legal = [IO.File]::ReadAllText((Join-Path $dir 'legal.html'))
$legal = $legal.Replace('__CORREO__', $datos[0].Trim()).Replace('__RESPONSABLE__', $datos[1].Trim())
[IO.File]::WriteAllText((Join-Path $sitio 'legal.html'), $legal, (New-Object Text.UTF8Encoding $false))
cmd /c "npx --yes wrangler pages project create $Proyecto --production-branch main >nul 2>&1"
npx --yes wrangler pages deploy $sitio --project-name $Proyecto --branch main --commit-dirty=true
$lista = (cmd /c "npx --yes wrangler pages project list 2>&1" | Out-String)
$m = [regex]::Match($lista, "($Proyecto[a-z0-9\-]*\.pages\.dev)")
Write-Host ""
if ($m.Success) { Write-Host "LISTO: https://$($m.Groups[1].Value)" -ForegroundColor Green }
Read-Host "Enter para cerrar"
