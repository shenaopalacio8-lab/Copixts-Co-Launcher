# Copixts Co. - convierte una imagen (PNG/JPG) en mapas de Minecraft para ponerla en una pared,
# dentro de marcos invisibles. Los jugadores NO necesitan ningún mod: son mapas normales.
# Uso: arrastra la imagen encima de PONER-IMAGEN.bat (o ábrelo y escribe la ruta).
param([string]$Imagen = '', [string]$Nombre = '', [int]$Ancho = 0, [int]$Alto = 0, [string]$Fondo = '', [switch]$SinPreguntas, [int]$IdInicio = 0)
$ErrorActionPreference = 'Stop'
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $dir
function Salir($t) { Write-Host $t -ForegroundColor Red; if (-not $SinPreguntas) { Read-Host "Enter para salir" }; exit 1 }

$codigo = @'
using System;
using System.IO;
using System.IO.Compression;
using System.Text;
public static class CopixtsMapas {
    // Colores base de los mapas de Minecraft 1.20.1 (MapColor 1..61); 0 = transparente
    static readonly int[] Base = {
        0x000000,0x7FB238,0xF7E9A3,0xC7C7C7,0xFF0000,0xA0A0FF,0xA7A7A7,0x007C00,0xFFFFFF,0xA4A8B8,
        0x976D4D,0x707070,0x4040FF,0x8F7748,0xFFFCF5,0xD87F33,0xB24CD8,0x6699D8,0xE5E533,0x7FCC19,
        0xF27FA5,0x4C4C4C,0x999999,0x4C7F99,0x7F3FB2,0x334CB2,0x664C33,0x667F33,0x993333,0x191919,
        0xFAEE4D,0x5CDBD5,0x4A80FF,0x00D93A,0x815631,0x700200,0xD1B1A1,0x9F5224,0x95576C,0x706C8A,
        0xBA8524,0x677535,0xA04D4E,0x392923,0x876B62,0x575C5C,0x7A4958,0x4C3E5C,0x4C3223,0x4C522A,
        0x8E3C2E,0x251610,0xBD3031,0x943F61,0x5C191D,0x167E86,0x3A8E8C,0x562C3E,0x14B485,0x646464,
        0xD8AF93,0x7FA796 };
    static readonly int[] Mult = { 180, 220, 255, 135 };
    static int[] pr, pg, pb, pid; static int n;
    static void Preparar() {
        if (pr != null) return;
        n = (Base.Length - 1) * 4; pr = new int[n]; pg = new int[n]; pb = new int[n]; pid = new int[n];
        int k = 0;
        for (int b = 1; b < Base.Length; b++) for (int m = 0; m < 4; m++) {
            int c = Base[b];
            pr[k] = ((c >> 16) & 255) * Mult[m] / 255; pg[k] = ((c >> 8) & 255) * Mult[m] / 255; pb[k] = (c & 255) * Mult[m] / 255;
            pid[k] = b * 4 + m; k++;
        }
    }
    static int Cercano(int r, int g, int b) {
        int mejor = 0; long md = long.MaxValue;
        for (int i = 0; i < n; i++) {
            int rm = (r + pr[i]) / 2, dr = r - pr[i], dg = g - pg[i], db = b - pb[i];
            long d = (long)((512 + rm) * dr * dr >> 8) + 4L * dg * dg + (long)((767 - rm) * db * db >> 8);
            if (d < md) { md = d; mejor = i; }
        }
        return mejor;
    }
    // argb: píxeles de una imagen de (ancho*128) x (alto*128). Devuelve cuántos mapas escribió.
    public static int Convertir(int[] argb, int anchoMapas, int altoMapas, string carpeta, int idInicio, bool difuminado) {
        Preparar();
        int W = anchoMapas * 128, H = altoMapas * 128;
        float[] er = new float[W * H], eg = new float[W * H], eb = new float[W * H];
        byte[] col = new byte[W * H];
        for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
            int i = y * W + x, p = argb[i];
            if (((p >> 24) & 255) < 128) { col[i] = 0; continue; }
            float r = ((p >> 16) & 255) + er[i], g = ((p >> 8) & 255) + eg[i], b = (p & 255) + eb[i];
            int ri = Math.Max(0, Math.Min(255, (int)r)), gi = Math.Max(0, Math.Min(255, (int)g)), bi = Math.Max(0, Math.Min(255, (int)b));
            int k = Cercano(ri, gi, bi);
            col[i] = (byte)pid[k];
            if (!difuminado) continue;
            float qr = r - pr[k], qg = g - pg[k], qb = b - pb[k];
            Repartir(er, eg, eb, argb, W, H, x + 1, y, qr, qg, qb, 7f / 16);
            Repartir(er, eg, eb, argb, W, H, x - 1, y + 1, qr, qg, qb, 3f / 16);
            Repartir(er, eg, eb, argb, W, H, x, y + 1, qr, qg, qb, 5f / 16);
            Repartir(er, eg, eb, argb, W, H, x + 1, y + 1, qr, qg, qb, 1f / 16);
        }
        Directory.CreateDirectory(carpeta);
        int id = idInicio;
        for (int my = 0; my < altoMapas; my++) for (int mx = 0; mx < anchoMapas; mx++) {
            byte[] c = new byte[128 * 128];
            for (int y = 0; y < 128; y++) Array.Copy(col, (my * 128 + y) * W + mx * 128, c, y * 128, 128);
            Escribir(Path.Combine(carpeta, "map_" + id + ".dat"), c);
            id++;
        }
        return id - idInicio;
    }
    static void Repartir(float[] er, float[] eg, float[] eb, int[] argb, int W, int H, int x, int y, float r, float g, float b, float f) {
        if (x < 0 || x >= W || y >= H) return;
        int i = y * W + x; if (((argb[i] >> 24) & 255) < 128) return;
        er[i] += r * f; eg[i] += g * f; eb[i] += b * f;
    }
    // ---- NBT (big endian) comprimido con gzip, igual que world/data/map_N.dat ----
    static void Nombre(BinaryWriter w, byte tipo, string nombre) { w.Write(tipo); var b = Encoding.UTF8.GetBytes(nombre); Corto(w, (short)b.Length); w.Write(b); }
    static void Corto(BinaryWriter w, short v) { w.Write((byte)(v >> 8)); w.Write((byte)v); }
    static void Entero(BinaryWriter w, int v) { w.Write((byte)(v >> 24)); w.Write((byte)(v >> 16)); w.Write((byte)(v >> 8)); w.Write((byte)v); }
    static void Escribir(string archivo, byte[] colores) {
        using (var fs = File.Create(archivo))
        using (var gz = new GZipStream(fs, CompressionLevel.Optimal))
        using (var w = new BinaryWriter(gz)) {
            Nombre(w, 10, "");
            Nombre(w, 10, "data");
            Nombre(w, 1, "scale"); w.Write((byte)0);
            Nombre(w, 8, "dimension"); var d = Encoding.UTF8.GetBytes("minecraft:overworld"); Corto(w, (short)d.Length); w.Write(d);
            Nombre(w, 1, "trackingPosition"); w.Write((byte)0);
            Nombre(w, 1, "unlimitedTracking"); w.Write((byte)0);
            Nombre(w, 1, "locked"); w.Write((byte)1);
            Nombre(w, 3, "xCenter"); Entero(w, 0);
            Nombre(w, 3, "zCenter"); Entero(w, 0);
            Nombre(w, 9, "banners"); w.Write((byte)0); Entero(w, 0);
            Nombre(w, 9, "frames"); w.Write((byte)0); Entero(w, 0);
            Nombre(w, 7, "colors"); Entero(w, colores.Length); w.Write(colores);
            w.Write((byte)0);
            Nombre(w, 3, "DataVersion"); Entero(w, 3465);
            w.Write((byte)0);
        }
    }
}
'@
if (-not ('CopixtsMapas' -as [type])) { Add-Type -TypeDefinition $codigo -Language CSharp }

