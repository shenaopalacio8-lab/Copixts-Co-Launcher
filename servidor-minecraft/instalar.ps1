# Copixts Co. - instalador del servidor (Java + Forge de la versión de VERSION-SERVIDOR.txt)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $dir
function Paso($t) { Write-Host ""; Write-Host "==> $t" -ForegroundColor Cyan }

Write-Host "=============================================" -ForegroundColor White
Write-Host "   COPIXTS CO. - Instalador del servidor" -ForegroundColor White
Write-Host "=============================================" -ForegroundColor White

# Versión: VERSION-SERVIDOR.txt (la escribe NUEVO-EVENTO.bat). Si no existe, es el Biohazard original (1.20.1).
$V = [ordered]@{ evento = 'Biohazard'; minecraft = '1.20.1'; forge = ''; java = ''; lista = 'biohazard' }
$vf = Join-Path $dir 'VERSION-SERVIDOR.txt'
if (Test-Path $vf) { foreach ($l in Get-Content $vf) { if ($l -match '^\s*([a-z]+)\s*=\s*(.+?)\s*$') { $V[$Matches[1]] = $Matches[2] } } }
$verFile = Join-Path $dir 'VERSION-FORGE.txt'
if (-not $V.forge -and (Test-Path $verFile)) { $V.forge = (Get-Content $verFile -Raw).Trim() }
$mc = $V.minecraft
$p = $mc.Split('.') | ForEach-Object { [int]$_ }
if (-not $V.java) { $V.java = if ($p[1] -gt 20 -or ($p[1] -eq 20 -and $p.Count -gt 2 -and $p[2] -ge 5)) { '21' } else { '17' } }

# 1. Java portátil (dentro de esta carpeta, sin tocar el resto del PC)
$java = Join-Path $dir 'java\bin\java.exe'
$javaActual = ''
$rel = Join-Path $dir 'java\release'
if (Test-Path $rel) { $m = Select-String -Path $rel -Pattern 'JAVA_VERSION="(\d+)' ; if ($m) { $javaActual = $m.Matches[0].Groups[1].Value } }
if ((Test-Path $java) -and $javaActual -and $javaActual -ne $V.java) {
    Paso "Este Minecraft necesita Java $($V.java) (hay Java $javaActual): se reemplaza."
    Remove-Item (Join-Path $dir 'java') -Recurse -Force
}
if (-not (Test-Path $java)) {
    Paso "Descargando Java $($V.java) (Eclipse Temurin)..."
    Invoke-WebRequest "https://api.adoptium.net/v3/binary/latest/$($V.java)/ga/windows/x64/jre/hotspot/normal/eclipse" -OutFile 'java.zip'
    Paso "Descomprimiendo Java..."
    if (Test-Path 'java_tmp') { Remove-Item 'java_tmp' -Recurse -Force }
    Expand-Archive 'java.zip' -DestinationPath 'java_tmp'
    $inner = Get-ChildItem 'java_tmp' -Directory | Select-Object -First 1
    Move-Item $inner.FullName (Join-Path $dir 'java')
    Remove-Item 'java_tmp' -Recurse -Force; Remove-Item 'java.zip' -Force
} else { Paso "Java $($V.java) ya está instalado." }

