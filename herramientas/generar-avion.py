"""Copixts Co. - AVIÓN ESTRELLADO v2 (grande y con interior) para Minecraft 1.20.1.
Salida: servidor-minecraft/datapacks/copixts-evento/data/copixts/structures/avion.nbt
Se coloca con  /evento avion [0|90|180|270]  donde estés parado (mejor una playa plana de la isla).

Avión de pasillo único (tipo A320) de 13 bloques de ancho partido en dos:
  TROZO DELANTERO (ladeado y con la nariz enterrada): cabina de pilotos con tablero, palancas y dos
    asientos, puerta blindada arrancada, clase ejecutiva 2-2 (asientos de cuarzo, alfombra roja),
    cocina delantera y el inicio de clase turista; el final está roto y abierto.
  TROZO TRASERO (girado): clase turista 3-3 con pasillo, compartimentos de equipaje arriba, luces de
    techo (casi todas apagadas, alguna de emergencia), ventanillas (algunas rotas), cocina trasera,
    dos baños y la cola con el timón; un ala sigue pegada con su motor.
  BODEGA bajo el piso con cofres de carga (armas/munición y equipaje, contenido aleatorio).
  Fuera: ala arrancada, motor suelto, asientos y maletas regados, zanja quemada, humo (fogatas de señal
  sobre paja: NO hay fuego que se propague).
Uso: python herramientas/generar-avion.py   (pip install nbtlib pillow)
Vistas previas en la carpeta temporal: avion-vista.png (arriba, lado, interior) y avion-3d.png."""
import os, random, math
import nbtlib
from nbtlib.tag import Compound, List, Int, String

random.seed(427)
W, H, D = 112, 30, 64
SUELO_Y = 3            # suelo de la estructura (queda a la altura de tus pies - 1); /evento avion baja 4
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, 'servidor-minecraft', 'datapacks', 'copixts-evento', 'data', 'copixts', 'structures', 'avion.nbt')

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


def mezcla(op):
    t = sum(p for _, p in op); r = random.uniform(0, t)
    for b, p in op:
        r -= p
        if r <= 0:
            return b
    return op[-1][0]


CASCO = [('white_concrete', 62), ('light_gray_concrete', 10), ('iron_block', 8), ('smooth_quartz', 12), ('white_terracotta', 4)]
QUEMADO = [('black_concrete', 30), ('coal_block', 15), ('gray_concrete', 20), ('blackstone', 10), ('basalt', 6), ('cracked_deepslate_bricks', 6)]
TIERRA = [('coarse_dirt', 30), ('gravel', 20), ('sand', 14), ('rooted_dirt', 8), ('black_concrete_powder', 6), ('tuff', 4)]
LOOT_ARMAS = 'copixts:armas/cofre'
LOOT_EQUIPAJE = 'copixts:avion/equipaje'


def contenedor(tipo, tabla, facing='north'):
    if tipo == 'chest':
        return ('chest[facing=%s,type=single,waterlogged=false]' % facing,
                Compound({'id': String('minecraft:chest'), 'LootTable': String(tabla)}))
    return ('barrel[facing=up,open=false]', Compound({'id': String('minecraft:barrel'), 'LootTable': String(tabla)}))


# =====================================================================  SECCIÓN DEL FUSELAJE
R = 6            # radio exterior (13 de ancho)
PISO = -2        # bloques del piso en v = -2; se camina en v = -1