# ---- Funciones de Minecraft que cuelgan los marcos: una por cada dirección a la que mire el jugador ----
function Escribir-Funciones($carpetaFn, $nombre, $ancho, $alto, $idInicio) {
    New-Item -ItemType Directory $carpetaFn -Force | Out-Null
    $tag = "copixts_img_$nombre"
    $item = '{id:"minecraft:filled_map",Count:1b,tag:{map:__ID__}}'
    $med = [math]::Floor(($ancho - 1) / 2)
    # mira -> (Facing del marco, cómo avanza la columna en x, en z)
    $dirs = @{ n = @(3, 1, 0); s = @(2, -1, 0); e = @(4, 0, 1); o = @(5, 0, -1) }
    foreach ($k in $dirs.Keys) {
        $f, $cx, $cz = $dirs[$k]
        $lineas = New-Object System.Collections.ArrayList
        for ($r = 0; $r -lt $alto; $r++) {
            for ($c = 0; $c -lt $ancho; $c++) {
                $id = $idInicio + $r * $ancho + $c
                $dx = ($c - $med) * $cx; $dz = ($c - $med) * $cz; $dy = $alto - 1 - $r
                $inv = [Globalization.CultureInfo]::InvariantCulture
                $X = ($dx + 0.5).ToString($inv); $Y = ($dy + 0.5).ToString($inv); $Z = ($dz + 0.5).ToString($inv)
                [void]$lineas.Add("summon minecraft:glow_item_frame ~$X ~$Y ~$Z {Facing:${f}b,Fixed:1b,Invisible:1b,Invulnerable:1b,Tags:[""$tag"",""copixts_img""],Item:$($item.Replace('__ID__', $id))}")
            }
        }
        [IO.File]::WriteAllLines((Join-Path $carpetaFn "${nombre}_$k.mcfunction"), $lineas, (New-Object System.Text.UTF8Encoding $false))
    }
    $principal = @(
        "# Imagen '$nombre' ($ancho x $alto bloques). Úsala mirando de frente a la pared, pegado a ella.",
        "# La imagen queda centrada en ti y empieza a la altura de tus pies. Quitarla: /kill @e[type=glow_item_frame,tag=$tag]",
        "execute if entity @s[y_rotation=135..-135] at @s align xyz run function copixts:imagen/${nombre}_n",
        "execute if entity @s[y_rotation=-45..45] at @s align xyz run function copixts:imagen/${nombre}_s",
        "execute if entity @s[y_rotation=-135..-45] at @s align xyz run function copixts:imagen/${nombre}_e",
        "execute if entity @s[y_rotation=45..135] at @s align xyz run function copixts:imagen/${nombre}_o",
        "tellraw @s [{""text"":""[Copixts Co.] "",""color"":""gold"",""bold"":true},{""text"":""Imagen $nombre colocada. Para quitarla: /kill @e[type=glow_item_frame,tag=$tag]"",""color"":""yellow""}]"
    )
    [IO.File]::WriteAllLines((Join-Path $carpetaFn "$nombre.mcfunction"), $principal, (New-Object System.Text.UTF8Encoding $false))
}

