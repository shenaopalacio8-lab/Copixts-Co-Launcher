"""Intro del evento BIOHAZARD: el vuelo nocturno. Uso:
   python3 anim.py stills t1 t2 ...      -> PNG de prueba en /tmp/still_<t>.png
   python3 anim.py render ini fin salida.mp4"""
import sys, math, random, subprocess, os
import numpy as np, cv2
from eng import *
import skins as SK
import world as Wd
from post import Post

FPS = 30
OUT_W, OUT_H = 1920, 1080
SS = 1.25                                   # supersampling
RW, RH = int(OUT_W * SS), int(OUT_H * SS)

# ------------------------------------------------------------ personajes
Wd.crear_texturas()
_cop = SK.cargar(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skins', 'copixts.png'))
tex('cop', _cop); tex('cop_z', SK.zombificar(_cop, seed=1))

PAS = {   # nombre: (fila, asiento, parámetros de skin)
    'victima':  (1, 'C', dict(seed=101, camisa=(190, 35, 35), patron='sudadera', pelo=(70, 45, 25))),
    'abuelo':   (0, 'B', dict(seed=102, estilo='calvo', pelo=(150, 150, 150), barba=(170, 170, 170), camisa=(120, 85, 55), pantalon=(70, 60, 50))),
    'rubia':    (0, 'D', dict(seed=103, estilo='largo', pelo=(225, 195, 90), camisa=(70, 120, 200), pantalon=(60, 100, 180), ojos=(40, 120, 60))),
    'turista':  (1, 'A', dict(seed=104, estilo='gorra', camisa=(220, 90, 40), patron='hawai', pantalon=(200, 180, 130), extra=(40, 80, 190))),
    'ejecutivo': (2, 'B', dict(seed=105, camisa=(35, 38, 50), patron='traje', pantalon=(35, 38, 50), extra=(160, 20, 30))),
    'rosa':     (2, 'D', dict(seed=106, estilo='largo', pelo=(40, 25, 20), camisa=(225, 120, 170), patron='sudadera', pantalon=(40, 40, 60), skin=(190, 140, 105))),
    'soldado':  (3, 'B', dict(seed=107, pelo=(30, 25, 20), camisa=(80, 95, 55), patron='camuflaje', pantalon=(70, 80, 50), skin=(160, 110, 75))),
    'verde':    (4, 'A', dict(seed=108, estilo='largo', pelo=(25, 20, 18), camisa=(50, 120, 70), pantalon=(30, 30, 35), skin=(120, 80, 55))),
    'gorra':    (4, 'C', dict(seed=109, estilo='gorra', camisa=(110, 110, 115), patron='sudadera', extra=(30, 30, 30))),
    'castana':  (5, 'B', dict(seed=110, estilo='largo', pelo=(110, 65, 35), camisa=(235, 235, 235), pantalon=(50, 70, 120))),
    'barba':    (5, 'D', dict(seed=111, barba=(60, 35, 20), camisa=(170, 30, 30), patron='rayas', extra=(30, 20, 20), pelo=(60, 35, 20))),
    'abuela':   (6, 'A', dict(seed=112, estilo='largo', pelo=(200, 200, 205), camisa=(120, 70, 140), pantalon=(80, 60, 90))),
    'lentes':   (6, 'C', dict(seed=113, camisa=(70, 150, 90), pantalon=(60, 60, 70), pelo=(20, 20, 20), skin=(200, 150, 110))),
}
for k, (_, _, p) in PAS.items():
    a = SK.hacer(**p); tex(k, a); tex(k + '_z', SK.zombificar(a, seed=p['seed']))
_mec = SK.zombificar(SK.hacer(seed=120, camisa=(70, 80, 95), patron='mono', pantalon=(70, 80, 95), pelo=(40, 30, 20)), seed=120)
tex('z0', _mec)
for k, p in (('piloto', dict(seed=130, estilo='piloto', camisa=(240, 240, 240), patron='piloto', pantalon=(25, 25, 40))),
             ('copiloto', dict(seed=131, estilo='piloto', camisa=(240, 240, 240), patron='piloto', pantalon=(25, 25, 40), skin=(150, 100, 70)))):
    a = SK.hacer(**p); tex(k, a); tex(k + '_z', SK.zombificar(a, seed=p['seed']))

def seat_pos(fila, asiento):
    return Wd.ASIENTOS_X[asiento], Wd.FILAS[fila]

def lerp(a, b, k):
    return a + (b - a) * k

def cl(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease(k):
    k = cl(k); return k * k * (3 - 2 * k)

def ramp(t, t0, t1):
    return ease((t - t0) / (t1 - t0)) if t1 > t0 else float(t >= t0)

def jit(t, f=17.0, a=1.0, s=0):
    return a * (math.sin(t * f + s) * 0.6 + math.sin(t * f * 2.3 + s * 1.7) * 0.4)

# ------------------------------------------------------------ poses
def pose_sentado(t, dormido=1.0, lado=1, susto=0.0, brazos_arriba=0.0, aferrado=0.0, s=0):
    br = math.sin(t * 1.3 + s) * 0.03 * dormido
    hp = lerp(0.0, 0.5, dormido) + br
    hr = lerp(0.0, 0.38 * lado, dormido)
    hy = susto * 0.6 * math.sin(t * 3 + s)
    ra = lerp(-0.45, -2.75, brazos_arriba); la = ra
    ra = lerp(ra, -1.45, aferrado); la = lerp(la, -1.45, aferrado)
    if susto > 0 or aferrado > 0:
        hp += jit(t, 23, 0.06 * (susto + aferrado), s)
    p = {'rleg': (-1.57, 0, 0.06), 'lleg': (-1.57, 0, -0.06),
         'rarm': (ra + jit(t, 19, 0.08 * brazos_arriba, s), 0, 0.12 + 0.25 * brazos_arriba - 0.08 * aferrado),
         'larm': (la + jit(t, 21, 0.08 * brazos_arriba, s + 1), 0, -0.12 - 0.25 * brazos_arriba + 0.08 * aferrado),
         'head': (hp, hy, hr), 'body': (0.25 * aferrado + jit(t, 11, 0.03 * aferrado, s), 0, jit(t, 9, 0.04 * aferrado, s))}
    return p

def pose_caminar(t, vel=1.0, zombi=0.0, s=0):
    a = math.sin(t * 7 * vel + s) * 0.6 * min(1, vel)
    arm_r = lerp(-a * 0.8, -1.5 + jit(t, 5, 0.1, s), zombi)
    arm_l = lerp(a * 0.8, -1.5 + jit(t, 5, 0.1, s + 2), zombi)
    return {'rleg': (a, 0, 0), 'lleg': (-a, 0, 0), 'rarm': (arm_r, 0, 0.05), 'larm': (arm_l, 0, -0.05),
            'head': (0.15 * zombi, 0, 0.18 * zombi * math.sin(t * 2 + s)), 'body': (0.12 * zombi, 0, 0)}

def pose_pie(t, brazos_arriba=0.0, zombi=0.0, forcejeo=0.0, morder=0.0, s=0):
    r = lerp(-0.05, -2.7, brazos_arriba); l = r
    r = lerp(r, -1.5, zombi); l = lerp(l, -1.5, zombi)
    r = lerp(r, -1.2 + jit(t, 25, 0.35, s), forcejeo); l = lerp(l, -1.2 + jit(t, 27, 0.35, s + 3), forcejeo)
    return {'rleg': (jit(t, 13, 0.1 * forcejeo, s), 0, 0), 'lleg': (jit(t, 13, -0.1 * forcejeo, s), 0, 0),
            'rarm': (r, 0, 0.1 + 0.2 * brazos_arriba), 'larm': (l, 0, -0.1 - 0.2 * brazos_arriba),
            'head': (0.35 * morder + 0.1 * zombi, jit(t, 6, 0.3 * forcejeo, s), jit(t, 15, 0.15 * forcejeo, s)),
            'body': (0.35 * morder + jit(t, 21, 0.08 * forcejeo, s), 0, jit(t, 17, 0.1 * forcejeo, s))}

def sentado(nombre, t, mix=0.0, **kw):
    f, a = PAS[nombre][0], PAS[nombre][1]
    x, z = seat_pos(f, a)
    lado = 1 if x > 0 else -1
    base = chain(T(x, -2, z - 4))
    p = pose_sentado(t, lado=lado, s=hash(nombre) % 7, **kw)
    return personaje(base, nombre, p, zskin=nombre + '_z', mix=mix)

def cop_sentado(t, **kw):
    x, z = seat_pos(3, 'A')
    p = pose_sentado(t, lado=-1, s=3, **kw)
    p['head'] = (p['head'][0] * 0.2 + 0.12, p['head'][1] * 0.5, p['head'][2] * 0.8)   # que se le vea la cara
    return personaje(T(x, -2, z - 4), 'cop', p, zskin='cop_z', mix=0)

def de_pie(skin, x, z, yaw, pose, mix=0.0, zskin=None, y=0.0, extra=I):
    return personaje(chain(T(x, y, z), RY(yaw), extra), skin, pose, zskin=zskin if zskin else (skin + '_z' if mix > 0 else None), mix=mix)

def cabeza(x, z, y=0.0):
    return (x, y + 32, z)

def mira(pos, obj, fov=55, roll=0.0):
    dx, dy, dz = obj[0] - pos[0], obj[1] - pos[1], obj[2] - pos[2]
    yaw = math.atan2(dx, dz); pit = math.atan2(dy, math.hypot(dx, dz))
    return (pos[0], pos[1], pos[2], yaw, pit, roll, fov)

# ------------------------------------------------------------ cielo
def cielo(w, h, seed=3, luna=True):
    rng = np.random.default_rng(seed)
    y = np.linspace(0, 1, h)[:, None]
    top = np.array([4, 6, 18], np.float32); hor = np.array([22, 30, 62], np.float32)
    g = (top[None, None, :] * (1 - y[..., None]) + hor[None, None, :] * y[..., None])
    img = np.repeat(g, w, axis=1).astype(np.uint8)
    n = int(w * h / 900)
    xs = rng.integers(0, w, n); ys = (rng.random(n) ** 1.6 * h * 0.85).astype(int)
    for x, yy in zip(xs, ys):
        v = int(rng.integers(120, 255)); img[yy, x] = (v, v, min(255, v + 20))
        if rng.random() < 0.08 and x + 1 < w and yy + 1 < h:
            img[yy:yy + 2, x:x + 2] = (v, v, min(255, v + 20))
    if luna:
        cx, cy, r = int(w * 0.72), int(h * 0.2), int(h * 0.055)
        glow = np.zeros_like(img)
        cv2.circle(glow, (cx, cy), r * 5, (30, 35, 55), -1, cv2.LINE_AA)
        glow = cv2.GaussianBlur(glow, (0, 0), r * 2)
        img = cv2.add(img, glow)
        s = r * 2 // 8 * 8 or 8   # luna cuadrada estilo Minecraft
        cv2.rectangle(img, (cx - s // 2, cy - s // 2), (cx + s // 2, cy + s // 2), (225, 228, 235), -1)
        cv2.rectangle(img, (cx - s // 4, cy - s // 6), (cx - s // 8, cy), (190, 195, 205), -1)
        cv2.rectangle(img, (cx + s // 8, cy + s // 8), (cx + s // 4, cy + s // 4), (190, 195, 205), -1)
    return img

SKY = cielo(RW * 2, RH)
NEGRO = np.zeros((RH, RW, 3), np.uint8)

def sky_crop(yaw):
    off = int(((yaw / (2 * math.pi)) % 1.0) * RW)
    return np.ascontiguousarray(SKY[:, off:off + RW])

# ------------------------------------------------------------ escenas
# cada escena devuelve dict: cam, env, luces, cajas, bg, ov (lista de superposiciones 2D), fx (efectos)
ESCENAS = []

def escena(t0, t1):
    def deco(f):
        ESCENAS.append((t0, t1, f)); return f
    return deco

ENV_EXT = (0.35, 0.38, 0.55, 8, 12, 28, 0.00012, 0.4, -0.5, 0.3, 0.25, 0.28, 0.4)

def todos_dormidos(t, excepto=()):
    out = []
    for k in PAS:
        if k in excepto:
            continue
        out += sentado(k, t)
    return out

@escena(0, 9)
def e_vuelo(t):
    # avión de noche sobre el mar, la cámara lo sigue de costado
    m = chain(T(0, 0, 0), RZ(math.sin(t * 0.6) * 0.04), RX(math.sin(t * 0.4) * 0.02))
    cajas = Wd.avion_exterior(m)
    off = t * 900
    cajas += Wd.nubes(1, 0, -400, -off % 8000, n=36, spread=5000)
    cajas += Wd.nubes(2, 0, -900, (-off * 0.8) % 8000 - 4000, n=30, spread=6000)
    cajas += Wd.mar(-3000)
    k = ramp(t, 0, 9)
    cam = mira((lerp(-900, -560, k), lerp(160, 40, k), lerp(-300, 260, k)), (0, 0, lerp(60, 160, k)), fov=lerp(46, 40, k))
    luces = [((sx * 300, 0, 70), (1, 0.2, 0.2) if sx < 0 else (0.2, 1, 0.3), 120) for sx in (-1, 1)]
    luces.append(((0, 200, 150), (0.25, 0.25, 0.3), 600))
    ov = []
    if t < 4.6:
        ov.append(('titulo', 'COPIXTS CO. PRESENTA', ramp(t, 0.6, 1.6) * (1 - ramp(t, 3.6, 4.6)), 0.82, 54))
    if t > 5:
        ov.append(('titulo', 'VUELO 0427  -  02:13 AM', ramp(t, 5.2, 6.0) * (1 - ramp(t, 8.0, 8.8)), 0.82, 40))
    return dict(cam=cam, env=ENV_EXT, luces=luces, cajas=cajas, bg=sky_crop(cam[3]), ov=ov,
                fx=dict(fade=1 - ramp(t, 0, 1.2)))

@escena(9, 21)
def e_dormidos(t):
    lt = t - 9
    cajas = Wd.cabina() + todos_dormidos(t) + cop_sentado(t)
    k = ramp(lt, 0, 12)
    z = lerp(212, 70, k)
    cam = (math.sin(lt * 0.4) * 4, 40, z, math.pi + math.sin(lt * 0.3) * 0.12, -0.22, 0, 60)
    ov = zzz(t, [k_ for k_ in PAS] + ['cop'], cam)
    return dict(cam=cam, env=Wd.ENV_NOCHE, luces=Wd.luces_cabina(t), cajas=cajas, bg=NEGRO, ov=ov,
                fx=dict(fade=1 - ramp(lt, 0, 0.8)))

def zzz(t, nombres, cam):
    ov = []
    for i, n in enumerate(nombres):
        if n == 'cop':
            x, z = seat_pos(3, 'A')
        else:
            x, z = seat_pos(PAS[n][0], PAS[n][1])
        for j in range(2):
            ph = (t * 0.35 + i * 0.37 + j * 0.5) % 1.0
            p = (x + ph * 6 * (1 if x > 0 else -1), 30 + ph * 14, z - 4)
            ov.append(('z3d', p, 1 - abs(ph * 2 - 1), 10 + ph * 6))
    return ov

@escena(21, 28)
def e_copixts(t):
    lt = t - 21
    cajas = Wd.cabina() + todos_dormidos(t) + cop_sentado(t)
    x, z = seat_pos(3, 'A')
    k = ramp(lt, 0, 7)
    cam = mira((lerp(-30, -36, k), 27, z + lerp(22, 16, k)), (x, 28, z - 4), fov=lerp(58, 50, k))
    ov = [('nametag', (x, 37, z - 4), 'Copixts_By', 1.0)] + zzz(t, ['cop', 'soldado'], cam)
    return dict(cam=cam, env=Wd.ENV_NOCHE, luces=Wd.luces_cabina(t), cajas=cajas, bg=NEGRO, ov=ov, fx={})

def victima_estado(t):
    """Posición de la víctima del baño entre 28 y 46 s."""
    sx, sz = seat_pos(1, 'C')
    if t < 31:
        return ('sentado', ramp(t, 28.3, 29.5))
    if t < 33:
        k = ramp(t, 31, 33)
        return ('levanta', k, lerp(sx, 4, k), sz)
    zt = lerp(sz, Wd.Z_BANO + 9, ramp(t, 33.2, 39.5))
    return ('camina', 4 * (1 - ramp(t, 33, 35)), zt)

def victima_cajas(t):
    st = victima_estado(t)
    sx, sz = seat_pos(1, 'C')
    if st[0] == 'sentado':
        return sentado('victima', t, dormido=1 - st[1])
    if st[0] == 'levanta':
        k = st[1]
        base = chain(T(st[2], lerp(-2, 0, k), st[3] - 4 + k * 4), RY(lerp(0, math.pi, ease(cl((k - 0.4) / 0.6)))))
        p = {'rleg': (lerp(-1.57, 0, k), 0, 0), 'lleg': (lerp(-1.57, 0, k), 0, 0), 'rarm': (-0.3, 0, 0.1), 'larm': (-0.3, 0, -0.1), 'head': (0.1, 0, 0)}
        return personaje(base, 'victima', p)
    x, z = st[1], st[2]
    moving = t < 39.5
    p = pose_caminar(t, 0.8 if moving else 0) if moving else pose_pie(t)
    if t > 39.6:
        p['rarm'] = (-1.3 * ramp(t, 39.6, 40.6), 0, 0.1)
    return de_pie('victima', x, z, math.pi, p)

@escena(28, 40)
def e_levanta(t):
    cajas = Wd.cabina() + todos_dormidos(t, excepto=('victima',)) + cop_sentado(t) + victima_cajas(t)
    st = victima_estado(t)
    if t < 33:
        sx, sz = seat_pos(1, 'C')
        cam = (-6, 36, sz + 34, math.pi - 0.35, -0.2, 0, 50)
    else:
        z = st[2]
        cam = (10 + math.sin(t) * 2, 38, z + 42, math.pi - 0.12, -0.12, 0, 55)
    return dict(cam=cam, env=Wd.ENV_NOCHE, luces=Wd.luces_cabina(t), cajas=cajas, bg=NEGRO, ov=[], fx={})

def zombi_bano(t):
    """El zombi del baño: escondido, se lanza a los 42.3 s."""
    z_in = Wd.Z_BANO - 14
    z_out = Wd.Z_BANO + 3
    k = ramp(t, 42.3, 42.7)
    z = lerp(z_in, z_out, k)
    return z

@escena(40, 46)
def e_bano(t):
    puerta = ramp(t, 40.8, 42.0)
    cajas = Wd.cabina(puerta_bano=puerta) + todos_dormidos(t, excepto=('victima',)) + cop_sentado(t)
    vz = Wd.Z_BANO + 9 + ramp(t, 42.4, 42.9) * 5
    if t < 42.4:
        p = pose_pie(t); p['rarm'] = (-1.3, 0, 0.1)
    else:
        p = pose_pie(t, forcejeo=1.0, s=1)
    cajas += de_pie('victima', 0, vz, math.pi, p)
    zz = zombi_bano(t)
    zp = pose_caminar(t, 0.2, zombi=1) if t < 42.3 else pose_pie(t, zombi=1, morder=ramp(t, 42.5, 42.8), s=2)
    cajas += personaje(chain(T(0, 0, zz), RY(0)), 'z0', zp)
    # luz roja que parpadea dentro del baño
    luces = Wd.luces_cabina(t)
    if puerta > 0.2:
        luces.append(((0, 30, Wd.Z_BANO - 14), (0.9 * (0.5 + 0.5 * (math.sin(t * 31) > 0)), 0.05, 0.05), 40))
    sh = 0 if t < 42.4 else 6 * (1 - ramp(t, 42.4, 44))
    cam = (14 + jit(t, 40, sh), 30 + jit(t, 37, sh, 1), Wd.Z_BANO + 34 - ramp(t, 40, 42.2) * 6, math.pi + 0.28, -0.05, jit(t, 30, sh * 0.01), 52)
    fx = dict(flash=(1 - ramp(t, 42.35, 42.9)) if t > 42.35 else 0, flashcol=(255, 255, 255))
    return dict(cam=cam, env=Wd.ENV_NOCHE, luces=luces, cajas=cajas, bg=NEGRO, ov=[], fx=fx)

@escena(46, 56)
def e_forcejeo(t):
    lt = t - 46
    cajas = Wd.cabina(puerta_bano=1) + todos_dormidos(t, excepto=('victima',)) + cop_sentado(t)
    mix = ramp(t, 50, 54.5)
    caida = ramp(t, 49, 50.5) * (1 - ramp(t, 53.5, 55))
    vz = Wd.Z_BANO + 13 + jit(t, 6, 2)
    pv = pose_pie(t, forcejeo=1 - ramp(t, 53, 55), zombi=ramp(t, 54.5, 55.5), s=1)
    pv['body'] = (pv['body'][0] + caida * 0.9, pv['body'][1], pv['body'][2])
    cajas += de_pie('victima', jit(t, 5, 2), vz, math.pi + jit(t, 4, 0.3), pv, mix=mix, y=-caida * 6)
    pz = pose_pie(t, zombi=1, morder=0.8 + jit(t, 12, 0.2), s=2)
    pz['body'] = (pz['body'][0] + caida * 0.5, 0, 0)
    cajas += de_pie('z0', jit(t, 5, 2) - 1, vz - 9 + caida * 3, jit(t, 4, 0.3), pz, mix=0, zskin='z0', y=-caida * 3)
    luces = Wd.luces_cabina(t) + [((0, 30, Wd.Z_BANO - 14), (0.9 * (0.5 + 0.5 * (math.sin(t * 31) > 0)), 0.05, 0.05), 40)]
    sh = 3.5
    c0 = mira((10 + jit(t, 9, sh), 40 + jit(t, 11, sh, 2), Wd.Z_BANO + 46 - lt * 0.8), (0, 20, vz - 4), fov=58, roll=jit(t, 8, 0.03))
    cam = c0
    pulso = max(0, math.sin(lt * 4.5)) ** 6 * 0.45
    return dict(cam=cam, env=Wd.ENV_NOCHE, luces=luces, cajas=cajas, bg=NEGRO, ov=[],
                fx=dict(flash=pulso * (1 if t > 49 else 0.5), flashcol=(190, 0, 0)))

# ---------------- contagio (56-72)
ATAQUES = [  # zombi que ataca, víctima, inicio
    ('victima', 'rubia', 58.0), ('z0', 'abuelo', 58.6),
    ('rubia', 'turista', 62.4), ('abuelo', 'ejecutivo', 63.2),
    ('turista', 'rosa', 66.0),
]

def tiempo_conversion(nombre):
    for z, v, t0 in ATAQUES:
        if v == nombre:
            return t0
    return None

def lugar_ataque(victima):
    x, z = seat_pos(PAS[victima][0], PAS[victima][1])
    return (14 if x > 0 else -14), z + 4

@escena(56, 72)
def e_contagio(t):
    cajas = Wd.cabina(puerta_bano=1) + cop_sentado(t, dormido=1 - ramp(t, 56.6, 57.2), susto=ramp(t, 57, 58))
    ov = []
    # pasajeros
    for k in PAS:
        if k == 'victima':
            continue
        tc = tiempo_conversion(k)
        dz = ramp(t, 56.2 + (PAS[k][0] * 0.25) + (hash(k) % 5) * 0.1, 57.4 + PAS[k][0] * 0.25)   # se despiertan
        if dz > 0 and dz < 1 and t < 58.5:
            x, z = seat_pos(PAS[k][0], PAS[k][1]); ov.append(('excl', (x, 38, z - 4), 1 - abs(dz * 2 - 1)))
        if tc is None or t < tc:
            asus = ramp(t, 57.5, 58.5)
            arriba = 1.0 if (k in ('gorra', 'castana', 'abuela', 'rubia', 'abuelo') and t > 57.8) else 0.0
            if tc is not None and t > tc - 0.8:
                arriba = 1.0
            cajas += sentado(k, t, dormido=1 - dz, susto=asus, brazos_arriba=arriba)
        else:
            mix = ramp(t, tc + 0.5, tc + 2.5)
            x, z = seat_pos(PAS[k][0], PAS[k][1])
            if t < tc + 3:
                cajas += sentado(k, t, mix=mix, susto=1, brazos_arriba=1 - ramp(t, tc + 1.5, tc + 2.5))
            else:   # se levanta como zombi y sigue avanzando
                k2 = ramp(t, tc + 3, tc + 4)
                ax, az = lugar_ataque(k)
                xx = lerp(x, ax * 0.3, k2)
                zz = az + max(0, t - tc - 4) * 9
                cajas += de_pie(k, xx, min(zz, 190), 0, pose_caminar(t, 0.7, zombi=1, s=hash(k) % 5), mix=1)
    # zombis atacando
    for zname, vic, t0 in ATAQUES:
        ax, az = lugar_ataque(vic)
        if zname == 'victima':
            start = (0, Wd.Z_BANO + 13)
        elif zname == 'z0':
            start = (-3, Wd.Z_BANO + 4)
        else:
            tc = tiempo_conversion(zname)
            if tc is None or t < tc + 3:
                continue
            start = (lugar_ataque(zname)[0] * 0.3, lugar_ataque(zname)[1] + 9)
        if zname not in ('victima', 'z0') and t > t0 + 3:
            continue
        if zname in ('victima', 'z0'):
            prev = [a for a in ATAQUES if a[0] == zname and a[2] < t0]
            if prev:
                start = lugar_ataque(prev[-1][1])
            nxt = [a for a in ATAQUES if a[0] == zname and a[2] > t0]
            if nxt and t > nxt[0][2] - 1.6:
                continue
        if t < t0 - 1.6:
            if zname in ('victima', 'z0') and not [a for a in ATAQUES if a[0] == zname and a[2] < t0]:
                pass
            else:
                continue
        k = ramp(t, t0 - 1.6, t0)
        x = lerp(start[0], ax, k); z = lerp(start[1], az - 6, k)
        mord = ramp(t, t0, t0 + 0.3)
        yaw = math.atan2(ax - start[0], (az - start[1]) or 1) if k < 1 else (0.8 if ax > 0 else -0.8)
        p = pose_caminar(t, 0.8, zombi=1, s=hash(zname) % 4) if k < 1 else pose_pie(t, zombi=1, morder=mord, s=2)
        sk = zname if zname != 'victima' else 'victima'
        cajas += de_pie(sk, x, z, yaw, p, mix=1, zskin='z0' if zname == 'z0' else None)
    # el que corre hacia la cabina (la víctima) al final
    if t > 68:
        k = ramp(t, 68, 71.8)
        cajas += de_pie('victima', 0, lerp(30, 200, k), 0, pose_caminar(t, 1.6, zombi=1), mix=1)
    # el de la gorra se levanta y retrocede al pasillo
    luces = Wd.luces_cabina(t, emergencia=0.0)
    if t > 60:
        luces = Wd.luces_cabina(t, emergencia=0.35, parpadeo=1)
    cam = mira((8 + jit(t, 3, 2), 48, lerp(128, 150, ramp(t, 56, 68))), (0, 18, lerp(15, 60, ramp(t, 57, 68))), fov=62, roll=jit(t, 2.5, 0.01))
    if t > 68:
        cam = mira((10, 46, 214), (0, 26, 120), fov=60)
    return dict(cam=cam, env=Wd.ENV_NOCHE, luces=luces, cajas=cajas, bg=NEGRO, ov=ov, fx={})

# ---------------- cabina de pilotos (72-82)
@escena(72, 82)
def e_piloto(t):
    puerta = ramp(t, 73.0, 73.35)
    cajas = Wd.cabina(puerta_bano=1, puerta_cabina=puerta)
    zc = Wd.Z_CABINA + 2
    mixp = ramp(t, 76.5, 79.5)
    gira = ramp(t, 73.4, 74.0)
    pp = pose_sentado(t, dormido=0, susto=ramp(t, 73.3, 74), brazos_arriba=ramp(t, 74.8, 75.2) * (1 - ramp(t, 78, 79)), s=4)
    pp['head'] = (pp['head'][0], -1.2 * gira, 0)
    cajas += personaje(T(-16, -2, zc + 16), 'piloto', pp, zskin='piloto_z', mix=mixp)
    pc = pose_sentado(t, dormido=0, susto=ramp(t, 73.3, 74), aferrado=ramp(t, 79, 80), s=5)
    pc['head'] = (pc['head'][0], 1.0 * gira * (1 - ramp(t, 78, 79)), 0)
    cajas += personaje(T(16, -2, zc + 16), 'copiloto', pc)
    # zombi entra y muerde
    k = ramp(t, 73.3, 74.8)
    zx = lerp(0, -8, k); zz = lerp(Wd.Z_CABINA - 6, zc + 8, k)
    pz = pose_caminar(t, 1.5, zombi=1) if k < 1 else pose_pie(t, zombi=1, morder=0.7 + jit(t, 14, 0.25), s=3)
    cajas += de_pie('victima', zx, zz, -0.5 if k >= 1 else 0, pz, mix=1)
    emer = ramp(t, 77, 77.5)
    luces = [((0, 40, zc + 20), (0.32, 0.34, 0.5), 70), ((0, 18, zc + 34), (0.2, 0.25, 0.4), 40)]
    if emer:
        f = 0.5 + 0.5 * (math.sin(t * 8) > 0)
        luces.append(((0, 44, zc + 20), (1.1 * emer * f, 0.05, 0.04), 90))
    roll = ramp(t, 79.5, 82) * 0.35
    sh = 2 + 4 * ramp(t, 79, 82)
    cam = mira((30 + jit(t, 8, sh * 0.5), 40 + jit(t, 10, sh * 0.5), zc + 36), (-8, 22, zc + 2), fov=72, roll=roll + jit(t, 7, 0.01 * sh))
    fx = dict(flash=(1 - ramp(t, 75.0, 75.5)) * 0.6 if t > 75 else 0, flashcol=(200, 0, 0))
    return dict(cam=cam, env=Wd.ENV_NOCHE, luces=luces, cajas=cajas, bg=NEGRO, ov=[], fx=fx)

# ---------------- caída (82-98)
def mascarillas(t, caida):
    out = []
    if t < 83:
        return out
    k = ramp(t, 83, 83.6)
    for z in Wd.FILAS:
        for x in (-36, 36):
            L = 14 * k
            sw = math.sin(t * 3 + x * 0.1 + z * 0.05) * 0.4 + caida * 0.6
            m = chain(T(x, Wd.ALTO - 16, z + 4), RX(sw), RZ(math.sin(t * 2.3 + z) * 0.3))
            out.append(box(m, (-0.3, -L, -0.3), (0.3, 0, 0.3), 'blanco', flags=8, tint=(0.8, 0.8, 0.8)))
            out.append(box(m, (-2.5, -L - 4, -2.5), (2.5, -L, 2.5), 'mascarilla', emit=0.3))
    return out

def escombros(t, n=70, seed=9):
    rng = random.Random(seed); lst = []
    for i in range(n):
        x = rng.uniform(-50, 50); z = rng.uniform(0, 210); y = rng.uniform(5, 55)
        sp = rng.uniform(0.3, 1.2)
        yy = (y + t * 12 * sp) % 55
        lst.append(((x + math.sin(t * sp + i) * 6, yy, z + math.cos(t * sp * 0.7 + i) * 6), rng.uniform(0.4, 1.0), (0.8, 0.8, 0.75)))
    return Wd.particulas(lst, 'blanco', 1.0, emit=0.2, flags=0)

def cabina_caida(t, conversiones_hasta=99):
    cajas = Wd.cabina(puerta_bano=1, puerta_cabina=1, emergencia=1)
    caida = ramp(t, 82, 86)
    cajas += mascarillas(t, caida)
    cajas += cop_sentado(t, dormido=0, aferrado=1)
    hum = {'soldado': dict(brazos_arriba=0, aferrado=0.3), 'verde': dict(aferrado=1), 'gorra': dict(brazos_arriba=1),
           'castana': dict(brazos_arriba=1), 'barba': dict(aferrado=1), 'abuela': dict(brazos_arriba=1, susto=1), 'lentes': dict(aferrado=1)}
    for k, kw in hum.items():
        kw = dict(kw); kw.setdefault('susto', 1)
        if k == 'soldado':   # forcejea con un zombi del pasillo
            p = pose_sentado(t, dormido=0, susto=1, s=2)
            p['rarm'] = (-1.4 + jit(t, 22, 0.35), 0.4, 0.4); p['larm'] = (-1.4 + jit(t, 24, 0.35, 1), 0.4, 0.2)
            p['body'] = (0.1, 0.5, jit(t, 15, 0.12))
            x, z = seat_pos(3, 'B')
            cajas += personaje(T(x, -2, z - 4), 'soldado', p)
        else:
            cajas += sentado(k, t, dormido=0, **kw)
    # zombis por el pasillo tambaleándose (se van al frente por la inclinación)
    zs = [('rubia', 8, 60), ('abuelo', -6, 40), ('turista', 4, 100), ('ejecutivo', -8, 128), ('rosa', 6, 160), ('z0', -4, 20)]
    for i, (k, x, z0) in enumerate(zs):
        zz = z0 + ramp(t, 82, 98) * 30 + jit(t, 2, 4, i)
        sk = 'z0' if k == 'z0' else k
        cajas += de_pie(sk, x + jit(t, 3, 3, i), min(zz, 205), math.pi + jit(t, 1.5, 0.6, i),
                        pose_pie(t, zombi=1, s=i), mix=1, zskin='z0' if k == 'z0' else None,
                        extra=RX(0.25 + jit(t, 4, 0.1, i)))
    # el que ataca al soldado
    x, z = seat_pos(3, 'B')
    cajas += de_pie('ejecutivo', -12, z - 2, -1.2, pose_pie(t, zombi=1, morder=0.6 + jit(t, 10, 0.2), s=5), mix=1)
    cajas += escombros(t)
    return cajas

@escena(82, 98)
def e_caida(t):
    cajas = cabina_caida(t)
    luces = Wd.luces_cabina(t, emergencia=1, parpadeo=1)
    if t > 96.4:
        luces = luces if (int(t * 12) % 3) else []
    lt = t - 82
    sh = 3 + 3 * ramp(t, 82, 98)
    roll = 0.22 * math.sin(lt * 0.8) + jit(t, 6, 0.02 * sh)
    ov = []
    if t < 88:
        cam = mira((jit(t, 9, sh * 0.5), 48 + jit(t, 11, sh * 0.4), 190), (0, 20, 90), fov=64, roll=roll)
    elif t < 94:
        x, z = seat_pos(3, 'A')
        cam = mira((-32 + jit(t, 9, sh * 0.4), 27 + jit(t, 11, sh * 0.3), z + 18), (x, 27, z - 4), fov=62, roll=roll * 1.2)
        ov.append(('nametag', (x, 37, z - 3), 'Copixts_By', 1.0))
    else:
        cam = (jit(t, 9, sh * 0.6), 40 + jit(t, 11, sh * 0.5), -4, jit(t, 3, 0.05), -0.25, roll * 1.4 + (t - 94) * 0.1, 62)
    fx = dict(flash=max(0, math.sin(t * 8)) ** 8 * 0.25, flashcol=(160, 0, 0), fade=ramp(t, 97.3, 98))
    return dict(cam=cam, env=Wd.ENV_NOCHE, luces=luces, cajas=cajas, bg=NEGRO, ov=ov, fx=fx)

# ---------------- exterior: el avión cae a la isla (98-108)
ISLA_Y = -3000
ISLA = None

def isla():
    global ISLA
    if ISLA is None:
        ISLA = Wd.isla(0, ISLA_Y, 0, celda=60, n=40)
    return ISLA

def fuego(t, centro, n, seed, escala=1.0, subir=30):
    rng = random.Random(seed); lst = []; hum = []
    for i in range(n):
        ph = (t * rng.uniform(0.8, 1.6) + rng.random()) % 1
        x = centro[0] + rng.uniform(-1, 1) * 20 * escala; z = centro[2] + rng.uniform(-1, 1) * 20 * escala
        y = centro[1] + ph * subir * escala
        lst.append(((x, y, z), (1 - ph) * 6 * escala, (1, 0.6 + 0.4 * (1 - ph), 0.4)))
        hum.append(((x * 1.0, y + subir * escala * 1.5 + ph * 160 * escala, z + ph * 40 * escala), (3 + ph * 18) * escala, (0.35, 0.35, 0.38)))
    return Wd.particulas(lst, 'fuego', 1.0, emit=1.0) + Wd.particulas(hum, 'humo', 1.0, emit=0.0, alpha=0.55, flags=8)

@escena(98, 108)
def e_cae(t):
    lt = t - 98
    k = ramp(t, 98, 106.2)
    # trayectoria: de arriba hacia la playa de la isla
    px, py, pz = lerp(-3000, -900, k), lerp(ISLA_Y + 2600, ISLA_Y + 120, k ** 1.4), lerp(-5000, -600, k)
    m = chain(T(px, py, pz), RY(0.55), RX(lerp(0.35, 0.55, k)), RZ(math.sin(lt * 1.7) * 0.5 + lt * 0.15))
    cajas = Wd.avion_exterior(m) + Wd.mar(ISLA_Y) + isla()
    eng = apply(m, (120, -32, 120))
    rng = random.Random(4); trail = []
    for i in range(40):
        a = i / 40.0
        q = apply(m, (120 + rng.uniform(-30, 30), -30 + rng.uniform(-20, 20), 120 - a * 900 - rng.uniform(0, 80)))
        trail.append((q, 10 + a * 50, (0.3, 0.3, 0.32)))
    cajas += Wd.particulas(trail, 'humo', 1.0, emit=0, alpha=0.6)
    cajas += fuego(t, eng, 30, 3, escala=1.6, subir=20)
    luces = [(eng, (1.6, 0.7, 0.2), 900)]
    if t < 103.5:
        cam = mira((px - 520, py + 260, pz - 560), (px, py - 60, pz + 120), fov=48, roll=0.05 * math.sin(lt))
    else:
        cam = mira((-150, ISLA_Y + 240, -1700), (px, py, pz), fov=50, roll=jit(t, 6, 0.01))
    fx = dict(flash=ramp(t, 106.2, 106.5) * (1 - ramp(t, 107.2, 108)) + ramp(t, 106.5, 106.6), flashcol=(255, 240, 210))
    return dict(cam=cam, env=ENV_EXT, luces=luces, cajas=cajas, bg=sky_crop(cam[3]), ov=[], fx=fx)

# ---------------- después del choque (108-114)
@escena(108, 114.5)
def e_isla(t):
    lt = t - 108
    restos = chain(T(-900, ISLA_Y + 110, -600), RY(0.55), RX(0.12), RZ(0.4))
    cajas = Wd.avion_exterior(restos) + Wd.mar(ISLA_Y) + isla()
    for i, q in enumerate([(-900, ISLA_Y + 160, -600), (-760, ISLA_Y + 130, -440), (-1060, ISLA_Y + 150, -760)]):
        cajas += fuego(t, q, 26, 10 + i, escala=2.2, subir=40)
    # Copixts se levanta en la arena
    cx, cz = -700, -1200
    gy = ISLA_Y + 122
    up = ramp(t, 109.2, 111.2)
    p = pose_pie(t)
    p['body'] = (lerp(1.45, 0, up), 0, 0); p['rleg'] = (lerp(-1.5, 0, up), 0, 0); p['lleg'] = (lerp(-1.5, 0, up), 0, 0)
    p['head'] = (lerp(-0.6, 0.05, up), lerp(0, 0.2, up), 0)
    cajas += personaje(chain(T(cx, gy + lerp(-8, 0, up), cz), RY(0.4), S(3)), 'cop', p)
    # zombis saliendo del fuego
    for i, (k, dx) in enumerate([('victima', 0), ('rubia', 80), ('z0', -70)]):
        zk = ramp(t, 110.5 + i * 0.5, 114.5)
        cajas += de_pie(k if k != 'z0' else 'z0', -900 + dx, -640 + zk * 220, 0.4, pose_caminar(t, 0.6, zombi=1, s=i), mix=1,
                        zskin='z0' if k == 'z0' else None, y=ISLA_Y + 122, extra=S(3))
    luces = [((-900, ISLA_Y + 220, -600), (1.8, 0.8, 0.3), 900), ((-760, ISLA_Y + 200, -1320), (0.45, 0.48, 0.7), 400)]
    cam = mira((cx - 140 + lt * 8, gy + 80 - lt * 2, cz - 240 + lt * 6), (-860, ISLA_Y + 150, -620), fov=50)
    ov = [('nametag', (cx, gy + 112 * lerp(0.3, 1, up), cz), 'Copixts_By', ramp(t, 110.5, 111.5))]
    fx = dict(fade=max(1 - ramp(t, 108, 109.4), ramp(t, 114, 114.5)), fadecol=(255, 240, 220) if t < 110 else (0, 0, 0))
    return dict(cam=cam, env=(0.22, 0.24, 0.36, 8, 10, 24, 0.0002, 0.4, -0.5, 0.3, 0.2, 0.22, 0.34), luces=luces, cajas=cajas,
                bg=sky_crop(cam[3]), ov=ov, fx=fx)

@escena(114.5, 121)
def e_titulo(t):
    return dict(cam=None, env=None, luces=[], cajas=[], bg=NEGRO, ov=[('final', t - 114.5)], fx={})

# ------------------------------------------------------------ fotograma
POST = None
REN = None

def frame(t):
    global POST, REN
    if POST is None:
        POST = Post(OUT_W, OUT_H, SS); REN = Escena(RW, RH)
    for t0, t1, f in ESCENAS:
        if t0 <= t < t1:
            d = f(t); break
    else:
        d = e_titulo(t)
    if d['cam'] is None:
        img = d['bg']
    else:
        img = REN.render(d['bg'], d['cam'], d['env'], d['luces'], d['cajas'])
    return POST.aplicar(img, d, t)

def main():
    if sys.argv[1] == 'stills':
        for s in sys.argv[2:]:
            t = float(s)
            im = frame(t)
            cv2.imwrite('/tmp/still_%s.png' % s, im[..., ::-1])
            print('ok', s)
    elif sys.argv[1] == 'render':
        t0, t1, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        tmp = out[:-4] + '.part.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (OUT_W, OUT_H),
                              '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', tmp],
                             stdin=subprocess.PIPE)
        n0, n1 = int(round(t0 * FPS)), int(round(t1 * FPS))
        for n in range(n0, n1):
            p.stdin.write(frame(n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0:
            os.replace(tmp, out)
            print('listo', out)

if __name__ == '__main__':
    main()
