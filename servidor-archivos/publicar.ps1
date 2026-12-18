# Copixts Co. - publica los archivos del evento para el launcher (Cloudflare Pages, gratis)
# - Mods y resource packs: se descargan directo de CurseForge/Modrinth (lista-cdn-<evento>.json)
# - Config, kubejs, tacz, etc.: se copian de tu instancia de CurseForge y se suben a Cloudflare
# - extras\<evento>\: archivos propios (pantalla de carga Copixts Co., skins...) que reemplazan a los del pack
param([string]$Evento = 'biohazard', [string]$Instancia = '')
$ErrorActionPreference = 'Continue'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $dir
$host.UI.RawUI.WindowTitle = "Publicar archivos del launcher - Copixts Co."
function Paso($t) { Write-Host ""; Write-Host "== $t" -ForegroundColor Cyan }
function Salir($t) { Write-Host $t -ForegroundColor Red; Read-Host "Enter para salir"; exit 1 }

# ---------- ajustes ----------
# Instancia de CurseForge del evento: parámetro -Instancia, o el archivo instancia-<evento>.txt (una línea con la ruta)
$instTxt = Join-Path $dir "instancia-$Evento.txt"
if (-not $Instancia -and (Test-Path $instTxt)) { $Instancia = (Get-Content $instTxt -Raw).Trim() }
if (-not $Instancia) { $Instancia = Join-Path $env:USERPROFILE 'curseforge\minecraft\Instances\Biohazard Project Genesis - The Ultimate Apocalypse' }
$Proyecto  = 'copixts-archivos'          # proyecto de Cloudflare Pages
$Carpetas  = 'config','defaultconfigs','kubejs','scripts','tacz','emotes','quests_structures','shaderpacks','resourcepacks','mods'
$NoSubir   = '(^|/)(saves|logs|crash-reports|screenshots|local|journeymap|xaero)(/|$)|\.log$|^mods/(BHMenu|e4mc)'
$LimiteMB  = 25                          # límite por archivo de Cloudflare Pages
$PedazoMB  = 20                          # los más grandes se parten en pedazos de 20 MB
$Worker    = 'https://copixts-launcher.shenaopalacio8.workers.dev'   # une los pedazos (/grande/<sha1>)
# -----------------------------