# ---- Preguntas ----
if (-not $Imagen) { $Imagen = (Read-Host "Arrastra aquí la imagen (PNG o JPG) y pulsa Enter").Trim('"', ' ') }
if (-not (Test-Path -LiteralPath $Imagen)) { Salir "No encuentro la imagen: $Imagen" }
Add-Type -AssemblyName System.Drawing
$bmp0 = [System.Drawing.Bitmap]::FromFile((Resolve-Path -LiteralPath $Imagen).Path)
$prop = $bmp0.Width / $bmp0.Height
if (-not $Nombre) {
    $sug = ([IO.Path]::GetFileNameWithoutExtension($Imagen).ToLower() -replace '[^a-z0-9_]', '_').Trim('_'); if (-not $sug) { $sug = 'imagen' }
    $Nombre = if ($SinPreguntas) { $sug } else { $r = Read-Host "Nombre de la imagen (letras, números y _) [Enter = $sug]"; if ($r) { $r } else { $sug } }
}
$Nombre = ($Nombre.ToLower() -replace '[^a-z0-9_]', '_').Trim('_')
Write-Host "La imagen mide $($bmp0.Width)x$($bmp0.Height). Cada bloque de pared = 1 mapa de 128x128 píxeles."
if ($Ancho -le 0) {
    $r = if ($SinPreguntas) { '' } else { Read-Host "¿Cuántos bloques de ANCHO? [Enter = 4]" }
    $Ancho = if ($r) { [int]$r } else { 4 }
}
if ($Alto -le 0) {
    $sugAlto = [math]::Max(1, [math]::Round($Ancho / $prop))
    $r = if ($SinPreguntas) { '' } else { Read-Host "¿Cuántos bloques de ALTO? [Enter = $sugAlto, mantiene la proporción]" }
    $Alto = if ($r) { [int]$r } else { $sugAlto }
}
if ($Ancho * $Alto -gt 400) { Salir "Demasiado grande ($($Ancho*$Alto) mapas). Máximo 400 (ej. 25x16)." }
if (-not $Fondo) {
    $r = if ($SinPreguntas) { '' } else { Read-Host "Fondo donde la imagen no llega: 1 = transparente (se ve la pared), 2 = negro, 3 = blanco [Enter = 1]" }
    $Fondo = @{ '2' = 'negro'; '3' = 'blanco' }[$r]; if (-not $Fondo) { $Fondo = 'transparente' }
}

