"""Copixts Co. - BASE MILITAR MEDIANA de 200 x 200 (DÍA 2, «La señal de radio»). Es la base por defecto.
Salida: servidor-minecraft/datapacks/copixts-evento/data/copixts/structures/base_media/t<i>_<j>.nbt
        (16 trozos de 50 x 44 x 50; el script los coloca uno tras otro) y herramientas/base-media-zonas.json.
Se coloca con  /evento dia2 base [0|90|180|270]  donde estés (tú = helipuerto central).
  NO comunicaciones (antena de 40 bloques), búnker de mando y generadores
  NE hangar con avioneta, pista corta, torre de control, 2 tanques de combustible
  SO 4 barracones, comedor, patio de armas
  SE armería, vehículos, contenedores y ZONA DE CUARENTENA (hospital de campaña y laboratorio)
  CENTRO plaza con el helipuerto (lanzamiento). Muro con alambre, 4 portones y 8 torres.
Uso: python herramientas/generar-base-media.py   (pip install nbtlib pillow)"""
import os, random, math, json
import nbtlib
from nbtlib.tag import Compound, List, Int, String

random.seed(2002027)
W = D = 200
H = 44
T = 50                       # lado de cada trozo
S = 1                        # suelo de la estructura (y=0 tierra, y=1 suelo); el script la pone 2 bloques por debajo de tus pies
C = 100
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, 'servidor-minecraft', 'datapacks', 'copixts-evento', 'data', 'copixts', 'structures', 'base_media')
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



# =====================================================================  SUELO, CARRETERAS, MURO, PORTONES Y TORRES
for x in range(W):
    for z in range(D):
        pon(x, 0, z, 'dirt')
        pon(x, S, z, mezcla(SUELO))
carretera(96, 4, 103, 195)             # norte-sur
carretera(4, 96, 195, 103)             # este-oeste
for i in range(1, 199):
    for (x, z) in [(i, 2), (i, 197), (2, i), (197, i)]:
        if (z in (2, 197) and 92 <= x <= 107) or (x in (2, 197) and 92 <= z <= 107):
            continue
        brecha = random.random() < 0.015
        alto = 0 if brecha else (2 if random.random() < 0.06 else 4)
        for y in range(S + 1, S + 1 + alto):
            pon(x, y, z, mezcla(MURO))
        if alto == 4 and random.random() < 0.85:
            pon(x, S + 5, z, 'minetraps:razor_wire')
