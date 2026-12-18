"""Copixts Co. - genera la estructura del AVIÓN ESTRELLADO (escena de la intro) para Minecraft 1.20.1.
Salida: servidor-minecraft/datapacks/copixts-evento/data/copixts/structures/avion.nbt
Se coloca con  /evento avion  (KubeJS: copixts_evento.js) donde estés parado, mejor en una playa plana.
El fuselaje partido en dos, un ala arrancada, motor suelto, asientos y maletas regados, zanja quemada,
humo (fogatas de señal), sin fuego que se propague. Dos cofres con algo de ayuda para los primeros minutos.
Uso: python herramientas/generar-avion.py   (necesita: pip install nbtlib pillow)"""
import os, random, math
import nbtlib
from nbtlib.tag import Compound, List, Int, String, Byte

random.seed(427)
W, H, D = 70, 22, 44
SUELO_Y = 2          # el suelo de la estructura (queda a la altura de tus pies - 1)
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, 'servidor-minecraft', 'datapacks', 'copixts-evento', 'data', 'copixts', 'structures', 'avion.nbt')

mundo = {}


def pon(x, y, z, b, nbt=None):
    x, y, z = int(round(x)), int(round(y)), int(round(z))
    if not (0 <= x < W and 0 <= z < D and 0 <= y < H):
        return
    if '[' in b:
        nombre, props = b.split('[')[0], dict(p.split('=') for p in b[b.index('[') + 1:-1].split(','))
    else:
        nombre, props = b, {}
    if ':' not in nombre:
        nombre = 'minecraft:' + nombre
    mundo[(x, y, z)] = (nombre, props, nbt)


def mezcla(op):
    t = sum(p for _, p in op); r = random.uniform(0, t)
    for b, p in op:
        r -= p
        if r <= 0:
            return b
    return op[-1][0]


CASCO = [('white_concrete', 60), ('light_gray_concrete', 14), ('iron_block', 8), ('smooth_quartz', 10), ('white_terracotta', 4)]
QUEMADO = [('black_concrete', 30), ('coal_block', 15), ('gray_concrete', 20), ('blackstone', 10), ('basalt', 6), ('cracked_deepslate_bricks', 6)]
TIERRA = [('coarse_dirt', 30), ('gravel', 20), ('sand', 14), ('suspicious_gravel', 0), ('rooted_dirt', 8), ('black_concrete_powder', 6), ('tuff', 4)]


def fuselaje(x0, x1, cy, cz, r, giro, nariz=False, cola=False, roto0=False, roto1=False, inclinar=0.0, deriva=0.0, quemado=0.0):
    """Tubo a lo largo de x. giro = rotación (rad) alrededor del eje (para que quede ladeado)."""
    for x in range(x0, x1 + 1):
        t = (x - x0) / max(1, x1 - x0)
        rr = r
        if nariz and x - x0 < 6:
            rr = r * (0.45 + 0.55 * (x - x0) / 6)
        if cola and x1 - x > -1 and x1 - x < 9:
            rr = r * (0.4 + 0.6 * (x1 - x) / 9)
        yc = cy + inclinar * (x - x0) + (2.2 * (1 - (x1 - x) / 9) if cola and x1 - x < 9 else 0)
        zc = cz + deriva * (x - x0)
        borde = (roto0 and x - x0 < 3) or (roto1 and x1 - x < 3)
        for a in range(0, 360, 6):
            ang = math.radians(a)
            for capa in (0, 0.6):
                dy, dz = (rr - capa) * math.sin(ang), (rr - capa) * math.cos(ang)
                ry = dy * math.cos(giro) - dz * math.sin(giro)
                rz = dy * math.sin(giro) + dz * math.cos(giro)
                y, z = yc + ry, zc + rz
                if y < SUELO_Y - 1:
                    continue               # enterrado
                if borde and random.random() < 0.45:
                    continue               # chapa arrancada
                if random.random() < 0.035:
                    continue               # agujeros
                b = mezcla(QUEMADO) if (random.random() < quemado or borde and random.random() < 0.6) else mezcla(CASCO)
                # franja azul de la aerolínea + ventanillas
                alto = math.sin(ang)
                if 0.15 < alto < 0.32 and capa == 0:
                    b = 'blue_concrete'
                if 0.36 < alto < 0.5 and capa == 0 and x % 2 == 0 and not nariz or (nariz and x - x0 < 4 and alto > 0.4 and capa == 0):
                    b = 'black_stained_glass' if nariz else ('glass' if random.random() > 0.3 else 'air')
                pon(x, y, z, b)
        # piso y asientos por dentro
        piso = yc - rr * 0.45
        for dz in range(-int(rr * 0.75), int(rr * 0.75) + 1):
            ry = (piso - yc) * math.cos(giro) - dz * math.sin(giro)
            rz = (piso - yc) * math.sin(giro) + dz * math.cos(giro)
            if yc + ry >= SUELO_Y - 1 and not borde:
                pon(x, yc + ry, zc + rz, 'light_gray_concrete' if random.random() > 0.15 else 'gray_concrete')
                if not nariz and not (cola and x1 - x < 8) and x % 3 != 0 and abs(dz) >= 1 and random.random() > 0.25:
                    pon(x, yc + ry + 1, zc + rz, random.choice(['blue_wool', 'cyan_wool']) if random.random() < 0.3
                        else 'blue_terracotta' if random.random() < 0.2 else 'light_blue_carpet')


