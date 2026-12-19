"""Copixts Co. - BASE MILITAR ABANDONADA del DÍA 2 («La señal de radio») para Minecraft 1.20.1.
Salida: servidor-minecraft/datapacks/copixts-evento/data/copixts/structures/base_militar.nbt
Se coloca con  /evento dia2 base [0|90|180|270]  donde estés parado (o sola, al llegar la señal).

Puesto de operaciones de 72 x 72 rodeado por un muro roto con alambre de cuchillas:
  - PORTÓN SUR destrozado, con sacos terreros, conos y alambre de púas (la entrada principal).
  - 4 TORRES DE VIGILANCIA en las esquinas (escalera, reflector y barandilla).
  - ESTACIÓN DE COMUNICACIONES al norte: consolas, terminal satelital, mesa de mapas y una antena
    de 26 bloques en el techo con sirena (de aquí sale «la señal»).
  - CUARTEL al oeste: literas, taquillas (cajas con botín pequeño), telarañas.
  - ARMERÍA / GARAJE al este (acero de búnker): camión militar hecho con bloques, bidones de
    combustible y dos armeros con armas sueltas.
  - HELIPUERTO en el centro (la H amarilla): ahí cae el LANZAMIENTO DE SUMINISTROS. Bengalas de humo
    en las esquinas que se ven desde lejos.
  - Contenedores de carga, sacos terreros, barricadas, cráteres y sangre.
El suelo de la estructura queda a la altura de tus pies (- 1). Debajo lleva 3 capas de relleno para tapar
huecos y por encima vacía el espacio (árboles y hierba de dentro desaparecen).
Uso: python herramientas/generar-base.py   (pip install nbtlib pillow)
Vistas previas en la carpeta temporal: base-vista.png y base-3d.png"""
import os, random, math
import nbtlib
from nbtlib.tag import Compound, List, Int, String

random.seed(2027)
W, H, D = 72, 34, 72
SUELO_Y = 3
C = 36                      # centro (helipuerto)
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, 'servidor-minecraft', 'datapacks', 'copixts-evento', 'data', 'copixts', 'structures', 'base_militar.nbt')
CAJA = 'copixts:dia2/caja'
ARMERO = 'copixts:armas/cofre'
mundo = {}


def parse(b):
    if '[' in b:
        nombre, props = b.split('[')[0], dict(p.split('=') for p in b[b.index('[') + 1:-1].split(','))
    else:
        nombre, props = b, {}
    if ':' not in nombre:
        nombre = 'minecraft:' + nombre
    return nombre, props


def pon(x, y, z, b, nbt=None, sobre=True):
    x, y, z = int(round(x)), int(round(y)), int(round(z))
    if not (0 <= x < W and 0 <= z < D and 0 <= y < H):
        return
    if not sobre and (x, y, z) in mundo and mundo[(x, y, z)][0] != 'minecraft:air':
        return
    n, p = parse(b)
    mundo[(x, y, z)] = (n, p, nbt)


def caja_(x0, y0, z0, x1, y1, z1, b, hueco=False):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                if hueco and x0 < x < x1 and z0 < z < z1 and y0 < y < y1:
                    continue
                pon(x, y, z, b() if callable(b) else b)


def mezcla(op):
    t = sum(p for _, p in op); r = random.uniform(0, t)
    for b, p in op:
        r -= p
        if r <= 0:
            return b
    return op[-1][0]


def contenedor(tabla, tipo='chest', facing='north'):
    if tipo == 'chest':
        return ('chest[facing=%s,type=single,waterlogged=false]' % facing, Compound({'id': String('minecraft:chest'), 'LootTable': String(tabla)}))
    return ('barrel[facing=up,open=false]', Compound({'id': String('minecraft:barrel'), 'LootTable': String(tabla)}))


def cofre(x, y, z, tabla, tipo='chest', facing='north'):
    b, nbt = contenedor(tabla, tipo, facing)
    pon(x, y, z, b, nbt)


