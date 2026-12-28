# Copixts Co. - inicia el servidor, hace un respaldo del mundo antes de cada arranque
# y evita que el PC se suspenda mientras está encendido
#  -Pruebas (PRUEBAS-SOLO-STAFF.bat): abre el MUNDO DE PRUEBAS (carpeta mundo-pruebas), solo entran los OP.
param([switch]$Pruebas)
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $dir
$ProgressPreference = 'SilentlyContinue'
$java = Join-Path $dir 'java\bin\java.exe'
# Versión del servidor: VERSION-SERVIDOR.txt (la escribe NUEVO-EVENTO.bat). Si no existe, es el Biohazard original.
$V = @{ evento = 'Biohazard'; minecraft = '1.20.1'; forge = ''; lista = 'biohazard' }
$vf = Join-Path $dir 'VERSION-SERVIDOR.txt'
if (Test-Path $vf) { foreach ($l in Get-Content $vf) { if ($l -match '^\s*([a-z]+)\s*=\s*(.+?)\s*$') { $V[$Matches[1]] = $Matches[2] } } }
if (-not $V.forge -and (Test-Path (Join-Path $dir 'VERSION-FORGE.txt'))) { $V.forge = (Get-Content (Join-Path $dir 'VERSION-FORGE.txt') -Raw).Trim() }
$mc = $V.minecraft; $forge = $V.forge
$winArgs = "libraries/net/minecraftforge/forge/$mc-$forge/win_args.txt"
if (-not (Test-Path $java) -or -not (Test-Path $winArgs)) {
    Write-Host "Falta instalar: abre primero 1-INSTALAR.bat" -ForegroundColor Red; Read-Host "Enter para salir"; exit
}

# ---------- Respaldos ----------
$respaldos = Join-Path $dir 'Respaldos-mundo'
$alIniciar = Join-Path $respaldos 'al-iniciar'
New-Item -ItemType Directory (Join-Path $respaldos 'automaticos') -Force | Out-Null
New-Item -ItemType Directory $alIniciar -Force | Out-Null
$GuardarAlIniciar = 3   # cuántos respaldos "al iniciar" se guardan (el mundo de 5000x5000 pesa varios GB)