def ala(x0, z0, largo, ancho, y, dirz, barrido=0.5, roto=False):
    for i in range(largo):
        z = z0 + dirz * i
        w = ancho * (1 - 0.55 * i / largo)
        xs = x0 + barrido * i
        for j in range(int(w)):
            if roto and i > largo - 4 and random.random() < 0.5:
                continue
            pon(xs + j, y, z, 'light_gray_concrete' if j < w - 1 else 'iron_block')
            if random.random() < 0.08:
                pon(xs + j, y, z, mezcla(QUEMADO))
        if i % 5 == 2:
            pon(xs + int(w) - 1, y + 1, z, 'iron_trapdoor[half=bottom,open=false,facing=north]')
    pon(x0 + barrido * (largo - 1), y, z0 + dirz * (largo - 1), 'red_concrete')   # luz de punta


def motor(x0, y, z, largo=6, r=1.6, quemado=False):
    for x in range(x0, x0 + largo):
        for a in range(0, 360, 15):
            dy, dz = r * math.sin(math.radians(a)), r * math.cos(math.radians(a))
            pon(x, y + dy, z + dz, mezcla(QUEMADO) if quemado and random.random() < 0.6 else 'light_gray_concrete')
        pon(x, y, z, 'black_concrete')
    pon(x0, y, z, 'iron_bars')


def fogata(x, z, alta=True):
    """Humo alto sin fuego que se propague: fogata de señal sobre paja."""
    y = SUELO_Y
    pon(x, y, z, 'hay_block' if alta else 'magma_block')
    pon(x, y + 1, z, 'campfire[lit=true,signal_fire=%s,facing=north]' % ('true' if alta else 'false'))


def cofre(x, y, z, items, facing='north'):
    lista = [Compound({'Slot': Byte(i), 'id': String('minecraft:' + n), 'Count': Byte(c)}) for i, (n, c) in enumerate(items)]
    pon(x, y, z, 'chest[facing=%s,type=single,waterlogged=false]' % facing,
        Compound({'id': String('minecraft:chest'), 'Items': List[Compound](lista)}))


# ---------- zanja de arrastre y suelo quemado (el avión se deslizó de +x hacia -x)
for x in range(W):
    for z in range(D):
        d = abs(z - (22 + (x - 35) * 0.05))
        if d < 6 - (x / W) * 1.5:
            pon(x, SUELO_Y, z, mezcla(TIERRA))
            if d < 3 and x > 8:
                pon(x, SUELO_Y - 1, z, mezcla(TIERRA))
                pon(x, SUELO_Y, z, 'air')       # surco hundido
        elif d < 9 and random.random() < 0.35:
            pon(x, SUELO_Y, z, mezcla(TIERRA))
# montículo de tierra empujada delante de la nariz
for x in range(0, 6):
    for z in range(14, 31):
        h = 3 - abs(z - 22) / 3 - x * 0.4
        for y in range(SUELO_Y + 1, SUELO_Y + 1 + int(max(0, h))):
            pon(x, y, z, mezcla(TIERRA))

# ---------- trozo delantero (nariz y cabina), ladeado y medio enterrado
fuselaje(4, 27, SUELO_Y + 3.2, 22, 4.6, math.radians(22), nariz=True, roto1=True, inclinar=0.03, quemado=0.12)
# ---------- trozo trasero con la cola, girado
fuselaje(35, 61, SUELO_Y + 3.6, 23, 4.6, math.radians(-12), cola=True, roto0=True, deriva=0.06, quemado=0.2)
# timón de cola (vertical)
for x in range(54, 62):
    for y in range(SUELO_Y + 8, SUELO_Y + 8 + int((x - 53) * 1.4)):
        pon(x, y, 24.4 + (x - 35) * 0.06 - 1.5, 'white_concrete' if y < SUELO_Y + 15 else 'blue_concrete')
for y in range(SUELO_Y + 11, SUELO_Y + 15):
    pon(59, y, 24.5 + 24 * 0.06 - 1.5, 'red_concrete')
# estabilizadores
ala(55, 21, 6, 4, SUELO_Y + 7, -1, barrido=0.6)
ala(55, 27, 6, 4, SUELO_Y + 6, 1, barrido=0.6, roto=True)

# ---------- ala izquierda aún pegada al trozo trasero (hacia -z), con su motor
ala(37, 18, 17, 9, SUELO_Y + 1, -1, barrido=0.55)
motor(37, SUELO_Y + 0.5, 11, quemado=True)
# ---------- ala derecha arrancada, tirada y partida
ala(10, 31, 12, 8, SUELO_Y + 1, 1, barrido=0.3, roto=True)
motor(26, SUELO_Y + 1.6, 34, quemado=True)            # motor suelto, ardiendo

