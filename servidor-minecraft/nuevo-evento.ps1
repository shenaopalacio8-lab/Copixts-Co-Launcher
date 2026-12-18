# Copixts Co. - NUEVO EVENTO: deja el servidor listo para cualquier versión de Minecraft + Forge.
# Antes de cambiar nada guarda TODO el evento actual (mods, config, mundo, Forge, listas del launcher
# y ajustes del panel) en "Respaldos-eventos\<fecha>_<evento>_<minecraft>-forge-<versión>".
# Se quedan en su sitio las herramientas (.bat/.ps1), el panel, la página web, los archivos del launcher,
# los admins, la whitelist, los baneos, el EULA y la RAM (user_jvm_args.txt).
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $dir
$host.UI.RawUI.WindowTitle = "Nuevo evento - Copixts Co."
$Worker = 'https://copixts-launcher.shenaopalacio8.workers.dev'
$respaldos = Join-Path $dir 'Respaldos-eventos'
function Paso($t) { Write-Host ""; Write-Host "== $t" -ForegroundColor Cyan }
function Aviso($t) { Write-Host $t -ForegroundColor Yellow }
function Salir($t) { Write-Host $t -ForegroundColor Red; Read-Host "Enter para salir"; exit 1 }

# Lo que NUNCA se mueve (se queda para el próximo evento)
$SeQuedan = @(
    'Archivos Launcher', 'Servidor Launcher Copixts', 'Pagina Web', 'Respaldos-eventos',
    'eula.txt', 'ops.json', 'whitelist.json', 'banned-players.json', 'banned-ips.json', 'usercache.json',
    'server-icon.png', 'user_jvm_args.txt', 'server.properties', 'LEEME.txt', 'Cosas necesarias para el servidor.txt'
)
function SeQueda($nombre) {
    if ($SeQuedan -contains $nombre) { return $true }
    if ($nombre -match '\.(bat|ps1)$') { return $true }   # todas las herramientas
    return $false
}

function Leer-Version {
    $V = [ordered]@{ evento = 'Biohazard'; minecraft = '1.20.1'; forge = ''; java = '17'; lista = 'biohazard' }
    $vf = Join-Path $dir 'VERSION-SERVIDOR.txt'
    if (Test-Path $vf) { foreach ($l in Get-Content $vf) { if ($l -match '^\s*([a-z]+)\s*=\s*(.+?)\s*$') { $V[$Matches[1]] = $Matches[2] } } }
    elseif (-not (Test-Path (Join-Path $dir 'mods'))) { $V.evento = '(vacío)' }
    if (-not $V.forge -and (Test-Path (Join-Path $dir 'VERSION-FORGE.txt'))) { $V.forge = (Get-Content (Join-Path $dir 'VERSION-FORGE.txt') -Raw).Trim() }
    return $V
}
function Servidor-Apagado {
    $vivo = Get-CimInstance Win32_Process -Filter "Name='java.exe'" -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -like "*win_args.txt*" -or $_.ExecutablePath -like "$dir*" }
    if ($vivo) { Salir "El servidor está encendido. Escribe 'stop' en su ventana, ciérrala y vuelve a abrir esto." }
}
function Nombre-Limpio($t) { return (($t -replace '[^\w\.\- ]', '') -replace '\s+', '-').Trim('-') }
function Num-Version($v) { $p = @($v.Split('.') | ForEach-Object { [int]$_ }); while ($p.Count -lt 3) { $p += 0 }; return $p[0] * 10000 + $p[1] * 100 + $p[2] }
function Java-Para($mc) { if ((Num-Version $mc) -ge (Num-Version '1.20.5')) { return '21' } else { return '17' } }

function Promos { return (Invoke-RestMethod 'https://files.minecraftforge.net/net/minecraftforge/forge/promotions_slim.json' -TimeoutSec 30).promos }
function Versiones-Forge($mc) {
    $x = [xml](Invoke-WebRequest 'https://maven.minecraftforge.net/net/minecraftforge/forge/maven-metadata.xml' -UseBasicParsing -TimeoutSec 60).Content
    return @($x.metadata.versioning.versions.version | Where-Object { $_ -like "$mc-*" } | ForEach-Object { $_.Substring($mc.Length + 1) })
}