class Seccion:
    """Trozo de fuselaje en coordenadas locales: u = a lo largo (u=0 hacia la nariz), v = arriba, w = lado."""

    def __init__(self, largo, nariz=False, cola=False, roto_ini=False, roto_fin=False, quemado=0.1):
        self.L, self.nariz, self.cola = largo, nariz, cola
        self.roto_ini, self.roto_fin, self.quemado = roto_ini, roto_fin, quemado
        self.b = {}

    def radio(self, u):
        if self.nariz and u < 8:
            return R * (0.42 + 0.58 * math.sin(u / 8 * math.pi / 2))
        if self.cola and u > self.L - 12:
            return R * (0.35 + 0.65 * (self.L - u) / 12)
        return R

    def centro_v(self, u):          # la cola sube
        if self.cola and u > self.L - 12:
            return 2.5 * (1 - (self.L - u) / 12)
        return 0

    def roto(self, u):
        return (self.roto_ini and u < 3) or (self.roto_fin and u > self.L - 4)

    def set(self, u, v, w, b, nbt=None):
        self.b[(int(u), int(v), int(w))] = (b, nbt)

    def casco(self):
        for u in range(self.L):
            r, cv = self.radio(u), self.centro_v(u)
            for v in range(-R - 1, R + 4):
                for w in range(-R - 1, R + 2):
                    d = math.hypot(v - cv, w)
                    if d > r + 0.5:
                        continue
                    if d > r - 0.7:                     # chapa
                        if self.roto(u) and random.random() < 0.5:
                            continue
                        if random.random() < 0.02:
                            continue
                        alto = (v - cv) / max(r, 1)
                        if random.random() < self.quemado or (self.roto(u) and random.random() < 0.6):
                            b = mezcla(QUEMADO)
                        else:
                            b = mezcla(CASCO)
                        if -0.15 < alto < 0.05:
                            b = 'blue_concrete'                         # franja de la aerolínea
                        elif 0.12 < alto < 0.38 and u % 2 == 0 and not (self.nariz and u < 9) and not (self.cola and u > self.L - 9):
                            b = 'light_gray_stained_glass' if random.random() > 0.25 else 'air'   # ventanillas
                        if self.nariz and u < 6 and 0.15 < alto < 0.75 and abs(w) < r * 0.8:
                            b = 'black_stained_glass'                   # parabrisas
                        self.set(u, v, w, b)
                    else:
                        self.set(u, v, w, 'air')                # aire interior (despeja arena/tierra)

    def piso_y_techo(self, ini, fin):
        for u in range(ini, fin):
            r = self.radio(u)
            for w in range(-R, R + 1):
                if math.hypot(PISO, w) < r - 0.7:
                    self.set(u, PISO, w, 'light_gray_concrete')
                    if math.hypot(PISO - 3, w) < r - 1.2 and abs(w) <= 3:
                        self.set(u, PISO - 4, w, 'dark_oak_planks')   # piso de la bodega
            if u % 4 == 1:                                         # luces de techo: casi todas apagadas
                self.set(u, int(r) - 1, 0, 'shroomlight' if random.random() < 0.18 else 'redstone_lamp')

    def asientos(self, ini, fin, tipo='turista'):
        for u in range(ini, fin):
            if self.roto(u):
                continue
            if tipo == 'turista':
                if u % 2:
                    continue
                cols = [-4, -3, -2, 2, 3, 4]
                silla = 'dark_prismarine_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]'
                tela = 'blue_carpet'
            else:                                   # ejecutiva 2-2, más espacio
                if u % 3:
                    continue
                cols = [-4, -3, 3, 4]
                silla = 'quartz_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]'
                tela = 'red_carpet'
            for w in range(-1, 2):
                self.set(u, PISO + 1, w, tela)          # alfombra del pasillo
                self.set(u + 1, PISO + 1, w, tela)
            for w in cols:
                if random.random() < 0.08:
                    continue                            # asiento arrancado
                self.set(u, PISO + 1, w, silla)
                if random.random() < 0.12:
                    self.set(u + 1, PISO + 1, w, 'red_carpet')   # sangre en el suelo
            for w in (-4, 4):                           # compartimentos de equipaje (algunos abiertos)
                abierto = 'true' if random.random() < 0.3 else 'false'
                cara = 'south' if w < 0 else 'north'
                self.set(u, 2, w, 'spruce_trapdoor[facing=%s,half=top,open=%s,powered=false,waterlogged=false]' % (cara, abierto))
                self.set(u + 1, 2, w, 'spruce_trapdoor[facing=%s,half=top,open=false,powered=false,waterlogged=false]' % cara)

    def cocina(self, ini, fin):
        for u in range(ini, fin):
            for w in (-4, -3, 3, 4):
                self.set(u, PISO + 1, w, random.choice(['iron_block', 'smoker[facing=east,lit=false]', 'barrel[facing=up,open=false]', 'iron_block']))
                self.set(u, PISO + 2, w, random.choice(['iron_trapdoor[facing=east,half=bottom,open=false,powered=false,waterlogged=false]', 'air',
                                                        'lantern[hanging=false,waterlogged=false]']))
            self.set(u, PISO + 1, 0, 'gray_carpet')

    def banos(self, ini):
        for lado in (-1, 1):
            for u in range(ini, ini + 4):
                for v in range(PISO + 1, PISO + 5):
                    self.set(u, v, lado * 2, 'white_concrete')     # pared del baño
            self.set(ini + 1, PISO + 1, lado * 4, 'cauldron')                                  # inodoro
            self.set(ini + 2, PISO + 2, lado * 4, 'quartz_slab[type=bottom,waterlogged=false]')   # lavamanos
            self.set(ini + 1, PISO + 1, lado * 2, 'iron_door[facing=east,half=lower,hinge=left,open=true,powered=false]')
            self.set(ini + 1, PISO + 2, lado * 2, 'iron_door[facing=east,half=upper,hinge=left,open=true,powered=false]')
            self.set(ini + 2, PISO + 4, lado * 3, 'sea_lantern')

    def cabina(self):
        for w in range(-3, 4):                       # tablero de instrumentos
            self.set(2, PISO + 1, w, 'black_concrete')
            self.set(2, PISO + 2, w, random.choice(['polished_blackstone_button[face=floor,facing=east,powered=false]', 'lever[face=floor,facing=east,powered=false]',
                                                    'daylight_detector[inverted=false,power=0]', 'redstone_lamp', 'black_concrete']))
            self.set(3, PISO + 1, w, 'gray_concrete' if abs(w) > 1 else 'black_concrete')
        self.set(3, PISO + 2, 0, 'lever[face=floor,facing=east,powered=true]')            # palanca de gases
        for w in (-2, 2):
            self.set(5, PISO + 1, w, 'polished_blackstone_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]')   # pilotos
        self.set(4, 3, 0, 'redstone_lamp')
        for w in range(-5, 6):                       # mamparo con la puerta blindada arrancada
            for v in range(PISO + 1, 5):
                if abs(w) <= 1 and v <= PISO + 3:
                    continue
                if math.hypot(v, w) < self.radio(8) - 0.7:
                    self.set(8, v, w, 'light_gray_concrete')
        self.set(10, PISO + 1, 2, 'iron_trapdoor[facing=east,half=bottom,open=false,powered=false,waterlogged=false]')

    def bodega(self, us):
        for i, u in enumerate(us):
            for w in (-2, 2):
                tabla = LOOT_ARMAS if (i + (w > 0)) % 2 == 0 else LOOT_EQUIPAJE
                b, nbt = contenedor('chest', tabla, 'south' if w < 0 else 'north')
                self.set(u, PISO - 3, w, b, nbt)
            b, nbt = contenedor('barrel', LOOT_EQUIPAJE)
            self.set(u + 1, PISO - 3, 0, b, nbt)
        for u in range(min(us), max(us) + 3, 3):     # escotilla abierta para bajar a la bodega
            self.set(u, PISO, 0, 'spruce_trapdoor[facing=east,half=top,open=true,powered=false,waterlogged=false]')
            break


