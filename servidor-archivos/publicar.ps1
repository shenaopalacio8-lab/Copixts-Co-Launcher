# Copixts Co. - publica los archivos del evento para el launcher (Cloudflare Pages, gratis)
# - Mods y resource packs: se descargan directo de CurseForge/Modrinth (lista-cdn-<evento>.json)
# - Config, kubejs, tacz, etc.: se copian de tu instancia de CurseForge y se suben a Cloudflare
# - extras\<evento>\: archivos propios (pantalla de carga Copixts Co., skins...) que reemplazan a los del pack
# -SoloComprobar: solo mira si los mods se pueden descargar.   -Todo: los mira todos aunque ya se hayan comprobado hoy.
param([string]$Evento = 'biohazard', [string]$Instancia = '', [switch]$SoloComprobar, [switch]$Todo)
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
# (31-dic-2026) Antes, un solo corte de internet o que CurseForge frenara las consultas tiraba la publicación entera.
# Ahora: repite lo que falla, dice el motivo, recuerda lo ya comprobado y separa "el archivo ya no existe" (SÍ se para)
# de "no pude preguntar" (si ya se había publicado bien antes, sigue y avisa).
#   comprobado-<evento>.json     = memoria de los enlaces que ya respondieron bien (se puede borrar: se rehace sola)
#   ultima-comprobacion.txt      = resultado de la última vez, con el motivo de cada fallo (para mandárselo a Claude)
$memFile = Join-Path $dir "comprobado-$Evento.json"
$logFile = Join-Path $dir 'ultima-comprobacion.txt'
$sinBom  = New-Object System.Text.UTF8Encoding $false
function Ahora { [int64]([DateTime]::UtcNow - [DateTime]'1970-01-01').TotalSeconds }
function Pedir($url, $metodo) {
    # Devuelve @{ codigo; largo; tipo; error }. Siempre cierra la conexión (si no, se atascan de 2 en 2).
    $resp = $null
    try {
        $q = [Net.HttpWebRequest][Net.WebRequest]::Create($url)
        $q.Method = $metodo; $q.Timeout = 20000; $q.ReadWriteTimeout = 20000
        $q.UserAgent = 'CopixtsCoLauncher/1.0'; $q.AllowAutoRedirect = $true
        if ($metodo -eq 'GET') { $q.AddRange(0, 0) }
        $resp = $q.GetResponse()
        return @{ codigo = [int]$resp.StatusCode; largo = [int64]$resp.ContentLength; tipo = "$($resp.ContentType)"; error = '' }
    } catch {
        $x = $_.Exception
        while ($x -and -not ($x -is [Net.WebException]) -and $x.InnerException) { $x = $x.InnerException }
        $cod = 0
        if (($x -is [Net.WebException]) -and $x.Response) { $resp = $x.Response; $cod = [int]$resp.StatusCode }
        return @{ codigo = $cod; largo = -1; tipo = ''; error = "$($x.Message)" }
    } finally { if ($resp) { $resp.Close() } }
}
function Mirar($c) {
    # '' = bien.  'NO EXISTE...' o 'CAMBIO...' = problema real del archivo.  Otra cosa = no se pudo preguntar.
    $r = Pedir $c.url 'HEAD'
    if ($r.codigo -ne 200 -and $r.codigo -ne 404 -and $r.codigo -ne 410 -and $r.codigo -ne 429 -and $r.codigo -ne 0) { $r = Pedir $c.url 'GET' }
    if ($r.codigo -eq 206) { return '' }
    if ($r.codigo -eq 200) {
        if ($r.tipo -like 'text/html*') { return 'responde una página web en vez del archivo (antivirus, proxy o red que se mete en medio)' }
        if ($r.largo -gt 1 -and $r.largo -ne [int64]$c.size) { return "CAMBIO de tamaño: esperaba $($c.size) y ahora pesa $($r.largo)" }
        return ''
    }
    if ($r.codigo -eq 404 -or $r.codigo -eq 410) { return "NO EXISTE (error $($r.codigo)): lo quitaron de la página de mods" }
    if ($r.codigo -eq 429 -or $r.codigo -eq 403) { return "la página de mods no deja preguntar ahora (error $($r.codigo))" }
    if ($r.codigo -gt 0) { return "la página de mods falla ahora (error $($r.codigo))" }
    return "no hubo conexión: $($r.error)"
}
function HayInternet {
    foreach ($u in "$Worker/launcher/instancias.json", 'https://www.cloudflare.com/') {
        if ((Pedir $u 'GET').codigo -gt 0) { return $true }
    }
    return $false
}
# Memoria: clave = huella + enlace  ->  cuándo respondió bien por última vez
$memoria = @{}
if (Test-Path $memFile) {
    try { (Get-Content $memFile -Raw -Encoding UTF8 | ConvertFrom-Json).PSObject.Properties | ForEach-Object { $memoria[$_.Name] = [int64]$_.Value } } catch { $memoria = @{} }
}
if (-not $memoria.Count) {
    # Primera vez: lo que ya está en la última publicación pasó esta misma comprobación
    $ant = Join-Path $dir "publico\$Evento\archivos.json"
    if (Test-Path $ant) {
        try {
            $cuando = [int64]((Get-Item $ant).LastWriteTimeUtc - [DateTime]'1970-01-01').TotalSeconds
            $viejos = Get-Content $ant -Raw -Encoding UTF8 | ConvertFrom-Json
            foreach ($v in $viejos) { if ($v.url -match 'forgecdn\.net|modrinth\.com') { $memoria["$($v.hash)|$($v.url)"] = $cuando } }
        } catch { }
    }
}
function GuardarMemoria { [IO.File]::WriteAllText($memFile, ($memoria | ConvertTo-Json -Compress), $sinBom) }

