"""Copixts Co. - genera el lobby de espera (100x100, ciudad en ruinas) como estructura de Minecraft 1.20.1.
Salida: servidor-minecraft/datapacks/copixts-evento/data/copixts/structures/lobby.nbt
El servidor lo coloca solo (KubeJS: copixts_evento.js) en la dimensión copixts:lobby, con la esquina en -50 60 -50.
Uso: python herramientas/generar-lobby.py   (necesita: pip install nbtlib pillow)"""
import os, random, math
import nbtlib
from nbtlib.tag import Compound, List, Int, String, Byte

random.seed(720)
W = D = 100
H = 46
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, 'servidor-minecraft', 'datapacks', 'copixts-evento', 'data', 'copixts', 'structures', 'lobby.nbt')

mundo = {}      # (x,y,z) -> (nombre, props dict, nbt o None)


def pon(x, y, z, b, nbt=None):
    if not (0 <= x < W and 0 <= z < D and 0 <= y < H):
        return
    if isinstance(b, str):
        nombre, props = (b.split('[')[0], dict(p.split('=') for p in b[b.index('[') + 1:-1].split(','))) if '[' in b else (b, {})
    else:
        nombre, props = b
    mundo[(x, y, z)] = (nombre, props, nbt)


def hay(x, y, z):
    return (x, y, z) in mundo and mundo[(x, y, z)][0] != 'minecraft:air'


def mezcla(opciones):
    t = sum(p for _, p in opciones)
    r = random.uniform(0, t)
    for b, p in opciones:
        r -= p
        if r <= 0:
            return b
    return opciones[-1][0]


def mc(n):
    return n if ':' in n else 'minecraft:' + n


SUELO = [('coarse_dirt', 30), ('gravel', 14), ('dirt', 10), ('podzol', 10), ('mud', 4), ('rooted_dirt', 5),
         ('moss_block', 5), ('grass_block', 10), ('packed_mud', 6), ('tuff', 4), ('cobblestone', 2)]
CALLE = [('black_concrete', 50), ('gray_concrete', 14), ('coal_block', 4), ('andesite', 8), ('gravel', 4),
         ('cobbled_deepslate', 10), ('black_concrete_powder', 6), ('cracked_deepslate_tiles', 4)]
ANDEN = [('stone_bricks', 40), ('cracked_stone_bricks', 30), ('mossy_stone_bricks', 14), ('andesite', 12), ('gravel', 4)]
PLAZA = [('polished_andesite', 30), ('stone_bricks', 25), ('cracked_stone_bricks', 25), ('polished_blackstone_bricks', 10),
         ('cracked_polished_blackstone_bricks', 10)]

CENTRO = 49.5


def en_calle(x, z):
    return 46 <= z <= 53 or 46 <= x <= 53


def en_anden(x, z):
    return (z in (44, 45, 54, 55) and not (46 <= x <= 53)) or (x in (44, 45, 54, 55) and not (46 <= z <= 53))


def en_plaza(x, z):
    return math.hypot(x - CENTRO, z - CENTRO) <= 10


# ---------------- suelo ----------------
for x in range(W):
    for z in range(D):
        pon(x, 0, z, mc(mezcla([('stone', 6), ('deepslate', 3), ('cobblestone', 1)])))
        if en_plaza(x, z):
            b = mezcla(PLAZA)
            if math.hypot(x - CENTRO, z - CENTRO) > 9:
                b = 'polished_blackstone_bricks'
        elif en_calle(x, z):
            b = mezcla(CALLE)
            # línea amarilla discontinua en el centro de las calles
            if z in (49, 50) and not (46 <= x <= 53) and x % 6 < 3:
                b = 'yellow_terracotta'
            if x in (49, 50) and not (46 <= z <= 53) and z % 6 < 3:
                b = 'yellow_terracotta'
            # paso de cebra junto a la plaza
            if (z in range(46, 54) and x in (37, 38, 61, 62)) or (x in range(46, 54) and z in (37, 38, 61, 62)):
                b = 'white_concrete' if ((x + z) % 2 == 0) else 'black_concrete'
        elif en_anden(x, z):
            b = mezcla(ANDEN)
        else:
            b = mezcla(SUELO)
        pon(x, 1, z, mc(b))