def colocar(sec, origen, roll=0.0, yaw=0.0, pitch=0.0):
    """Pone la sección en el mundo: origen = dónde queda (u=0,v=0,w=0); giros en grados."""
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))

    def a_mundo(u, v, w):
        v, w = v * cr - w * sr, v * sr + w * cr           # roll (alrededor de u)
        u, v = u * cp - v * sp, u * sp + v * cp           # pitch
        u, w = u * cy - w * sy, u * sy + w * cy           # yaw
        return origen[0] + u, origen[1] + v, origen[2] + w

    def a_local(x, y, z):
        u, v, w = x - origen[0], y - origen[1], z - origen[2]
        u, w = u * cy + w * sy, -u * sy + w * cy
        u, v = u * cp + v * sp, -u * sp + v * cp
        v, w = v * cr + w * sr, -v * sr + w * cr
        return u, v, w

    pts = [a_mundo(u, v, w) for u in (0, sec.L) for v in (-R - 2, R + 4) for w in (-R - 2, R + 2)]
    xs, ys, zs = zip(*pts)
    for x in range(int(min(xs)) - 1, int(max(xs)) + 2):
        for y in range(max(0, int(min(ys)) - 1), int(max(ys)) + 2):
            for z in range(int(min(zs)) - 1, int(max(zs)) + 2):
                u, v, w = a_local(x, y, z)
                k = (int(round(u)), int(round(v)), int(round(w)))
                if k in sec.b:
                    b, nbt = sec.b[k]
                    if y < SUELO_Y - 2 and b == 'air':
                        continue                                       # no cavar bajo el suelo
                    pon(x, y, z, b, nbt)


