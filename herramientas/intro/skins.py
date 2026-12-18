"""Skins de los pasajeros (originales, hechas por código) y versión zombi de cualquier skin."""
import numpy as np, random
from PIL import Image

def _n(rng, c, k=10):
    return tuple(int(max(0, min(255, x + rng.randint(-k, k)))) for x in c)

def nueva():
    return np.zeros((64, 64, 4), np.uint8)

def fill(a, u, v, w, h, c, rng, k=8):
    for y in range(v, v + h):
        for x in range(u, u + w):
            a[y, x, :3] = _n(rng, c, k); a[y, x, 3] = 255

def caja(a, u, v, w, h, d, c, rng, k=8):
    """Rellena todas las caras de una parte (formato de skin de Minecraft)."""
    fill(a, u + d, v, w, d, c, rng, k); fill(a, u + d + w, v, w, d, c, rng, k)
    fill(a, u, v + d, 2 * d + 2 * w, h, c, rng, k)

def frente(u, v, w, d):
    return (u + d, v + d)

def hacer(skin=(222, 172, 130), pelo=(60, 40, 25), estilo='corto', ojos=(40, 70, 160), camisa=(180, 40, 40),
          patron='liso', pantalon=(40, 50, 90), zapatos=(30, 30, 30), barba=None, extra=None, seed=1):
    rng = random.Random(seed)
    a = nueva()
    # cabeza
    caja(a, 0, 0, 8, 8, 8, skin, rng, 6)
    # pelo: arriba, atrás, lados (parte de arriba) y flequillo
    fill(a, 8, 0, 8, 8, pelo, rng)                     # arriba
    fill(a, 24, 8, 8, 8 if estilo in ('largo', 'cola') else 5, pelo, rng)   # atrás
    for u in (0, 16):                                   # lados
        fill(a, u, 8, 8, 3 if estilo != 'largo' else 7, pelo, rng)
        if estilo == 'largo':
            fill(a, u + (4 if u == 0 else 0), 8, 4, 8, pelo, rng)
    if estilo == 'calvo':
        fill(a, 8, 0, 8, 8, skin, rng, 6); fill(a, 24, 8, 8, 3, pelo, rng)
    fu, fv = 8, 8                                       # cara (8x8)
    if estilo != 'calvo':
        fill(a, fu, fv, 8, 2, pelo, rng)
        if estilo == 'largo':
            a[fv + 2, fu, :3] = pelo; a[fv + 2, fu + 7, :3] = pelo
    # ojos
    for x in (fu + 1, fu + 5):
        a[fv + 4, x, :3] = (250, 250, 250); a[fv + 4, x + 1, :3] = ojos
    a[fv + 3, fu + 1:fu + 3, :3] = _n(rng, pelo, 4); a[fv + 3, fu + 5:fu + 7, :3] = _n(rng, pelo, 4)
    a[fv + 6, fu + 3:fu + 5, :3] = (int(skin[0] * .75), int(skin[1] * .55), int(skin[2] * .5))   # boca
    if barba:
        fill(a, fu + 1, fv + 6, 6, 2, barba, rng); fill(a, 0, 14, 8, 2, barba, rng); fill(a, 16, 14, 8, 2, barba, rng)
        a[fv + 6, fu + 3:fu + 5, :3] = (90, 40, 40)
    # cuerpo y brazos
    caja(a, 16, 16, 8, 12, 4, camisa, rng)
    caja(a, 40, 16, 4, 12, 4, camisa, rng); caja(a, 32, 48, 4, 12, 4, camisa, rng)
    for (u, v) in ((40, 16), (32, 48)):                # manos
        for x in range(u, u + 16):
            for y in range(v + 4 + 9, v + 4 + 12):
                a[y, x, :3] = _n(rng, skin, 6)
        fill(a, u + 8, v, 4, 4, skin, rng, 6)
    # patrones de la ropa
    bu, bv = 20, 20   # frente del torso 8x12
    if patron == 'traje':
        fill(a, bu + 3, bv, 2, 12, (235, 235, 235), rng, 4); fill(a, bu + 3, bv + 1, 2, 8, extra or (150, 20, 30), rng, 6)
    elif patron == 'rayas':
        for y in range(bv, bv + 12, 2):
            fill(a, 16, y + 0, 24, 1, extra or (240, 240, 240), rng, 6)
    elif patron == 'hawai':
        for _ in range(70):
            x, y = rng.randint(16, 39), rng.randint(20, 31)
            a[y, x, :3] = _n(rng, rng.choice([(250, 220, 60), (240, 240, 240), (60, 170, 90)]), 10)
    elif patron == 'sudadera':
        fill(a, bu + 1, bv + 7, 6, 3, tuple(int(c * .8) for c in camisa), rng)
        a[bv + 1:bv + 6, bu + 3, :3] = (230, 230, 230); a[bv + 1:bv + 6, bu + 4, :3] = (230, 230, 230)
    elif patron == 'piloto':
        fill(a, bu + 3, bv, 2, 10, (25, 25, 40), rng, 4)
        for x in (16, 28): fill(a, x, 20, 4, 1, (220, 180, 60), rng, 4)
        a[bv + 2, bu + 6, :3] = (230, 190, 60)
    elif patron == 'camuflaje':
        for _ in range(110):
            x, y = rng.randint(16, 55), rng.randint(16, 31)
            if a[y, x, 3]: a[y, x, :3] = _n(rng, rng.choice([(70, 90, 50), (110, 100, 60), (50, 60, 40)]), 8)
    elif patron == 'mono':   # mecánico / técnico
        fill(a, 16, 26, 24, 2, (40, 40, 40), rng); a[bv + 2, bu + 1:bu + 3, :3] = (230, 230, 230)
    # piernas
    caja(a, 0, 16, 4, 12, 4, pantalon, rng); caja(a, 16, 48, 4, 12, 4, pantalon, rng)
    for (u, v) in ((0, 16), (16, 48)):
        fill(a, u, v + 4 + 10, 16, 2, zapatos, rng); fill(a, u + 8, v, 4, 4, zapatos, rng)
    if estilo == 'gorra' or estilo == 'piloto':   # capa del sombrero
        col = extra if estilo == 'gorra' and extra else ((20, 20, 35) if estilo == 'piloto' else (200, 30, 30))
        caja(a, 32, 0, 8, 3, 8, col, rng)
        fill(a, 40, 0, 8, 8, col, rng)
        if estilo == 'piloto':
            a[8 + 1, 40 + 3:40 + 5, :3] = (230, 190, 60)
    return a