# 2. Forge
$forge = $V.forge
if (-not $forge) {
    Paso "Buscando la versión recomendada de Forge $mc..."
    $promos = Invoke-RestMethod 'https://files.minecraftforge.net/net/minecraftforge/forge/promotions_slim.json'
    $forge = $promos.promos."$mc-recommended"
    if (-not $forge) { $forge = $promos.promos."$mc-latest" }
    if (-not $forge) { throw "Forge no tiene versiones para Minecraft $mc" }
}
$full = "$mc-$forge"
$args_file = Join-Path $dir "libraries\net\minecraftforge\forge\$full\win_args.txt"
if (-not (Test-Path $args_file)) {
    Paso "Descargando Forge $full..."
    $inst = "forge-$full-installer.jar"
    Invoke-WebRequest "https://maven.minecraftforge.net/net/minecraftforge/forge/$full/$inst" -OutFile $inst
    Paso "Instalando Forge (tarda unos minutos)..."
    & $java -jar $inst --installServer | Out-Host
    Remove-Item $inst -Force -ErrorAction SilentlyContinue
    Remove-Item "$inst.log" -Force -ErrorAction SilentlyContinue
    if (-not (Test-Path $args_file)) { throw "La instalación de Forge $full no terminó bien (falta win_args.txt). Mira el texto de arriba." }
} else { Paso "Forge $full ya está instalado." }
$V.forge = $forge
Set-Content $verFile $forge -Encoding ASCII
($V.Keys | ForEach-Object { "$_=$($V[$_])" }) | Set-Content $vf -Encoding ASCII

# 3. Memoria RAM según el PC
if (Test-Path (Join-Path $dir 'user_jvm_args.txt')) {
    Paso "RAM: se conserva la de user_jvm_args.txt."
} else {
$ramGB = [math]::Floor((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB)
$xmx = [math]::Max(3, [math]::Min(10, [math]::Floor($ramGB * 0.4)))
Paso "Tu PC tiene $ramGB GB de RAM: el servidor usará hasta $xmx GB."
@"
-Xms${xmx}G
-Xmx${xmx}G
-XX:+UseG1GC
-XX:+ParallelRefProcEnabled
-XX:MaxGCPauseMillis=200
-XX:+UnlockExperimentalVMOptions
-XX:+DisableExplicitGC
-XX:+AlwaysPreTouch
-XX:G1NewSizePercent=30
-XX:G1MaxNewSizePercent=40
-XX:G1HeapRegionSize=8M
-XX:G1ReservePercent=20
-XX:InitiatingHeapOccupancyPercent=15
-Dfile.encoding=UTF-8
"@ | Set-Content (Join-Path $dir 'user_jvm_args.txt') -Encoding ASCII
}

# 4. Configuración del servidor (solo si no existe)
$props = Join-Path $dir 'server.properties'
if (-not (Test-Path $props)) {
    Paso "Creando server.properties..."
    @"
motd=§f§lCOPIXTS CO. §7- §c$($V.evento.ToUpper())
server-port=25565
online-mode=false
white-list=false
enforce-whitelist=false
max-players=40
difficulty=hard
gamemode=survival
pvp=true
spawn-protection=0
view-distance=6
simulation-distance=6
network-compression-threshold=128
sync-chunk-writes=false
entity-broadcast-range-percentage=100
enable-command-block=true
allow-flight=true
level-name=world
"@ | Set-Content $props -Encoding Default   # Java lee server.properties en Latin-1 (para la §)
}

# 5. EULA de Minecraft
$eula = Join-Path $dir 'eula.txt'
if (-not ((Test-Path $eula) -and ((Get-Content $eula -Raw) -match 'eula=true'))) {
    Write-Host ""
    Write-Host "Para usar un servidor de Minecraft hay que aceptar el EULA de Mojang:" -ForegroundColor Yellow
    Write-Host "https://aka.ms/MinecraftEULA" -ForegroundColor Yellow
    $r = Read-Host "¿Lo aceptas? Escribe S y pulsa Enter"
    if ($r -match '^[sS]') { Set-Content $eula 'eula=true' -Encoding ASCII }
    else { Write-Host "Sin aceptar el EULA el servidor no arranca. Puedes volver a ejecutar el instalador." -ForegroundColor Red }
}

New-Item -ItemType Directory -Force (Join-Path $dir 'mods') | Out-Null
Write-Host ""
Write-Host "=============================================" -ForegroundColor Green
Write-Host " Listo. Forge $full instalado." -ForegroundColor Green
Write-Host " Ahora abre 2-INICIAR-SERVIDOR.bat" -ForegroundColor Green
Write-Host "=============================================" -ForegroundColor Green