for (gx, gz, vertical) in [(100, 2, False), (100, 197, False), (2, 100, True), (197, 100, True)]:
    for d in (-8, 8):
        px, pz = (gx, gz + d) if vertical else (gx + d, gz)
        caja_(px - 1, S + 1, pz - 1, px + 1, S + 8, pz + 1, lambda: mezcla(CEMENTO))
    for d in range(-7, 8):
        px, pz = (gx, gz + d) if vertical else (gx + d, gz)
        pon(px, S + 8, pz, 'yellow_concrete' if (d // 2) % 2 else 'black_concrete')
    for k in range(2):
        for d in range(-6 + k * 6, -2 + k * 6):
            off = 6 + k * 4
            px, pz = ((gx + off if gx < 100 else gx - off), gz + d) if vertical else (gx + d, (gz + off if gz < 100 else gz - off))
            pon(px, S + 1, pz, 'mud_bricks'); pon(px, S + 2, pz, 'mud_brick_slab[type=bottom,waterlogged=false]')
    for _ in range(4):
        d = random.randint(-7, 7); off = random.randint(1, 5)
        px, pz = ((gx + off if gx < 100 else gx - off), gz + d) if vertical else (gx + d, (gz + off if gz < 100 else gz - off))
        pon(px, S + 1, pz, 'vehicle:traffic_cone', sobre=False)
zona('puerta_norte', 100, 12, 5, 8); zona('puerta_sur', 100, 188, 5, 8); zona('puerta_oeste', 12, 100, 5, 8); zona('puerta_este', 188, 100, 5, 8)
for (x, z) in [(5, 5), (190, 5), (5, 190), (190, 190), (50, 5), (146, 190), (5, 146), (190, 50)]:
    torre(x, z)

# =====================================================================  CENTRO: PLAZA Y HELIPUERTO (aquí cae el lanzamiento)
for x in range(80, 120):
    for z in range(80, 120):
        if random.random() < 0.92:
            pon(x, S, z, mezcla(CEMENTO))
helipuerto(C, C, 8)
for (x, z) in [(C - 10, C - 10), (C + 10, C - 10), (C - 10, C + 10), (C + 10, C + 10)]:
    bengala(x, z)
for (x0, z0, dx, dz, n) in [(81, 81, 1, 0, 9), (110, 81, 1, 0, 9), (81, 118, 1, 0, 9), (110, 118, 1, 0, 9),
                            (81, 82, 0, 1, 9), (118, 82, 0, 1, 9), (81, 109, 0, 1, 9), (118, 109, 0, 1, 9)]:
    sacos(x0, z0, dx, dz, n)
for y in range(S + 1, S + 14):
    pon(88, y, 88, BARRAS)
for d in range(1, 4):
    pon(88 + d, S + 13, 88, 'red_wool' if d < 3 else 'air'); pon(88 + d, S + 12, 88, 'white_wool' if d < 2 else 'air')
for (x, z) in [(84, 100), (115, 100), (100, 84), (100, 115)]:
    pon(x, S + 1, z, 'searchlight:searchlight')
zona('plaza', 100, 100, 7, 16)

# =====================================================================  NO: COMUNICACIONES Y MANDO
edificio(12, 12, 50, 38, 6, CEMENTO, 'smooth_stone', [(31, 38, 3), (50, 25, 3)])
for x in range(15, 48, 3):
    pon(x, S + 1, 13, 'biohazardchanges:console[facing=south]' if x % 2 else 'biohazardchanges:satcom_terminal[facing=south,powered=false]')
    pon(x, S + 1, 15, 'spruce_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]')
for x in range(22, 41):
    for z in (24, 25, 26):
        pon(x, S + 1, z, 'dark_oak_slab[type=top,waterlogged=false]' if 22 < x < 40 else 'spruce_planks')
pon(31, S + 2, 25, 'cartography_table'); pon(27, S + 2, 25, 'lectern[facing=south,has_book=false,powered=false]')
cajas_en(12, 12, 50, 38, 5)
AX, AZ = 31, 25
for y in range(S + 8, H - 2):
    for (dx, dz) in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        pon(AX + dx, y, AZ + dz, BARRAS)
    if y % 4 == 0:
        for d in (-1, 0, 1):
            pon(AX + d, y, AZ - 1, 'iron_bars[east=true,north=false,south=false,waterlogged=false,west=true]')
            pon(AX + d, y, AZ + 1, 'iron_bars[east=true,north=false,south=false,waterlogged=false,west=true]')
    pon(AX, y, AZ, 'chain[axis=y,waterlogged=false]')
pon(AX, H - 2, AZ, 'shroomlight'); pon(AX, H - 1, AZ, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
for (x, z) in [(18, 18), (45, 33)]:
    pon(x, S + 8, z, 'biohazardchanges:antenna')
pon(46, S + 8, 15, 'orva_alarms:siren_base_war')
for (x, z) in [(14, 50), (44, 50)]:
    for y in range(S + 1, S + 4):
        pon(x, y, z, 'iron_block')
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if abs(dx) + abs(dz) <= 3:
                pon(x + dx, S + 4 + (1 if abs(dx) + abs(dz) >= 3 else 0), z + dz, 'light_gray_concrete')
zona('comunicaciones', 31, 25, 7, 18)
edificio(56, 12, 86, 42, 6, ACERO, 'bunker_down:steel_block_slab', [(71, 42, 3), (56, 27, 3)], ventanas=False)
caja_(64, S + 1, 24, 78, S + 1, 30, 'dark_oak_planks')
pon(71, S + 2, 27, 'cartography_table'); pon(67, S + 2, 25, 'lantern[hanging=false,waterlogged=false]')
for x in range(60, 84, 6):
    for z in (16, 38):
        pon(x, S + 1, z, 'spruce_planks'); pon(x + 1, S + 1, z, 'spruce_planks')
cajas_en(56, 12, 86, 42, 5)
zona('mando', 71, 28, 6, 15)
for x in range(20, 50, 4):
    pon(x, S + 1, 62, 'vehicle:fuel_drum'); pon(x, S + 1, 64, 'vehicle:industrial_fuel_drum'); pon(x + 1, S + 1, 63, 'iron_block')
sacos(18, 58, 1, 0, 34); sacos(18, 68, 1, 0, 34)
zona('generadores', 35, 63, 5, 14)

# =====================================================================  NE: HANGAR, PISTA CORTA, TORRE DE CONTROL Y COMBUSTIBLE
for x in range(112, 192):
    for z in range(46, 58):
        pon(x, S, z, mezcla([('gray_concrete', 70), ('cracked_deepslate_tiles', 6), ('gray_concrete_powder', 5), ('andesite', 5)]))
    if (x // 6) % 2 == 0:
        pon(x, S, 51, 'white_concrete'); pon(x, S, 52, 'white_concrete')
for x in range(113, 193, 8):
    pon(x, S + 1, 45, 'searchlight:wall_light_red', sobre=False); pon(x, S + 1, 58, 'searchlight:wall_light_red', sobre=False)
for x in range(118, 162):
    for z in range(12, 41):
        pon(x, S, z, 'gray_concrete')
        alto = int(4 + 8 * math.sin(math.pi * (x - 118) / 43))
        pon(x, S + alto, z, 'light_gray_concrete' if random.random() < 0.93 else 'air')
        for y in range(S + 1, S + alto):
            pon(x, y, z, mezcla(ACERO) if (x in (118, 161) or z == 12) else 'air')
for x in range(130, 148):
    pon(x, S + 2, 26, 'white_concrete'); pon(x, S + 3, 26, 'white_concrete')
    pon(x, S + 2, 27, 'white_concrete'); pon(x, S + 3, 27, 'light_gray_concrete')
for z in range(17, 37):
    if abs(z - 26.5) > 1:
        pon(135, S + 3, z, 'white_concrete'); pon(136, S + 3, z, 'white_concrete')
for y in range(S + 4, S + 7):
    pon(147, y, 26, 'red_concrete')
pon(129, S + 3, 26, 'black_stained_glass')
cajas_en(118, 12, 161, 40, 4)
zona('hangar', 140, 27, 7, 18)
for y in range(S + 1, S + 19):
    for x in range(170, 178):
        for z in range(12, 20):
            if x in (170, 177) or z in (12, 19):
                pon(x, y, z, mezcla(CEMENTO) if y < S + 15 else ('light_blue_stained_glass' if y < S + 18 else 'smooth_stone'))
            elif y < S + 18:
                pon(x, y, z, 'air')
    if y < S + 15:
        pon(173, y, 15, 'stone_bricks'); pon(173, y, 16, 'ladder[facing=south,waterlogged=false]')
for x in range(171, 177):
    for z in range(13, 19):
        pon(x, S + 14, z, 'smooth_stone_slab[type=top,waterlogged=false]')
pon(173, S + 14, 16, 'spruce_trapdoor[facing=south,half=top,open=false,powered=false,waterlogged=false]')
pon(171, S + 15, 13, 'biohazardchanges:console[facing=south]'); cofre(176, S + 15, 18, CAJA, 'chest', 'north')
for y in range(S + 1, S + 4):
    pon(173, y, 19, 'air')
for (x, z) in [(132, 74), (154, 74)]:
    tanque(x, z)
zona('combustible', 143, 74, 6, 18)

# =====================================================================  SO: CUARTELES, COMEDOR Y PATIO
for bx in (12, 28, 44, 60):
    bz = 112
    edificio(bx, bz, bx + 12, bz + 26, 4, VERDE, 'dark_oak_slab[type=bottom,waterlogged=false]', [(bx + 6, bz + 26, 3), (bx + 6, bz, 3)])
    for z in range(bz + 2, bz + 25, 3):
        for x in (bx + 1, bx + 10):
            pon(x, S + 1, z, 'red_wool'); pon(x + 1, S + 1, z, 'red_wool')
            pon(x, S + 2, z, 'spruce_slab[type=bottom,waterlogged=false]'); pon(x + 1, S + 2, z, 'spruce_slab[type=bottom,waterlogged=false]')
            pon(x, S + 3, z, 'green_wool'); pon(x + 1, S + 3, z, 'green_wool')
        if random.random() < 0.35:
            cofre(bx + 6, S + 1, z, CAJA, 'barrel')
zona('cuarteles', 42, 125, 8, 22)
edificio(12, 148, 56, 170, 5, CEMENTO, 'smooth_stone', [(34, 148, 5), (56, 159, 3)])
for z in range(152, 168, 4):
    for x in range(16, 53):
        pon(x, S + 1, z, 'spruce_planks' if x % 10 else 'spruce_fence[east=false,north=false,south=false,waterlogged=false,west=false]')
for x in range(15, 54, 6):
    pon(x, S + 1, 169, 'smoker[facing=north,lit=false]'); pon(x + 1, S + 1, 169, 'cauldron')
cajas_en(12, 148, 56, 170, 4)
zona('comedor', 34, 159, 6, 16)
for x in range(62, 92):
    for z in range(146, 190):
        if random.random() < 0.9:
            pon(x, S, z, 'packed_mud' if random.random() < 0.7 else 'dirt_path')
for y in range(S + 1, S + 16):
    pon(77, y, 168, BARRAS)
for d in range(1, 5):
    pon(77 + d, S + 15, 168, 'green_wool'); pon(77 + d, S + 14, 168, 'green_wool' if d < 4 else 'air')
for i in range(8):
    x, z = random.randint(64, 90), random.randint(176, 188)
    for d in range(4):
        pon(x + d, S + 1, z, random.choice(['oak_planks', 'hay_block[axis=y]', 'oak_log[axis=x]']))
zona('patio', 77, 168, 6, 18)

# =====================================================================  SE: ARMERÍA, VEHÍCULOS, CONTENEDORES Y CUARENTENA
edificio(112, 112, 146, 136, 6, ACERO, 'bunker_down:steel_block_slab', [(129, 112, 3), (112, 124, 3)], ventanas=False)
for x in range(115, 144, 3):
    pon(x, S + 1, 135, 'gray_concrete'); pon(x, S + 2, 135, 'iron_bars[east=true,north=false,south=false,waterlogged=false,west=true]')
for x in (119, 127, 135, 141):
    cofre(x, S + 1, 133, ARMERO, 'chest', 'north')
cajas_en(112, 112, 146, 136, 4)
zona('armeria', 129, 124, 7, 16)
for i, (x, z) in enumerate([(112, 142), (126, 142), (140, 142), (112, 152), (126, 152)]):
    camion(x, z, verde=i != 2, quemado=i == 3)
for z in range(143, 160, 4):
    pon(152, S + 1, z, 'vehicle:fuel_drum')
pon(152, S + 1, 158, 'vehicle:gas_pump')
zona('vehiculos', 130, 151, 6, 16)
for i in range(8):
    x = 112 + (i % 4) * 10; z = 166 + (i // 4) * 14
    colores = ['orange_terracotta', 'blue_terracotta', 'red_terracotta', 'green_terracotta', 'cyan_terracotta', 'white_terracotta']
    contenedor_carga(x, S + 1, z, random.choice(colores), random.random() < 0.45)
    if random.random() < 0.5:
        contenedor_carga(x, S + 4, z, random.choice(colores), False)
zona('contenedores', 130, 177, 6, 16)
for x in range(156, 194):
    for z in (112, 193):
        if not (172 <= x <= 177 and z == 112):
            pon(x, S + 1, z, VALLA_PUAS); pon(x, S + 2, z, VALLA_PUAS)
for z in range(112, 194):
    for x in (156, 193):
        pon(x, S + 1, z, VALLA_PUAS); pon(x, S + 2, z, VALLA_PUAS)
for x in range(172, 178):
    pon(x, S + 3, 112, 'yellow_concrete' if x % 2 else 'black_concrete')
for (x, z) in [(160, 118), (160, 130), (176, 118)]:
    tienda(x, z)
edificio(164, 146, 190, 172, 5, [('white_concrete', 50), ('light_gray_concrete', 20), ('quartz_bricks', 15), ('cracked_stone_bricks', 10)],
         'smooth_quartz', [(164, 159, 3), (177, 146, 3)])
for x in range(167, 188, 3):
    pon(x, S + 1, 148, 'brewing_stand[has_bottle_0=false,has_bottle_1=false,has_bottle_2=false]'); pon(x + 1, S + 1, 148, 'white_concrete')
    pon(x, S + 1, 170, 'iron_block'); pon(x, S + 2, 170, 'glass')
cajas_en(164, 146, 190, 172, 4); cajas_en(156, 175, 193, 193, 3)
for _ in range(40):
    pon(random.randint(158, 191), S + 1, random.randint(114, 191), mezcla([('red_carpet', 4), ('cobweb', 2), ('skeleton_skull[rotation=7]', 1), ('bone_block[axis=y]', 1)]), sobre=False)
zona('cuarentena', 175, 152, 8, 20)

# =====================================================================  RESTOS
for _ in range(7):
    crater(random.randint(20, 180), random.randint(20, 180), random.uniform(2, 3.5))
for _ in range(5):
    if random.random() < 0.5:
        camion(random.randint(20, 165), random.randint(91, 95), quemado=True)
    else:
        camion(random.randint(90, 92), random.randint(20, 175), quemado=True)
for _ in range(170):
    pon(random.randint(6, 193), S + 1, random.randint(6, 193), mezcla([('cobblestone', 4), ('gravel', 3), ('stone_brick_slab[type=bottom,waterlogged=false]', 3),
                                                                        ('iron_trapdoor[facing=north,half=bottom,open=false,powered=false,waterlogged=false]', 2),
                                                                        ('red_carpet', 4), ('minetraps:barbed_wire', 3), ('vehicle:traffic_cone', 1),
                                                                        ('oak_fence[east=false,north=false,south=false,waterlogged=false,west=false]', 2),
                                                                        ('skeleton_skull[rotation=3]', 1), ('chain[axis=x,waterlogged=false]', 1)]), sobre=False)
for _ in range(6):
    x, z = random.randint(20, 180), random.randint(20, 180)
    for (dx, dz) in [(-2, -2), (-1, -2), (0, -2), (1, -2), (2, -2), (-2, -1), (-2, 0), (2, -1), (2, 0)]:
        pon(x + dx, S + 1, z + dz, 'mud_bricks', sobre=False)
    cofre(x, S + 1, z, CAJA, 'barrel')


# =====================================================================  ESCRIBIR LOS 16 TROZOS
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
json.dump(ZONAS, open(os.path.join(RAIZ, 'herramientas', 'base-media-zonas.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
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
    E = 5
    big = img.resize((W * E, D * E), Image.NEAREST)
    dr = ImageDraw.Draw(big)
    for k, v in ZONAS.items():
        x, z = (v['c'][0] + C) * E, (v['c'][1] + C) * E
        dr.text((x - 20, z - 6), k.replace('_', ' ').upper(), fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    for i in range(1, 5):
        dr.line([(i * T * E, 0), (i * T * E, D * E)], fill=(255, 255, 255, 40), width=1)
        dr.line([(0, i * T * E), (W * E, i * T * E)], fill=(255, 255, 255, 40), width=1)
    big.save(os.path.join(tempfile.gettempdir(), 'base-media-vista.png'))
except Exception as e:
    print('vista previa:', e)