def ala(x0, z0, largo, ancho, y, dirz, barrido=0.5, roto=False, grosor=1):
    for i in range(largo):
        z = z0 + dirz * i
        w = ancho * (1 - 0.55 * i / largo)
        xs = x0 + barrido * i
        for j in range(int(w)):
            if roto and i > largo - 5 and random.random() < 0.5:
                continue
            for g in range(grosor):
                b = 'light_gray_concrete' if j < w - 1 else 'iron_block'
                if random.random() < 0.08:
                    b = mezcla(QUEMADO)
                pon(xs + j, y + g, z, b)
        if i % 5 == 2:
            pon(xs + int(w) - 1, y + grosor, z, 'iron_trapdoor[facing=north,half=bottom,open=false,powered=false,waterlogged=false]')
    pon(x0 + barrido * (largo - 1), y, z0 + dirz * (largo - 1), 'red_concrete')


def motor(x0, y, z, largo=8, r=2.2, quemado=False):
    for x in range(x0, x0 + largo):
        for a in range(0, 360, 12):
            for rr in (r, r - 0.6):
                dy, dz = rr * math.sin(math.radians(a)), rr * math.cos(math.radians(a))
                pon(x, y + dy, z + dz, mezcla(QUEMADO) if quemado and random.random() < 0.6 else 'light_gray_concrete')
        pon(x, y, z, 'black_concrete')
    for a in range(0, 360, 30):
        pon(x0, y + 1.2 * math.sin(math.radians(a)), z + 1.2 * math.cos(math.radians(a)), 'iron_bars[east=false,north=false,south=false,waterlogged=false,west=false]')


def fogata(x, z, alta=True):
    pon(x, SUELO_Y, z, 'hay_block[axis=y]' if alta else 'magma_block')
    pon(x, SUELO_Y + 1, z, 'campfire[facing=north,lit=true,signal_fire=%s,waterlogged=false]' % ('true' if alta else 'false'))


# =====================================================================  SUELO
for x in range(W):
    for z in range(D):
        d = abs(z - (32 + (x - 55) * 0.05))
        if d < 8 - (x / W) * 2:
            pon(x, SUELO_Y, z, mezcla(TIERRA))
            if d < 4 and x > 10:
                pon(x, SUELO_Y - 1, z, mezcla(TIERRA))
                pon(x, SUELO_Y, z, 'air')                # surco hundido
        elif d < 12 and random.random() < 0.35:
            pon(x, SUELO_Y, z, mezcla(TIERRA))
for x in range(0, 8):                                     # tierra empujada delante de la nariz
    for z in range(20, 45):
        h = 4 - abs(z - 32) / 3 - x * 0.45
        for y in range(SUELO_Y + 1, SUELO_Y + 1 + int(max(0, h))):
            pon(x, y, z, mezcla(TIERRA))

# =====================================================================  TROZO DELANTERO
frente = Seccion(38, nariz=True, roto_fin=True, quemado=0.08)
frente.casco()
frente.piso_y_techo(4, 38)
frente.cabina()
frente.asientos(11, 22, 'ejecutiva')
frente.cocina(23, 26)
frente.asientos(27, 38, 'turista')
frente.bodega([14, 20, 30])
colocar(frente, (6, SUELO_Y + 4.6, 32), roll=9, yaw=-3, pitch=-4)

# =====================================================================  TROZO TRASERO
cola = Seccion(50, cola=True, roto_ini=True, quemado=0.14)
cola.casco()
cola.piso_y_techo(0, 40)
cola.asientos(2, 30, 'turista')
cola.cocina(31, 35)
cola.banos(36)
cola.bodega([6, 13, 20, 27])
colocar(cola, (54, SUELO_Y + 5.2, 33), roll=-7, yaw=7, pitch=0)

# timón de cola (vertical) y estabilizadores
xc, zc = 54 + 46 * math.cos(math.radians(7)), 33 + 46 * math.sin(math.radians(7))
for i in range(10):
    x = int(xc - 2 + i)
    for y in range(SUELO_Y + 11, SUELO_Y + 11 + int((i + 1) * 1.3)):
        pon(x, y, zc, 'white_concrete' if y < SUELO_Y + 20 else 'blue_concrete')