# ---- Ajustar la imagen al tamaño (sin deformarla) ----
$W = $Ancho * 128; $H = $Alto * 128
$bmp = New-Object System.Drawing.Bitmap $W, $H, ([System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::HighQuality
$g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
switch ($Fondo) { 'negro' { $g.Clear([System.Drawing.Color]::FromArgb(255, 12, 12, 12)) } 'blanco' { $g.Clear([System.Drawing.Color]::White) } default { $g.Clear([System.Drawing.Color]::Transparent) } }
$esc = [math]::Min($W / $bmp0.Width, $H / $bmp0.Height)
$w2 = [int]($bmp0.Width * $esc); $h2 = [int]($bmp0.Height * $esc)
$g.DrawImage($bmp0, [int](($W - $w2) / 2), [int](($H - $h2) / 2), $w2, $h2)
$g.Dispose(); $bmp0.Dispose()
$rect = New-Object System.Drawing.Rectangle 0, 0, $W, $H
$datos = $bmp.LockBits($rect, [System.Drawing.Imaging.ImageLockMode]::ReadOnly, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
$px = New-Object int[] ($W * $H)
[System.Runtime.InteropServices.Marshal]::Copy($datos.Scan0, $px, 0, $px.Length)
$bmp.UnlockBits($datos); $bmp.Dispose()

# ---- Números de mapa (desde 21000; del 20000 al 20999 son del logo de la sala de espera) ----
$carpetaImg = Join-Path $dir 'imagenes-evento'
New-Item -ItemType Directory $carpetaImg -Force | Out-Null
$contador = Join-Path $carpetaImg 'siguiente-id.txt'
if ($IdInicio -le 0) { $IdInicio = 21000; if (Test-Path $contador) { $IdInicio = [int](Get-Content $contador -Raw).Trim() } }
$mapas = Join-Path $dir 'mapas-evento'
$hechos = [CopixtsMapas]::Convertir($px, $Ancho, $Alto, $mapas, $IdInicio, $true)
if ($IdInicio -ge 21000) { Set-Content $contador ($IdInicio + $hechos) -Encoding ASCII }

# ---- Función para colgarla + copias en el mundo actual (sirve sin reiniciar) ----
$fnRepo = Join-Path $dir 'datapacks-evento\copixts-evento\data\copixts\functions\imagen'
Escribir-Funciones $fnRepo $Nombre $Ancho $Alto $IdInicio
$nivel = 'world'
if (Test-Path (Join-Path $dir 'server.properties')) { foreach ($l in Get-Content (Join-Path $dir 'server.properties')) { if ($l -match '^\s*level-name\s*=\s*(.+?)\s*$') { $nivel = $Matches[1] } } }
$mundo = Join-Path $dir $nivel
if (Test-Path $mundo) {
    New-Item -ItemType Directory (Join-Path $mundo 'data') -Force | Out-Null
    for ($i = 0; $i -lt $hechos; $i++) { Copy-Item (Join-Path $mapas "map_$($IdInicio + $i).dat") (Join-Path $mundo 'data') -Force }
    $fnMundo = Join-Path $mundo 'datapacks\copixts-evento\data\copixts\functions\imagen'
    if (Test-Path (Join-Path $mundo 'datapacks\copixts-evento')) { New-Item -ItemType Directory $fnMundo -Force | Out-Null; Copy-Item (Join-Path $fnRepo "$Nombre*.mcfunction") $fnMundo -Force }
}
Add-Content (Join-Path $carpetaImg 'lista.txt') ("{0}  {1}  {2}x{3} bloques  mapas {4}-{5}  ({6})" -f (Get-Date -Format 'yyyy-MM-dd HH:mm'), $Nombre, $Ancho, $Alto, $IdInicio, ($IdInicio + $hechos - 1), (Split-Path $Imagen -Leaf)) -Encoding UTF8

Write-Host ""
Write-Host "LISTO: '$Nombre' = $hechos mapas ($Ancho x $Alto bloques), números $IdInicio a $($IdInicio + $hechos - 1)." -ForegroundColor Green
Write-Host "En el juego (siendo OP):" -ForegroundColor Cyan
Write-Host "  1) /reload   (solo la primera vez después de crearla)"
Write-Host "  2) Ponte pegado a la pared, mirándola de frente, y escribe:"
Write-Host "       /function copixts:imagen/$Nombre" -ForegroundColor Yellow
Write-Host "     Queda centrada en ti y empieza a la altura de tus pies (sube $Alto bloques)."
Write-Host "  Quitarla:  /kill @e[type=glow_item_frame,tag=copixts_img_$Nombre]"
if (-not $SinPreguntas) { Read-Host "Enter para cerrar" }