# Mods que van SOLO en el servidor (o que el servidor exige): se descargan solos la primera vez
#  - Simple Backups: respaldos automáticos cada hora
#  - ezac (Trusted Clients): anti-trampas; revisa los mods y paquetes de texturas de cada jugador
$modsServidor = @(
    @{ n = 'SimpleBackups-1.20.1-3.1.24.jar'; u = 'https://cdn.modrinth.com/data/fzSKSXVK/versions/27zw3anx/SimpleBackups-1.20.1-3.1.24.jar'; h = 'dcbb71212dd474e160152d12c37b807e580f5043' },
    # El anti-trampas exige que el jugador también lo tenga: solo se instala cuando el launcher ya lo
    # reparte (está en la lista publicada con PUBLICAR-ARCHIVOS.bat). Si no, nadie podría entrar.
    @{ n = 'ezac-0.3.2.jar'; u = 'https://cdn.modrinth.com/data/G2Z02IvF/versions/dYyKLvaf/ezac-0.3.2.jar'; h = 'e3b44efcba514823fd685024e99aaa15758b6fea'; publicado = 'ezac-0.3.2.jar' },
    # Zombis "como en Cursed Walking" (18/12/2026): Zombie Awareness (te rastrean por sangre, ruido y luz)
    # y su librería CoroUtil. También los necesita el jugador, así que igual que el anti-trampas:
    # se instalan cuando el launcher ya los reparte.
    @{ n = 'coroutil-forge-1.20.1-1.3.7.jar'; u = 'https://edge.forgecdn.net/files/5096/38/coroutil-forge-1.20.1-1.3.7.jar'; h = '7f5f0b62a638b6053c95919cbe8c2bea2e0c93d0'; publicado = 'coroutil-forge-1.20.1-1.3.7.jar' },
    @{ n = 'zombieawareness-1.20.1-1.13.1.jar'; u = 'https://cdn.modrinth.com/data/mMTOWOaA/versions/vmo9rLxO/zombieawareness-1.20.1-1.13.1.jar'; h = '173c30c8918da57be9398b3687ea19a81455c2c1'; publicado = 'zombieawareness-1.20.1-1.13.1.jar' }
)
if ($mc -ne '1.20.1') {
    # Otra versión de Minecraft (evento nuevo): se buscan en Modrinth las versiones que correspondan
    function Mod-Modrinth($id, [switch]$Publicado) {
        try {
            $q = "https://api.modrinth.com/v2/project/$id/version?loaders=%5B%22forge%22%5D&game_versions=%5B%22$mc%22%5D"
            $vs = Invoke-RestMethod $q -UserAgent 'CopixtsCo-Servidor/1.0' -TimeoutSec 30
            $v = @($vs | Where-Object { $_.version_type -eq 'release' }) + @($vs) | Select-Object -First 1
            if (-not $v) { return $null }
            $f = @($v.files | Where-Object { $_.primary }) + @($v.files) | Select-Object -First 1
            $r = @{ n = $f.filename; u = $f.url; h = $f.hashes.sha1 }
            if ($Publicado) { $r.publicado = $f.filename }
            return $r
        } catch { return $null }
    }
    $modsServidor = @()
    $sb = Mod-Modrinth 'fzSKSXVK'; if ($sb) { $modsServidor += $sb } else { Write-Host "Simple Backups no tiene versión para Minecraft $mc (no habrá respaldos cada hora)." -ForegroundColor Yellow }
    $ac = Mod-Modrinth 'G2Z02IvF' -Publicado; if ($ac) { $modsServidor += $ac }
}
$listaPublicada = $null
foreach ($m in $modsServidor) {
    $dest = Join-Path $dir "mods\$($m.n)"
    if (Test-Path $dest) { continue }
    if ($m.publicado) {
        if ($null -eq $listaPublicada) {
            try { $listaPublicada = (Invoke-WebRequest "https://copixts-archivos.pages.dev/$($V.lista)/archivos.json" -UseBasicParsing -TimeoutSec 30).Content } catch { $listaPublicada = '' }
        }
        if ($listaPublicada -notlike "*$($m.publicado)*") {
            Write-Host "$($m.n) (también lo necesitan los jugadores) se instalará cuando publiques los archivos del launcher con PUBLICAR-ARCHIVOS.bat." -ForegroundColor Yellow
            continue
        }
    }
    Write-Host "Instalando $($m.n)..." -ForegroundColor Cyan
    try {
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        Invoke-WebRequest $m.u -OutFile $dest -UseBasicParsing -TimeoutSec 120
        if ((Get-FileHash $dest -Algorithm SHA1).Hash.ToLower() -ne $m.h) { Remove-Item $dest -Force; throw "archivo dañado" }
        Write-Host "  + listo" -ForegroundColor Green
    } catch {
        Write-Host "  No se pudo descargar ($($_.Exception.Message)). El servidor arranca igual; se reintenta la próxima vez." -ForegroundColor Yellow
    }
}

# Terreno del evento: las ciudades grandes (Lost Cities) solo se encienden en los mundos que llevan copixts-terreno, y el
# mundo nuevo nace siempre con la misma semilla (2027), porque las ciudades están colocadas en sitios llanos de esa semilla.
$SemillaTerreno = '2027'
function Ajustar-Terreno($con, $nuevo) {
    $utf8 = New-Object Text.UTF8Encoding $false
    try {
        $f = Join-Path $dir 'config\lostcities\common.toml'
        if (Test-Path $f) {
            $t = [IO.File]::ReadAllText($f)
            $lista = if ($con) { '["lostcities:lostcity=default", "minecraft:overworld=copixts"]' } else { '["lostcities:lostcity=default"]' }
            $n = [regex]::Replace($t, 'dimensionsWithProfiles\s*=\s*\[[^\]]*\]', "dimensionsWithProfiles = $lista")
            if ($n -ne $t) { [IO.File]::WriteAllText($f, $n, $utf8) }
        }
        $p = Join-Path $dir 'server.properties'
        if ($con -and $nuevo -and (Test-Path $p)) {
            $t = [IO.File]::ReadAllText($p)
            $n = [regex]::Replace($t, '(?m)^level-seed=[^\r\n]*', "level-seed=$SemillaTerreno")
            if ($n -ne $t) { [IO.File]::WriteAllText($p, $n, $utf8) }
            Write-Host "  + mundo nuevo con el terreno del evento (lomas suaves, ciudades grandes)" -ForegroundColor Green
        }
    } catch { Write-Host "  OJO: no pude ajustar el terreno del evento: $($_.Exception.Message)" -ForegroundColor Yellow }
}