# huecos y grietas en la calle
for _ in range(26):
    cx, cz = random.randint(3, 96), random.randint(3, 96)
    if not en_calle(cx, cz) or en_plaza(cx, cz):
        continue
    for dx in range(-1, 2):
        for dz in range(-1, 2):
            if random.random() < 0.7:
                pon(cx + dx, 1, cz + dz, mc(random.choice(['gravel', 'coarse_dirt', 'mud'])))
    if random.random() < 0.4:
        pon(cx, 1, cz, 'minecraft:water')


# ---------------- edificios en ruinas ----------------
def edificio(x0, z0, w, d, h, muro, piso='stone_bricks', vidrio='gray_stained_glass_pane', puerta='s', ruina=0.35):
    alturas = {}
    for x in range(x0, x0 + w):
        for z in range(z0, z0 + d):
            borde = x in (x0, x0 + w - 1) or z in (z0, z0 + d - 1)
            if not borde:
                continue
            # derrumbe: la parte de arriba queda dentada
            hx = h - int(abs(math.sin(x * 0.7 + z * 1.3)) * h * ruina) - random.randint(0, 2)
            alturas[(x, z)] = hx
    for (x, z), hx in alturas.items():
        esquina = x in (x0, x0 + w - 1) and z in (z0, z0 + d - 1)
        for y in range(2, hx + 2):
            nivel = (y - 2) % 4
            b = muro
            if esquina:
                b = mezcla([(muro, 6), ('cracked_stone_bricks', 2), ('andesite', 1)])
            elif nivel in (1, 2) and (x + z) % 3 != 0:
                b = random.choice([vidrio, 'air', 'air', 'iron_bars']) if y > 2 else muro
            elif random.random() < 0.06 + 0.25 * (y / max(h, 1)) ** 2:
                b = 'air'                       # agujeros que crecen con la altura
            elif random.random() < 0.18:
                b = mezcla([('cracked_stone_bricks', 3), ('mossy_cobblestone', 2), ('cobblestone', 1), ('cracked_deepslate_bricks', 1)]) if muro in ('stone_bricks', 'deepslate_bricks') else muro
            pon(x, y, z, mc(b))
    # pisos con huecos
    for y in range(5, h + 1, 4):
        for x in range(x0 + 1, x0 + w - 1):
            for z in range(z0 + 1, z0 + d - 1):
                if random.random() < 0.72 and math.hypot(x - (x0 + w / 2), z - (z0 + d / 2)) > 1.5:
                    pon(x, y + 1, z, mc(piso))
    # interior: telarañas, musgo, escombros
    for x in range(x0 + 1, x0 + w - 1):
        for z in range(z0 + 1, z0 + d - 1):
            r = random.random()
            if r < 0.06:
                pon(x, 2, z, 'minecraft:cobweb')
            elif r < 0.14:
                pon(x, 2, z, 'minecraft:moss_carpet')
            elif r < 0.18:
                pon(x, 2, z, mc(random.choice(['cobblestone_slab', 'stone_brick_slab', 'andesite_slab'])))
            pon(x, 1, z, mc(mezcla([(piso, 5), ('cracked_stone_bricks', 2), ('gravel', 1)])))
    # puerta hacia la calle
    mx, mz = x0 + w // 2, z0 + d // 2
    huecos = {'s': [(mx, z0 + d - 1), (mx + 1, z0 + d - 1)], 'n': [(mx, z0), (mx + 1, z0)],
              'e': [(x0 + w - 1, mz), (x0 + w - 1, mz + 1)], 'o': [(x0, mz), (x0, mz + 1)]}[puerta]
    for (x, z) in huecos:
        for y in (2, 3, 4):
            pon(x, y, z, 'minecraft:air')
    # escombros alrededor
    for _ in range(int((w + d) * 1.2)):
        lado = random.choice('nseo')
        if lado == 'n':
            x, z = random.randint(x0 - 1, x0 + w), z0 - random.randint(1, 3)
        elif lado == 's':
            x, z = random.randint(x0 - 1, x0 + w), z0 + d - 1 + random.randint(1, 3)
        elif lado == 'e':
            x, z = x0 + w - 1 + random.randint(1, 3), random.randint(z0 - 1, z0 + d)
        else:
            x, z = x0 - random.randint(1, 3), random.randint(z0 - 1, z0 + d)
        if en_calle(x, z) or en_plaza(x, z) or hay(x, 2, z):
            continue
        pon(x, 2, z, mc(random.choice(['cobblestone', 'gravel', 'stone_brick_slab', 'cobblestone_slab', 'mossy_cobblestone', muro if ':' not in muro else 'cobblestone'])))
        if random.random() < 0.25 and not hay(x, 3, z):
            pon(x, 3, z, mc(random.choice(['cobblestone_slab', 'stone_brick_slab'])))