$hoy = Ahora
$pend = @($cdn | Where-Object { $k = "$($_.hash)|$($_.url)"; $Todo -or -not $memoria.ContainsKey($k) -or ($hoy - $memoria[$k]) -gt 86400 })
$yaBien = $cdn.Count - $pend.Count
Paso "Comprobando $($cdn.Count) descargas directas (1-2 minutos)"
if ($yaBien) { Write-Host "  $yaBien ya se comprobaron en las últimas 24 horas; faltan $($pend.Count)" }
$motivos = @{}
$esperas = 0, 15, 45, 90
for ($ronda = 0; $ronda -lt $esperas.Count -and $pend.Count; $ronda++) {
    if ($ronda) {
        $graves = @($pend | Where-Object { $motivos[$_.path] -cmatch '^(NO EXISTE|CAMBIO)' })
        if ($ronda -ge 2 -and $graves.Count -eq $pend.Count) { break }   # ya se confirmó dos veces: repetir no lo arregla
        Write-Host "  $($pend.Count) sin respuesta. Espero $($esperas[$ronda]) segundos y las repito (intento $($ronda + 1) de $($esperas.Count))..." -ForegroundColor Yellow
        Start-Sleep $esperas[$ronda]
    }
    $quedan = @(); $seguidos = 0; $i = 0
    foreach ($c in $pend) {
        $i++
        if ($seguidos -ge 8) { $quedan += $c; if (-not $motivos[$c.path]) { $motivos[$c.path] = 'no se llegó a preguntar (la conexión ya estaba fallando)' }; continue }
        $m = Mirar $c
        if ($m) { $motivos[$c.path] = $m; $quedan += $c; if ($m -cmatch '^(NO EXISTE|CAMBIO)') { $seguidos = 0 } else { $seguidos++ } }
        else { $memoria["$($c.hash)|$($c.url)"] = Ahora; $motivos.Remove($c.path); $seguidos = 0 }
        if ($i % 50 -eq 0) { Write-Host "  $i de $($pend.Count)..." }
    }
    $pend = @($quedan)
    GuardarMemoria
}
# Resultado
$graves   = @($pend | Where-Object { $motivos[$_.path] -cmatch '^(NO EXISTE|CAMBIO)' })
$dudosos  = @($pend | Where-Object { $motivos[$_.path] -cnotmatch '^(NO EXISTE|CAMBIO)' })
$sinHist  = @($dudosos | Where-Object { -not $memoria.ContainsKey("$($_.hash)|$($_.url)") })
$log = @("Comprobación de descargas del evento '$Evento' - $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')", "Bien: $($cdn.Count - $pend.Count) de $($cdn.Count)", "Con problema real: $($graves.Count)", "Sin poder preguntar: $($dudosos.Count)", '')
foreach ($c in $pend) { $log += "X $($c.path)"; $log += "    $($motivos[$c.path])"; $log += "    $($c.url)" }
[IO.File]::WriteAllLines($logFile, [string[]]$log, (New-Object System.Text.UTF8Encoding $true))

