"""Motor de la intro: cajas, matrices, personajes estilo Minecraft, texturas procedurales."""
import ctypes, math, random, os
import numpy as np
from PIL import Image

LIB = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'librender.so'))

class Box(ctypes.Structure):
    _fields_ = [('m', ctypes.c_float * 12), ('lo', ctypes.c_float * 3), ('hi', ctypes.c_float * 3),
                ('tex', ctypes.c_int), ('texb', ctypes.c_int), ('mix', ctypes.c_float),
                ('uv', (ctypes.c_float * 4) * 6), ('tint', ctypes.c_float * 3), ('emit', ctypes.c_float),
                ('alpha', ctypes.c_float), ('flags', ctypes.c_int)]

LIB.begin.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int]
LIB.draw.argtypes = [ctypes.c_void_p, ctypes.c_int]
LIB.finish.argtypes = [ctypes.c_void_p]
LIB.set_texture.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p]

# ---------------- matrices afines 3x4 (listas de 12) ----------------
I = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0]

def mul(a, b):
    r = [0.0] * 12
    for i in range(3):
        for j in range(3):
            r[i * 4 + j] = a[i * 4] * b[j] + a[i * 4 + 1] * b[4 + j] + a[i * 4 + 2] * b[8 + j]
        r[i * 4 + 3] = a[i * 4] * b[3] + a[i * 4 + 1] * b[7] + a[i * 4 + 2] * b[11] + a[i * 4 + 3]
    return r

def T(x, y, z):
    return [1, 0, 0, x, 0, 1, 0, y, 0, 0, 1, z]

def RX(a):
    c, s = math.cos(a), math.sin(a)
    return [1, 0, 0, 0, 0, c, -s, 0, 0, s, c, 0]

def RY(a):
    c, s = math.cos(a), math.sin(a)
    return [c, 0, s, 0, 0, 1, 0, 0, -s, 0, c, 0]

def RZ(a):
    c, s = math.cos(a), math.sin(a)
    return [c, -s, 0, 0, s, c, 0, 0, 0, 0, 1, 0]

def S(x, y=None, z=None):
    y = x if y is None else y
    z = x if z is None else z
    return [x, 0, 0, 0, 0, y, 0, 0, 0, 0, z, 0]

def chain(*ms):
    r = I
    for m in ms:
        r = mul(r, m)
    return r

def apply(m, p):
    return (m[0] * p[0] + m[1] * p[1] + m[2] * p[2] + m[3],
            m[4] * p[0] + m[5] * p[1] + m[6] * p[2] + m[7],
            m[8] * p[0] + m[9] * p[1] + m[10] * p[2] + m[11])

# ---------------- texturas ----------------
TEX = {}
_next = [0]

def tex(name, arr):
    """arr: numpy HxWx4 uint8. Devuelve id."""
    arr = np.ascontiguousarray(arr, dtype=np.uint8)
    if name in TEX:
        i = TEX[name][0]
    else:
        i = _next[0]; _next[0] += 1
    TEX[name] = (i, arr.shape[1], arr.shape[0])
    LIB.set_texture(i, arr.shape[1], arr.shape[0], arr.ctypes.data)
    return i

def tid(name):
    return TEX[name][0]

def tsize(name):
    return TEX[name][1], TEX[name][2]

# ---------------- cajas ----------------
NOFACE = (-1, 0, 0, 0)

def box(m, lo, hi, texname, uv=None, tint=(1, 1, 1), emit=0.0, alpha=1.0, flags=0, texb=None, mix=0.0, faces=None):
    b = Box()
    b.m[:] = [float(v) for v in m]
    b.lo[:] = [float(v) for v in lo]
    b.hi[:] = [float(v) for v in hi]
    b.tex = tid(texname)
    b.texb = tid(texb) if texb else -1
    b.mix = mix
    if uv is None:   # textura entera en cada cara
        w, h = tsize(texname)
        uv = [(0, 0, w, h)] * 6
    elif len(uv) == 4 and not isinstance(uv[0], (tuple, list)):
        uv = [uv] * 6
    for f in range(6):
        u = uv[f]
        if faces is not None and f not in faces:
            u = NOFACE
        b.uv[f][:] = [float(v) for v in u]
    b.tint[:] = [float(v) for v in tint]
    b.emit = emit; b.alpha = alpha; b.flags = flags
    return b

def wbox(lo, hi, texname, scale=1.0, **kw):
    """Caja en el mundo con textura repetida (1 texel por unidad * scale)."""
    kw['flags'] = kw.get('flags', 0) | 4
    return box(I, lo, hi, texname, uv=(0, 0, scale, scale), **kw)

# ---------------- personaje estilo Minecraft ----------------
def uv_box(u, v, w, h, d):
    return [(u + d + w, v + d, u + 2 * d + w, v + d + h),   # +x  (lado izquierdo del personaje)
            (u, v + d, u + d, v + d + h),                   # -x  (lado derecho)
            (u + d, v, u + d + w, v + d),                   # arriba
            (u + d + w, v, u + d + 2 * w, v + d),           # abajo
            (u + d, v + d, u + d + w, v + d + h),           # frente
            (u + 2 * d + w, v + d, u + 2 * d + 2 * w, v + d + h)]  # espalda