# Datapacks propios del evento (sala de espera copixts:lobby, etc.): carpeta datapacks-evento\<nombre>
# Se copian al mundo en cada arranque, así también los tiene un mundo nuevo (NUEVO-EVENTO).
function Copiar-DatapacksEvento {
    $origen = Join-Path $dir 'datapacks-evento'
    if (-not (Test-Path $origen)) { return }
    $nivel = 'world'
    $props = Join-Path $dir 'server.properties'
    if (Test-Path $props) { foreach ($l in Get-Content $props) { if ($l -match '^\s*level-name\s*=\s*(.+?)\s*$') { $nivel = $Matches[1] } } }
    $destino = Join-Path $dir "$nivel\datapacks"
    New-Item -ItemType Directory $destino -Force | Out-Null
    # TERRENO DEL EVENTO (copixts-terreno, 28/12/2026): solo para mundos NUEVOS o que ya nacieron con él. A un mundo hecho
    # con el terreno de antes no se le pone: quedarían cortes entre lo viejo y lo nuevo.
    $terreno = (Test-Path (Join-Path $origen 'copixts-terreno')) -and
        ((-not (Test-Path (Join-Path $dir "$nivel\level.dat"))) -or (Test-Path (Join-Path $destino 'copixts-terreno')))
    Ajustar-Terreno $terreno (-not (Test-Path (Join-Path $dir "$nivel\level.dat")))
    foreach ($dp in @(Get-ChildItem $origen -Directory)) {
        if ($dp.Name -eq 'copixts-terreno' -and -not $terreno) { continue }
        $d = Join-Path $destino $dp.Name
        if (Test-Path $d) { Remove-Item $d -Recurse -Force }
        Copy-Item -LiteralPath $dp.FullName $d -Recurse -Force
        Write-Host "  + datapack del evento: $($dp.Name)" -ForegroundColor DarkGray
    }
    # Imágenes (mapas en marcos): mapas-evento\map_N.dat -> <mundo>\data (logo de la sala = 20000-20083)
    $mapas = Join-Path $dir 'mapas-evento'
    if (Test-Path $mapas) {
        New-Item -ItemType Directory (Join-Path $dir "$nivel\data") -Force | Out-Null
        Copy-Item (Join-Path $mapas 'map_*.dat') (Join-Path $dir "$nivel\data") -Force
    }
    # Punto de aparición del mundo para el script del evento (kubejs\config\copixts-centro.json)
    try {
        $ld = Join-Path $dir "$nivel\level.dat"
        if (Test-Path $ld) {
            $in = New-Object IO.Compression.GZipStream ([IO.File]::OpenRead($ld)), ([IO.Compression.CompressionMode]::Decompress)
            $ms = New-Object IO.MemoryStream; $in.CopyTo($ms); $in.Close(); $b = $ms.ToArray()
            $leer = {
                param($nombre)
                $pat = [byte[]](@(3, 0, $nombre.Length) + [Text.Encoding]::ASCII.GetBytes($nombre))
                for ($i = 0; $i -lt $b.Length - $pat.Length - 4; $i++) {
                    $ok = $true; for ($j = 0; $j -lt $pat.Length; $j++) { if ($b[$i + $j] -ne $pat[$j]) { $ok = $false; break } }
                    if ($ok) { $p = $i + $pat.Length; return [BitConverter]::ToInt32([byte[]]@($b[$p + 3], $b[$p + 2], $b[$p + 1], $b[$p]), 0) }
                }
                return $null
            }
            $sx = & $leer 'SpawnX'; $sz = & $leer 'SpawnZ'
            if ($null -ne $sx -and $null -ne $sz) {
                New-Item -ItemType Directory (Join-Path $dir 'kubejs\config') -Force | Out-Null
                [IO.File]::WriteAllText((Join-Path $dir 'kubejs\config\copixts-centro.json'), "{`"x`":$sx,`"z`":$sz}")
            }
        }
    } catch { Write-Host "  (no pude leer el punto de aparición del mundo: $($_.Exception.Message))" -ForegroundColor DarkGray }
}

