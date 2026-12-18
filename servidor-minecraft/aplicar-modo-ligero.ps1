# Copixts Co. - MODO LIGERO: quita los mods pesados del evento (servidor + launcher)
# Lee "Archivos Launcher\ligero-<evento>.json" (grupos de mods). Antes de tocar nada guarda un
# respaldo en "Respaldos-eventos\<fecha>_antes-del-modo-ligero". Con -Deshacer lo devuelve todo.
param([string]$Evento = 'biohazard', [switch]$Deshacer)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $dir
$host.UI.RawUI.WindowTitle = "Modo ligero - Copixts Co."
function Paso($t) { Write-Host ""; Write-Host "== $t" -ForegroundColor Cyan }
function Salir($t) { Write-Host $t -ForegroundColor Red; Read-Host "Enter para salir"; exit 1 }
function GuardarJson($ruta, $obj) {
    $txt = $obj | ConvertTo-Json -Depth 8
    [IO.File]::WriteAllText($ruta, $txt, (New-Object System.Text.UTF8Encoding $false))
}

$vivo = Get-CimInstance Win32_Process -Filter "Name='java.exe'" -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -like "*win_args.txt*" -or $_.ExecutablePath -like "$dir*" }
if ($vivo) { Salir "El servidor está encendido. Escribe 'stop' en su ventana, ciérrala y vuelve a abrir esto." }

$archivos  = Join-Path $dir 'Archivos Launcher'
$ligeroF   = Join-Path $archivos "ligero-$Evento.json"
$cdnF      = Join-Path $archivos "lista-cdn-$Evento.json"
$completaF = Join-Path $archivos "lista-cdn-$Evento.completa.json"
$mods      = Join-Path $dir 'mods'
$capitulos = Join-Path $dir 'config\ftbquests\quests\chapters'
$respaldos = Join-Path $dir 'Respaldos-eventos'

# Devuelve al servidor los mods y misiones de TODOS los modos ligeros aplicados antes
function Restaurar-Previos([switch]$Mostrar) {
    $n = 0
    foreach ($r in @(Get-ChildItem $respaldos -Directory -Filter '*_antes-del-modo-ligero' -ErrorAction SilentlyContinue)) {
        $q = Join-Path $r.FullName 'mods-quitados'
        if (Test-Path $q) {
            Get-ChildItem $q -Force | ForEach-Object {
                $d = Join-Path $mods $_.Name
                if (Test-Path -LiteralPath $d) { Remove-Item -LiteralPath $_.FullName -Recurse -Force } else { Move-Item -LiteralPath $_.FullName $d; $n++ }
                if ($Mostrar) { Write-Host "  + $($_.Name)" }
            }
        }
        $c = Join-Path $r.FullName 'capitulos'
        if (Test-Path $c) {
            Get-ChildItem $c -File | ForEach-Object { Move-Item -LiteralPath $_.FullName (Join-Path $capitulos $_.Name) -Force; if ($Mostrar) { Write-Host "  + misión $($_.Name)" } }
        }
    }
    return $n
}

if ($Deshacer) {
    Paso "Deshacer el modo ligero"
    $todos = @(Get-ChildItem $respaldos -Directory -Filter '*_antes-del-modo-ligero' -ErrorAction SilentlyContinue | Sort-Object Name -Descending)
    if (-not $todos.Count -and -not (Test-Path $completaF)) { Salir "No encuentro ningún modo ligero aplicado (Respaldos-eventos)." }
    $r = Read-Host "Se devuelven todos los mods, misiones y la lista completa del launcher. Escribe SI para seguir"
    if ($r -ne 'SI') { Salir "Cancelado. No se cambió nada." }
    $n = Restaurar-Previos -Mostrar
    Write-Host "  $n mods devueltos al servidor" -ForegroundColor Green
    if (Test-Path $completaF) { Copy-Item -LiteralPath $completaF $cdnF -Force; Remove-Item -LiteralPath $completaF -Force; Write-Host "  + lista completa del launcher restaurada" -ForegroundColor Green }
    $conMundo = $todos | Where-Object { Test-Path (Join-Path $_.FullName 'world') } | Select-Object -First 1
    if ($conMundo) {
        $r = Read-Host "¿Recuperar también el mundo de antes del modo ligero? (el mundo actual se guarda en ese respaldo como 'world-ligero-...') S/N"
        if ($r -match '^[sS]') {
            $actual = Join-Path $dir 'world'
            if (Test-Path $actual) { Move-Item -LiteralPath $actual (Join-Path $conMundo.FullName ("world-ligero-" + (Get-Date -Format 'yyyy-MM-dd_HH-mm'))) }
            Move-Item -LiteralPath (Join-Path $conMundo.FullName 'world') $actual
            Write-Host "  + mundo de antes recuperado" -ForegroundColor Green
        }
    }
    Remove-Item (Join-Path $dir 'MODO-LIGERO.txt') -Force -ErrorAction SilentlyContinue
    Paso "LISTO"
    Write-Host "  Ahora abre Archivos Launcher\PUBLICAR-ARCHIVOS.bat para que los jugadores vuelvan a tener todos los mods."
    Read-Host "Enter para cerrar"; exit 0
}