def zombificar(src, seed=7, mordidas=True):
    """Versión zombi: piel verde, ojos negros/rojos, sangre y ropa rota. Sirve para cualquier skin."""
    rng = random.Random(seed)
    a = src.copy().astype(np.int32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    piel = (r > 120) & (g > 80) & (b > 50) & (r > g) & (g > b) & (r - b > 35) & (a[..., 3] > 0)
    lum = (r * 0.4 + g * 0.45 + b * 0.15)
    a[..., 0] = np.where(piel, lum * 0.42, r)
    a[..., 1] = np.where(piel, lum * 0.78, g)
    a[..., 2] = np.where(piel, lum * 0.40, b)
    # ropa más sucia y oscura
    ropa = ~piel & (a[..., 3] > 0)
    for c in range(3):
        a[..., c] = np.where(ropa, a[..., c] * 0.72, a[..., c])
    # ojos: cara frontal (8..16, 8..16): fila de ojos
    a[12, 9, :3] = (15, 10, 10); a[12, 10, :3] = (170, 10, 10); a[12, 13, :3] = (15, 10, 10); a[12, 14, :3] = (170, 10, 10)
    a[11, 9:11, :3] = (25, 40, 25); a[11, 13:15, :3] = (25, 40, 25)
    a[14, 11:13, :3] = (60, 5, 5); a[15, 10:14, :3] = (110, 15, 15)    # boca con sangre
    if mordidas:
        for _ in range(55):
            x, y = rng.randint(16, 55), rng.randint(16, 31)
            if a[y, x, 3] > 0:
                a[y, x, :3] = (rng.randint(90, 140), rng.randint(5, 20), rng.randint(5, 20))
        for _ in range(25):   # huecos/rasgaduras
            x, y = rng.randint(16, 39), rng.randint(20, 31)
            a[y, x, :3] = (40, 70, 40)
    return np.clip(a, 0, 255).astype(np.uint8)

def cargar(path):
    im = Image.open(path).convert('RGBA')
    a = np.array(im)
    # las capas transparentes de la base (si las hay) se rellenan para que no queden huecos
    return a