# The Hordes trae pauseEventServer = true: sin nadie conectado PARA el mundo entero (28/12/2026: el ensayo de carga no
# avanzaba y el terreno pregenerado de noche no se guardaba y llenaba la memoria). Aquí se deja siempre en false.
# Igual con infectPlayers (la infección que mataba por suerte, quitada el 19/12): si algo restaura la config, se corrige sola.
function Mundo-SinPausa {
    $f = Join-Path $dir 'config\hordes-common.toml'
    if (-not (Test-Path $f)) { return }
    try {
        $t = [IO.File]::ReadAllText($f)
        $n = $t -replace 'pauseEventServer\s*=\s*true', 'pauseEventServer = false' -replace 'infectPlayers\s*=\s*true', 'infectPlayers = false'
        if ($n -ne $t) {
            [IO.File]::WriteAllText($f, $n, (New-Object Text.UTF8Encoding $false))
            Write-Host "  + The Hordes ajustado: el mundo no se para sin jugadores y no hay infección" -ForegroundColor DarkGray
        }
    } catch { Write-Host "  (no pude revisar hordes-common.toml: $($_.Exception.Message))" -ForegroundColor Yellow }
}

# HARDER SPAWNERS tumba el servidor mientras se genera terreno deprisa (28/12/2026, 16:10: ConcurrentModificationException).
# Con permiso de Copixts se aparta SOLO mientras al mapa del evento le falta generarse, y vuelve solo al terminar.
# El mapa está listo cuando existe <mundo>\copixts-mapa.json (lo escribe copixts_vehiculos.js al acabar Chunky).
$ModsAlGenerar = @('harderspawners*.jar')
function Mods-AlGenerar {
    try {
        $nivel = 'world'; $props = Join-Path $dir 'server.properties'
        if (Test-Path $props) { foreach ($l in Get-Content $props) { if ($l -match '^\s*level-name\s*=\s*(.+?)\s*$') { $nivel = $Matches[1] } } }
        $mundo = Join-Path $dir $nivel
        $falta = (Test-Path (Join-Path $mundo 'datapacks\copixts-terreno')) -and -not (Test-Path (Join-Path $mundo 'copixts-mapa.json'))
        $mods = Join-Path $dir 'mods'; $aparte = Join-Path $dir 'mods-desactivados\mientras-se-genera-el-mapa'
        $de = if ($falta) { $mods } else { $aparte }
        $a = if ($falta) { $aparte } else { $mods }
        if (-not (Test-Path $de)) { return }
        foreach ($patron in $ModsAlGenerar) {
            foreach ($j in @(Get-ChildItem $de -Filter $patron -File)) {
                New-Item -ItemType Directory $a -Force | Out-Null
                Move-Item -LiteralPath $j.FullName (Join-Path $a $j.Name) -Force
                if ($falta) { Write-Host "  - $($j.Name) apartado mientras se genera el mapa (vuelve solo al terminar)" -ForegroundColor Yellow }
                else { Write-Host "  + $($j.Name) puesto otra vez: el mapa ya está generado" -ForegroundColor Green }
            }
        }
    } catch { Write-Host "  OJO: no pude apartar o devolver Harder Spawners: $($_.Exception.Message)" -ForegroundColor Red }
}