PARTES = {  # base (u,v), capa (u,v), w,h,d
    'head': ((0, 0), (32, 0), 8, 8, 8),
    'body': ((16, 16), (16, 32), 8, 12, 4),
    'rarm': ((40, 16), (40, 32), 4, 12, 4),
    'larm': ((32, 48), (48, 48), 4, 12, 4),
    'rleg': ((0, 16), (0, 32), 4, 12, 4),
    'lleg': ((16, 48), (0, 48), 4, 12, 4),
}

def personaje(base, skin, pose=None, zskin=None, mix=0.0, tint=(1, 1, 1), emit=0.0, capa=True):
    """base: matriz del personaje (origen a sus pies, mirando a +z). pose: ángulos en radianes."""
    p = {'head': (0, 0, 0), 'body': (0, 0, 0), 'rarm': (0, 0, 0), 'larm': (0, 0, 0), 'rleg': (0, 0, 0), 'lleg': (0, 0, 0)}
    if pose:
        p.update(pose)
    out = []
    bodyM = chain(base, T(0, 12, 0), RX(p['body'][0]), RY(p['body'][1]), RZ(p['body'][2]), T(0, -12, 0))
    defs = {
        'head': (chain(bodyM, T(0, 24, 0)), (-4, 0, -4), (4, 8, 4), 0.5),
        'body': (bodyM, (-4, 12, -2), (4, 24, 2), 0.25),
        'rarm': (chain(bodyM, T(-5, 22, 0)), (-3, -10, -2), (1, 2, 2), 0.25),
        'larm': (chain(bodyM, T(5, 22, 0)), (-1, -10, -2), (3, 2, 2), 0.25),
        'rleg': (chain(base, T(-2, 12, 0)), (-2, -12, -2), (2, 0, 2), 0.25),
        'lleg': (chain(base, T(2, 12, 0)), (-2, -12, -2), (2, 0, 2), 0.25),
    }
    for k, (m0, lo, hi, g) in defs.items():
        a = p[k]
        m = chain(m0, RY(a[1]), RX(a[0]), RZ(a[2]))
        (bu, bv), (cu, cv), w, h, d = PARTES[k]
        out.append(box(m, lo, hi, skin, uv=uv_box(bu, bv, w, h, d), texb=zskin, mix=mix, tint=tint, emit=emit))
        if capa:
            lo2 = tuple(x - g for x in lo); hi2 = tuple(x + g for x in hi)
            out.append(box(m, lo2, hi2, skin, uv=uv_box(cu, cv, w, h, d), texb=zskin, mix=mix, tint=tint, emit=emit, flags=1))
    return out

def cabeza_pos(base, pose=None):
    p = (pose or {}).get('body', (0, 0, 0))
    bodyM = chain(base, T(0, 12, 0), RX(p[0]), RY(p[1]), RZ(p[2]), T(0, -12, 0))
    return apply(bodyM, (0, 34, 0))

# ---------------- render de un fotograma ----------------
class Escena:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.out = np.zeros((h, w, 3), np.uint8)

    def render(self, bg, camara, env, luces, cajas):
        bg = np.ascontiguousarray(bg, dtype=np.uint8)
        cam = (ctypes.c_float * 7)(*camara)
        e = (ctypes.c_float * 13)(*env)
        fl = []
        for l in luces:
            fl += list(l[0]) + list(l[1]) + [l[2]]
        la = (ctypes.c_float * max(1, len(fl)))(*fl) if fl else (ctypes.c_float * 1)(0)
        LIB.begin(self.w, self.h, bg.ctypes.data, cam, e, la, len(luces))
        arr = (Box * len(cajas))(*cajas)
        LIB.draw(arr, len(cajas))
        LIB.finish(self.out.ctypes.data)
        return self.out.copy()

def proyectar(camara, p, w, h):
    """Posición en pantalla de un punto del mundo (o None si está detrás)."""
    cx, cy, cz, yaw, pit, rol, fov = camara
    fwd = (math.sin(yaw) * math.cos(pit), math.sin(pit), math.cos(yaw) * math.cos(pit))
    r = (fwd[1] * 0 - fwd[2] * 1, fwd[2] * 0 - fwd[0] * 0, fwd[0] * 1 - fwd[1] * 0)
    n = math.sqrt(sum(x * x for x in r)); r = tuple(x / n for x in r)
    u = (r[1] * fwd[2] - r[2] * fwd[1], r[2] * fwd[0] - r[0] * fwd[2], r[0] * fwd[1] - r[1] * fwd[0])
    c, s = math.cos(rol), math.sin(rol)
    r2 = tuple(r[i] * c + u[i] * s for i in range(3)); u2 = tuple(u[i] * c - r[i] * s for i in range(3))
    d = (p[0] - cx, p[1] - cy, p[2] - cz)
    z = sum(d[i] * fwd[i] for i in range(3))
    if z < 1:
        return None
    f = (h * 0.5) / math.tan(math.radians(fov) * 0.5)
    x = sum(d[i] * r2[i] for i in range(3)); y = sum(d[i] * u2[i] for i in range(3))
    return (w * 0.5 + x * f / z, h * 0.5 - y * f / z, z)
