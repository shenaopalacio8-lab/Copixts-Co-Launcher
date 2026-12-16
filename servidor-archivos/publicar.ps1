# Copixts Co. - publica los archivos del evento para el launcher (Cloudflare Pages, gratis)
# - Mods y resource packs: se descargan directo de CurseForge/Modrinth (lista-cdn-<evento>.json)
# - Config, kubejs, tacz, etc.: se copian de tu instancia de CurseForge y se suben a Cloudflare
# - extras\<evento>\: archivos propios (pantalla de carga Copixts Co., skins...) que reemplazan a los del pack
param([string]$Evento = 'biohazard')
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $dir
$host.UI.RawUI.WindowTitle = "Publicar archivos del launcher - Copixts Co."
function Paso($t) { Write-Host ""; Write-Host "== $t" -ForegroundColor Cyan }
function Salir($t) { Write-Host $t -ForegroundColor Red; Read-Host "Enter para salir"; exit 1 }

# ---------- ajustes ----------
$Instancia = Join-Path $env:USERPROFILE 'curseforge\minecraft\Instances\Biohazard Project Genesis - The Ultimate Apocalypse'
$Proyecto  = 'copixts-archivos'          # proyecto de Cloudflare Pages
$Carpetas  = 'config','defaultconfigs','kubejs','scripts','tacz','emotes','quests_structures','shaderpacks','resourcepacks','mods'
$NoSubir   = '(^|/)(saves|logs|crash-reports|screenshots|local|journeymap|xaero)(/|$)|\.log$|^mods/(BHMenu|e4mc)'
$LimiteMB  = 25
# -----------------------------

if (-not (Get-Command npx -ErrorAction SilentlyContinue)) { Salir "Falta Node.js (https://nodejs.org)." }
if (-not (Test-Path $Instancia)) { Salir "No encuentro la instancia de CurseForge:`n$Instancia" }
$cdnFile = Join-Path $dir "lista-cdn-$Evento.json"
if (-not (Test-Path $cdnFile)) { Salir "Falta $cdnFile" }
$cdn = (Get-Content $cdnFile -Raw -Encoding UTF8 | ConvertFrom-Json).archivos
$enCdn = @{}; foreach ($c in $cdn) { $enCdn[$c.path] = $true }

# 1) Comprobar que los enlaces de CurseForge/Modrinth funcionan
Paso "Comprobando $($cdn.Count) descargas directas (1-2 minutos)"
$malos = @()
foreach ($c in $cdn) {
    $r = $null
    try { $r = Invoke-WebRequest $c.url -Method Head -UseBasicParsing -TimeoutSec 30 -UserAgent 'CopixtsCoLauncher/1.0' }
    catch {
        try { $r = Invoke-WebRequest $c.url -UseBasicParsing -TimeoutSec 60 -UserAgent 'CopixtsCoLauncher/1.0' -Headers @{ Range = 'bytes=0-0' } } catch { }
    }
    if (-not $r) { $malos += $c.path; continue }
    if ($r.StatusCode -eq 206) { continue }
    $len = $r.Headers['Content-Length']
    if ($len -and [int64]$len -ne [int64]$c.size) { $malos += "$($c.path) (tamaño distinto)" }
}
if ($malos.Count) { $malos | ForEach-Object { Write-Host "  X $_" -ForegroundColor Red }; Salir "Hay descargas que fallan. Mándale esta lista a Claude." }
Write-Host "  todas bien" -ForegroundColor Green