function Respaldo-AlIniciar {
    $mundo = Join-Path $dir 'world'
    if (-not (Test-Path (Join-Path $mundo 'level.dat'))) { return }
    $libreGB = [math]::Round((New-Object IO.DriveInfo ([IO.Path]::GetPathRoot($dir))).AvailableFreeSpace / 1GB, 1)
    if ($libreGB -lt 5) {
        Write-Host "AVISO: solo quedan $libreGB GB libres en el disco. No se hace el respaldo al iniciar." -ForegroundColor Red
        Write-Host "       Borra respaldos viejos de la carpeta Respaldos-mundo o libera espacio." -ForegroundColor Red
        return
    }
    $destino = Join-Path $alIniciar ("world_inicio_{0}.zip" -f (Get-Date -Format 'yyyy-MM-dd_HH-mm-ss'))
    Write-Host "Respaldando el mundo antes de arrancar (unos segundos)..." -ForegroundColor Cyan
    try {
        Add-Type -AssemblyName System.IO.Compression
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        [IO.Compression.ZipFile]::CreateFromDirectory($mundo, $destino, [IO.Compression.CompressionLevel]::Fastest, $true)
        $mb = [math]::Round((Get-Item $destino).Length / 1MB)
        Write-Host "  + Respaldo guardado: Respaldos-mundo\al-iniciar\$(Split-Path $destino -Leaf) ($mb MB, quedan $libreGB GB libres)" -ForegroundColor Green
        Get-ChildItem $alIniciar -Filter 'world_inicio_*.zip' | Sort-Object LastWriteTime -Descending |
            Select-Object -Skip $GuardarAlIniciar | Remove-Item -Force -ErrorAction SilentlyContinue
    } catch {
        Remove-Item $destino -Force -ErrorAction SilentlyContinue
        Write-Host "  No se pudo hacer el respaldo al iniciar: $($_.Exception.Message). El servidor arranca igual." -ForegroundColor Yellow
    }
}
# --------------------------------