# Cuadrante NO (x 2..41, z 2..41)
edificio(4, 4, 14, 12, 18, 'bricks', puerta='s')
edificio(24, 6, 14, 14, 12, 'stone_bricks', puerta='s')
edificio(5, 24, 10, 10, 7, 'blackstone', piso='spruce_planks', vidrio='black_stained_glass_pane', puerta='e', ruina=0.5)   # casa quemada
# gasolinera (techo sobre columnas)
for x in range(22, 38):
    for z in range(26, 38):
        pon(x, 1, z, mc(mezcla([('gray_concrete', 6), ('black_concrete', 2), ('andesite', 1)])))
for (x, z) in [(23, 27), (36, 27), (23, 36), (36, 36)]:
    for y in range(2, 7):
        pon(x, y, z, 'minecraft:polished_andesite')
for x in range(22, 38):
    for z in range(26, 38):
        if random.random() < 0.82:
            pon(x, 7, z, 'minecraft:white_concrete' if (x + z) % 7 else 'minecraft:red_concrete')
for (x, z) in [(28, 31), (31, 31)]:             # surtidores
    pon(x, 2, z, 'minecraft:red_terracotta'); pon(x, 3, z, 'minecraft:red_terracotta'); pon(x, 4, z, 'minecraft:iron_block')

# Cuadrante NE (x 58..97, z 2..41)
edificio(60, 4, 16, 12, 24, 'gray_concrete', piso='smooth_stone', vidrio='light_blue_stained_glass_pane', puerta='s', ruina=0.45)  # oficinas
edificio(81, 8, 14, 16, 10, 'andesite', puerta='o')
edificio(62, 24, 10, 10, 6, 'deepslate_bricks', puerta='s')

# Cuadrante SO: campamento militar (x 4..40, z 58..96)
for x in range(6, 40):
    for z in (60, 95):
        if random.random() < 0.9:
            pon(x, 2, z, 'minecraft:packed_mud')
            if random.random() < 0.7:
                pon(x, 3, z, 'minecraft:mud_bricks' if random.random() < 0.5 else 'minecraft:packed_mud')
for z in range(60, 96):
    for x in (6, 39):
        if random.random() < 0.9 and not (75 <= z <= 79 and x == 39):
            pon(x, 2, z, 'minecraft:packed_mud')
            if random.random() < 0.7:
                pon(x, 3, z, 'minecraft:mud_bricks')


def carpa(x0, z0, w, d, color):
    for x in range(x0, x0 + w):
        for z in range(z0, z0 + d):
            dz = min(z - z0, z0 + d - 1 - z)
            y = 2 + min(dz, 2)
            pon(x, y, z, mc(color + '_wool'))
            if dz < 2:
                pon(x, y + 1, z, 'minecraft:air')
    for x in (x0, x0 + w - 1):
        for z in range(z0 + 1, z0 + d - 1):
            for y in range(2, 2 + min(z - z0, z0 + d - 1 - z, 2)):
                if x == x0 and z == z0 + d // 2:
                    continue
                pon(x, y, z, mc(color + '_wool'))


carpa(10, 64, 9, 7, 'green')
carpa(23, 64, 9, 7, 'green')
carpa(10, 82, 9, 7, 'lime')
carpa(25, 84, 11, 7, 'white')                 # carpa médica
pon(30, 5, 87, 'minecraft:red_wool'); pon(29, 5, 87, 'minecraft:red_wool'); pon(31, 5, 87, 'minecraft:red_wool')
# torre de vigilancia
for (x, z) in [(32, 73), (35, 73), (32, 76), (35, 76)]:
    for y in range(2, 11):
        pon(x, y, z, 'minecraft:stripped_spruce_log')