MURO = [('stone_bricks', 40), ('cracked_stone_bricks', 22), ('andesite', 12), ('mossy_stone_bricks', 10), ('cobblestone', 8), ('gray_concrete', 8)]
SUELO = [('gravel', 22), ('coarse_dirt', 26), ('packed_mud', 10), ('dirt_path', 8), ('gray_concrete_powder', 6), ('rooted_dirt', 6), ('tuff', 4)]
VERDE = [('green_terracotta', 50), ('green_concrete', 15), ('moss_block', 5), ('mossy_cobblestone', 6), ('cracked_stone_bricks', 6)]
ACERO = [('bunker_down:steel_block', 45), ('iron_block', 15), ('gray_concrete', 20), ('light_gray_concrete', 10), ('cracked_deepslate_tiles', 6)]
CEMENTO = [('gray_concrete', 30), ('light_gray_concrete', 25), ('stone_bricks', 15), ('cracked_stone_bricks', 15), ('andesite', 8), ('polished_andesite', 7)]
S = SUELO_Y
VALLA = 'iron_bars[east=false,north=false,south=false,waterlogged=false,west=false]'

# =====================================================================  TERRENO: relleno, suelo y vaciado
for x in range(W):
    for z in range(D):
        for y in range(0, S):
            pon(x, y, z, 'dirt' if y < S - 1 else mezcla([('dirt', 6), ('coarse_dirt', 3), ('gravel', 1)]))
        pon(x, S, z, mezcla(SUELO))
        for y in range(S + 1, S + 16):
            pon(x, y, z, 'air')
# caminos de cemento: portón -> helipuerto -> comunicaciones, y este-oeste
for z in range(8, 70):
    for x in range(C - 3, C + 3):
        if random.random() < 0.85:
            pon(x, S, z, mezcla(CEMENTO))
for x in range(8, 64):
    for z in range(C - 2, C + 2):
        if random.random() < 0.8:
            pon(x, S, z, mezcla(CEMENTO))

# =====================================================================  MURO PERIMETRAL roto con alambre de cuchillas
for i in range(2, 70):
    for (x, z) in [(i, 2), (i, 69), (2, i), (69, i)]:
        if z == 69 and C - 5 <= x <= C + 5:          # portón sur
            continue
        brecha = (x, z) in [(20, 2), (21, 2), (2, 46), (2, 47), (2, 48), (69, 18), (69, 19), (52, 69)]
        alto = 0 if brecha else (1 if random.random() < 0.08 else 3)
        for y in range(S + 1, S + 1 + alto):
            pon(x, y, z, mezcla(MURO))
        if alto == 3 and random.random() < 0.85:
            pon(x, S + 4, z, 'minetraps:razor_wire')
        if brecha:
            for _ in range(2):
                pon(x + random.randint(-2, 2), S + 1, z + random.randint(-2, 2), mezcla(MURO), sobre=False)
# portón destrozado: pilares, una hoja de reja caída, sacos terreros en zigzag, conos y púas
for x in (C - 6, C + 6):
    caja_(x, S + 1, 68, x, S + 6, 70, lambda: mezcla(CEMENTO))
for x in range(C - 5, C + 6):
    pon(x, S + 6, 69, 'gray_concrete' if x % 3 else 'yellow_concrete')       # viga del portón (amarillo y gris)
for x in range(C - 4, C + 2):
    pon(x, S + 1, 71 if x % 2 else 70, 'iron_bars[east=true,north=false,south=false,waterlogged=false,west=true]', sobre=False)   # reja caída
for (x0, z0, largo) in [(C - 5, 64, 4), (C + 2, 61, 4), (C - 4, 58, 3)]:
    for x in range(x0, x0 + largo):
        pon(x, S + 1, z0, 'mud_bricks'); pon(x, S + 2, z0, 'mud_brick_slab[type=bottom,waterlogged=false]')
for (x, z) in [(C - 5, 71), (C + 5, 71), (C - 2, 66), (C + 3, 67), (C, 71)]:
    pon(x, S + 1, z, 'vehicle:traffic_cone', sobre=False)
for x in range(C - 5, C + 6, 2):
    pon(x, S + 1, 67, 'minetraps:barbed_wire', sobre=False)