# Guarda todo el evento actual en Respaldos-eventos y deja la carpeta solo con las herramientas
function Guardar-EventoActual($etiqueta) {
    $V = Leer-Version
    $nombre = '{0}_{1}_{2}-forge-{3}{4}' -f (Get-Date -Format 'yyyy-MM-dd_HH-mm'), (Nombre-Limpio $V.evento), $V.minecraft, $V.forge, $etiqueta
    $dest = Join-Path $respaldos $nombre
    New-Item -ItemType Directory $dest -Force | Out-Null
    Paso "Guardando el evento actual en Respaldos-eventos\$nombre"
    $n = 0
    Get-ChildItem $dir -Force | ForEach-Object {
        if (SeQueda $_.Name) { return }
        Move-Item -LiteralPath $_.FullName (Join-Path $dest $_.Name)
        $n++
    }
    # copias de lo que se queda pero conviene tener junto al evento
    foreach ($f in 'server.properties', 'user_jvm_args.txt', 'ops.json', 'whitelist.json') {
        if (Test-Path (Join-Path $dir $f)) { Copy-Item (Join-Path $dir $f) $dest }
    }
    $la = Join-Path $dest '_launcher'
    New-Item -ItemType Directory $la -Force | Out-Null
    Get-ChildItem (Join-Path $dir 'Archivos Launcher') -Filter '*.json' -File -ErrorAction SilentlyContinue | Copy-Item -Destination $la
    $pa = Join-Path $dest '_panel'
    New-Item -ItemType Directory $pa -Force | Out-Null
    foreach ($doc in 'config', 'instancias', 'noticias') {
        try { Invoke-WebRequest "$Worker/launcher/$doc.json" -UseBasicParsing -TimeoutSec 20 -OutFile (Join-Path $pa "$doc.json") } catch { }
    }
    @"
evento=$($V.evento)
minecraft=$($V.minecraft)
forge=$($V.forge)
guardado=$(Get-Date -Format 'yyyy-MM-dd HH:mm')
motivo=$etiqueta
"@ | Set-Content (Join-Path $dest 'EVENTO.txt') -Encoding UTF8
    Write-Host "  + $n carpetas/archivos movidos, listas del launcher y ajustes del panel copiados" -ForegroundColor Green
    return $dest
}

function Instalar-ModsBase($mc, $carpetaMods) {
    # Mods solo de servidor que siempre queremos: Chunky (pregenerar) y Simple Backups (respaldos cada hora)
    foreach ($m in @(@{ id = 'fALzjamp'; n = 'Chunky' }, @{ id = 'fzSKSXVK'; n = 'Simple Backups' })) {
        try {
            $q = "https://api.modrinth.com/v2/project/$($m.id)/version?loaders=%5B%22forge%22%5D&game_versions=%5B%22$mc%22%5D"
            $vs = @(Invoke-RestMethod $q -UserAgent 'CopixtsCo-Servidor/1.0' -TimeoutSec 30)
            $v = @($vs | Where-Object { $_.version_type -eq 'release' }) + $vs | Select-Object -First 1
            if (-not $v) { Aviso "  $($m.n) no tiene versión para Minecraft $mc (se omite)"; continue }
            $f = @($v.files | Where-Object { $_.primary }) + @($v.files) | Select-Object -First 1
            $dest = Join-Path $carpetaMods $f.filename
            Invoke-WebRequest $f.url -OutFile $dest -UseBasicParsing -TimeoutSec 120
            if ((Get-FileHash $dest -Algorithm SHA1).Hash.ToLower() -ne $f.hashes.sha1) { Remove-Item $dest -Force; throw 'archivo dañado' }
            Write-Host "  + $($f.filename)" -ForegroundColor Green
        } catch { Aviso "  No pude instalar $($m.n): $($_.Exception.Message)" }
    }
}