for x in range(31, 37):
    for z in range(72, 78):
        pon(x, 11, z, 'minecraft:spruce_planks')
        if x in (31, 36) or z in (72, 77):
            pon(x, 12, z, 'minecraft:spruce_fence')
for y in range(2, 11):
    pon(34, y, 77, 'minecraft:ladder[facing=south]') if False else None
for x in range(31, 37):
    for z in range(72, 78):
        if x in (31, 36) or z in (72, 77):
            if (x, z) in [(31, 72), (36, 72), (31, 77), (36, 77)]:
                pon(x, 13, z, 'minecraft:spruce_fence'); pon(x, 14, z, 'minecraft:spruce_planks')
for x in range(31, 37):
    for z in range(72, 78):
        pon(x, 15, z, 'minecraft:spruce_slab')
# cajas de suministros
for (x, z) in [(14, 75), (15, 75), (14, 76), (21, 77), (22, 77), (17, 90), (18, 90)]:
    pon(x, 2, z, 'minecraft:barrel[facing=up]')
    if random.random() < 0.5:
        pon(x, 3, z, 'minecraft:barrel[facing=up]')

# Cuadrante SE (x 58..97, z 58..97)
edificio(60, 62, 12, 12, 14, 'bricks', puerta='n', ruina=0.55)
edificio(76, 62, 19, 16, 12, 'white_concrete', piso='smooth_stone', vidrio='white_stained_glass_pane', puerta='n', ruina=0.3)  # hospital
for (x, y) in [(85, 10), (85, 11), (85, 12), (84, 11), (86, 11)]:   # cruz roja en la fachada
    pon(x, y, 61, 'minecraft:red_concrete')
edificio(62, 82, 10, 10, 6, 'oak_planks', piso='oak_planks', vidrio='glass_pane', puerta='e', ruina=0.5)
edificio(80, 84, 14, 10, 8, 'cut_sandstone', piso='smooth_sandstone', puerta='n', ruina=0.4)


# ---------------- carros destrozados ----------------
def carro(x, z, eje, color, quemado=False):
    largo, ancho = (5, 2)
    c = 'blackstone' if quemado else color + '_concrete'
    for i in range(largo):
        for j in range(ancho):
            px, pz = (x + i, z + j) if eje == 'x' else (x + j, z + i)
            rueda = i in (0, largo - 1)
            pon(px, 2, pz, mc('polished_blackstone' if rueda else c))
            if 1 <= i <= 3:
                pon(px, 3, pz, mc('black_stained_glass' if quemado else ('gray_stained_glass' if i == 2 else c)))
            if i == 2:
                pon(px, 4, pz, mc(c))
    if quemado:
        px, pz = (x + 2, z) if eje == 'x' else (x, z + 2)
        pon(px, 5, pz, 'minecraft:campfire[lit=true]') if False else None


carro(14, 47, 'x', 'red')
carro(28, 50, 'x', 'white', quemado=True)
carro(70, 46, 'x', 'blue')
carro(84, 51, 'x', 'black', quemado=True)
carro(47, 14, 'z', 'light_gray')
carro(51, 25, 'z', 'green', quemado=True)
carro(47, 70, 'z', 'orange')
carro(51, 86, 'z', 'white')
carro(62, 47, 'x', 'cyan', quemado=True)
# autobús escolar atravesado
for i in range(11):
    for j in range(3):
        x, z = 6 + i, 47 + j + (1 if i > 6 else 0)
        pon(x, 2, z, 'minecraft:polished_blackstone' if i in (1, 9) else 'minecraft:yellow_concrete')
        pon(x, 3, z, 'minecraft:yellow_concrete' if j != 1 or i in (0, 10) else 'minecraft:yellow_stained_glass')
        pon(x, 4, z, 'minecraft:yellow_concrete' if random.random() < 0.85 else 'minecraft:air')

# ---------------- barricadas en las salidas ----------------
for (xa, xb, za, zb) in [(1, 3, 45, 54), (96, 98, 45, 54), (45, 54, 1, 3), (45, 54, 96, 98)]:
    for x in range(xa, xb + 1):
        for z in range(za, zb + 1):
            pon(x, 2, z, mc(random.choice(['packed_mud', 'mud_bricks', 'hay_block', 'barrel[facing=up]', 'packed_mud'])))
            if random.random() < 0.6:
                pon(x, 3, z, mc(random.choice(['packed_mud', 'cobweb', 'hay_block'])))