# ---------- escombros entre los dos trozos y alrededor
for _ in range(140):
    x = random.gauss(31, 10); z = random.gauss(22, 7)
    b = mezcla([('white_concrete', 20), ('light_gray_concrete', 10), ('iron_trapdoor[half=bottom,open=false,facing=east]', 10),
                ('iron_bars', 6), ('chain[axis=x]', 4), ('black_concrete', 12), ('coal_block', 6), ('blue_concrete', 4),
                ('light_blue_carpet', 6), ('gray_carpet', 6), ('cobweb', 2), ('red_carpet', 2)])
    pon(x, SUELO_Y + 1, z, b)
# asientos sueltos (escaleras azules) y maletas (barriles / cofres)
for _ in range(16):
    x = random.randint(20, 50); z = random.randint(8, 38)
    pon(x, SUELO_Y + 1, z, 'blue_terracotta' if random.random() < 0.5 else 'cyan_terracotta')
    pon(x, SUELO_Y + 2, z, 'light_blue_carpet')
for _ in range(10):
    pon(random.randint(14, 56), SUELO_Y + 1, random.randint(6, 40), random.choice(['barrel[facing=up,open=false]', 'brown_wool', 'black_wool']))
# humo y brasas
for (x, z) in [(29, 21), (33, 25), (26, 34), (39, 11), (48, 25), (18, 23), (58, 22), (11, 33)]:
    fogata(x, z, alta=random.random() < 0.7)
for _ in range(14):
    pon(random.randint(15, 55), SUELO_Y, random.randint(10, 36), 'magma_block')
# sangre
for _ in range(18):
    pon(random.randint(8, 60), SUELO_Y + 1, random.randint(12, 34), 'red_carpet' if random.random() < 0.5 else 'redstone_wire')

# ---------- cofres de ayuda dentro del trozo trasero
cofre(44, SUELO_Y + 2, 23, [('bread', 6), ('cooked_beef', 4), ('apple', 4), ('torch', 16), ('stone_sword', 1),
                           ('leather_chestplate', 1), ('water_bucket', 1), ('paper', 2)], 'west')
cofre(46, SUELO_Y + 2, 21, [('cooked_porkchop', 4), ('melon_slice', 8), ('wooden_axe', 1), ('crossbow', 1), ('arrow', 12),
                           ('oak_planks', 16), ('compass', 1)], 'west')

# ---------- escribir el .nbt
paleta, idx, bloques = [], {}, []
for (x, y, z), (nombre, props, nbt) in sorted(mundo.items(), key=lambda t: (t[0][1], t[0][2], t[0][0])):
    if nombre == 'minecraft:air' and y > SUELO_Y:
        continue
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

# vista previa: desde arriba y de lado (para revisar)
try:
    from PIL import Image
    import tempfile

    def col(n):
        n = n.split(':')[1]
        c = {'white_concrete': (225, 225, 225), 'light_gray_concrete': (160, 160, 160), 'iron_block': (200, 200, 205),
             'smooth_quartz': (235, 230, 225), 'blue_concrete': (40, 60, 160), 'black_concrete': (20, 20, 22),
             'coal_block': (15, 15, 15), 'glass': (170, 210, 230), 'black_stained_glass': (30, 30, 40),
             'coarse_dirt': (110, 80, 55), 'gravel': (125, 120, 115), 'sand': (215, 200, 150), 'red_concrete': (150, 30, 30),
             'campfire': (255, 140, 40), 'hay_block': (200, 170, 40), 'magma_block': (190, 80, 20)}.get(n)
        if c is None:
            h = sum(map(ord, n)); c = (70 + h % 110, 70 + (h // 7) % 110, 70 + (h // 13) % 110)
        return c
    arr = Image.new('RGB', (W, D), (60, 90, 60)); lado = Image.new('RGB', (W, H), (30, 30, 50))
    for (x, y, z), (n, _, _) in sorted(mundo.items(), key=lambda t: t[0][1]):
        if n != 'minecraft:air':
            arr.putpixel((x, z), tuple(min(255, int(v * (0.7 + y * 0.03))) for v in col(n)))
    for (x, y, z), (n, _, _) in sorted(mundo.items(), key=lambda t: -t[0][2]):
        if n != 'minecraft:air':
            lado.putpixel((x, H - 1 - y), col(n))
    out = Image.new('RGB', (W * 8, (D + H) * 8 + 8))
    out.paste(arr.resize((W * 8, D * 8), Image.NEAREST), (0, 0))
    out.paste(lado.resize((W * 8, H * 8), Image.NEAREST), (0, D * 8 + 8))
    out.save(os.path.join(tempfile.gettempdir(), 'avion-vista.png'))
except Exception as e:
    print('vista previa:', e)