# =====================================================================  TORRES DE VIGILANCIA
def torre(x0, z0):
    for y in range(S + 1, S + 10):
        for (dx, dz) in [(0, 0), (4, 0), (0, 4), (4, 4)]:
            pon(x0 + dx, y, z0 + dz, 'stripped_spruce_log[axis=y]')
        if y % 3 == 0:
            for d in range(1, 4):
                pon(x0 + d, y, z0, 'spruce_fence[east=true,north=false,south=false,waterlogged=false,west=true]')
                pon(x0, y, z0 + d, 'spruce_fence[east=false,north=true,south=true,waterlogged=false,west=false]')
    for x in range(x0, x0 + 5):                                       # plataforma
        for z in range(z0, z0 + 5):
            pon(x, S + 10, z, 'spruce_planks')
            if x in (x0, x0 + 4) or z in (z0, z0 + 4):
                pon(x, S + 11, z, 'spruce_fence[east=false,north=false,south=false,waterlogged=false,west=false]')
            pon(x, S + 14, z, 'spruce_slab[type=bottom,waterlogged=false]')
    for (dx, dz) in [(0, 0), (4, 0), (0, 4), (4, 4)]:
        for y in (S + 12, S + 13):
            pon(x0 + dx, y, z0 + dz, 'spruce_fence[east=false,north=false,south=false,waterlogged=false,west=false]')
    for y in range(S + 1, S + 11):                                    # escalera de mano (cara sur del poste)
        pon(x0 + 2, y, z0 + 2, 'spruce_planks')
        pon(x0 + 2, y, z0 + 3, 'ladder[facing=south,waterlogged=false]')
    pon(x0 + 2, S + 10, z0 + 3, 'spruce_trapdoor[facing=south,half=top,open=false,powered=false,waterlogged=false]')
    pon(x0 + 2, S + 11, z0 + 2, 'searchlight:searchlight')
    pon(x0 + 1, S + 11, z0 + 1, 'lantern[hanging=false,waterlogged=false]')
    cofre(x0 + 3, S + 11, z0 + 1, CAJA, 'barrel')


for (x, z) in [(3, 3), (64, 3), (3, 64), (64, 64)]:
    torre(x, z)


