# Copixts Co. - mods del servidor: login (TrueUUID + OfflineAuth) y limpieza
$ErrorActionPreference = 'Continue'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $dir
function Paso($t) { Write-Host ""; Write-Host "== $t" -ForegroundColor Cyan }
function Salir($t) { Write-Host $t -ForegroundColor Red; Read-Host "Enter para salir"; exit 1 }

$vivo = Get-CimInstance Win32_Process -Filter "Name='java.exe'" -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -like "*win_args.txt*" -or $_.ExecutablePath -like "$dir*" }
if ($vivo) { Salir "El servidor está encendido. Escribe 'stop' en su ventana, ciérrala y vuelve a abrir esto." }

$mods = Join-Path $dir 'mods'
$off = Join-Path $dir 'mods-desactivados'
New-Item -ItemType Directory $off -Force | Out-Null

Paso "Quitando mods que ya no se usan"
foreach ($patron in 'waterframes-*.jar') {
    Get-ChildItem $mods -Filter $patron | ForEach-Object { Move-Item $_.FullName $off -Force; Write-Host "  - $($_.Name) -> mods-desactivados" }
}

Paso "Instalando el sistema de login"
$descargas = @(
    @{ n = 'trueuuid-1.3.0-forge-1.20.1.jar'; u = 'https://cdn.modrinth.com/data/fMgRLYNA/versions/DBcYjyan/trueuuid-1.3.0-forge-1.20.1.jar'; h = '2afe019a3b772da9c613f6145a4b7321b3daac50' },
    @{ n = 'offlineauth-1.0.3.jar'; u = 'https://cdn.modrinth.com/data/DQxq3OlC/versions/eCq3jJ8h/offlineauth-1.0.3.jar'; h = 'c357ee6604a997852a4a63ac54d191cc59d4e7eb' }
)
foreach ($d in $descargas) {
    $dest = Join-Path $mods $d.n
    if ((Test-Path $dest) -and ((Get-FileHash $dest -Algorithm SHA1).Hash.ToLower() -eq $d.h)) { Write-Host "  = $($d.n) (ya estaba)"; continue }
    try { Invoke-WebRequest $d.u -OutFile $dest -UseBasicParsing -TimeoutSec 120 } catch { Salir "No pude descargar $($d.n): $($_.Exception.Message)" }
    if ((Get-FileHash $dest -Algorithm SHA1).Hash.ToLower() -ne $d.h) { Remove-Item $dest -Force; Salir "$($d.n) se descargó dañado. Vuelve a intentarlo." }
    Write-Host "  + $($d.n)" -ForegroundColor Green
}

Paso "Manteniendo a Copixts_By como administrador"
# Con TrueUUID las cuentas premium usan su UUID real de Mojang
$opsFile = Join-Path $dir 'ops.json'
$ops = @()
if (Test-Path $opsFile) { $ops = @(Get-Content $opsFile -Raw | ConvertFrom-Json) }
$real = 'dcdd849b-c1a3-4fae-9500-b5d6ae7469ba'
if (-not ($ops | Where-Object { $_.uuid -eq $real })) {
    $ops += [pscustomobject]@{ uuid = $real; name = 'Copixts_By'; level = 4; bypassesPlayerLimit = $false }
    Copy-Item $opsFile "$opsFile.respaldo" -ErrorAction SilentlyContinue
    [IO.File]::WriteAllText($opsFile, (ConvertTo-Json @($ops) -Depth 3), (New-Object System.Text.UTF8Encoding $false))
    Write-Host "  + UUID premium añadido a ops.json (respaldo en ops.json.respaldo)" -ForegroundColor Green
} else { Write-Host "  = ya estaba" }

Paso "LISTO"
Write-Host "  Inicia el servidor con 2-INICIAR-SERVIDOR.bat."
Write-Host "  Premium: entran directo (verificados con Mojang)."
Write-Host "  No premium: la primera vez  /register <clave> <clave>  y luego cada vez  /login <clave>"
Read-Host "Enter para cerrar"