# =====================================================================
if (-not (Test-Path $ligeroF)) { Salir "Falta $ligeroF" }
if (-not (Test-Path $cdnF)) { Salir "Falta $cdnF" }
$L = Get-Content $ligeroF -Raw -Encoding UTF8 | ConvertFrom-Json

# 1) Qué se quita
$quitar = @{}; $mundoNuevo = $false; $caps = @()
Paso "Grupos del modo ligero"
foreach ($g in $L.grupos) {
    $n = @($g.mods).Count
    if ($g.activo) {
        Write-Host ("  [X] {0}  ({1} mods)" -f $g.nombre, $n) -ForegroundColor Green
        foreach ($m in $g.mods) { $quitar[$m] = $g.nombre }
        if ($g.mundo_nuevo) { $mundoNuevo = $true }
        foreach ($c in @($g.capitulos_misiones)) { if ($c) { $caps += $c } }
    } else {
        Write-Host ("  [ ] {0}  ({1} mods) - se conservan" -f $g.nombre, $n) -ForegroundColor DarkGray
    }
}
# Un mod que se quita pero que otro que se queda necesita, se conserva
do {
    $cambio = $false
    foreach ($m in @($quitar.Keys)) {
        $p = $L.necesitan.PSObject.Properties[$m]
        if (-not $p) { continue }
        foreach ($d in @($p.Value)) {
            if (-not $quitar.ContainsKey($d)) { $quitar.Remove($m); $cambio = $true; Write-Host "  (se conserva $m porque lo necesita $d)" -ForegroundColor Yellow; break }
        }
    }
} while ($cambio)

Write-Host ""
Write-Host "  Mods que se quitan: $($quitar.Count)  (los que no estén en el servidor solo se quitan de la lista de los jugadores)"
if ($caps.Count) { Write-Host "  Capítulos de misiones que se ocultan: $($caps -join ', ')" }
if ($mundoNuevo) {
    Write-Host "  MUNDO NUEVO: hay grupos que cambian la generación del mundo." -ForegroundColor Yellow
    Write-Host "  El mundo actual se guarda en el respaldo y el servidor crea uno nuevo al encenderlo." -ForegroundColor Yellow
}
Write-Host ""
$r = Read-Host "Escribe SI para aplicar (todo queda respaldado y se puede deshacer)"
if ($r -ne 'SI') { Salir "Cancelado. No se cambió nada." }

# Si ya había un modo ligero aplicado, primero se devuelve lo que se quitó (para aplicar los grupos de cero)
$previos = Restaurar-Previos
if ($previos) { Write-Host "  (se devolvieron $previos mods de un modo ligero anterior para aplicar los grupos de nuevo)" }
$enServidor = @($quitar.Keys | Where-Object { Test-Path -LiteralPath (Join-Path $mods $_) })
$yaHabiaMundoGuardado = [bool](Get-ChildItem $respaldos -Directory -Filter '*_antes-del-modo-ligero' -ErrorAction SilentlyContinue | Where-Object { Test-Path (Join-Path $_.FullName 'world') })

# 2) Respaldo
$resp = Join-Path $respaldos ((Get-Date -Format 'yyyy-MM-dd_HH-mm') + '_antes-del-modo-ligero')
Paso "Respaldo en Respaldos-eventos\$(Split-Path $resp -Leaf)"
New-Item -ItemType Directory (Join-Path $resp 'mods-quitados') -Force | Out-Null
New-Item -ItemType Directory (Join-Path $resp 'capitulos') -Force | Out-Null
Copy-Item -LiteralPath $cdnF (Join-Path $resp "lista-cdn-$Evento.json")
Copy-Item -LiteralPath $ligeroF (Join-Path $resp "ligero-$Evento.json")
Get-ChildItem $mods -File | Select-Object -ExpandProperty Name | Set-Content (Join-Path $resp 'mods-antes.txt') -Encoding UTF8
foreach ($f in @('server.properties')) { if (Test-Path $f) { Copy-Item $f $resp } }
Write-Host "  + lista del launcher, lista de mods y server.properties"