# =====================================================================  EDIFICIOS
def edificio(x0, z0, x1, z1, alto, mat, techo, puertas, ventanas=True):
    caja_(x0, S, z0, x1, S, z1, lambda: mezcla(CEMENTO))                         # piso
    for y in range(S + 1, S + alto + 1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                borde = x in (x0, x1) or z in (z0, z1)
                if not borde:
                    pon(x, y, z, 'air'); continue
                if ventanas and y == S + 2 and (x + z) % 4 == 0 and not (x in (x0, x1) and z in (z0, z1)):
                    pon(x, y, z, 'glass_pane[east=false,north=false,south=false,waterlogged=false,west=false]' if random.random() < 0.55 else 'air')
                else:
                    pon(x, y, z, mezcla(mat))
    for x in range(x0, x1 + 1):                                                  # techo con agujeros
        for z in range(z0, z1 + 1):
            if random.random() < 0.06 and x0 < x < x1 and z0 < z < z1:
                pon(x, S + alto + 1, z, 'air'); pon(x, S + 1, z, mezcla([('gravel', 3), ('cobblestone', 2), ('cobweb', 1)]), sobre=False)
            else:
                pon(x, S + alto + 1, z, techo)
    for (px, pz) in puertas:                                                     # huecos de puerta (3 de ancho, 3 de alto)
        for d in (-1, 0, 1):
            for y in (S + 1, S + 2, S + 3):
                if px in (x0, x1):
                    pon(px, y, pz + d, 'air')
                else:
                    pon(px + d, y, pz, 'air')
    for _ in range((x1 - x0) * (z1 - z0) // 14):                                 # telarañas
        pon(random.randint(x0 + 1, x1 - 1), S + alto, random.randint(z0 + 1, z1 - 1), 'cobweb', sobre=False)


# ---- ESTACIÓN DE COMUNICACIONES (norte)
edificio(22, 7, 50, 20, 5, CEMENTO, 'smooth_stone', [(C, 20), (22, 13)])
for x in range(25, 48, 3):                                                       # consolas contra la pared norte
    pon(x, S + 1, 8, 'biohazardchanges:console[facing=south]' if x % 2 else 'biohazardchanges:satcom_terminal[facing=south,powered=false]')
    pon(x + 1, S + 1, 8, 'gray_concrete'); pon(x + 1, S + 2, 8, 'lever[face=wall,facing=south,powered=false]')
    pon(x, S + 1, 10, 'spruce_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]')
for x in range(31, 42):                                                          # mesa de mapas
    for z in (13, 14):
        pon(x, S + 1, z, 'spruce_planks' if x in (31, 41) else 'dark_oak_slab[type=top,waterlogged=false]')
pon(36, S + 2, 13, 'cartography_table'); pon(34, S + 2, 14, 'lectern[facing=south,has_book=false,powered=false]')
pon(39, S + 2, 13, 'lantern[hanging=false,waterlogged=false]')
for x in (24, 48):
    for z in (12, 16):
        cofre(x, S + 1, z, CAJA, 'chest', 'east' if x == 24 else 'west')
for x in range(23, 50, 6):
    pon(x, S + 5, 14, 'bunker_down:ceiling_lamp', sobre=False)
# antena en el techo: torre de rejas con cadena, luz arriba, antenas y sirena
AX, AZ = 36, 14
for y in range(S + 7, H - 2):
    for (dx, dz) in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        pon(AX + dx, y, AZ + dz, 'iron_bars[east=false,north=false,south=false,waterlogged=false,west=false]')
    if y % 4 == 0:
        for d in (-1, 0, 1):
            pon(AX + d, y, AZ - 1, 'iron_bars[east=true,north=false,south=false,waterlogged=false,west=true]')
            pon(AX + d, y, AZ + 1, 'iron_bars[east=true,north=false,south=false,waterlogged=false,west=true]')
    pon(AX, y, AZ, 'chain[axis=y,waterlogged=false]')
pon(AX, H - 2, AZ, 'shroomlight'); pon(AX, H - 1, AZ, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
for (dx, dz) in [(-3, 0), (3, 0)]:
    pon(AX + dx, S + 7, AZ + dz, 'biohazardchanges:antenna')
pon(42, S + 7, 10, 'orva_alarms:siren_base_war'); pon(29, S + 7, 18, 'biohazardchanges:antenna')
for (x, z) in [(24, 9), (48, 18)]:                                               # parabólicas viejas
    pon(x, S + 7, z, 'iron_block'); pon(x, S + 8, z, 'light_gray_concrete')
    for d in (-1, 1):
        pon(x + d, S + 8, z, 'iron_trapdoor[facing=north,half=top,open=false,powered=false,waterlogged=false]')
        pon(x, S + 8, z + d, 'iron_trapdoor[facing=north,half=top,open=false,powered=false,waterlogged=false]')

# ---- CUARTEL (oeste)
edificio(7, 26, 18, 49, 4, VERDE, 'dark_oak_slab[type=bottom,waterlogged=false]', [(18, 37), (12, 49)])
for z in range(28, 48, 3):                                                       # literas a ambos lados
    for x in (8, 16):
        pon(x, S + 1, z, 'red_wool'); pon(x + 1, S + 1, z, 'red_wool')
        pon(x, S + 2, z, 'spruce_slab[type=bottom,waterlogged=false]'); pon(x + 1, S + 2, z, 'spruce_slab[type=bottom,waterlogged=false]')
        pon(x, S + 3, z, 'green_wool'); pon(x + 1, S + 3, z, 'green_wool')
    if z % 2:
        cofre(12, S + 1, z, CAJA, 'barrel')                                       # taquillas
    else:
        pon(12, S + 1, z, 'iron_trapdoor[facing=east,half=bottom,open=true,powered=false,waterlogged=false]')
pon(13, S + 4, 37, 'lantern[hanging=true,waterlogged=false]', sobre=False)

# ---- ARMERÍA / GARAJE (este): abierto hacia el patio
edificio(53, 25, 65, 50, 6, ACERO, 'bunker_down:steel_block_slab', [(53, 30), (53, 36), (53, 42)], ventanas=False)
for z in range(27, 48, 5):
    pon(64, S + 1, z, 'vehicle:fuel_drum')
for z in (29, 31):
    cofre(64, S + 1, z + 12, ARMERO, 'chest', 'west')                              # armeros
pon(64, S + 2, 41, 'gray_concrete'); pon(64, S + 3, 41, 'iron_bars[east=false,north=true,south=true,waterlogged=false,west=false]')
for z in range(26, 50, 4):
    pon(59, S + 6, z, 'bunker_down:ceiling_lamp', sobre=False)


# camión militar de bloques (5 de ancho, 10 de largo), mirando al oeste
def camion(x0, z0):
    for x in range(x0, x0 + 10):
        for z in range(z0, z0 + 5):
            pon(x, S + 1, z, 'black_concrete' if (x - x0 in (1, 2, 7, 8)) and z in (z0, z0 + 4) else 'air')
            pon(x, S + 2, z, 'green_concrete')
    for x in range(x0, x0 + 3):                                                   # cabina
        for z in range(z0, z0 + 5):
            for y in (S + 3, S + 4):
                borde = z in (z0, z0 + 4) or x == x0 + 2
                pon(x, y, z, 'black_stained_glass_pane[east=false,north=true,south=true,waterlogged=false,west=false]' if x == x0 and y == S + 4 else
                    ('green_concrete' if borde or x == x0 else 'air'))
            pon(x, S + 5, z, 'green_terracotta')
    for x in range(x0 + 3, x0 + 10):                                              # caja con lona
        for z in range(z0, z0 + 5):
            for y in (S + 3, S + 4, S + 5):
                if z in (z0, z0 + 4) or y == S + 5:
                    pon(x, y, z, 'green_wool' if random.random() < 0.85 else 'air')
    cofre(x0 + 8, S + 3, z0 + 2, CAJA, 'barrel')
    pon(x0 - 1, S + 2, z0 + 1, 'iron_trapdoor[facing=west,half=bottom,open=true,powered=false,waterlogged=false]')
    pon(x0 - 1, S + 2, z0 + 3, 'iron_trapdoor[facing=west,half=bottom,open=true,powered=false,waterlogged=false]')


camion(55, 31)
camion(55, 41)

# =====================================================================  HELIPUERTO (aquí cae el lanzamiento)
for x in range(C - 7, C + 7):
    for z in range(C - 7, C + 7):
        r = max(abs(x - C + 0.5), abs(z - C + 0.5))
        pon(x, S, z, 'white_concrete' if r > 6 else 'gray_concrete')
H_ = [(-3, d) for d in range(-4, 4)] + [(2, d) for d in range(-4, 4)] + [(d, 0) for d in range(-2, 2)]
for (dx, dz) in H_:
    pon(C + dx, S, C + dz, 'yellow_concrete')
for (x, z) in [(C - 8, C - 8), (C + 7, C - 8), (C - 8, C + 7), (C + 7, C + 7)]:     # bengalas de humo (se ven desde lejos)
    pon(x, S, z, 'hay_block[axis=y]')
    pon(x, S + 1, z, 'campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]')
for (x, z) in [(C - 8, C), (C + 7, C), (C, C - 8)]:
    pon(x, S + 1, z, 'searchlight:wall_light_red', sobre=False)

# =====================================================================  PATIO: contenedores, sacos, barricadas, restos


def contenedor_carga(x0, z0, color, abierto):
    for x in range(x0, x0 + 8):
        for z in range(z0, z0 + 3):
            for y in range(S + 1, S + 4):
                borde = z in (z0, z0 + 2) or y in (S + 1, S + 3) or x in (x0, x0 + 7)
                if abierto and x == x0 + 7 and y < S + 3 and z == z0 + 1:
                    borde = False
                pon(x, y, z, color if borde else 'air')
    if abierto:
        cofre(x0 + 2, S + 2, z0 + 1, CAJA, 'barrel'); cofre(x0 + 4, S + 2, z0 + 1, CAJA, 'barrel')


contenedor_carga(24, 26, 'orange_terracotta', True)
contenedor_carga(24, 30, 'blue_terracotta', False)
contenedor_carga(40, 54, 'red_terracotta', True)
contenedor_carga(24, 56, 'green_terracotta', False)
for y in range(S + 4, S + 7):                                                    # uno encima de otro
    for x in range(24, 32):
        for z in range(30, 33):
            if y in (S + 4, S + 6) or z in (30, 32) or x in (24, 31):
                pon(x, y, z, 'cyan_terracotta')
# líneas de sacos terreros
for (x0, z0, dx, dz, n) in [(26, 44, 1, 0, 7), (43, 44, 1, 0, 6), (22, 23, 1, 0, 5), (46, 23, 1, 0, 5), (47, 28, 0, 1, 5)]:
    for i in range(n):
        x, z = x0 + dx * i, z0 + dz * i
        pon(x, S + 1, z, 'mud_bricks'); pon(x, S + 2, z, 'mud_brick_slab[type=bottom,waterlogged=false]')
# barricadas (vallas, alambre, rejas) entre los edificios
for (x, z) in [(20, 40), (20, 41), (20, 33), (51, 34), (51, 38), (30, 52), (31, 52), (44, 22), (28, 22)]:
    pon(x, S + 1, z, 'oak_fence[east=false,north=false,south=false,waterlogged=false,west=false]' if random.random() < 0.5 else 'minetraps:barbed_wire_fence', sobre=False)
for _ in range(26):
    pon(random.randint(6, 66), S + 1, random.randint(22, 66), 'minetraps:barbed_wire', sobre=False)
# cráteres quemados y sangre
for (cx, cz, r) in [(30, 63, 2.5), (47, 47, 2), (14, 58, 3), (58, 15, 2.5)]:
    for x in range(int(cx - r - 1), int(cx + r + 2)):
        for z in range(int(cz - r - 1), int(cz + r + 2)):
            d = math.hypot(x - cx, z - cz)
            if d <= r:
                pon(x, S, z, mezcla([('black_concrete_powder', 4), ('coal_block', 2), ('blackstone', 2), ('gravel', 2)]))
                if d < r - 1:
                    pon(x, S, z, 'air'); pon(x, S - 1, z, 'black_concrete_powder')
for _ in range(40):
    pon(random.randint(5, 66), S + 1, random.randint(5, 66), mezcla([('red_carpet', 4), ('redstone_wire[east=none,north=none,power=0,south=none,west=none]', 3)]), sobre=False)
for _ in range(30):                                                              # escombros
    pon(random.randint(5, 66), S + 1, random.randint(5, 66), mezcla([('cobblestone', 4), ('gravel', 3), ('stone_brick_slab[type=bottom,waterlogged=false]', 3),
                                                                     ('iron_trapdoor[facing=north,half=bottom,open=false,powered=false,waterlogged=false]', 2),
                                                                     ('chain[axis=x,waterlogged=false]', 1), ('skeleton_skull[rotation=3]', 1)]), sobre=False)
# torre de agua/generador junto al cuartel
for y in range(S + 1, S + 4):
    pon(20, y, 52, 'iron_block' if y < S + 3 else 'vehicle:industrial_fuel_drum')
pon(21, S + 1, 52, 'vehicle:gas_pump', sobre=False)

# =====================================================================  ESCRIBIR .nbt
paleta, idx, bloques = [], {}, []
for (x, y, z), (nombre, props, nbt) in sorted(mundo.items(), key=lambda t: (t[0][1], t[0][2], t[0][0])):
    clave = (nombre, tuple(sorted(props.items())))
    if clave not in idx:
        idx[clave] = len(paleta)
        c = Compound({'Name': String(nombre)})
        if props:
            c['Properties'] = Compound({k: String(v) for k, v in props.items()})
        paleta.append(c)
    b = Compound({'pos': List[Int]([Int(x), Int(y), Int(z)]), 'state': Int(idx[clave])})
    if nbt is not None:
        b['nbt'] = nbt
    bloques.append(b)
raiz = nbtlib.File({'DataVersion': Int(3465), 'size': List[Int]([Int(W), Int(H), Int(D)]),
                    'palette': List[Compound](paleta), 'blocks': List[Compound](bloques), 'entities': List[Compound]([])})
os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
raiz.save(SALIDA, gzipped=True)
cofres = sum(1 for v in mundo.values() if v[2] is not None)
print(f'{SALIDA}\n  {len(bloques)} bloques, {len(paleta)} tipos, {cofres} cofres/barriles, tamaño {W}x{H}x{D}')

# =====================================================================  VISTAS PREVIAS
try:
    from PIL import Image, ImageDraw
    import tempfile
    COL = {'stone_bricks': (122, 121, 122), 'cracked_stone_bricks': (110, 108, 108), 'mossy_stone_bricks': (100, 118, 90), 'andesite': (136, 136, 137),
           'cobblestone': (120, 120, 120), 'gray_concrete': (55, 58, 62), 'light_gray_concrete': (125, 125, 115), 'white_concrete': (207, 213, 214),
           'yellow_concrete': (240, 175, 21), 'green_terracotta': (76, 83, 42), 'green_concrete': (73, 91, 36), 'green_wool': (84, 109, 27),
           'red_wool': (160, 39, 34), 'gravel': (131, 127, 126), 'coarse_dirt': (119, 85, 59), 'packed_mud': (142, 106, 79), 'dirt_path': (148, 122, 65),
           'smooth_stone': (158, 158, 158), 'spruce_planks': (114, 84, 48), 'stripped_spruce_log': (115, 89, 52), 'spruce_slab': (114, 84, 48),
           'spruce_fence': (114, 84, 48), 'mud_bricks': (137, 103, 79), 'mud_brick_slab': (137, 103, 79), 'iron_bars': (150, 150, 150),
           'iron_block': (220, 220, 220), 'chain': (60, 60, 70), 'shroomlight': (240, 146, 70), 'orange_terracotta': (161, 83, 37),
           'blue_terracotta': (74, 59, 91), 'red_terracotta': (143, 61, 46), 'cyan_terracotta': (86, 91, 91), 'black_concrete': (8, 10, 15),
           'black_concrete_powder': (25, 27, 32), 'coal_block': (16, 16, 16), 'campfire': (255, 140, 40), 'hay_block': (166, 136, 38),
           'chest': (160, 110, 40), 'barrel': (130, 95, 55), 'red_carpet': (160, 35, 35), 'cobweb': (220, 220, 220), 'dark_oak_slab': (66, 43, 20),
           'steel_block': (90, 95, 100), 'steel_block_slab': (90, 95, 100), 'razor_wire': (170, 170, 175), 'barbed_wire': (150, 140, 130),
           'dirt': (134, 96, 67), 'polished_andesite': (132, 134, 133), 'tuff': (108, 109, 102), 'rooted_dirt': (144, 103, 76),
           'gray_concrete_powder': (76, 81, 84), 'moss_block': (89, 109, 45), 'mossy_cobblestone': (110, 118, 94)}

    def col(n):
        n = n.split(':')[1]
        c = COL.get(n)
        if c is None:
            h = sum(map(ord, n)); c = (70 + h % 110, 70 + (h // 7) % 110, 70 + (h // 13) % 110)
        return c
    solidos = {k: v for k, v in mundo.items() if v[0] != 'minecraft:air' and k[1] >= S}
    arr = Image.new('RGB', (W, D), (60, 90, 60))
    for (x, y, z), (n, _, _) in sorted(solidos.items(), key=lambda t: t[0][1]):
        arr.putpixel((x, z), tuple(min(255, int(v * (0.6 + (y - S) * 0.03))) for v in col(n)))
    planta = Image.new('RGB', (W, D), (25, 25, 30))
    for (x, y, z), (n, _, _) in sorted(solidos.items(), key=lambda t: t[0][1]):
        if y <= S + 2:
            planta.putpixel((x, z), col(n))
    E = 9
    out = Image.new('RGB', (W * E * 2 + 10, D * E + 16), (15, 15, 18))
    dr = ImageDraw.Draw(out)
    out.paste(arr.resize((W * E, D * E), Image.NEAREST), (0, 14))
    out.paste(planta.resize((W * E, D * E), Image.NEAREST), (W * E + 10, 14))
    dr.text((4, 1), 'ARRIBA (norte arriba; portón al sur)', fill=(255, 255, 255))
    dr.text((W * E + 14, 1), 'PLANTA (sin techos)', fill=(255, 255, 255))
    out.save(os.path.join(tempfile.gettempdir(), 'base-vista.png'))

    def isometrica(bloques, nombre, Sz=7):
        iso = Image.new('RGB', (int((W + D) * Sz * 0.87) + 40, int((W + D) * Sz * 0.5 + H * Sz) + 60), (20, 24, 34))
        di = ImageDraw.Draw(iso)
        ox, oy = D * Sz * 0.87 + 20, H * Sz + 20
        for (x, y, z), (n, _, _) in sorted(bloques.items(), key=lambda t: (t[0][0] + t[0][2], t[0][1])):
            c = col(n)
            px = ox + (x - z) * Sz * 0.87
            py = oy + (x + z) * Sz * 0.5 - y * Sz
            top = [(px, py - Sz * 0.5), (px + Sz * 0.87, py), (px, py + Sz * 0.5), (px - Sz * 0.87, py)]
            left = [(px - Sz * 0.87, py), (px, py + Sz * 0.5), (px, py + Sz * 1.5), (px - Sz * 0.87, py + Sz)]
            right = [(px + Sz * 0.87, py), (px, py + Sz * 0.5), (px, py + Sz * 1.5), (px + Sz * 0.87, py + Sz)]
            di.polygon(left, fill=tuple(int(v * 0.62) for v in c))
            di.polygon(right, fill=tuple(int(v * 0.8) for v in c))
            di.polygon(top, fill=c)
        iso.save(os.path.join(tempfile.gettempdir(), nombre))
    isometrica(solidos, 'base-3d.png')
except Exception as e:
    print('vista previa:', e)
