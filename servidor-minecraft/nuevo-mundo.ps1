# Copixts Co. - MUNDO NUEVO: borra el mundo actual y deja todo listo para que el servidor cree uno nuevo.
# Al encender el servidor (2-INICIAR-SERVIDOR.bat) el script del evento pone el borde de 5000 x 5000
# (de -2500 a 2500) y empieza a pregenerar el terreno con Chunky (1-2 horas).
# Se queda: mods, configs, launcher, contraseñas de no premium, premium verificados, admins, baneos.
# Se pierde (es del mundo): terreno, construcciones, inventarios, misiones, claims, estado del evento,
# avión estrellado (hay que volver a ponerlo con /evento avion), etc.
$ErrorActionPreference = 'Stop'
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $dir
$host.UI.RawUI.WindowTitle = "Mundo nuevo - Copixts Co."
function Salir($t, $c = 'Red') { Write-Host $t -ForegroundColor $c; Read-Host "Enter para salir"; exit }

# 1) El servidor tiene que estar apagado
$java = Get-CimInstance Win32_Process -Filter "Name='java.exe'" -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like '*win_args.txt*' -and $_.ExecutablePath -like "$dir*" }
if ($java) { Salir "El servidor está ENCENDIDO. Apágalo primero (escribe stop o /evento cerrar 1) y vuelve a abrir esto." }

$mundo = Join-Path $dir 'world'
if (-not (Test-Path $mundo)) { Write-Host "No hay mundo (carpeta world). Al encender el servidor se creará uno nuevo." -ForegroundColor Green; Read-Host "Enter para salir"; exit }
$gb = [math]::Round(((Get-ChildItem $mundo -Recurse -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum) / 1GB, 2)

Write-Host ""
Write-Host "  MUNDO NUEVO" -ForegroundColor Cyan
Write-Host "  Se BORRARÁ el mundo actual ($gb GB): terreno, construcciones, inventarios, misiones, claims," -ForegroundColor Yellow
Write-Host "  estado del evento y el avión. NO se puede deshacer." -ForegroundColor Yellow
Write-Host "  El mundo nuevo tendrá borde de 5000 x 5000 y se pregenerará solo al encender el servidor." -ForegroundColor Yellow
Write-Host ""
$r = Read-Host "Escribe BORRAR para continuar"
if ($r -ne 'BORRAR') { Salir "Cancelado. No se tocó nada." 'Green' }

# 2) Los ajustes del mundo (serverconfig) pasan a defaultconfigs para que el mundo nuevo los tenga igual
$sc = Join-Path $mundo 'serverconfig'
if (Test-Path $sc) {
    New-Item -ItemType Directory (Join-Path $dir 'defaultconfigs') -Force | Out-Null
    Copy-Item (Join-Path $sc '*') (Join-Path $dir 'defaultconfigs') -Recurse -Force
    Write-Host "  + ajustes del mundo guardados en defaultconfigs (el mundo nuevo los usa)" -ForegroundColor Green
}

# 3) Borrar el mundo y lo que dependía de él
Remove-Item $mundo -Recurse -Force
Write-Host "  + mundo borrado" -ForegroundColor Green
foreach ($f in @('config\chunky\tasks\minecraft\overworld.properties', 'kubejs\config\copixts-centro.json')) {
    $p = Join-Path $dir $f
    if (Test-Path $p) { Remove-Item $p -Force }
}

# 4) Respaldos del mundo viejo (opcional)
$resp = Join-Path $dir 'Respaldos-mundo'
if (Test-Path $resp) {
    $rgb = [math]::Round(((Get-ChildItem $resp -Recurse -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum) / 1GB, 2)
    if ($rgb -gt 0) {
        $r = Read-Host "¿Borrar también las copias de seguridad del mundo viejo ($rgb GB en Respaldos-mundo)? Escribe S para borrarlas"
        if ($r -match '^[sS]') {
            Get-ChildItem $resp -Recurse -File | Remove-Item -Force -ErrorAction SilentlyContinue
            Write-Host "  + copias del mundo viejo borradas" -ForegroundColor Green
        }
    }
}

Write-Host ""
Write-Host "LISTO. Ahora:" -ForegroundColor Green
Write-Host "  1) Abre 2-INICIAR-SERVIDOR.bat: crea el mundo nuevo (tarda un poco más la primera vez)."
Write-Host "  2) A los 10 s de encender empieza solo la pregeneración con Chunky (1-2 horas). Déjalo"
Write-Host "     encendido y sin jugadores; el avance sale en la consola (/evento pregenerar para verlo)."
Write-Host "  3) Al 100 % se reparten solos los vehículos (unos minutos). Espera a que la consola diga"
Write-Host "     'Vehículos: Listo' antes de apagar o de jugar."
Write-Host "  4) Pon el avión con /evento avion y, cuando toque, la base con /evento dia2 base."
Read-Host "Enter para salir"