if ($graves.Count) {
    $graves | ForEach-Object { Write-Host "  X $($_.path)" -ForegroundColor Red; Write-Host "      $($motivos[$_.path])" -ForegroundColor Red }
    Salir "ESTADO: MAL. Esos $($graves.Count) archivos ya no se pueden descargar. No se publicó nada (lo de antes sigue igual).`nMándale a Claude el archivo ultima-comprobacion.txt"
}
if ($dudosos.Count) {
    Write-Host "  $($dudosos.Count) no respondieron. Motivos:" -ForegroundColor Yellow
    $dudosos | Group-Object { $motivos[$_.path] } | Sort-Object Count -Descending | Select-Object -First 4 | ForEach-Object { Write-Host "    $($_.Count) x $($_.Name)" -ForegroundColor Yellow }
    if (-not (HayInternet)) {
        Salir "ESTADO: TU PC ESTÁ SIN INTERNET (o se corta). Los mods están bien. No se publicó nada (lo de antes sigue igual).`nRevisa el wifi o el cable y vuelve a abrir este .bat: seguirá donde quedó."
    }
    if ($sinHist.Count) {
        $sinHist | Select-Object -First 15 | ForEach-Object { Write-Host "  ? $($_.path)" -ForegroundColor Yellow }
        Salir "ESTADO: FALTA COMPROBAR. $($sinHist.Count) archivos nuevos no se han podido comprobar nunca. No se publicó nada (lo de antes sigue igual).`nEspera unos minutos y vuelve a abrir este .bat: seguirá donde quedó."
    }
    Write-Host "  AVISO: sigo adelante, porque esos $($dudosos.Count) ya se publicaron bien antes y no han cambiado." -ForegroundColor Yellow
} else { Write-Host "  todas bien" -ForegroundColor Green }
if ($SoloComprobar) { Write-Host "ESTADO: BIEN (solo comprobar, no se publicó nada)" -ForegroundColor Green; Read-Host "Enter para cerrar"; exit 0 }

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
# Si se corta el internet a mitad, repite: lo que ya subió no se vuelve a subir
for ($v = 1; $v -le 3; $v++) {
    npx --yes wrangler pages deploy $pub --project-name $Proyecto --branch main --commit-dirty=true
    if ($LASTEXITCODE -eq 0) { break }
    if ($v -lt 3) { Write-Host "  La subida se cortó. Espero 20 segundos y sigo (intento $($v + 1) de 3)..." -ForegroundColor Yellow; Start-Sleep 20 }
}
if ($LASTEXITCODE -ne 0) { Salir "ESTADO: MAL. Falló la subida 3 veces. Lo publicado antes sigue igual. Vuelve a abrir este .bat: seguirá donde quedó." }

# 5) Apuntar el launcher a la nueva lista, respetando lo que se haya cambiado en el panel
$UrlLista = "$Base/$Evento/archivos.json"
$wk = Join-Path (Split-Path $dir -Parent) 'Servidor Launcher Copixts'
$inst = Join-Path $wk 'predeterminado\instancias.json'
Paso "Actualizando el servidor del launcher"
$txt = $null
for ($v = 1; $v -le 3 -and -not $txt; $v++) {
    try { $txt = (Invoke-WebRequest "$Worker/launcher/instancias.json" -UseBasicParsing -TimeoutSec 30).Content } catch { Start-Sleep 5 }
}
if (-not $txt) {
    $txt = [IO.File]::ReadAllText($inst)
    # Sin poder leer lo del panel no se sobrescribe: se perdería lo que hayas cambiado allí
    if ($txt.Contains($UrlLista)) {
        Write-Host "  AVISO: no pude leer el panel (internet). Los archivos SÍ se subieron y el launcher ya los ve; no toqué el panel." -ForegroundColor Yellow
        Paso "LISTO"; Read-Host "Enter para cerrar"; exit 0
    }
}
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

Paso "LISTO - ESTADO: BIEN"
Write-Host "  Lista de archivos: $UrlLista" -ForegroundColor Green
Write-Host "  Abre el launcher y dale a JUGAR: descargará todo solo."
Read-Host "Enter para cerrar"
