"""Copixts Co. - COMPLEJO MILITAR ABANDONADO de 400 x 400 (DÍA 2, «La señal de radio»).
Salida: servidor-minecraft/datapacks/copixts-evento/data/copixts/structures/base_grande/t<i>_<j>.nbt
        (25 trozos de 80 x 48 x 80; el script los coloca uno tras otro para no congelar el servidor)
        y herramientas/base-grande-zonas.json (centros de cada zona, para la horda del script).
Se coloca con  /evento dia2 base [0|90|180|270]  donde estés (tú = helipuerto central).

Zonas (norte arriba):
  NO  COMUNICACIONES Y MANDO: estación de radio con antena de 44 bloques (de aquí sale la señal),
      búnker de mando de acero, parabólicas, generadores.
  NE  AERÓDROMO: pista de 150 bloques, hangar grande con una avioneta, torre de control, depósito
      de combustible (4 tanques).
  SO  CUARTELES: 6 barracones con literas y taquillas, comedor, patio de armas con bandera,
      campo de entrenamiento.
  SE  ARMERÍA Y CUARENTENA: armería de acero con armeros, taller y parque de vehículos (camiones),
      patio de contenedores apilados y la ZONA DE CUARENTENA vallada (hospital de campaña y
      laboratorio: aquí empezó todo).
  CENTRO: plaza con el HELIPUERTO donde cae el lanzamiento de suministros.
  Muro de 4 m con alambre de cuchillas, 4 portones (N, S, E, O) y 12 torres de vigilancia.
El terreno lo prepara el script antes de colocar cada trozo (rellena huecos y quita colinas/árboles).
Uso: python herramientas/generar-base-grande.py   (pip install nbtlib pillow)"""
import os, random, math, json
import nbtlib
from nbtlib.tag import Compound, List, Int, String

random.seed(4002027)
W = D = 400
H = 48
T = 80                       # lado de cada trozo
S = 1                        # suelo de la estructura (y=0 tierra, y=1 suelo); el script la pone 2 bloques por debajo de tus pies
C = 200
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, 'servidor-minecraft', 'datapacks', 'copixts-evento', 'data', 'copixts', 'structures', 'base_grande')
CAJA = 'copixts:dia2/caja'
ARMERO = 'copixts:armas/cofre'
mundo = {}
ZONAS = {}


def parse(b):
    if '[' in b:
        nombre, props = b.split('[')[0], dict(p.split('=') for p in b[b.index('[') + 1:-1].split(','))
    else:
        nombre, props = b, {}
    if ':' not in nombre:
        nombre = 'minecraft:' + nombre
    return nombre, props


CACHE = {}


def pon(x, y, z, b, nbt=None, sobre=True):
    x, y, z = int(round(x)), int(round(y)), int(round(z))
    if not (0 <= x < W and 0 <= z < D and 0 <= y < H):
        return
    if not sobre and (x, y, z) in mundo and mundo[(x, y, z)][0] != 'minecraft:air':
        return
    if b not in CACHE:
        CACHE[b] = parse(b)
    n, p = CACHE[b]
    mundo[(x, y, z)] = (n, p, nbt)


def caja_(x0, y0, z0, x1, y1, z1, b):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                pon(x, y, z, b() if callable(b) else b)


def mezcla(op):
    t = sum(p for _, p in op); r = random.uniform(0, t)
    for b, p in op:
        r -= p
        if r <= 0:
            return b
    return op[-1][0]


def cofre(x, y, z, tabla, tipo='chest', facing='north'):
    if tipo == 'chest':
        pon(x, y, z, 'chest[facing=%s,type=single,waterlogged=false]' % facing, Compound({'id': String('minecraft:chest'), 'LootTable': String(tabla)}))
    else:
        pon(x, y, z, 'barrel[facing=up,open=false]', Compound({'id': String('minecraft:barrel'), 'LootTable': String(tabla)}))


def zona(nombre, x, z, guardias=6, radio=14):
    ZONAS[nombre] = {'c': [x - C, z - C], 'n': guardias, 'r': radio}


MURO = [('stone_bricks', 40), ('cracked_stone_bricks', 22), ('andesite', 12), ('mossy_stone_bricks', 10), ('cobblestone', 8), ('gray_concrete', 8)]
SUELO = [('coarse_dirt', 28), ('gravel', 18), ('dirt', 14), ('grass_block[snowy=false]', 14), ('packed_mud', 8), ('rooted_dirt', 6), ('dirt_path', 6), ('podzol[snowy=false]', 4)]
ASFALTO = [('gray_concrete', 50), ('black_concrete', 18), ('gray_concrete_powder', 8), ('cracked_deepslate_tiles', 6), ('andesite', 6)]
CEMENTO = [('light_gray_concrete', 30), ('gray_concrete', 20), ('stone_bricks', 15), ('cracked_stone_bricks', 15), ('andesite', 10), ('polished_andesite', 10)]
VERDE = [('green_terracotta', 50), ('green_concrete', 15), ('moss_block', 5), ('mossy_cobblestone', 6), ('cracked_stone_bricks', 6)]
ACERO = [('bunker_down:steel_block', 45), ('iron_block', 10), ('gray_concrete', 25), ('light_gray_concrete', 10), ('cracked_deepslate_tiles', 6)]
BARRAS = 'iron_bars[east=false,north=false,south=false,waterlogged=false,west=false]'
VALLA_PUAS = 'minetraps:barbed_wire_fence'

