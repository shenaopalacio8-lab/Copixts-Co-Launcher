"""Texturas procedurales y piezas del mundo: cabina del avión, baño, cabina de pilotos, avión exterior, mar, isla."""
import numpy as np, random, math
from eng import *

R = random.Random(42)

def t16(base, var=10, w=16, h=16, seed=0, fn=None):
    rng = random.Random(seed)
    a = np.zeros((h, w, 4), np.uint8); a[..., 3] = 255
    for y in range(h):
        for x in range(w):
            c = fn(x, y, rng) if fn else base
            a[y, x, :3] = [max(0, min(255, v + rng.randint(-var, var))) for v in c]
    return a

def crear_texturas():
    tex('tela', t16((40, 60, 120), 8, seed=1, fn=lambda x, y, r: (60, 85, 150) if (x + y) % 6 == 0 else (38, 55, 110)))
    tex('tela_cab', t16((80, 80, 90), 6, seed=2))
    tex('alfombra', t16((50, 45, 60), 8, seed=3, fn=lambda x, y, r: (70, 55, 50) if (x // 4 + y // 4) % 2 else (55, 45, 55)))
    tex('pared', t16((205, 205, 200), 6, seed=4, fn=lambda x, y, r: (180, 180, 178) if y == 15 else (210, 210, 205)))
    tex('techo', t16((190, 190, 195), 5, seed=5))
    tex('bin', t16((215, 215, 215), 4, seed=6, fn=lambda x, y, r: (150, 150, 155) if y in (0, 15) or x == 0 else (220, 220, 222)))
    tex('luz', t16((255, 240, 210), 4, seed=7))
    tex('luzazul', t16((120, 150, 255), 6, seed=8))
    tex('metal', t16((120, 125, 135), 8, seed=9))
    tex('negro', t16((15, 15, 20), 4, seed=10))
    tex('rojo', t16((200, 20, 20), 6, seed=11))
    tex('amarillo', t16((240, 200, 30), 8, seed=12))
    tex('blanco', t16((235, 235, 240), 5, seed=13))
    tex('puerta', t16((170, 172, 178), 5, seed=14, fn=lambda x, y, r: (120, 120, 125) if x in (0, 15) or y in (0, 15) else (175, 177, 182)))
    # letrero WC
    wc = t16((170, 172, 178), 3, seed=15)
    for (x, y) in [(3, 6), (3, 7), (3, 8), (4, 9), (5, 8), (6, 9), (7, 6), (7, 7), (7, 8), (10, 6), (10, 7), (10, 8), (10, 9), (11, 6), (12, 6), (11, 9), (12, 9)]:
        wc[y, x, :3] = (30, 90, 200)
    tex('puertawc', wc)
    # ventana: marco + noche + luna
    def ven(x, y, r):
        if x in (0, 1, 14, 15) or y in (0, 1, 14, 15):
            return (190, 190, 192)
        if (x - 9) ** 2 + (y - 5) ** 2 < 5:
            return (230, 230, 210)
        return (12 + y, 18 + y, 45 + y * 2) if r.random() > 0.02 else (220, 220, 255)
    tex('ventana', t16(None, 3, seed=16, fn=ven))
    tex('parabrisas', t16(None, 6, w=32, h=16, seed=17, fn=lambda x, y, r: (240, 240, 255) if r.random() < 0.03 else (10 + y, 14 + y, 40 + y * 3)))
    tex('panel', t16(None, 5, seed=18, fn=lambda x, y, r: r.choice([(50, 220, 80), (240, 180, 40), (60, 140, 250), (230, 40, 40)]) if r.random() < 0.2 else (35, 38, 45)))
    # exterior
    tex('fuselaje', t16((232, 234, 238), 4, seed=20, fn=lambda x, y, r: (30, 70, 170) if y in (10, 11) else (232, 234, 238)))
    tex('ventanilla', t16(None, 3, seed=21, fn=lambda x, y, r: (255, 220, 140) if 4 <= x <= 11 and 4 <= y <= 11 else (232, 234, 238)))
    tex('ala', t16((170, 175, 185), 5, seed=22))
    tex('mar', t16(None, 6, w=64, h=64, seed=23, fn=lambda x, y, r: (10, 25, 55) if r.random() > 0.06 else (30, 60, 110)))
    tex('nube', t16((200, 205, 220), 8, seed=24))
    tex('arena', t16((214, 200, 150), 10, seed=25))
    tex('pasto', t16((80, 150, 60), 12, seed=26))
    tex('tierra', t16((120, 85, 55), 10, seed=27))
    tex('tronco', t16(None, 6, seed=28, fn=lambda x, y, r: (120, 90, 55) if (y // 3) % 2 else (95, 70, 40)))
    tex('hojas', t16(None, 12, seed=29, fn=lambda x, y, r: (40, 110, 40) if r.random() > 0.2 else (25, 70, 25)))
    tex('fuego', t16(None, 25, seed=30, fn=lambda x, y, r: r.choice([(255, 200, 40), (255, 120, 20), (255, 60, 10)])))
    tex('humo', t16((60, 60, 65), 12, seed=31))
    tex('chispa', t16((255, 230, 150), 10, seed=32))
    tex('agua', t16((40, 110, 170), 10, seed=33))
    tex('piedra', t16((110, 110, 115), 12, seed=34))
    tex('mascarilla', t16((240, 210, 40), 6, seed=35))
    tex('carta_z', np.dstack([np.full((8, 8, 3), 255, np.uint8), np.full((8, 8), 255, np.uint8)]))

# ---------------- cabina de pasajeros ----------------
FILAS = [20 + 30 * i for i in range(7)]      # z de cada fila
ASIENTOS_X = {'A': -44, 'B': -28, 'C': 28, 'D': 44}
ANCHO = 56
ALTO = 58
Z_BANO = -16
Z_CABINA = 222

def asiento(x, z, tela='tela', inclin=0.0):
    out = []
    m = chain(T(x, 0, z))
    out.append(box(m, (-8, 3, -7), (8, 10, 7), tela))                       # cojín
    mb = chain(m, T(0, 10, -8), RX(inclin))
    out.append(box(mb, (-8, -6, -3), (8, 24, 1), tela))                     # respaldo
    out.append(box(mb, (-6, 24, -3), (6, 28, 0), 'blanco'))                 # funda cabecero
    out.append(box(m, (-8.5, 9, -7), (-7.5, 14, 6), 'metal'))               # brazos
    out.append(box(m, (7.5, 9, -7), (8.5, 14, 6), 'metal'))
    out.append(box(m, (-2, 0, -4), (2, 3, 4), 'metal'))                     # pata
    return out

def cabina(emergencia=0.0, sin_puerta_bano=False, puerta_bano=0.0, puerta_cabina=0.0):
    out = []
    z0, z1 = Z_BANO - 30, Z_CABINA + 44
    out.append(wbox((-ANCHO, -2, z0), (ANCHO, 0, z1), 'alfombra'))                 # piso
    out.append(wbox((-ANCHO, ALTO, z0), (ANCHO, ALTO + 2, z1), 'techo'))           # techo
    out.append(wbox((-ANCHO - 2, 0, z0), (-ANCHO, ALTO, z1), 'pared'))             # paredes
    out.append(wbox((ANCHO, 0, z0), (ANCHO + 2, ALTO, z1), 'pared'))
    # compartimentos superiores
    for sx in (-1, 1):
        x0, x1 = (-ANCHO, -30) if sx < 0 else (30, ANCHO)
        out.append(box(I, (x0, 42, 0), (x1, ALTO, Z_CABINA - 4), 'bin', uv=(0, 0, 1, 1), flags=4))
        xe = -30 if sx < 0 else 30
        out.append(box(I, (xe - 1.5, 41, 0), (xe + 1.5, 42, Z_CABINA - 4), 'luzazul', flags=8, tint=(0.45, 0.55, 0.9)))
    # tira de luz del techo
    col = (1, 0.25, 0.2) if emergencia > 0.5 else (1, 1, 1)
    out.append(box(I, (-6, ALTO - 1, 0), (6, ALTO, Z_CABINA - 4), 'luz', flags=8, tint=tuple(c * (0.35 + 0.3 * emergencia) for c in col)))
    for z in FILAS:
        for k, x in ASIENTOS_X.items():
            out += asiento(x, z)
        for sx in (-1, 1):   # ventanas
            out.append(box(I, (sx * ANCHO - 1, 20, z - 6), (sx * ANCHO + 1, 34, z + 6), 'ventana', flags=8, tint=(0.9, 0.9, 1.0)))
    # pared del baño (atrás) con puerta corrediza
    out.append(wbox((-ANCHO, 0, Z_BANO - 2), (-10, ALTO, Z_BANO), 'pared'))
    out.append(wbox((10, 0, Z_BANO - 2), (ANCHO, ALTO, Z_BANO), 'pared'))
    out.append(wbox((-10, 38, Z_BANO - 2), (10, ALTO, Z_BANO), 'pared'))
    if not sin_puerta_bano:
        dx = puerta_bano * 19
        out.append(box(T(dx, 0, 0), (-10, 0, Z_BANO - 1.5), (10, 38, Z_BANO - 0.5), 'puertawc'))
    # baño por dentro
    out.append(wbox((-14, 0, Z_BANO - 28), (14, 2, Z_BANO - 2), 'blanco'))
    out.append(box(I, (-6, 0, Z_BANO - 26), (6, 10, Z_BANO - 18), 'blanco'))          # inodoro
    out.append(box(I, (8, 14, Z_BANO - 26), (14, 18, Z_BANO - 14), 'blanco'))         # lavamanos
    # pared de la cabina de pilotos con puerta
    out.append(wbox((-ANCHO, 0, Z_CABINA), (-10, ALTO, Z_CABINA + 2), 'pared'))
    out.append(wbox((10, 0, Z_CABINA), (ANCHO, ALTO, Z_CABINA + 2), 'pared'))
    out.append(wbox((-10, 38, Z_CABINA), (10, ALTO, Z_CABINA + 2), 'pared'))
    ang = -puerta_cabina * 1.7
    out.append(box(chain(T(-10, 0, Z_CABINA + 1), RY(ang)), (0, 0, -1), (20, 38, 1), 'puerta'))
    # cabina de pilotos
    zc = Z_CABINA + 2
    out.append(box(I, (-ANCHO, 0, zc + 34), (ANCHO, 22, zc + 42), 'panel', uv=(0, 0, 1, 1), flags=4 | 8, tint=(0.8, 0.8, 0.8)))
    out.append(box(I, (-ANCHO, 22, zc + 41), (ANCHO, 48, zc + 42), 'parabrisas', flags=8))
    for x in (-16, 16):
        out += asiento(x, zc + 20, tela='tela_cab')
    return out

def luces_cabina(t, emergencia=0.0, parpadeo=0.0):
    ls = []
    if emergencia < 1:
        k = 1 - emergencia
        for z in FILAS[::2]:
            ls.append(((0, ALTO - 4, z), (0.30 * k, 0.32 * k, 0.50 * k), 80))
        ls.append(((-48, 34, FILAS[3]), (0.35 * k, 0.40 * k, 0.65 * k), 34))       # luz de luna en la ventana de Copixts
        ls.append(((28, 38, FILAS[5]), (0.55 * k, 0.42 * k, 0.25 * k), 34))       # luz de lectura de alguien
    if emergencia > 0:
        f = 0.6 + 0.4 * math.sin(t * 9) if parpadeo else 1
        for z in FILAS[::2] + [Z_CABINA + 20]:
            ls.append(((0, ALTO - 4, z), (0.75 * emergencia * f, 0.06 * emergencia * f, 0.05 * emergencia * f), 80))
    return ls

ENV_NOCHE = (0.24, 0.26, 0.38, 6, 8, 16, 0.002, 0.3, -0.6, 0.4, 0.05, 0.06, 0.1)

# ---------------- avión por fuera ----------------
def avion_exterior(m, fuego=0.0):
    out = []
    out.append(box(m, (-60, -40, -60), (60, 40, 300), 'fuselaje', uv=(0, 0, 0.5, 0.5), flags=4))
    out.append(box(m, (-50, -32, 300), (50, 32, 340), 'fuselaje', uv=(0, 0, 0.5, 0.5), flags=4))     # morro
    out.append(box(m, (-36, -22, 340), (36, 22, 360), 'fuselaje', uv=(0, 0, 0.5, 0.5), flags=4))
    out.append(box(m, (-30, 0, 336), (30, 18, 352), 'negro', tint=(0.6, 0.7, 1)))                    # parabrisas
    out.append(box(m, (-44, -26, -120), (44, 26, -60), 'fuselaje', uv=(0, 0, 0.5, 0.5), flags=4))   # cola
    out.append(box(m, (-6, 26, -130), (6, 130, -70), 'fuselaje', uv=(0, 0, 0.5, 0.5), flags=4))     # timón
    out.append(box(m, (-110, -4, -125), (110, 4, -90), 'ala'))                                       # estabilizador
    out.append(box(m, (-300, -12, 60), (300, -2, 150), 'ala'))                                       # alas
    for sx in (-1, 1):
        out.append(box(m, (sx * 120 - 22, -50, 70), (sx * 120 + 22, -14, 170), 'metal'))             # motores
        out.append(box(m, (sx * 120 - 16, -44, 170), (sx * 120 + 16, -20, 172), 'negro'))
        out.append(box(m, (sx * 298, -12, 60), (sx * 300 + sx * 2, 6, 80), 'rojo' if sx < 0 else 'pasto', emit=1, flags=8))   # luces de navegación
    for z in range(-40, 290, 24):       # ventanillas iluminadas
        for sx in (-1, 1):
            out.append(box(m, (sx * 60 - (1 if sx > 0 else -1) * 0.5 - 0.6, 4, z), (sx * 60 + 0.6, 16, z + 10), 'luz', flags=8, tint=(1, 0.85, 0.55)))
    return out

def mar(y=-3000, ext=60000):
    return [box(I, (-ext, y - 2, -ext), (ext, y, ext), 'mar', uv=(0, 0, 0.05, 0.05), flags=4 | 8, tint=(0.75, 0.8, 1.0), faces=[2])]

def nubes(seed, cx, cy, cz, n=40, spread=4000, tam=(300, 900)):
    rng = random.Random(seed); out = []
    for _ in range(n):
        x = cx + rng.uniform(-spread, spread); z = cz + rng.uniform(-spread, spread); y = cy + rng.uniform(-200, 200)
        w = rng.uniform(*tam); d = rng.uniform(*tam)
        hh = rng.uniform(80, 200)
        out.append(box(I, (x - w / 2, y, z - d / 2), (x + w / 2, y + hh, z + d / 2), 'nube', flags=8, tint=(0.30, 0.32, 0.42), alpha=0.75))
        out.append(box(I, (x - w / 4, y + hh, z - d / 4), (x + w / 4, y + hh * 1.5, z + d / 4), 'nube', flags=8, tint=(0.34, 0.36, 0.46), alpha=0.75))
    return out

# ---------------- isla ----------------
def isla(cx, cy, cz, celda=40, n=36, seed=5):
    rng = random.Random(seed); out = []
    for i in range(n):
        for j in range(n):
            dx, dz = (i - n / 2) / (n / 2), (j - n / 2) / (n / 2)
            r = math.sqrt(dx * dx + dz * dz)
            h = (1 - r) * 5 + math.sin(i * 0.7) * 0.6 + math.cos(j * 0.5) * 0.6
            if h <= 0.2:
                continue
            hh = int(h)
            top = 'arena' if hh <= 1 else 'pasto'
            x0, z0 = cx + (i - n / 2) * celda, cz + (j - n / 2) * celda
            yb = cy + hh * celda * 0.5
            out.append(box(I, (x0, cy - 40, z0), (x0 + celda, yb, z0 + celda), 'tierra' if top == 'pasto' else 'arena',
                           uv=(0, 0, 0.4, 0.4), flags=4))
            out.append(box(I, (x0, yb, z0), (x0 + celda, yb + 2, z0 + celda), top, uv=(0, 0, 0.4, 0.4), flags=4))
            if top == 'pasto' and rng.random() < 0.08:    # palmeras
                th = rng.randint(5, 8) * 20
                out.append(box(I, (x0 + 14, yb, z0 + 14), (x0 + 26, yb + th, z0 + 26), 'tronco', uv=(0, 0, 0.5, 0.5), flags=4))
                for (ax, az) in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                    out.append(box(I, (x0 + 20 - 20 + ax * 30, yb + th - 6, z0 + 20 - 20 + az * 30), (x0 + 20 + 20 + ax * 30, yb + th + 6, z0 + 20 + 20 + az * 30), 'hojas', uv=(0, 0, 0.5, 0.5), flags=4))
                out.append(box(I, (x0, yb + th, z0), (x0 + 40, yb + th + 14, z0 + 40), 'hojas', uv=(0, 0, 0.5, 0.5), flags=4))
    return out

def particulas(lista, tex_name, tam, emit=1.0, alpha=1.0, flags=8):
    return [box(T(*p), (-s, -s, -s), (s, s, s), tex_name, emit=emit, alpha=alpha, flags=flags, tint=tint)
            for (p, s, tint) in [(q[0], q[1] * tam, q[2] if len(q) > 2 else (1, 1, 1)) for q in lista]]