for z in range(45, 55, 3):                     # conos
    pon(40, 2, z, 'minecraft:orange_terracotta')
    pon(59, 2, z, 'minecraft:orange_terracotta')

# ---------------- postes de luz y fogatas ----------------
for i, (x, z) in enumerate([(43, 30), (56, 30), (43, 69), (56, 69), (30, 43), (30, 56), (69, 43), (69, 56), (43, 12), (56, 88), (12, 56), (88, 43)]):
    for y in range(2, 7):
        pon(x, y, z, 'minecraft:stone_brick_wall' if y < 6 else 'minecraft:polished_andesite')
    pon(x, 7, z, 'minecraft:lantern' if i % 3 else 'minecraft:soul_lantern')
for (x, z) in [(20, 42), (79, 40), (40, 79), (58, 20), (17, 70), (27, 92), (90, 58), (66, 92), (38, 34), (60, 38)]:
    pon(x, 2, z, 'minecraft:barrel[facing=up]')
    pon(x, 3, z, 'minecraft:campfire[lit=true]')
for (x, z) in [(31, 50), (86, 47), (52, 28)]:   # carros que todavía arden
    pon(x, 5, z, 'minecraft:netherrack') if False else None

# ---------------- plaza central: escenario y letrero ----------------
for x in range(42, 58):
    for z in range(39, 42):
        pon(x, 2, z, 'minecraft:polished_blackstone_bricks')
for x in range(42, 58):
    for y in range(3, 11):
        pon(x, y, 39, 'minecraft:polished_blackstone' if x in (42, 57) or y in (3, 10) else 'minecraft:black_concrete')
# logo de Copixts Co. (cubo con "C") incrustado en el panel, en bloques blancos
LOGO = ["..####..",
        ".######.",
        "##.##.##",
        "##.##...",
        "##.##.##",
        ".######."]
for r, fila in enumerate(LOGO):
    for c, ch in enumerate(fila):
        if ch == '#':
            pon(43 + c, 9 - r, 39, 'minecraft:white_concrete')


def texto(lineas, color='red'):
    msgs = List[String]([String('{"text":"%s"}' % t) for t in (lineas + ['', '', '', ''])[:4]])
    vacio = List[String]([String('{"text":""}')] * 4)
    return Compound({'id': String('minecraft:sign'), 'is_waxed': Byte(1),
                     'front_text': Compound({'messages': msgs, 'color': String(color), 'has_glowing_text': Byte(1)}),
                     'back_text': Compound({'messages': vacio, 'color': String('black'), 'has_glowing_text': Byte(0)})})


pon(54, 8, 40, 'minecraft:dark_oak_wall_sign[facing=south]', texto(['COPIXTS CO.', '', 'B I O H A Z A R D', ''], 'white'))
pon(53, 6, 40, 'minecraft:dark_oak_wall_sign[facing=south]', texto(['Sala de espera', '', 'El evento empieza', 'muy pronto'], 'red'))
pon(55, 6, 40, 'minecraft:dark_oak_wall_sign[facing=south]', texto(['Mantente cerca', 'de tu equipo', '', 'Sobrevive 3 dias'], 'red'))
# escalones y fogatas a los lados
for x in (40, 59):
    pon(x, 2, 40, 'minecraft:barrel[facing=up]'); pon(x, 3, 40, 'minecraft:soul_campfire[lit=true]')
# punto de aparición marcado
for (dx, dz) in [(0, 0), (1, 0), (0, 1), (1, 1)]:
    pon(49 + dx, 1, 49 + dz, 'minecraft:red_concrete')