# =====================================================================  SUELO
for x in range(W):
    for z in range(D):
        pon(x, 0, z, 'dirt')
        pon(x, S, z, mezcla(SUELO))


def carretera(x0, z0, x1, z1, linea=True):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if random.random() < 0.93:
                pon(x, S, z, mezcla(ASFALTO))
    if linea:
        if x1 - x0 > z1 - z0:
            zc = (z0 + z1) // 2
            for x in range(x0, x1 + 1):
                if (x // 4) % 2 == 0 and random.random() < 0.85:
                    pon(x, S, zc, 'yellow_concrete')
        else:
            xc = (x0 + x1) // 2
            for z in range(z0, z1 + 1):
                if (z // 4) % 2 == 0 and random.random() < 0.85:
                    pon(xc, S, z, 'yellow_concrete')


carretera(194, 6, 205, 393)            # norte-sur
carretera(6, 194, 393, 205)            # este-oeste
carretera(16, 16, 23, 383, False); carretera(376, 16, 383, 383, False)       # anillo interior
carretera(16, 16, 383, 23, False); carretera(16, 376, 383, 383, False)

# =====================================================================  MURO, PORTONES Y TORRES
for i in range(2, 398):
    for (x, z) in [(i, 3), (i, 396), (3, i), (396, i)]:
        if (z in (3, 396) and 191 <= x <= 208) or (x in (3, 396) and 191 <= z <= 208):
            continue
        brecha = random.random() < 0.012
        alto = 0 if brecha else (2 if random.random() < 0.06 else 4)
        for y in range(S + 1, S + 1 + alto):
            pon(x, y, z, mezcla(MURO))
        if alto == 4 and random.random() < 0.85:
            pon(x, S + 5, z, 'minetraps:razor_wire')
# portones: pilares con viga amarilla y negra, sacos terreros y conos
for (gx, gz, vertical) in [(200, 3, False), (200, 396, False), (3, 200, True), (396, 200, True)]:
    for d in (-9, 9):
        px, pz = (gx, gz + d) if vertical else (gx + d, gz)
        caja_(px - 1, S + 1, pz - 1, px + 1, S + 8, pz + 1, lambda: mezcla(CEMENTO))
    for d in range(-8, 9):
        px, pz = (gx, gz + d) if vertical else (gx + d, gz)
        pon(px, S + 8, pz, 'yellow_concrete' if (d // 2) % 2 else 'black_concrete')
    for k in range(3):
        for d in range(-6 + k * 5, -2 + k * 5):
            off = 8 + k * 4
            px, pz = ((gx + off if gx < 200 else gx - off), gz + d) if vertical else (gx + d, (gz + off if gz < 200 else gz - off))
            pon(px, S + 1, pz, 'mud_bricks'); pon(px, S + 2, pz, 'mud_brick_slab[type=bottom,waterlogged=false]')
    for _ in range(5):
        d = random.randint(-8, 8); off = random.randint(1, 6)
        px, pz = ((gx + off if gx < 200 else gx - off), gz + d) if vertical else (gx + d, (gz + off if gz < 200 else gz - off))
        pon(px, S + 1, pz, 'vehicle:traffic_cone', sobre=False)
zona('puerta_norte', 200, 14, 6, 10); zona('puerta_sur', 200, 386, 6, 10); zona('puerta_oeste', 14, 200, 6, 10); zona('puerta_este', 386, 200, 6, 10)


def torre(x0, z0, alto=12):
    for y in range(S + 1, S + alto):
        for (dx, dz) in [(0, 0), (4, 0), (0, 4), (4, 4)]:
            pon(x0 + dx, y, z0 + dz, 'stripped_spruce_log[axis=y]')
        if y % 4 == 0:
            for d in range(1, 4):
                for (a, b) in [(x0 + d, z0), (x0 + d, z0 + 4)]:
                    pon(a, y, b, 'spruce_fence[east=true,north=false,south=false,waterlogged=false,west=true]')
                for (a, b) in [(x0, z0 + d), (x0 + 4, z0 + d)]:
                    pon(a, y, b, 'spruce_fence[east=false,north=true,south=true,waterlogged=false,west=false]')
    for x in range(x0 - 1, x0 + 6):
        for z in range(z0 - 1, z0 + 6):
            pon(x, S + alto, z, 'spruce_planks')
            if x in (x0 - 1, x0 + 5) or z in (z0 - 1, z0 + 5):
                pon(x, S + alto + 1, z, 'spruce_fence[east=false,north=false,south=false,waterlogged=false,west=false]')
            pon(x, S + alto + 4, z, 'spruce_slab[type=bottom,waterlogged=false]')
    for (dx, dz) in [(-1, -1), (5, -1), (-1, 5), (5, 5)]:
        for y in (S + alto + 2, S + alto + 3):
            pon(x0 + dx, y, z0 + dz, 'spruce_fence[east=false,north=false,south=false,waterlogged=false,west=false]')
    for y in range(S + 1, S + alto + 1):
        pon(x0 + 2, y, z0 + 2, 'spruce_planks'); pon(x0 + 2, y, z0 + 3, 'ladder[facing=south,waterlogged=false]')
    pon(x0 + 2, S + alto, z0 + 3, 'spruce_trapdoor[facing=south,half=top,open=false,powered=false,waterlogged=false]')
    pon(x0 + 2, S + alto + 1, z0 + 1, 'searchlight:searchlight')
    pon(x0 + 4, S + alto + 1, z0 + 4, 'lantern[hanging=false,waterlogged=false]')
    cofre(x0, S + alto + 1, z0, CAJA, 'barrel')


for (x, z) in [(6, 6), (389, 6), (6, 389), (389, 389), (98, 6), (298, 6), (98, 389), (298, 389), (6, 98), (6, 298), (389, 98), (389, 298)]:
    torre(x, z)


# =====================================================================  PIEZAS
def edificio(x0, z0, x1, z1, alto, mat, techo, puertas, ventanas=True, telas=True):
    caja_(x0, S, z0, x1, S, z1, lambda: mezcla(CEMENTO))
    for y in range(S + 1, S + alto + 1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if not (x in (x0, x1) or z in (z0, z1)):
                    pon(x, y, z, 'air'); continue
                if ventanas and y == S + 2 and (x + z) % 4 == 0 and not (x in (x0, x1) and z in (z0, z1)):
                    pon(x, y, z, 'glass_pane[east=false,north=false,south=false,waterlogged=false,west=false]' if random.random() < 0.5 else 'air')
                else:
                    pon(x, y, z, mezcla(mat))
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if random.random() < 0.05 and x0 < x < x1 and z0 < z < z1:
                pon(x, S + alto + 1, z, 'air'); pon(x, S + 1, z, mezcla([('gravel', 3), ('cobblestone', 2), ('cobweb', 1)]), sobre=False)
            else:
                pon(x, S + alto + 1, z, techo)
    for (px, pz, ancho) in puertas:
        for d in range(-(ancho // 2), ancho // 2 + 1):
            for y in range(S + 1, S + min(alto, 4) + 1):
                pon(px, y, pz + d, 'air') if px in (x0, x1) else pon(px + d, y, pz, 'air')
    if telas:
        for _ in range((x1 - x0) * (z1 - z0) // 18):
            pon(random.randint(x0 + 1, x1 - 1), S + alto, random.randint(z0 + 1, z1 - 1), 'cobweb', sobre=False)
    for x in range(x0 + 4, x1 - 2, 8):
        pon(x, S + alto, (z0 + z1) // 2, 'bunker_down:ceiling_lamp', sobre=False)


def cajas_en(x0, z0, x1, z1, n, tabla=CAJA):
    for _ in range(n):
        x, z = random.randint(x0 + 1, x1 - 1), random.randint(z0 + 1, z1 - 1)
        if mundo.get((x, S + 1, z), ('minecraft:air',))[0] == 'minecraft:air':
            cofre(x, S + 1, z, tabla, random.choice(['chest', 'barrel']), random.choice(['north', 'south', 'east', 'west']))


def sacos(x0, z0, dx, dz, n):
    for i in range(n):
        x, z = x0 + dx * i, z0 + dz * i
        pon(x, S + 1, z, 'mud_bricks'); pon(x, S + 2, z, 'mud_brick_slab[type=bottom,waterlogged=false]')


def camion(x0, z0, verde=True, quemado=False):
    cuerpo = 'green_concrete' if verde else 'brown_concrete'
    if quemado:
        cuerpo = 'black_concrete'
    for x in range(x0, x0 + 10):
        for z in range(z0, z0 + 5):
            pon(x, S + 1, z, 'black_concrete' if (x - x0 in (1, 2, 7, 8)) and z in (z0, z0 + 4) else 'air')
            pon(x, S + 2, z, cuerpo)
    for x in range(x0, x0 + 3):
        for z in range(z0, z0 + 5):
            for y in (S + 3, S + 4):
                pon(x, y, z, 'black_stained_glass' if x == x0 and y == S + 4 and z0 < z < z0 + 4 else (cuerpo if z in (z0, z0 + 4) or x <= x0 + 2 and (x == x0 + 2 or x == x0) else 'air'))
            pon(x, S + 5, z, 'coal_block' if quemado else 'green_terracotta')
    for x in range(x0 + 3, x0 + 10):
        for z in range(z0, z0 + 5):
            for y in (S + 3, S + 4, S + 5):
                if z in (z0, z0 + 4) or y == S + 5:
                    if random.random() < (0.5 if quemado else 0.88):
                        pon(x, y, z, 'coal_block' if quemado else 'green_wool')
    if not quemado and random.random() < 0.6:
        cofre(x0 + 8, S + 3, z0 + 2, CAJA, 'barrel')


def contenedor_carga(x0, y0, z0, color, abierto, largo=8):
    for x in range(x0, x0 + largo):
        for z in range(z0, z0 + 3):
            for y in range(y0, y0 + 3):
                borde = z in (z0, z0 + 2) or y in (y0, y0 + 2) or x in (x0, x0 + largo - 1)
                if abierto and x == x0 + largo - 1 and y < y0 + 2 and z == z0 + 1:
                    borde = False
                pon(x, y, z, color if borde else 'air')
    if abierto:
        cofre(x0 + 2, y0 + 1, z0 + 1, CAJA, 'barrel')


def helipuerto(cx, cz, r=7):
    for x in range(cx - r, cx + r + 1):
        for z in range(cz - r, cz + r + 1):
            pon(x, S, z, 'white_concrete' if max(abs(x - cx), abs(z - cz)) == r else 'gray_concrete')
    for d in range(-4, 5):
        pon(cx - 3, S, cz + d, 'yellow_concrete'); pon(cx + 3, S, cz + d, 'yellow_concrete')
    for d in range(-2, 3):
        pon(cx + d, S, cz, 'yellow_concrete')


def bengala(x, z):
    pon(x, S, z, 'hay_block[axis=y]'); pon(x, S + 1, z, 'campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]')


def crater(cx, cz, r):
    for x in range(int(cx - r - 1), int(cx + r + 2)):
        for z in range(int(cz - r - 1), int(cz + r + 2)):
            d = math.hypot(x - cx, z - cz)
            if d <= r:
                pon(x, S, z, mezcla([('black_concrete_powder', 4), ('coal_block', 2), ('blackstone', 2), ('gravel', 2)]))
                if d < r - 1:
                    pon(x, S, z, 'air'); pon(x, S - 1, z, 'black_concrete_powder')
                for y in range(S + 1, S + 4):
                    pon(x, y, z, 'air')


def tanque(cx, cz, r=5, alto=8):
    for x in range(cx - r - 1, cx + r + 2):
        for z in range(cz - r - 1, cz + r + 2):
            d = math.hypot(x - cx, z - cz)
            if d <= r + 0.5:
                for y in range(S + 1, S + alto + 1):
                    pon(x, y, z, 'white_concrete' if d > r - 0.6 else 'air')
                pon(x, S + alto + 1, z, 'light_gray_concrete')
                pon(x, S, z, 'gray_concrete')
    for y in range(S + 1, S + alto + 2):
        pon(cx + r + 1, y, cz, 'ladder[facing=east,waterlogged=false]')
    for a in range(0, 360, 20):
        pon(cx + round((r + 0.4) * math.cos(math.radians(a))), S + 4, cz + round((r + 0.4) * math.sin(math.radians(a))), 'red_concrete')


def tienda(x0, z0, largo=8, ancho=5):
    for x in range(x0, x0 + largo):
        for dz in range(ancho):
            h = ancho // 2 - abs(dz - ancho // 2)
            pon(x, S + 1 + h, z0 + dz, 'white_wool' if random.random() < 0.9 else 'air')
            for y in range(S + 1, S + 1 + h):
                pon(x, y, z0 + dz, 'air')
    pon(x0 + 2, S + 1, z0 + ancho // 2, 'white_bed[facing=north,occupied=false,part=foot]')
    pon(x0 + 1, S + 1, z0 + ancho // 2, 'white_bed[facing=north,occupied=false,part=head]')
    cofre(x0 + largo - 2, S + 1, z0 + ancho // 2, CAJA, 'barrel')


# =====================================================================  CENTRO: PLAZA Y HELIPUERTO (aquí cae el lanzamiento)
for x in range(165, 235):
    for z in range(165, 235):
        if random.random() < 0.92:
            pon(x, S, z, mezcla(CEMENTO))
helipuerto(C, C, 9)
for (x, z) in [(C - 11, C - 11), (C + 11, C - 11), (C - 11, C + 11), (C + 11, C + 11)]:
    bengala(x, z)
for (x0, z0, dx, dz, n) in [(170, 170, 1, 0, 12), (218, 170, 1, 0, 12), (170, 229, 1, 0, 12), (218, 229, 1, 0, 12),
                            (170, 171, 0, 1, 12), (229, 171, 0, 1, 12), (170, 217, 0, 1, 12), (229, 217, 0, 1, 12)]:
    sacos(x0, z0, dx, dz, n)
for y in range(S + 1, S + 14):                                                   # mástil con bandera rota
    pon(186, y, 186, 'iron_bars[east=false,north=false,south=false,waterlogged=false,west=false]')
for d in range(1, 4):
    pon(186 + d, S + 13, 186, 'red_wool' if d < 3 else 'air'); pon(186 + d, S + 12, 186, 'white_wool' if d < 2 else 'air')
for (x, z) in [(178, 200), (222, 200), (200, 178), (200, 222)]:
    pon(x, S + 1, z, 'searchlight:searchlight')
zona('plaza', 200, 200, 8, 22)

# =====================================================================  NO: COMUNICACIONES Y MANDO
edificio(50, 40, 105, 72, 7, CEMENTO, 'smooth_stone', [(77, 72, 3), (50, 56, 3), (105, 56, 3)])
for x in range(53, 103, 3):
    pon(x, S + 1, 41, 'biohazardchanges:console[facing=south]' if x % 2 else 'biohazardchanges:satcom_terminal[facing=south,powered=false]')
    pon(x, S + 1, 43, 'spruce_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]')
for x in range(65, 90):
    for z in (55, 56, 57):
        pon(x, S + 1, z, 'dark_oak_slab[type=top,waterlogged=false]' if 65 < x < 89 else 'spruce_planks')
pon(77, S + 2, 56, 'cartography_table'); pon(72, S + 2, 56, 'lectern[facing=south,has_book=false,powered=false]')
cajas_en(50, 40, 105, 72, 8)
AX, AZ = 77, 56                                                                  # antena de 44 bloques
for y in range(S + 9, H - 2):
    for (dx, dz) in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        pon(AX + dx, y, AZ + dz, BARRAS)
    if y % 4 == 0:
        for d in (-1, 0, 1):
            pon(AX + d, y, AZ - 1, 'iron_bars[east=true,north=false,south=false,waterlogged=false,west=true]')
            pon(AX + d, y, AZ + 1, 'iron_bars[east=true,north=false,south=false,waterlogged=false,west=true]')
    pon(AX, y, AZ, 'chain[axis=y,waterlogged=false]')
pon(AX, H - 2, AZ, 'shroomlight'); pon(AX, H - 1, AZ, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
for (x, z) in [(60, 46), (95, 66), (88, 46)]:
    pon(x, S + 9, z, 'biohazardchanges:antenna')
pon(100, S + 9, 44, 'orva_alarms:siren_base_war'); pon(55, S + 9, 68, 'orva_alarms:siren_base_war')
for (x, z) in [(40, 92), (116, 96)]:                                             # parabólicas
    for y in range(S + 1, S + 4):
        pon(x, y, z, 'iron_block')
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if abs(dx) + abs(dz) <= 3:
                pon(x + dx, S + 4 + (1 if abs(dx) + abs(dz) >= 3 else 0), z + dz, 'light_gray_concrete')
    pon(x, S + 6, z, 'iron_bars[east=false,north=false,south=false,waterlogged=false,west=false]')
zona('comunicaciones', 77, 56, 8, 22)
edificio(120, 40, 165, 85, 6, ACERO, 'bunker_down:steel_block_slab', [(142, 85, 3), (120, 62, 3)], ventanas=False)
for x in range(124, 162, 6):
    for z in (46, 78):
        pon(x, S + 1, z, 'spruce_planks'); pon(x + 1, S + 1, z, 'spruce_planks')
caja_(132, S + 1, 58, 152, S + 1, 66, 'dark_oak_planks')
pon(142, S + 2, 62, 'cartography_table'); pon(138, S + 2, 60, 'lantern[hanging=false,waterlogged=false]')
cajas_en(120, 40, 165, 85, 7)
zona('mando', 142, 62, 7, 20)
for x in range(60, 92, 4):                                                       # generadores
    pon(x, S + 1, 110, 'vehicle:fuel_drum'); pon(x, S + 1, 112, 'vehicle:industrial_fuel_drum'); pon(x + 1, S + 1, 111, 'iron_block')
sacos(56, 104, 1, 0, 40); sacos(56, 118, 1, 0, 40)
zona('generadores', 75, 111, 5, 18)

# =====================================================================  NE: AERÓDROMO
for x in range(225, 376):
    for z in range(38, 58):
        pon(x, S, z, mezcla([('gray_concrete', 70), ('cracked_deepslate_tiles', 6), ('gray_concrete_powder', 5), ('andesite', 5)]))
    if (x // 6) % 2 == 0:
        pon(x, S, 47, 'white_concrete'); pon(x, S, 48, 'white_concrete')
for x in list(range(228, 234)) + list(range(367, 373)):
    for z in range(40, 56, 2):
        pon(x, S, z, 'white_concrete')
for x in range(226, 376, 10):
    pon(x, S + 1, 37, 'searchlight:wall_light_red', sobre=False); pon(x, S + 1, 58, 'searchlight:wall_light_red', sobre=False)
# hangar con techo en arco, abierto al sur
for x in range(235, 291):
    for z in range(85, 121):
        pon(x, S, z, 'gray_concrete')
for x in range(235, 291):
    for k in range(0, 37):
        z = 85 + k
        alto = int(4 + 10 * math.sin(math.pi * (x - 235) / 55))
        if z == 85 or x in (235, 290) or z == 120:
            pass
        pon(x, S + alto, z, 'light_gray_concrete' if random.random() < 0.93 else 'air')
        if x in (235, 290) or z == 85:
            for y in range(S + 1, S + alto):
                if not (z == 120):
                    pon(x, y, z, mezcla(ACERO))
        else:
            for y in range(S + 1, S + alto):
                pon(x, y, z, 'air')
# avioneta dentro del hangar
for x in range(252, 274):
    pon(x, S + 2, 100, 'white_concrete'); pon(x, S + 3, 100, 'white_concrete')
    pon(x, S + 2, 101, 'white_concrete'); pon(x, S + 3, 101, 'light_gray_concrete')
for z in range(88, 114):
    if abs(z - 100) > 1:
        pon(258, S + 3, z, 'white_concrete'); pon(259, S + 3, z, 'white_concrete')
for z in range(96, 106):
    pon(272, S + 4, z, 'white_concrete') if abs(z - 100) < 4 else None
for y in range(S + 4, S + 8):
    pon(273, y, 100, 'red_concrete')
pon(251, S + 3, 100, 'black_stained_glass'); pon(251, S + 2, 101, 'gray_concrete')
pon(254, S + 1, 100, 'black_concrete'); pon(260, S + 1, 97, 'black_concrete'); pon(260, S + 1, 104, 'black_concrete')
cajas_en(235, 85, 290, 120, 6)
zona('hangar', 262, 103, 8, 22)
for y in range(S + 1, S + 21):                                                   # torre de control
    for x in range(315, 324):
        for z in range(85, 94):
            if x in (315, 323) or z in (85, 93):
                pon(x, y, z, mezcla(CEMENTO) if y < S + 17 else ('light_blue_stained_glass' if y < S + 20 else 'smooth_stone'))
            elif y < S + 20:
                pon(x, y, z, 'air')
    pon(319, y, 89, 'ladder[facing=south,waterlogged=false]') if y < S + 17 else None
    pon(319, y, 88, 'stone_bricks') if y < S + 17 else None
for x in range(316, 323):
    for z in range(86, 93):
        pon(x, S + 16, z, 'smooth_stone_slab[type=top,waterlogged=false]')
pon(319, S + 16, 89, 'spruce_trapdoor[facing=south,half=top,open=false,powered=false,waterlogged=false]')
pon(317, S + 17, 87, 'biohazardchanges:console[facing=south]'); pon(321, S + 17, 87, 'biohazardchanges:satcom_terminal[facing=south,powered=false]')
cofre(321, S + 17, 91, CAJA, 'chest', 'north'); pon(319, S + 21, 89, 'orva_alarms:siren_base_war')
for y in range(S + 1, S + 4):
    for (x, z) in [(316, 94), (322, 94)]:
        pon(x, y, z, 'air')
zona('torre_control', 319, 89, 5, 16)
for (x, z) in [(330, 140), (352, 140), (330, 164), (352, 164)]:
    tanque(x, z)
carretera(300, 128, 368, 132, False)
zona('combustible', 341, 152, 6, 20)

# =====================================================================  SO: CUARTELES
for (bx, bz) in [(40, 225), (58, 225), (76, 225), (40, 270), (58, 270), (76, 270)]:
    edificio(bx, bz, bx + 12, bz + 28, 4, VERDE, 'dark_oak_slab[type=bottom,waterlogged=false]', [(bx + 6, bz + 28, 3), (bx + 6, bz, 3)])
    for z in range(bz + 2, bz + 27, 3):
        for x in (bx + 1, bx + 10):
            pon(x, S + 1, z, 'red_wool'); pon(x + 1, S + 1, z, 'red_wool')
            pon(x, S + 2, z, 'spruce_slab[type=bottom,waterlogged=false]'); pon(x + 1, S + 2, z, 'spruce_slab[type=bottom,waterlogged=false]')
            pon(x, S + 3, z, 'green_wool'); pon(x + 1, S + 3, z, 'green_wool')
        if random.random() < 0.35:
            cofre(bx + 6, S + 1, z, CAJA, 'barrel')
zona('cuarteles', 70, 260, 9, 30)
edificio(110, 225, 160, 250, 5, CEMENTO, 'smooth_stone', [(135, 250, 5), (110, 237, 3)])
for z in range(229, 247, 4):
    for x in range(115, 156):
        pon(x, S + 1, z, 'spruce_planks' if x % 10 else 'spruce_fence[east=false,north=false,south=false,waterlogged=false,west=false]')
for x in range(114, 157, 6):
    pon(x, S + 1, 248, 'smoker[facing=north,lit=false]'); pon(x + 1, S + 1, 248, 'cauldron')
cajas_en(110, 225, 160, 250, 5)
zona('comedor', 135, 237, 6, 20)
for x in range(110, 172):
    for z in range(265, 322):
        if random.random() < 0.9:
            pon(x, S, z, 'packed_mud' if random.random() < 0.7 else 'dirt_path')
for y in range(S + 1, S + 16):
    pon(140, y, 292, BARRAS)
for d in range(1, 5):
    pon(140 + d, S + 15, 292, 'green_wool'); pon(140 + d, S + 14, 292, 'green_wool' if d < 4 else 'air')
zona('patio', 140, 292, 6, 25)
for i in range(14):                                                              # campo de entrenamiento
    x, z = random.randint(42, 98), random.randint(322, 368)
    t = random.choice(['muro', 'troncos', 'paja', 'escalera'])
    if t == 'muro':
        for d in range(4):
            pon(x + d, S + 1, z, 'oak_planks'); pon(x + d, S + 2, z, 'oak_planks')
    elif t == 'troncos':
        for d in range(5):
            pon(x + d, S + 1, z, 'oak_log[axis=x]')
    elif t == 'paja':
        for d in range(3):
            pon(x, S + 1, z + d, 'hay_block[axis=y]')
    else:
        for y in range(S + 1, S + 5):
            pon(x, y, z, 'oak_planks'); pon(x, y, z + 1, 'ladder[facing=south,waterlogged=false]')
zona('entrenamiento', 70, 345, 6, 25)

# =====================================================================  SE: ARMERÍA, TALLER, VEHÍCULOS, CONTENEDORES Y CUARENTENA
edificio(230, 225, 275, 255, 7, ACERO, 'bunker_down:steel_block_slab', [(252, 225, 3), (230, 240, 3)], ventanas=False)
for x in range(233, 273, 3):
    pon(x, S + 1, 254, 'gray_concrete'); pon(x, S + 2, 254, 'iron_bars[east=true,north=false,south=false,waterlogged=false,west=true]')
for (x, z) in [(240, 252), (250, 252), (260, 252), (268, 252)]:
    cofre(x, S + 1, z, ARMERO, 'chest', 'north')
cajas_en(230, 225, 275, 255, 6)
zona('armeria', 252, 240, 8, 22)
edificio(290, 225, 350, 250, 7, ACERO, 'bunker_down:steel_block_slab', [(305, 250, 7), (320, 250, 7), (335, 250, 7)], ventanas=False)
camion(296, 230); camion(316, 236, verde=False)
for z in range(228, 248, 5):
    pon(348, S + 1, z, 'vehicle:fuel_drum')
pon(345, S + 1, 247, 'vehicle:gas_pump')
zona('taller', 320, 237, 6, 22)
for i, (x, z) in enumerate([(296, 265), (310, 265), (324, 265), (338, 265), (296, 280), (310, 280), (324, 280), (338, 280)]):
    camion(x, z, verde=i % 3 != 2, quemado=i in (3, 5))
zona('vehiculos', 322, 282, 7, 24)
for i in range(18):                                                              # patio de contenedores
    x = 232 + (i % 6) * 10; z = 322 + (i // 6) * 16
    colores = ['orange_terracotta', 'blue_terracotta', 'red_terracotta', 'green_terracotta', 'cyan_terracotta', 'white_terracotta']
    contenedor_carga(x, S + 1, z, random.choice(colores), random.random() < 0.4)
    if random.random() < 0.5:
        contenedor_carga(x, S + 4, z, random.choice(colores), False)
    if random.random() < 0.2:
        contenedor_carga(x, S + 7, z, random.choice(colores), False)
zona('contenedores', 260, 347, 8, 25)
# zona de cuarentena vallada: hospital de campaña y laboratorio
for x in range(308, 378):
    for z in (308, 377):
        if not (338 <= x <= 344 and z == 308):
            pon(x, S + 1, z, VALLA_PUAS); pon(x, S + 2, z, VALLA_PUAS)
for z in range(308, 378):
    for x in (308, 377):
        pon(x, S + 1, z, VALLA_PUAS); pon(x, S + 2, z, VALLA_PUAS)
for x in range(338, 345):
    pon(x, S + 3, 308, 'yellow_concrete' if x % 2 else 'black_concrete')
for (x, z) in [(314, 316), (326, 316), (314, 330), (326, 330), (314, 344), (326, 344)]:
    tienda(x, z)
edificio(345, 320, 372, 345, 5, [('white_concrete', 50), ('light_gray_concrete', 20), ('quartz_bricks', 15), ('cracked_stone_bricks', 10)],
         'smooth_quartz', [(345, 332, 3), (358, 345, 3)])
for x in range(348, 370, 3):
    pon(x, S + 1, 322, 'brewing_stand[has_bottle_0=false,has_bottle_1=false,has_bottle_2=false]'); pon(x + 1, S + 1, 322, 'white_concrete')
    pon(x, S + 1, 343, 'iron_block'); pon(x, S + 2, 343, 'glass')
cajas_en(345, 320, 372, 345, 5); cajas_en(308, 350, 377, 377, 4)
for _ in range(60):
    pon(random.randint(310, 375), S + 1, random.randint(310, 375), mezcla([('red_carpet', 4), ('cobweb', 2), ('skeleton_skull[rotation=7]', 1), ('bone_block[axis=y]', 1)]), sobre=False)
zona('cuarentena', 342, 342, 9, 28)

# =====================================================================  RESTOS POR TODA LA BASE
for _ in range(16):
    crater(random.randint(30, 370), random.randint(30, 370), random.uniform(2, 4))
for _ in range(12):                                                              # coches quemados en las carreteras
    if random.random() < 0.5:
        camion(random.randint(30, 360), random.randint(190, 200), quemado=True)
    else:
        camion(random.randint(190, 192), random.randint(30, 360), quemado=True)
for _ in range(500):
    pon(random.randint(8, 391), S + 1, random.randint(8, 391), mezcla([('cobblestone', 4), ('gravel', 3), ('stone_brick_slab[type=bottom,waterlogged=false]', 3),
                                                                        ('iron_trapdoor[facing=north,half=bottom,open=false,powered=false,waterlogged=false]', 2),
                                                                        ('red_carpet', 4), ('minetraps:barbed_wire', 3), ('vehicle:traffic_cone', 1),
                                                                        ('oak_fence[east=false,north=false,south=false,waterlogged=false,west=false]', 2),
                                                                        ('skeleton_skull[rotation=3]', 1), ('chain[axis=x,waterlogged=false]', 1)]), sobre=False)
for _ in range(14):                                                              # nidos de sacos terreros con cajas
    x, z = random.randint(30, 370), random.randint(30, 370)
    for (dx, dz) in [(-2, -2), (-1, -2), (0, -2), (1, -2), (2, -2), (-2, -1), (-2, 0), (2, -1), (2, 0)]:
        pon(x + dx, S + 1, z + dz, 'mud_bricks', sobre=False)
    cofre(x, S + 1, z, CAJA, 'barrel')

# =====================================================================  ESCRIBIR LOS 25 TROZOS
os.makedirs(SALIDA, exist_ok=True)
trozos = {}
for (x, y, z), v in mundo.items():
    trozos.setdefault((x // T, z // T), []).append(((x % T, y, z % T), v))
total, cofres = 0, 0
for (i, j), lista in sorted(trozos.items()):
    paleta, idx, bloques = [], {}, []
    for (x, y, z), (nombre, props, nbt) in sorted(lista, key=lambda t: (t[0][1], t[0][2], t[0][0])):
        clave = (nombre, tuple(sorted(props.items())))
        if clave not in idx:
            idx[clave] = len(paleta)
            c = Compound({'Name': String(nombre)})
            if props:
                c['Properties'] = Compound({k: String(v) for k, v in props.items()})
            paleta.append(c)
        b = Compound({'pos': List[Int]([Int(x), Int(y), Int(z)]), 'state': Int(idx[clave])})
        if nbt is not None:
            b['nbt'] = nbt; cofres += 1
        bloques.append(b)
    raiz = nbtlib.File({'DataVersion': Int(3465), 'size': List[Int]([Int(T), Int(H), Int(T)]),
                        'palette': List[Compound](paleta), 'blocks': List[Compound](bloques), 'entities': List[Compound]([])})
    raiz.save(os.path.join(SALIDA, 't%d_%d.nbt' % (i, j)), gzipped=True)
    total += len(bloques)
json.dump(ZONAS, open(os.path.join(RAIZ, 'herramientas', 'base-grande-zonas.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(f'{SALIDA}\n  {len(trozos)} trozos, {total} bloques, {cofres} cofres/barriles, {len(ZONAS)} zonas')
print(json.dumps({k: v['c'] for k, v in ZONAS.items()}))

# =====================================================================  VISTA PREVIA (desde arriba)
try:
    from PIL import Image, ImageDraw
    import tempfile
    COL = {'stone_bricks': (122, 121, 122), 'cracked_stone_bricks': (110, 108, 108), 'mossy_stone_bricks': (100, 118, 90), 'andesite': (136, 136, 137),
           'cobblestone': (120, 120, 120), 'gray_concrete': (60, 63, 67), 'light_gray_concrete': (140, 140, 132), 'white_concrete': (207, 213, 214),
           'yellow_concrete': (240, 175, 21), 'green_terracotta': (76, 83, 42), 'green_concrete': (73, 91, 36), 'green_wool': (84, 109, 27),
           'red_wool': (160, 39, 34), 'gravel': (131, 127, 126), 'coarse_dirt': (119, 85, 59), 'packed_mud': (142, 106, 79), 'dirt_path': (148, 122, 65),
           'smooth_stone': (158, 158, 158), 'spruce_planks': (114, 84, 48), 'spruce_slab': (114, 84, 48), 'mud_bricks': (137, 103, 79),
           'mud_brick_slab': (137, 103, 79), 'iron_block': (220, 220, 220), 'orange_terracotta': (161, 83, 37), 'blue_terracotta': (74, 59, 91),
           'red_terracotta': (143, 61, 46), 'cyan_terracotta': (86, 91, 91), 'white_terracotta': (209, 178, 161), 'black_concrete': (8, 10, 15),
           'black_concrete_powder': (25, 27, 32), 'coal_block': (16, 16, 16), 'dirt': (134, 96, 67), 'grass_block': (95, 140, 60),
           'podzol': (91, 63, 24), 'rooted_dirt': (144, 103, 76), 'white_wool': (234, 236, 236), 'smooth_quartz': (236, 231, 224),
           'steel_block': (90, 95, 100), 'steel_block_slab': (90, 95, 100), 'dark_oak_slab': (66, 43, 20), 'red_concrete': (142, 33, 33)}

    def col(n):
        n = n.split(':')[1]
        c = COL.get(n)
        if c is None:
            h = sum(map(ord, n)); c = (70 + h % 110, 70 + (h // 7) % 110, 70 + (h // 13) % 110)
        return c
    alto = {}
    for (x, y, z), (n, _, _) in mundo.items():
        if n != 'minecraft:air' and y >= alto.get((x, z), (-1, None))[0]:
            alto[(x, z)] = (y, n)
    img = Image.new('RGB', (W, D), (40, 60, 40))
    for (x, z), (y, n) in alto.items():
        img.putpixel((x, z), tuple(min(255, int(v * (0.75 + y * 0.03))) for v in col(n)))
    E = 3
    big = img.resize((W * E, D * E), Image.NEAREST)
    dr = ImageDraw.Draw(big)
    for k, v in ZONAS.items():
        x, z = (v['c'][0] + C) * E, (v['c'][1] + C) * E
        dr.text((x - 20, z - 6), k.replace('_', ' ').upper(), fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    for i in range(1, 5):
        dr.line([(i * T * E, 0), (i * T * E, D * E)], fill=(255, 255, 255, 40), width=1)
        dr.line([(0, i * T * E), (W * E, i * T * E)], fill=(255, 255, 255, 40), width=1)
    big.save(os.path.join(tempfile.gettempdir(), 'base-grande-vista.png'))
except Exception as e:
    print('vista previa:', e)