# 2) Preparar la carpeta que se sube
Paso "Copiando archivos de la instancia"
$pub = Join-Path $dir 'publico'
if (Test-Path $pub) { Remove-Item $pub -Recurse -Force }
New-Item -ItemType Directory (Join-Path $pub 'f') -Force | Out-Null
New-Item -ItemType Directory (Join-Path $pub $Evento) -Force | Out-Null
$propios = [ordered]@{}   # ruta relativa -> archivo de origen
foreach ($c in $Carpetas) {
    $base = Join-Path $Instancia $c
    if (-not (Test-Path $base)) { continue }
    Get-ChildItem $base -Recurse -File -Force | ForEach-Object {
        $rel = $_.FullName.Substring($Instancia.Length + 1).Replace('\', '/')
        if ($rel -match $NoSubir) { return }
        if ($enCdn.ContainsKey($rel)) { return }
        $propios[$rel] = $_.FullName
    }
}
$extras = Join-Path $dir "extras\$Evento"
if (Test-Path $extras) {
    Get-ChildItem $extras -Recurse -File -Force | ForEach-Object {
        $rel = $_.FullName.Substring($extras.Length + 1).Replace('\', '/')
        $propios[$rel] = $_.FullName    # reemplaza al del pack
    }
}

$lista = New-Object System.Collections.ArrayList
foreach ($c in $cdn) { [void]$lista.Add([ordered]@{ path = $c.path; size = [int64]$c.size; hash = $c.hash; url = $c.url }) }
$grandes = @(); $n = 0
foreach ($rel in $propios.Keys) {
    $f = Get-Item -LiteralPath $propios[$rel]
    if ($f.Length -gt $LimiteMB * 1MB) { $grandes += "$rel ($([math]::Round($f.Length/1MB,1)) MB)"; continue }
    $sha = (Get-FileHash -LiteralPath $f.FullName -Algorithm SHA1).Hash.ToLower()
    $dest = Join-Path $pub "f\$sha"
    if (-not (Test-Path $dest)) { Copy-Item -LiteralPath $f.FullName $dest }
    [void]$lista.Add([ordered]@{ path = $rel; size = [int64]$f.Length; hash = $sha; url = "__BASE__/f/$sha" })
    $n++; if ($n % 500 -eq 0) { Write-Host "  $n archivos..." }
}
if ($grandes.Count) { $grandes | ForEach-Object { Write-Host "  X $_" -ForegroundColor Red }; Salir "Estos archivos pasan de $LimiteMB MB (límite de Cloudflare). Mándale la lista a Claude." }
Write-Host "  $n archivos propios + $($cdn.Count) descargas directas" -ForegroundColor Green

# 3) Proyecto de Cloudflare Pages y su dirección
Paso "Preparando Cloudflare Pages"
npx --yes wrangler pages project create $Proyecto --production-branch main 2>&1 | Out-Null
$proj = (npx --yes wrangler pages project list 2>&1 | Out-String)
$m = [regex]::Match($proj, "($([regex]::Escape($Proyecto))[a-z0-9\-]*\.pages\.dev)")
if (-not $m.Success) { Write-Host $proj; Salir "No pude leer la dirección del proyecto. ¿Sesión de Cloudflare iniciada? (npx wrangler login)" }
$Base = "https://$($m.Groups[1].Value)"
Write-Host "  $Base"

$json = ($lista | ConvertTo-Json -Depth 5 -Compress).Replace('__BASE__', $Base)
[IO.File]::WriteAllText((Join-Path $pub "$Evento\archivos.json"), $json, (New-Object System.Text.UTF8Encoding $false))
Set-Content (Join-Path $pub '_headers') "/$Evento/*`n  Cache-Control: no-cache" -Encoding ASCII

# 4) Subir
Paso "Subiendo a Cloudflare (la primera vez tarda varios minutos)"
npx --yes wrangler pages deploy $pub --project-name $Proyecto --branch main --commit-dirty=true
if ($LASTEXITCODE -ne 0) { Salir "Falló la subida." }

# 5) Apuntar el launcher a la nueva lista (servidor del launcher)
$UrlLista = "$Base/$Evento/archivos.json"
$wk = Join-Path (Split-Path $dir -Parent) 'Servidor Launcher Copixts'
$inst = Join-Path $wk 'predeterminado\instancias.json'
$txt = [IO.File]::ReadAllText($inst)
$nuevo = [regex]::Replace($txt, '"url"\s*:\s*"[^"]*"', "`"url`": `"$UrlLista`"", 1)
if ($nuevo -ne $txt) {
    Paso "Actualizando el servidor del launcher"
    [IO.File]::WriteAllText($inst, $nuevo, (New-Object System.Text.UTF8Encoding $false))
}
Push-Location $wk
npx --yes wrangler kv key delete --binding DATOS "doc:instancias" --remote 2>&1 | Out-Null
npx --yes wrangler deploy
Pop-Location

Paso "LISTO"
Write-Host "  Lista de archivos: $UrlLista" -ForegroundColor Green
Write-Host "  Abre el launcher y dale a JUGAR: descargará todo solo."
Read-Host "Enter para cerrar"
