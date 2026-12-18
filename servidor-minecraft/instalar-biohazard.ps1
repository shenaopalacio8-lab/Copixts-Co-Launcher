# Copixts Co. - instala el server pack de Biohazard en este servidor
# Respalda lo anterior, conserva Forge 1.20.1-47.4.28, Java, ops, playit y tu configuración.
$ErrorActionPreference = 'Stop'
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $dir
$host.UI.RawUI.WindowTitle = "Instalar Biohazard - Copixts Co."

function Paso($t) { Write-Host ""; Write-Host "== $t" -ForegroundColor Cyan }

# 1) Buscar el zip
$zip = Join-Path $env:USERPROFILE 'Downloads\Biohazard_Beta_0.4.6.1_server_pack.zip'
if (-not (Test-Path $zip)) {
    $cand = Get-ChildItem (Join-Path $env:USERPROFILE 'Downloads') -Filter '*server_pack*.zip' -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if ($cand) { $zip = $cand.FullName }
}
if (-not (Test-Path $zip)) { Write-Host "No encontré el server pack en Descargas." -ForegroundColor Red; Read-Host "Enter para salir"; exit }
Write-Host "Server pack: $zip"

# 2) El servidor debe estar apagado
$javaVivo = Get-CimInstance Win32_Process -Filter "Name='java.exe'" -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -like "*win_args.txt*" -or $_.ExecutablePath -like "$dir*" }
if ($javaVivo) { Write-Host "El servidor está encendido. Ciérralo (escribe 'stop' en su ventana) y vuelve a abrir este instalador." -ForegroundColor Red; Read-Host "Enter para salir"; exit }

# 3) Espacio libre
$libre = (Get-PSDrive ($dir.Substring(0,1))).Free / 1GB
if ($libre -lt 4) { Write-Host ("Poco espacio libre ({0:N1} GB). Necesitas al menos 4 GB." -f $libre) -ForegroundColor Red; Read-Host "Enter para salir"; exit }

# 4) Respaldo
Paso "Respaldando lo anterior"
$resp = Join-Path $dir ("Respaldo-" + (Get-Date -Format 'yyyy-MM-dd_HH-mm'))
New-Item -ItemType Directory $resp | Out-Null
foreach ($c in 'mods','config','defaultconfigs','kubejs','scripts','world','server.properties') {
    $p = Join-Path $dir $c
    if (Test-Path $p) { Move-Item $p $resp; Write-Host "  $c -> $(Split-Path $resp -Leaf)" }
}
Copy-Item (Join-Path $dir 'user_jvm_args.txt') $resp -ErrorAction SilentlyContinue
Copy-Item (Join-Path $dir 'ops.json') $resp -ErrorAction SilentlyContinue

# 5) Descomprimir (rápido)
Paso "Descomprimiendo (puede tardar unos minutos)"
$tmp = Join-Path $dir '_tmp_biohazard'
if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force }
Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::ExtractToDirectory($zip, $tmp)

# raíz real del pack = carpeta que contiene "mods"
$raiz = Get-ChildItem $tmp -Directory -Recurse -Depth 3 -Filter 'mods' | Select-Object -First 1
if (-not $raiz) { Write-Host "El zip no trae carpeta mods. Algo raro pasa; no toqué tu respaldo." -ForegroundColor Red; Read-Host "Enter"; exit }
$raiz = $raiz.Parent.FullName
Write-Host "  Contenido en: $raiz"

# Versión de Forge que trae el pack (solo informativo)
$forgePack = (Get-ChildItem $raiz -Recurse -Depth 2 -File | Where-Object Name -match 'forge-1\.20\.1-(47\.\d+\.\d+)' | Select-Object -First 1)
if ($forgePack) { Write-Host ("  El pack trae Forge " + [regex]::Match($forgePack.Name,'47\.\d+\.\d+').Value + " (usamos 47.4.28, compatible)") }

# 6) Copiar contenido del pack (sin scripts de arranque, Forge, Java ni eula)
Paso "Copiando mods y configuración del pack"
$saltar = @('libraries','java','eula.txt','user_jvm_args.txt','run.bat','run.sh','server.properties')
Get-ChildItem $raiz -Force | ForEach-Object {
    $n = $_.Name
    if ($saltar -contains $n) { return }
    if ($_.Extension -in '.bat','.sh','.ps1','.command') { return }
    if ($n -match 'installer.*\.jar$|^forge-.*\.jar$|^minecraft_server.*\.jar$') { return }
    Copy-Item $_.FullName (Join-Path $dir $n) -Recurse -Force
    Write-Host "  + $n"
}

# 7) server.properties: base del pack (tipo de mundo, etc.) + nuestros ajustes
Paso "Ajustando server.properties"
$nuestro = Join-Path $resp 'server.properties'
$delPack = Join-Path $raiz 'server.properties'
$base = if (Test-Path $delPack) { $delPack } else { $nuestro }
$lineas = if (Test-Path $base) { Get-Content $base } else { @() }
$forzar = [ordered]@{
    'online-mode'='false'; 'white-list'='false'; 'enforce-whitelist'='false'
    'server-port'='25565'; 'allow-flight'='true'; 'spawn-protection'='0'
    'max-players'='40'; 'enable-command-block'='true'; 'difficulty'='hard'
    'motd'='§f§lCOPIXTS CO. §7- §cBIOHAZARD'
    'level-name'='world'; 'max-tick-time'='-1'
}
$fuera = @()
foreach ($l in $lineas) { $k = ($l -split '=',2)[0]; if (-not $forzar.Contains($k)) { $fuera += $l } }
foreach ($k in $forzar.Keys) { $fuera += "$k=$($forzar[$k])" }
[IO.File]::WriteAllLines((Join-Path $dir 'server.properties'), $fuera)
Write-Host "  listo (mundo nuevo: se genera solo al iniciar)"

# 8) Mods que no queremos en el servidor
$desact = Join-Path $dir 'mods-desactivados'
New-Item -ItemType Directory $desact -Force | Out-Null
Get-ChildItem (Join-Path $dir 'mods') -File | Where-Object Name -match '^e4mc' | ForEach-Object { Move-Item $_.FullName $desact -Force; Write-Host "  - $($_.Name) (desactivado)" }

# 9) RAM: 10 GB para el servidor (laptop de 16 GB dedicada)
Paso "RAM del servidor -> 10 GB"
$jvm = Get-Content (Join-Path $dir 'user_jvm_args.txt') | ForEach-Object { $_ -replace '^-Xms\d+[GM]$','-Xms10G' -replace '^-Xmx\d+[GM]$','-Xmx10G' }
[IO.File]::WriteAllLines((Join-Path $dir 'user_jvm_args.txt'), $jvm)

# 10) Limpieza
Remove-Item $tmp -Recurse -Force
$n = (Get-ChildItem (Join-Path $dir 'mods') -File -Filter *.jar).Count
Paso "LISTO"
Write-Host "  $n mods en el servidor. Respaldo en: $(Split-Path $resp -Leaf)" -ForegroundColor Green
Write-Host "  Ahora abre 2-INICIAR-SERVIDOR.bat. El primer arranque tarda varios minutos (genera el mundo)."
Read-Host "Enter para cerrar"