for y in range(SUELO_Y + 14, SUELO_Y + 19):
    pon(int(xc + 5), y, zc, 'red_concrete')
ala(int(xc - 1), int(zc - 3), 8, 5, SUELO_Y + 9, -1, barrido=0.6)
ala(int(xc - 1), int(zc + 3), 8, 5, SUELO_Y + 8, 1, barrido=0.6, roto=True)

# ala izquierda pegada al trozo trasero, con su motor
ala(58, 26, 24, 13, SUELO_Y + 2, -1, barrido=0.55)
motor(57, SUELO_Y + 0.8, 17, quemado=True)
# ala derecha arrancada, tirada cerca del trozo delantero, y su motor ardiendo
ala(14, 44, 17, 11, SUELO_Y + 1, 1, barrido=0.3, roto=True)
motor(36, SUELO_Y + 2.2, 50, quemado=True)

# =====================================================================  ESCOMBROS
for _ in range(220):
    x = random.gauss(47, 14); z = random.gauss(32, 10)
    b = mezcla([('white_concrete', 20), ('light_gray_concrete', 10), ('iron_trapdoor[facing=east,half=bottom,open=false,powered=false,waterlogged=false]', 10),
                ('iron_bars[east=false,north=false,south=false,waterlogged=false,west=false]', 6), ('chain[axis=x,waterlogged=false]', 4), ('black_concrete', 12),
                ('coal_block', 6), ('blue_concrete', 4), ('blue_carpet', 6), ('gray_carpet', 6), ('cobweb', 2), ('red_carpet', 3)])
    pon(x, SUELO_Y + 1, z, b, sobre=False)
for _ in range(26):                                        # asientos sueltos
    x = random.randint(36, 62); z = random.randint(14, 52)
    pon(x, SUELO_Y + 1, z, random.choice(['dark_prismarine_stairs[facing=%s,half=bottom,shape=straight,waterlogged=false]' % random.choice(['north', 'south', 'east', 'west']),
                                          'quartz_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]']), sobre=False)
for _ in range(16):                                        # maletas
    if random.random() < 0.5:
        b, nbt = contenedor('barrel', LOOT_EQUIPAJE)
    else:
        b, nbt = random.choice(['brown_wool', 'black_wool', 'gray_wool']), None
    pon(random.randint(20, 80), SUELO_Y + 1, random.randint(12, 54), b, nbt, sobre=False)
for (x, z) in [(42, 31), (47, 35), (38, 50), (62, 18), (75, 33), (25, 34), (95, 32), (16, 46), (50, 27)]:
    fogata(x, z, alta=random.random() < 0.7)
for _ in range(20):
    pon(random.randint(20, 80), SUELO_Y, random.randint(16, 48), 'magma_block', sobre=False)
for _ in range(24):
    pon(random.randint(10, 95), SUELO_Y + 1, random.randint(18, 46), 'red_carpet', sobre=False)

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
print(f'{SALIDA}\n  {len(bloques)} bloques, {len(paleta)} tipos, tamaño {W}x{H}x{D}')