# 3) Servidor: mods
Paso "Quitando mods del servidor"
foreach ($m in $enServidor) {
    Move-Item -LiteralPath (Join-Path $mods $m) (Join-Path $resp "mods-quitados\$m") -Force
}
Write-Host "  - $($enServidor.Count) mods movidos a la carpeta del respaldo" -ForegroundColor Green
$cx = Join-Path $mods '.connector'
if ((@($quitar.Keys) -like 'Connector-*').Count -and (Test-Path $cx)) { Move-Item -LiteralPath $cx (Join-Path $resp 'mods-quitados\.connector') -Force; Write-Host "  - caché de Connector (Fabric) quitada" }

# 4) Misiones de cosas que ya no existen
foreach ($c in $caps) {
    $src = Join-Path $capitulos $c
    if (Test-Path -LiteralPath $src) { Move-Item -LiteralPath $src (Join-Path $resp "capitulos\$c") -Force; Write-Host "  - misión $c oculta" }
}

# 5) Mundo nuevo
if ($mundoNuevo -and $yaHabiaMundoGuardado) {
    Write-Host ""; Write-Host "  El mundo de antes del modo ligero ya está guardado; se conserva el mundo actual." -ForegroundColor DarkGray
} elseif ($mundoNuevo -and (Test-Path (Join-Path $dir 'world'))) {
    Paso "Guardando el mundo actual"
    Move-Item -LiteralPath (Join-Path $dir 'world') (Join-Path $resp 'world')
    Write-Host "  + world -> respaldo (el servidor creará uno nuevo)" -ForegroundColor Green
}

# 6) Lista del launcher (lo que descargan los jugadores)
Paso "Actualizando la lista del launcher"
if (-not (Test-Path $completaF)) { Copy-Item -LiteralPath $cdnF $completaF; Write-Host "  + copia de la lista completa: $(Split-Path $completaF -Leaf)" }
$doc = Get-Content $completaF -Raw -Encoding UTF8 | ConvertFrom-Json
$antes = @($doc.archivos).Count
$nuevos = New-Object System.Collections.ArrayList
foreach ($a in @($doc.archivos)) { if (-not $quitar.ContainsKey(($a.path -replace '^mods/', ''))) { [void]$nuevos.Add($a) } }
$qs = New-Object System.Collections.ArrayList
foreach ($q in @($doc.quitados)) { if ($q -and -not $qs.Contains($q)) { [void]$qs.Add($q) } }
foreach ($q in ($quitar.Keys | Sort-Object)) { if (-not $qs.Contains($q)) { [void]$qs.Add($q) } }
# se arma de nuevo como tabla simple (Windows PowerShell 5.1 a veces escribe mal los arreglos de objetos leídos)
$salida = [ordered]@{}
foreach ($p in $doc.PSObject.Properties) { $salida[$p.Name] = $p.Value }
$salida['quitados'] = [string[]]$qs.ToArray()
$salida['archivos'] = [object[]]$nuevos.ToArray()
GuardarJson $cdnF $salida
Write-Host "  $antes -> $($nuevos.Count) archivos que descarga el launcher" -ForegroundColor Green

@"
MODO LIGERO aplicado el $(Get-Date -Format 'yyyy-MM-dd HH:mm')
Respaldo: Respaldos-eventos\$(Split-Path $resp -Leaf)
Mods quitados: $($quitar.Count)
Para deshacer: DESHACER-MODO-LIGERO.bat
"@ | Set-Content (Join-Path $dir 'MODO-LIGERO.txt') -Encoding UTF8

Paso "LISTO. Ahora:"
Write-Host "  1) Abre Archivos Launcher\PUBLICAR-ARCHIVOS.bat  (los jugadores bajan la lista nueva y el launcher borra solo los mods que sobran)"
Write-Host "  2) Abre 2-INICIAR-SERVIDOR.bat"
if ($mundoNuevo) {
    Write-Host "  3) Mundo nuevo: en la consola del servidor escribe:" -ForegroundColor Yellow
    Write-Host "       worldborder set 3000"
    Write-Host "       chunky radius 1500"
    Write-Host "       chunky start"
    Write-Host "     (pregenera el mapa; tarda un rato, deja el servidor encendido hasta que diga 'Task finished')"
}
Read-Host "Enter para cerrar"