# ======================================================================
function Menu-Versiones {
    Paso "Versiones de Minecraft con Forge (desde 1.17)"
    $pr = Promos
    $mcs = @{}
    foreach ($k in $pr.PSObject.Properties.Name) { if ($k -match '^(\d+\.\d+(\.\d+)?)-(latest|recommended)$') { $mcs[$Matches[1]] = $true } }
    $lista = $mcs.Keys | Where-Object { (Num-Version $_) -ge (Num-Version '1.17') } | Sort-Object { Num-Version $_ } -Descending
    foreach ($m in $lista) {
        $rec = $pr."$m-recommended"; $lat = $pr."$m-latest"
        Write-Host ("  Minecraft {0,-8} Forge recomendado: {1,-10} más nuevo: {2,-10} Java {3}" -f $m, ($(if ($rec) { $rec } else { '-' })), $lat, (Java-Para $m))
    }
}

function Menu-NuevoEvento {
    Servidor-Apagado
    $actual = Leer-Version
    Paso "Evento nuevo"
    Write-Host "  Ahora mismo: $($actual.evento) (Minecraft $($actual.minecraft), Forge $($actual.forge))"
    $pr = Promos
    $mc = (Read-Host "Versión de Minecraft (ej. 1.20.1, 1.21.1)").Trim()
    if ((Num-Version $mc) -lt (Num-Version '1.17')) { Salir "Solo se admiten versiones 1.17 o más nuevas." }
    $todas = Versiones-Forge $mc
    if (-not $todas.Count) { Salir "Forge no tiene versiones para Minecraft $mc." }
    $rec = $pr."$mc-recommended"; $lat = $pr."$mc-latest"; if (-not $lat) { $lat = $todas[-1] }
    $def = $(if ($rec) { $rec } else { $lat })
    Write-Host "  Forge para $mc -> recomendado: $(if ($rec) { $rec } else { '(no hay)' })   más nuevo: $lat   (hay $($todas.Count) versiones)"
    $fv = (Read-Host "Versión de Forge (Enter = $def)").Trim()
    if (-not $fv) { $fv = $def }
    if ($todas -notcontains $fv) { Salir "Forge $fv no existe para Minecraft $mc." }
    $ev = (Read-Host "Nombre del evento (ej. Biohazard 2)").Trim()
    if (-not $ev) { $ev = "Evento $mc" }
    $lista = (Nombre-Limpio $ev).ToLower()
    $mismoMc = ($mc -eq $actual.minecraft)
    $conservarMods = $false; $conservarMundo = $false
    if ($mismoMc -and (Test-Path (Join-Path $dir 'mods'))) {
        $conservarMods = ((Read-Host "Es el mismo Minecraft. ¿Conservar los mods y la config actuales? S/N") -match '^[sS]')
        if ($conservarMods) { $conservarMundo = ((Read-Host "¿Conservar también el mundo? S/N") -match '^[sS]') }
    }
    $java = Java-Para $mc
    Write-Host ""
    Write-Host "  RESUMEN" -ForegroundColor White
    Write-Host "   Evento nuevo:  $ev  (lista del launcher: $lista)"
    Write-Host "   Minecraft $mc  + Forge $fv  + Java $java"
    Write-Host "   Mods/config:   $(if ($conservarMods) { 'se copian del evento actual' } else { 'carpeta vacía (pones los del modpack nuevo)' })"
    Write-Host "   Mundo:         $(if ($conservarMundo) { 'se copia el actual' } else { 'nuevo' })"
    Write-Host "   Respaldo:      TODO el evento actual se guarda en Respaldos-eventos (se puede volver con la opción 4)"
    Write-Host ""
    if ((Read-Host "Escribe SI para continuar") -ne 'SI') { Salir "Cancelado. No se cambió nada." }

    $resp = Guardar-EventoActual ''
    if ($conservarMods) {
        Paso "Copiando mods y configuración del evento anterior"
        foreach ($c in 'mods', 'config', 'defaultconfigs', 'kubejs', 'scripts', 'tacz') {
            $s = Join-Path $resp $c
            if (Test-Path $s) { Copy-Item -LiteralPath $s (Join-Path $dir $c) -Recurse; Write-Host "  + $c" }
        }
        if ($conservarMundo -and (Test-Path (Join-Path $resp 'world'))) { Copy-Item -LiteralPath (Join-Path $resp 'world') (Join-Path $dir 'world') -Recurse; Write-Host "  + world" }
    } else {
        New-Item -ItemType Directory (Join-Path $dir 'mods') -Force | Out-Null
        New-Item -ItemType Directory (Join-Path $dir 'config') -Force | Out-Null
        # nuestros ajustes de respaldos y anti-trampas
        foreach ($c in 'simplebackups-common.toml', 'ezac-common.toml') {
            $s = Join-Path $resp "config\$c"; if (Test-Path $s) { Copy-Item $s (Join-Path $dir "config\$c") }
        }
    }
    # Java de la versión correcta: si coincide, se reutiliza el que ya estaba
    $jOld = Join-Path $resp 'java'
    if ((Test-Path $jOld) -and (Test-Path (Join-Path $jOld 'release')) -and ((Get-Content (Join-Path $jOld 'release') -Raw) -match "JAVA_VERSION=`"$java[\.`"]")) {
        Copy-Item -LiteralPath $jOld (Join-Path $dir 'java') -Recurse
    }
    @"
evento=$ev
minecraft=$mc
forge=$fv
java=$java
lista=$lista
"@ | Set-Content (Join-Path $dir 'VERSION-SERVIDOR.txt') -Encoding ASCII
    Set-Content (Join-Path $dir 'VERSION-FORGE.txt') $fv -Encoding ASCII

    Paso "Instalando Java $java y Forge $mc-$fv"
    & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $dir 'instalar.ps1') | Out-Host
    if (-not (Test-Path (Join-Path $dir "libraries\net\minecraftforge\forge\$mc-$fv\win_args.txt"))) {
        Salir "La instalación no terminó bien. Tu evento anterior está intacto en:`n$resp`nPuedes volver con NUEVO-EVENTO.bat -> opción 4."
    }
    if (-not $conservarMods) { Paso "Mods base del servidor"; Instalar-ModsBase $mc (Join-Path $dir 'mods') }

    Paso "LISTO: servidor $ev (Minecraft $mc, Forge $fv)"
    Write-Host "  Siguientes pasos:"
    Write-Host "   1) Copia los mods del modpack nuevo (versión servidor) a la carpeta 'mods'."
    Write-Host "   2) En CurseForge instala el modpack y genera la lista del launcher:"
    Write-Host "        python Archivos Launcher\generar-lista-cdn.py `"...\minecraftinstance.json`" $lista"
    Write-Host "      y publícala con  Archivos Launcher\PUBLICAR-ARCHIVOS.bat $lista"
    Write-Host "   3) En el panel (pestaña 'Servidor del evento') pon Minecraft $mc y Forge $fv."
    Write-Host "   4) Abre 2-INICIAR-SERVIDOR.bat. Para pregenerar el mapa: worldborder set 3000 / chunky radius 1500 / chunky start"
    Write-Host "  (Todo esto está explicado en 'Cosas necesarias para el servidor.txt', sección Nuevo evento.)"
}

function Menu-MundoNuevo {
    Servidor-Apagado
    $w = Join-Path $dir 'world'
    if (-not (Test-Path $w)) { Salir "No hay mundo; el servidor creará uno al encenderse." }
    if ((Read-Host "El mundo actual se guarda en Respaldos-eventos y el servidor creará uno nuevo (mismos mods). Escribe SI") -ne 'SI') { Salir "Cancelado." }
    $V = Leer-Version
    $dest = Join-Path $respaldos ('{0}_{1}_mundo' -f (Get-Date -Format 'yyyy-MM-dd_HH-mm'), (Nombre-Limpio $V.evento))
    New-Item -ItemType Directory $dest -Force | Out-Null
    Move-Item -LiteralPath $w (Join-Path $dest 'world')
    Paso "LISTO. Mundo guardado en Respaldos-eventos\$(Split-Path $dest -Leaf)"
    Write-Host "  Abre 2-INICIAR-SERVIDOR.bat y en la consola: worldborder set 3000 / chunky radius 1500 / chunky start"
}

function Menu-Volver {
    Servidor-Apagado
    $evs = @(Get-ChildItem $respaldos -Directory -ErrorAction SilentlyContinue | Where-Object { Test-Path (Join-Path $_.FullName 'EVENTO.txt') } | Sort-Object Name -Descending)
    if (-not $evs.Count) { Salir "No hay eventos guardados en Respaldos-eventos." }
    Paso "Eventos guardados"
    for ($i = 0; $i -lt $evs.Count; $i++) { Write-Host ("  {0}) {1}" -f ($i + 1), $evs[$i].Name) }
    $n = [int](Read-Host "Número del evento a recuperar (0 = cancelar)")
    if ($n -lt 1 -or $n -gt $evs.Count) { Salir "Cancelado." }
    $src = $evs[$n - 1].FullName
    if ((Read-Host "El evento actual también se guarda antes de recuperar '$($evs[$n-1].Name)'. Escribe SI") -ne 'SI') { Salir "Cancelado." }
    $guardado = Guardar-EventoActual '_antes-de-volver'
    Paso "Recuperando $($evs[$n-1].Name)"
    Get-ChildItem $src -Force | ForEach-Object {
        if ($_.Name -in '_launcher', '_panel', 'EVENTO.txt') { return }
        if (SeQueda $_.Name) { return }      # copias de server.properties, ops... (las actuales se quedan)
        Move-Item -LiteralPath $_.FullName (Join-Path $dir $_.Name)
    }
    Rename-Item -LiteralPath (Join-Path $src 'EVENTO.txt') 'EVENTO-ya-recuperado.txt' -ErrorAction SilentlyContinue
    $la = Join-Path $src '_launcher'
    if (Test-Path $la) {
        Get-ChildItem $la -Filter 'lista-cdn-*.json' -File | ForEach-Object { Copy-Item $_.FullName (Join-Path $dir "Archivos Launcher\$($_.Name)") -Force }
        Write-Host "  + listas del launcher recuperadas" -ForegroundColor Green
    }
    $V = Leer-Version
    Paso "LISTO: $($V.evento) (Minecraft $($V.minecraft), Forge $($V.forge))"
    Write-Host "  1) Publica los archivos del launcher:  Archivos Launcher\PUBLICAR-ARCHIVOS.bat $($V.lista)"
    Write-Host "  2) En el panel pon Minecraft $($V.minecraft) y Forge $($V.forge) (los ajustes que tenía están en"
    Write-Host "     $src\_panel)."
    Write-Host "  3) Abre 2-INICIAR-SERVIDOR.bat"
    Write-Host "  (El evento que tenías antes quedó guardado en $guardado)"
}

# ======================================================================
while ($true) {
    $V = Leer-Version
    Write-Host ""
    Write-Host "=============================================" -ForegroundColor White
    Write-Host "   COPIXTS CO. - Eventos del servidor" -ForegroundColor White
    Write-Host "   Actual: $($V.evento)  (Minecraft $($V.minecraft), Forge $($V.forge))" -ForegroundColor White
    Write-Host "=============================================" -ForegroundColor White
    Write-Host "  1) Ver versiones de Minecraft y Forge disponibles"
    Write-Host "  2) Preparar un EVENTO NUEVO (elegir Minecraft + Forge; guarda todo el actual)"
    Write-Host "  3) Solo MUNDO NUEVO (mismos mods; guarda el mundo actual)"
    Write-Host "  4) VOLVER a un evento guardado"
    Write-Host "  5) Salir"
    $o = Read-Host "Opción"
    try {
        switch ($o) {
            '1' { Menu-Versiones }
            '2' { Menu-NuevoEvento; Read-Host "Enter para volver al menú" | Out-Null }
            '3' { Menu-MundoNuevo; Read-Host "Enter para volver al menú" | Out-Null }
            '4' { Menu-Volver; Read-Host "Enter para volver al menú" | Out-Null }
            '5' { exit 0 }
        }
    } catch {
        Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
        Write-Host "Si a medias se movieron cosas, todo está en la carpeta Respaldos-eventos." -ForegroundColor Yellow
    }
}