# =====================================================================  VISTAS PREVIAS
try:
    from PIL import Image, ImageDraw
    import tempfile
    COL = {'white_concrete': (226, 226, 226), 'light_gray_concrete': (158, 158, 158), 'iron_block': (205, 205, 210), 'smooth_quartz': (236, 231, 224),
           'blue_concrete': (45, 65, 165), 'black_concrete': (22, 22, 25), 'coal_block': (16, 16, 16), 'light_gray_stained_glass': (180, 200, 215),
           'black_stained_glass': (35, 35, 50), 'coarse_dirt': (110, 80, 55), 'gravel': (125, 120, 115), 'sand': (215, 200, 150), 'red_concrete': (150, 30, 30),
           'campfire': (255, 140, 40), 'hay_block': (200, 170, 40), 'magma_block': (190, 80, 20), 'dark_prismarine_stairs': (40, 90, 85),
           'quartz_stairs': (238, 232, 222), 'red_carpet': (160, 35, 35), 'blue_carpet': (55, 70, 170), 'gray_carpet': (70, 72, 76),
           'chest': (160, 110, 40), 'barrel': (130, 95, 55), 'spruce_trapdoor': (110, 80, 50), 'shroomlight': (250, 160, 70), 'redstone_lamp': (120, 70, 40),
           'iron_door': (200, 200, 200), 'cauldron': (70, 70, 75), 'smoker': (90, 85, 80), 'sea_lantern': (190, 230, 225), 'dark_oak_planks': (66, 43, 20),
           'gray_concrete': (55, 58, 62), 'blackstone': (40, 36, 42), 'basalt': (75, 75, 80), 'polished_blackstone_stairs': (50, 45, 55)}

    def col(n):
        n = n.split(':')[1]
        c = COL.get(n)
        if c is None:
            h = sum(map(ord, n)); c = (70 + h % 110, 70 + (h // 7) % 110, 70 + (h // 13) % 110)
        return c
    solidos = {k: v for k, v in mundo.items() if v[0] != 'minecraft:air'}
    arr = Image.new('RGB', (W, D), (60, 90, 60))
    for (x, y, z), (n, _, _) in sorted(solidos.items(), key=lambda t: t[0][1]):
        arr.putpixel((x, z), tuple(min(255, int(v * (0.65 + y * 0.025))) for v in col(n)))
    lado = Image.new('RGB', (W, H), (30, 30, 50))
    for (x, y, z), (n, _, _) in sorted(solidos.items(), key=lambda t: -t[0][2]):
        lado.putpixel((x, H - 1 - y), col(n))
    # interior: para cada columna, el bloque más alto por DEBAJO del techo (corte bajo el techo)
    planta = Image.new('RGB', (W, D), (25, 25, 30))
    for (x, y, z), (n, _, _) in sorted(solidos.items(), key=lambda t: t[0][1]):
        if y <= SUELO_Y + 6:
            planta.putpixel((x, z), tuple(min(255, int(v * (0.7 + y * 0.03))) for v in col(n)))
    E = 7
    out = Image.new('RGB', (W * E, (D * 2 + H) * E + 34), (15, 15, 18))
    dr = ImageDraw.Draw(out)
    dr.text((6, 1), 'ARRIBA', fill=(255, 255, 255))
    out.paste(arr.resize((W * E, D * E), Image.NEAREST), (0, 12))
    dr.text((6, D * E + 13), 'LADO', fill=(255, 255, 255))
    out.paste(lado.resize((W * E, H * E), Image.NEAREST), (0, D * E + 23))
    dr.text((6, (D + H) * E + 24), 'INTERIOR (sin techo)', fill=(255, 255, 255))
    out.paste(planta.resize((W * E, D * E), Image.NEAREST), (0, (D + H) * E + 34))
    out.save(os.path.join(tempfile.gettempdir(), 'avion-vista.png'))

    def isometrica(bloques, nombre, S=6):
        iso = Image.new('RGB', (int((W + D) * S * 0.87) + 40, int((W + D) * S * 0.5 + H * S) + 60), (20, 24, 34))
        di = ImageDraw.Draw(iso)
        ox, oy = D * S * 0.87 + 20, H * S + 20
        for (x, y, z), (n, _, _) in sorted(bloques.items(), key=lambda t: (t[0][0] + t[0][2], t[0][1])):
            c = col(n)
            px = ox + (x - z) * S * 0.87
            py = oy + (x + z) * S * 0.5 - y * S
            top = [(px, py - S * 0.5), (px + S * 0.87, py), (px, py + S * 0.5), (px - S * 0.87, py)]
            left = [(px - S * 0.87, py), (px, py + S * 0.5), (px, py + S * 1.5), (px - S * 0.87, py + S)]
            right = [(px + S * 0.87, py), (px, py + S * 0.5), (px, py + S * 1.5), (px + S * 0.87, py + S)]
            di.polygon(left, fill=tuple(int(v * 0.62) for v in c))
            di.polygon(right, fill=tuple(int(v * 0.8) for v in c))
            di.polygon(top, fill=c)
        iso.save(os.path.join(tempfile.gettempdir(), nombre))
    isometrica(solidos, 'avion-3d.png')
    isometrica({k: v for k, v in solidos.items() if k[1] <= SUELO_Y + 5}, 'avion-3d-interior.png')
except Exception as e:
    print('vista previa:', e)