# ---------------- vegetación muerta y telarañas sueltas ----------------
for x in range(1, 99):
    for z in range(1, 99):
        if hay(x, 2, z) or en_plaza(x, z):
            continue
        r = random.random()
        suelo = mundo.get((x, 1, z), ('',))[0]
        if en_calle(x, z):
            if r < 0.015:
                pon(x, 2, z, 'minecraft:cobweb')
            elif r < 0.04:
                pon(x, 2, z, mc(random.choice(['stone_button[face=floor]', 'andesite_slab', 'cobblestone_slab'])))
            continue
        if suelo in ('minecraft:grass_block', 'minecraft:podzol', 'minecraft:coarse_dirt', 'minecraft:dirt', 'minecraft:moss_block', 'minecraft:rooted_dirt'):
            if r < 0.06:
                pon(x, 2, z, 'minecraft:dead_bush')
            elif r < 0.12:
                pon(x, 2, z, 'minecraft:grass')
            elif r < 0.14:
                pon(x, 2, z, 'minecraft:fern')
            elif r < 0.155:
                pon(x, 2, z, 'minecraft:brown_mushroom')
            elif r < 0.17:
                pon(x, 2, z, 'minecraft:cobweb')
            elif r < 0.175:
                pon(x, 2, z, 'minecraft:skeleton_skull[rotation=%d]' % random.randint(0, 15))

# árboles muertos
for (x, z) in [(20, 20), (40, 6), (90, 30), (8, 90), (92, 92), (70, 30), (40, 92)]:
    if hay(x, 2, z):
        continue
    for y in range(2, 2 + random.randint(5, 8)):
        pon(x, y, z, 'minecraft:dark_oak_log')
    for _ in range(4):
        dx, dz = random.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
        pon(x + dx, 5 + random.randint(0, 2), z + dz, 'minecraft:dark_oak_log[axis=%s]' % ('x' if dx else 'z'))

# ---------------- reja perimetral + muro invisible ----------------
for i in range(W):
    for (x, z) in [(i, 0), (i, D - 1), (0, i), (W - 1, i)]:
        poste = i % 6 == 0
        for y in range(2, 6):
            if poste:
                pon(x, y, z, 'minecraft:stone_brick_wall')
            elif not hay(x, y, z):
                pon(x, y, z, 'minecraft:iron_bars' if random.random() < 0.93 else 'minecraft:air')
        if poste:
            pon(x, 6, z, 'minecraft:chain') if False else None
        for y in range(6, H):
            pon(x, y, z, 'minecraft:barrier')
        if poste or random.random() < 0.3:
            pon(x, 6, z, 'minecraft:cobweb') if random.random() < 0.3 else None

# ---------------- escribir el .nbt ----------------
paleta, idx, bloques = [], {}, []
for (x, y, z), (nombre, props, nbt) in sorted(mundo.items(), key=lambda t: (t[0][1], t[0][2], t[0][0])):
    if nombre == 'minecraft:air' and y >= 2:
        continue          # el aire no se guarda (la dimensión ya está vacía)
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
print(f'{SALIDA}\n  {len(bloques)} bloques, {len(paleta)} tipos, tamaño {W}x{H}x{D}')

# vista previa desde arriba (para revisar)
try:
    from PIL import Image
    COLORES = {}
    img = Image.new('RGB', (W, D))
    for x in range(W):
        for z in range(D):
            top = None
            for y in range(H - 1, -1, -1):
                b = mundo.get((x, y, z))
                if b and b[0] not in ('minecraft:air', 'minecraft:barrier'):
                    top = (b[0], y); break
            n, y = top
            h = sum(map(ord, n))
            col = {'black_concrete': (25, 25, 28), 'gray_concrete': (70, 70, 75), 'yellow_terracotta': (190, 140, 40),
                   'white_concrete': (220, 220, 220), 'red_concrete': (160, 30, 30), 'grass_block': (80, 110, 50),
                   'coarse_dirt': (110, 80, 55), 'gravel': (120, 115, 110), 'bricks': (150, 80, 60),
                   'packed_mud': (140, 100, 70), 'iron_bars': (150, 150, 150), 'yellow_concrete': (230, 190, 30)}.get(n.split(':')[1])
            if col is None:
                col = (60 + h % 120, 60 + (h // 7) % 120, 60 + (h // 13) % 120)
            k = min(1.6, 0.75 + y * 0.04)
            img.putpixel((x, z), tuple(min(255, int(c * k)) for c in col))
    img.resize((W * 6, D * 6), Image.NEAREST).save(os.path.join(os.path.dirname(SALIDA), '..', '..', '..', '..', 'lobby-vista.png'))
except Exception as e:
    print('vista previa:', e)