if (-not (Get-Command npx -ErrorAction SilentlyContinue)) { Salir "Falta Node.js (https://nodejs.org)." }
if (-not (Test-Path $Instancia)) { Salir "No encuentro la instancia de CurseForge:`n$Instancia" }
$cdnFile = Join-Path $dir "lista-cdn-$Evento.json"
if (-not (Test-Path $cdnFile)) { Salir "Falta $cdnFile" }
$cdnDoc = Get-Content $cdnFile -Raw -Encoding UTF8 | ConvertFrom-Json
$cdn = $cdnDoc.archivos
$enCdn = @{}; foreach ($c in $cdn) { $enCdn[$c.path] = $true }
# mods quitados a propósito (pesados o innecesarios): no se suben aunque estén en la instancia
$quitados = @{}; foreach ($q in @($cdnDoc.quitados)) { if ($q) { $quitados["mods/$q"] = $true } }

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
New-Item -ItemType Directory (Join-Path $pub 'p') -Force | Out-Null
$propios = [ordered]@{}   # ruta relativa -> archivo de origen
foreach ($c in $Carpetas) {
    $base = Join-Path $Instancia $c
    if (-not (Test-Path $base)) { continue }
    Get-ChildItem $base -Recurse -File -Force | ForEach-Object {
        $rel = $_.FullName.Substring($Instancia.Length + 1).Replace('\', '/')
        if ($rel -match $NoSubir) { return }
        if ($quitados.ContainsKey($rel)) { return }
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
# Videos del evento (intro): carpeta "video" junto a este script. Van DENTRO de los archivos del
# evento (video/<nombre>.mp4): el launcher los baja por adelantado con todo lo demás, así se ven
# fluidos y a la vez en todos. En el juego: /playvideo "water://local/video/intro.mp4" (lo hace /evento intro).
# Sin límite práctico de tamaño: si pasa de 25 MB se parte en pedazos de 20 MB y el worker los une
# (máximo ~49 pedazos por archivo = ~980 MB, límite del plan gratis de Cloudflare Workers).
$videos = Join-Path $dir 'video'
if (Test-Path $videos) {
    Get-ChildItem $videos -File | Where-Object { $_.Extension -match '^\.(mp4|webm|mov|mkv)$' } | ForEach-Object {
        $mb = [math]::Round($_.Length / 1MB, 1)
        if ($_.Length -gt 49 * $PedazoMB * 1MB) { Write-Host "  X $($_.Name) pesa $mb MB: el máximo es $(49 * $PedazoMB) MB (expórtalo más liviano)" -ForegroundColor Red; return }
        $limpio = ($_.Name -replace '[^A-Za-z0-9._-]', '-')
        $propios["video/$limpio"] = $_.FullName
        Write-Host "  + video del evento: video/$limpio ($mb MB) -> en el juego: water://local/video/$limpio" -ForegroundColor Green
    }
}

$lista = New-Object System.Collections.ArrayList
foreach ($c in $cdn) { [void]$lista.Add([ordered]@{ path = $c.path; size = [int64]$c.size; hash = $c.hash; url = $c.url }) }
function Partir($origen, $sha, $tam) {
    $buf = New-Object byte[] ($PedazoMB * 1MB)
    $in = [IO.File]::OpenRead($origen); $i = 0
    try {
        while (($leidos = $in.Read($buf, 0, $buf.Length)) -gt 0) {
            $out = [IO.File]::Create((Join-Path $pub "p\$sha.$i"))
            $out.Write($buf, 0, $leidos); $out.Close(); $i++
        }
    } finally { $in.Close() }
    [IO.File]::WriteAllText((Join-Path $pub "p\$sha.json"), "{`"size`":$tam,`"parts`":$i}")
}
$grandes = @(); $n = 0
foreach ($rel in $propios.Keys) {
    $f = Get-Item -LiteralPath $propios[$rel]
    $sha = (Get-FileHash -LiteralPath $f.FullName -Algorithm SHA1).Hash.ToLower()
    if ($f.Length -gt $LimiteMB * 1MB) {
        if (-not (Test-Path (Join-Path $pub "p\$sha.json"))) { Partir $f.FullName $sha $f.Length }
        [void]$lista.Add([ordered]@{ path = $rel; size = [int64]$f.Length; hash = $sha; url = "$Worker/grande/$sha" })
        $grandes += "$rel ($([math]::Round($f.Length/1MB,1)) MB)"; $n++; continue
    }
    $dest = Join-Path $pub "f\$sha"
    if (-not (Test-Path $dest)) { Copy-Item -LiteralPath $f.FullName $dest }
    [void]$lista.Add([ordered]@{ path = $rel; size = [int64]$f.Length; hash = $sha; url = "__BASE__/f/$sha" })
    $n++; if ($n % 500 -eq 0) { Write-Host "  $n archivos..." }
}
if ($grandes.Count) { Write-Host "  Partidos en pedazos (los une el worker):"; $grandes | ForEach-Object { Write-Host "    - $_" } }
Write-Host "  $n archivos propios + $($cdn.Count) descargas directas" -ForegroundColor Green

# 3) Proyecto de Cloudflare Pages y su dirección
Paso "Preparando Cloudflare Pages"
cmd /c "npx --yes wrangler pages project create $Proyecto --production-branch main >nul 2>&1"
$proj = (cmd /c "npx --yes wrangler pages project list 2>&1" | Out-String)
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

# 5) Apuntar el launcher a la nueva lista, respetando lo que se haya cambiado en el panel
$UrlLista = "$Base/$Evento/archivos.json"
$wk = Join-Path (Split-Path $dir -Parent) 'Servidor Launcher Copixts'
$inst = Join-Path $wk 'predeterminado\instancias.json'
Paso "Actualizando el servidor del launcher"
$txt = $null
try { $txt = (Invoke-WebRequest "$Worker/launcher/instancias.json" -UseBasicParsing -TimeoutSec 30).Content } catch { }
if (-not $txt) { $txt = [IO.File]::ReadAllText($inst) }
if ($txt -is [byte[]]) { $txt = [Text.Encoding]::UTF8.GetString($txt) }
$nuevo = [regex]::Replace($txt, '"url"\s*:\s*("[^"]*"|null)', "`"url`": `"$UrlLista`"", 1)
[IO.File]::WriteAllText($inst, $nuevo, (New-Object System.Text.UTF8Encoding $false))
Push-Location $wk
npx --yes wrangler deploy --var "ARCHIVOS_URL:$Base"
if ($LASTEXITCODE -ne 0) { Pop-Location; Salir "Falló la publicación del worker." }
$tmpJson = Join-Path $env:TEMP 'copixts-instancias.json'
[IO.File]::WriteAllText($tmpJson, $nuevo, (New-Object System.Text.UTF8Encoding $false))
npx --yes wrangler kv key put "doc:instancias" --path "$tmpJson" --binding DATOS --remote
if ($LASTEXITCODE -ne 0) { Write-Host "  Aviso: no pude guardar la lista en los datos del panel; revisa la pestaña 'Servidor del evento'." -ForegroundColor Yellow }
Pop-Location

# 6) Comprobar los archivos grandes ya unidos
if ($grandes.Count) {
    Paso "Comprobando los archivos grandes"
    Start-Sleep 5
    foreach ($e in $lista) {
        if ($e.url -notlike "$Worker/grande/*") { continue }
        try { $r = Invoke-WebRequest $e.url -Method Head -UseBasicParsing -TimeoutSec 60 } catch { $r = $null }
        if ($r -and [int64]$r.Headers['Content-Length'] -eq $e.size) { Write-Host "  OK $($e.path)" -ForegroundColor Green }
        else { Write-Host "  X $($e.path)  (puede tardar un minuto en estar listo; si sigue fallando, avísale a Claude)" -ForegroundColor Yellow }
    }
}

Paso "LISTO"
Write-Host "  Lista de archivos: $UrlLista" -ForegroundColor Green
Write-Host "  Abre el launcher y dale a JUGAR: descargará todo solo."
Read-Host "Enter para cerrar"