# ---------- Modo normal / modo pruebas ----------
# Cambia en server.properties el mundo (level-name) y el mensaje de la lista de servidores (motd), y le
# dice a KubeJS en qué modo está (kubejs\config\copixts-modo.json). El modo normal SIEMPRE vuelve a
# poner level-name=world, así que abrir 2-INICIAR-SERVIDOR.bat deja todo como siempre.
$PuertoPruebas = 25566
function Poner-Modo {
    $props = Join-Path $dir 'server.properties'
    $utf8 = New-Object Text.UTF8Encoding($false)
    $S = [string][char]0xA7
    $motdPruebas = "motd=$($S)c$($S)lPRUEBAS $($S)7- $($S)fsolo staff (Copixts Co.)"
    $guardado = Join-Path $dir 'motd-normal.txt'
    if (Test-Path $props) {
        $lineas = [IO.File]::ReadAllLines($props, $utf8)
        for ($i = 0; $i -lt $lineas.Length; $i++) {
            if ($lineas[$i] -match '^\s*level-name\s*=') { $lineas[$i] = if ($Pruebas) { 'level-name=mundo-pruebas' } else { 'level-name=world' } }
            # pruebas en OTRO puerto (25566): el túnel del evento (25565) y el launcher no lo ven; solo se
            # entra por el túnel privado de pruebas que crees en playit (apuntando a 127.0.0.1:25566)
            elseif ($lineas[$i] -match '^\s*server-port\s*=') { $lineas[$i] = if ($Pruebas) { "server-port=$PuertoPruebas" } else { 'server-port=25565' } }
            elseif ($lineas[$i] -match '^\s*query\.port\s*=') { $lineas[$i] = if ($Pruebas) { "query.port=$PuertoPruebas" } else { 'query.port=25565' } }
            elseif ($lineas[$i] -match '^\s*motd\s*=') {
                if ($Pruebas) {
                    if ($lineas[$i] -ne $motdPruebas) { [IO.File]::WriteAllText($guardado, $lineas[$i], $utf8) }
                    $lineas[$i] = $motdPruebas
                } elseif ($lineas[$i] -eq $motdPruebas -and (Test-Path $guardado)) { $lineas[$i] = [IO.File]::ReadAllText($guardado, $utf8).Trim() }
            }
        }
        [IO.File]::WriteAllLines($props, $lineas, $utf8)
    }
    New-Item -ItemType Directory (Join-Path $dir 'kubejs\config') -Force | Out-Null
    [IO.File]::WriteAllText((Join-Path $dir 'kubejs\config\copixts-modo.json'), "{`"pruebas`":$(if ($Pruebas) { 'true' } else { 'false' })}", $utf8)
    if ($Pruebas) {
        # mundo nuevo de pruebas: el centro lo calcula el juego (no el del mundo del evento)
        if (-not (Test-Path (Join-Path $dir 'mundo-pruebas\level.dat'))) { Remove-Item (Join-Path $dir 'kubejs\config\copixts-centro.json') -Force -ErrorAction SilentlyContinue }
        Write-Host ""
        Write-Host "=============== MODO PRUEBAS ===============" -ForegroundColor Magenta
        Write-Host " Mundo: carpeta mundo-pruebas (el mundo del evento NO se toca)" -ForegroundColor Magenta
        Write-Host " Puerto $($PuertoPruebas): el launcher y la dirección del evento NO lo ven (sale apagado)." -ForegroundColor Magenta
        Write-Host " Se entra solo con la dirección del túnel PRIVADO de pruebas de playit (127.0.0.1:$PuertoPruebas)." -ForegroundColor Magenta
        Write-Host " Solo entran los OP. Dar acceso a alguien: escribe aquí  op <nombre>" -ForegroundColor Magenta
        Write-Host " Para volver al evento: stop y luego 2-INICIAR-SERVIDOR.bat" -ForegroundColor Magenta
        Write-Host " Mundo de pruebas nuevo: con el servidor apagado borra la carpeta mundo-pruebas" -ForegroundColor Magenta
        Write-Host "============================================" -ForegroundColor Magenta
        Write-Host ""
    }
}
Poner-Modo
# --------------------------------

Add-Type -Namespace Win32 -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);'
[Win32.Power]::SetThreadExecutionState([uint32]2147483649) | Out-Null  # ES_CONTINUOUS + ES_SYSTEM_REQUIRED  # mantener el PC despierto
# ---------- Memoria libre (27/12/2026) ----------
# El 20/12 la laptop tenía la RAM llena y casi todo el archivo de paginación usado (servidor + juego a la vez):
# de ahí salieron los congelones de 5 a 20 segundos. Solo avisa, no cierra nada.
try {
    $so = Get-CimInstance Win32_OperatingSystem -ErrorAction Stop
    $libre = [math]::Round($so.FreePhysicalMemory / 1MB, 1)
    $total = [math]::Round($so.TotalVisibleMemorySize / 1MB, 1)
    if ($libre -lt 11) {
        Write-Host ""
        Write-Host "OJO CON LA MEMORIA: hay $libre GB libres de $total GB y el servidor usa hasta 11 GB." -ForegroundColor Yellow
        Write-Host "Si no cabe, habrá congelones de varios segundos. Cierra lo que no uses (sobre todo Minecraft y el navegador)." -ForegroundColor Yellow
        Write-Host "Lo que más memoria usa ahora:" -ForegroundColor Yellow
        Get-Process | Group-Object ProcessName | ForEach-Object { [pscustomobject]@{ n = $_.Name; gb = [math]::Round((($_.Group | Measure-Object WorkingSet64 -Sum).Sum) / 1GB, 1) } } |
            Sort-Object gb -Descending | Select-Object -First 6 | ForEach-Object { Write-Host ("   {0,-28} {1} GB" -f $_.n, $_.gb) }
        Write-Host ""
    } else { Write-Host "Memoria libre: $libre GB de $total GB." -ForegroundColor DarkGray }
} catch { }
$host.UI.RawUI.WindowTitle = if ($Pruebas) { "PRUEBAS (solo staff) - Servidor $($V.evento) - Copixts Co." } else { "Servidor $($V.evento) - Copixts Co." }
while ($true) {
    if (-not $Pruebas) { Respaldo-AlIniciar }      # el mundo de pruebas no se respalda
    Mundo-SinPausa
    Copiar-DatapacksEvento
    Mods-AlGenerar
    Write-Host "Iniciando servidor $($V.evento) (Minecraft $mc, Forge $forge)..." -ForegroundColor Cyan
    $inicio = Get-Date
    # Vigía del apagado: cuando escribes "stop", Minecraft guarda todo ("All dimensions are saved")
    # pero a veces un hilo de algún mod no termina y la ventana se queda colgada. El vigía espera a
    # que el guardado haya TERMINADO y, si 40 s después Java sigue abierto, lo cierra. Nunca cierra
    # nada mientras se está guardando.
    $vigia = Start-Job -ArgumentList $dir, $inicio -ScriptBlock {
        param($dir, $inicio)
        $log = Join-Path $dir 'logs\latest.log'
        $guardado = $null
        while ($true) {
            Start-Sleep 5
            if (-not (Test-Path $log) -or (Get-Item $log).LastWriteTime -lt $inicio) { continue }
            if (-not $guardado) {
                $t = Get-Content $log -Tail 4000 -ErrorAction SilentlyContinue
                if (($t | Select-String -SimpleMatch 'Stopping the server' -Quiet) -and ($t | Select-String -SimpleMatch 'All dimensions are saved' -Quiet)) { $guardado = Get-Date }
                continue
            }
            if (((Get-Date) - $guardado).TotalSeconds -ge 40) {
                Get-CimInstance Win32_Process -Filter "Name='java.exe'" -ErrorAction SilentlyContinue |
                    Where-Object { $_.CommandLine -like '*win_args.txt*' -and $_.ExecutablePath -like "$dir*" } |
                    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
                return 'cerrado'
            }
        }
    }
    & $java "@user_jvm_args.txt" "@$winArgs" nogui
    $vigiaCerro = (Receive-Job $vigia -ErrorAction SilentlyContinue) -contains 'cerrado'
    Stop-Job $vigia -ErrorAction SilentlyContinue; Remove-Job $vigia -Force -ErrorAction SilentlyContinue
    Write-Host ""
    $colaLog = Get-Content (Join-Path $dir 'logs\latest.log') -Tail 4000 -ErrorAction SilentlyContinue
    $paradaManual = [bool]($colaLog | Select-String -SimpleMatch 'Stopping the server' -Quiet)
    $todoGuardado = [bool]($colaLog | Select-String -SimpleMatch 'All dimensions are saved' -Quiet)
    if ($colaLog | Select-String -SimpleMatch 'OutOfMemoryError' -Quiet) {
        Write-Host "OJO: el servidor se quedó sin memoria RAM (OutOfMemoryError). Mándale logs\latest.log a Claude." -ForegroundColor Red
    }
    if ($paradaManual) {
        if ($todoGuardado) {
            Write-Host "Servidor APAGADO y TODO GUARDADO (mundo, jugadores, misiones)." -ForegroundColor Green
            if ($vigiaCerro) { Write-Host "(Un mod se quedó trabado al cerrar; se cerró solo después de guardar, no se perdió nada.)" -ForegroundColor DarkGray }
        } else {
            Write-Host "El servidor se cerró ANTES de terminar de guardar. Si falta algo, usa 5-RESTAURAR-RESPALDO.bat" -ForegroundColor Red
        }
        Write-Host "No se reinicia porque lo apagaste con stop. Para encenderlo: 2-INICIAR-SERVIDOR.bat (evento) o PRUEBAS-SOLO-STAFF.bat (pruebas)" -ForegroundColor Cyan
        [Win32.Power]::SetThreadExecutionState([uint32]2147483648) | Out-Null   # deja que el PC vuelva a suspenderse
        Read-Host "Enter para cerrar"; exit
    }
    if (((Get-Date) - $inicio).TotalMinutes -lt 3) {
        Write-Host "El servidor falló al arrancar (duró menos de 3 minutos), así que NO se reinicia." -ForegroundColor Red
        Write-Host "Revisa logs\latest.log o mándaselo a Claude." -ForegroundColor Red
        Read-Host "Enter para salir"; exit
    }
    Write-Host "El servidor se cerró solo (sin escribir stop): se reinicia en 10 s (cierra la ventana para apagarlo del todo)." -ForegroundColor Yellow
    Start-Sleep 10
}
