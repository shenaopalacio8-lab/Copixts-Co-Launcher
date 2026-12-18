"""Post-proceso: reducción, textos estilo pixel, etiqueta de nombre, Zzz, destellos, viñeta, grano, franjas de cine, título final."""
import math, random, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from eng import proyectar

FUENTE = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
_cache = {}

def texto_pixel(txt, px=10, escala=6, color=(255, 255, 255), sombra=True):
    """Texto con aspecto de pixel (dibujado pequeño sin suavizado y ampliado)."""
    k = (txt, px, escala, color, sombra)
    if k in _cache:
        return _cache[k]
    f = ImageFont.truetype(FUENTE, px)
    l, t, r, b = f.getbbox(txt)
    w, h = r - l + 2, b - t + 2
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im); d.fontmode = '1'
    d.text((-l, -t), txt, font=f, fill=255)
    m = np.array(im)
    m = cv2.resize(m, (w * escala, h * escala), interpolation=cv2.INTER_NEAREST)
    H, W = m.shape
    rgba = np.zeros((H + escala, W + escala, 4), np.uint8)
    if sombra:
        rgba[escala:, escala:, 3] = np.maximum(rgba[escala:, escala:, 3], m)
        rgba[escala:, escala:, :3] = (np.array(color) * 0.25).astype(np.uint8)
    top = m > 0
    rgba[:H, :W][top] = list(color) + [255]
    _cache[k] = rgba
    return rgba

def pegar(img, rgba, cx, cy, alpha=1.0):
    h, w = rgba.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    x1, y1 = x0 + w, y0 + h
    ix0, iy0, ix1, iy1 = max(0, x0), max(0, y0), min(img.shape[1], x1), min(img.shape[0], y1)
    if ix0 >= ix1 or iy0 >= iy1:
        return
    sub = rgba[iy0 - y0:iy1 - y0, ix0 - x0:ix1 - x0]
    a = sub[..., 3:4].astype(np.float32) / 255 * alpha
    roi = img[iy0:iy1, ix0:ix1].astype(np.float32)
    img[iy0:iy1, ix0:ix1] = (roi * (1 - a) + sub[..., :3] * a).astype(np.uint8)

class Post:
    def __init__(self, w, h, ss):
        self.w, self.h, self.ss = w, h, ss
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2)
        self.vig = np.clip(1.15 - 0.42 * r ** 2, 0.35, 1.0)[..., None].astype(np.float32)
        rng = np.random.default_rng(1)
        self.grano = [rng.integers(0, 14, (h, w, 1), dtype=np.uint8).repeat(3, 2) for _ in range(6)]
        self.barra = int(h * 0.09)
        x = np.arange(256) / 255.0
        self.lut = np.clip((x ** 0.78) * 1.08 * 255 - 4, 0, 255).astype(np.uint8)
        logo = cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'marca', 'logo_brillo_grande.png'), cv2.IMREAD_UNCHANGED)
        s = (w * 0.42) / logo.shape[1]
        self.logo = cv2.resize(logo, (int(logo.shape[1] * s), int(logo.shape[0] * s)), interpolation=cv2.INTER_AREA)
        self.logo = np.dstack([self.logo[..., 2::-1][..., :3], self.logo[..., 3]])
        self.brasas = [(random.Random(i).random(), random.Random(i + 99).random(), random.Random(i + 7).uniform(0.4, 1.4)) for i in range(90)]

    def aplicar(self, img, d, t):
        w, h = self.w, self.h
        if img.shape[1] != w:
            img = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
        else:
            img = img.copy()
        cam = d.get('cam')
        # superposiciones 3D
        for o in d.get('ov', []):
            if o[0] == 'z3d' and cam:
                q = proyectar(cam, o[1], w, h)
                if q and o[2] > 0.05:
                    pegar(img, texto_pixel('z', 9, max(2, min(4, int(o[3] * 30 / q[2] * 1.2))), (235, 235, 255)), q[0], q[1], o[2] * 0.85)
            elif o[0] == 'excl' and cam:
                q = proyectar(cam, o[1], w, h)
                if q:
                    pegar(img, texto_pixel('!', 10, max(3, int(600 / q[2])), (255, 230, 60)), q[0], q[1], o[2])
            elif o[0] == 'nametag' and cam and o[3] > 0:
                q = proyectar(cam, o[1], w, h)
                if q:
                    tx = texto_pixel(o[2], 9, max(3, min(6, int(380 / q[2]))), (255, 255, 255), sombra=False)
                    th, tw = tx.shape[:2]
                    x0, y0 = int(q[0] - tw / 2 - 8), int(q[1] - th / 2 - 6)
                    x1, y1 = x0 + tw + 16, y0 + th + 12
                    if 0 <= x0 and x1 < w and 0 <= y0 and y1 < h:
                        roi = img[y0:y1, x0:x1]
                        img[y0:y1, x0:x1] = (roi * (1 - 0.45 * o[3])).astype(np.uint8)
                    pegar(img, tx, q[0], q[1], o[3])
        # color de cine (un poco de contraste y frío)
        img = cv2.LUT(img, self.lut)
        fx = d.get('fx', {})
        if fx.get('flash', 0) > 0:
            c = np.zeros_like(img); c[:] = fx.get('flashcol', (255, 255, 255))
            img = cv2.addWeighted(img, 1 - min(1, fx['flash']), c, min(1, fx['flash']), 0)
        # viñeta y grano
        img = (img.astype(np.float32) * self.vig).astype(np.uint8)
        img = cv2.add(img, self.grano[int(t * 24) % 6])
        img = cv2.subtract(img, self.grano[(int(t * 24) + 3) % 6] // 2)
        for o in d.get('ov', []):
            if o[0] == 'titulo' and o[2] > 0:
                pegar(img, texto_pixel(o[1], 11, 5, (235, 235, 240)), w / 2, h * o[3], o[2])
            elif o[0] == 'final':
                img = self.final(img, o[1])
        if fx.get('fade', 0) > 0:
            c = np.zeros_like(img); c[:] = fx.get('fadecol', (0, 0, 0))
            img = cv2.addWeighted(img, 1 - min(1, fx['fade']), c, min(1, fx['fade']), 0)
        # franjas de cine
        b = self.barra
        img[:b] = 0; img[h - b:] = 0
        return img

    def final(self, img, lt):
        w, h = self.w, self.h
        img[:] = 0
        # brasas que suben
        for (bx, by, sp) in self.brasas:
            y = h - ((by + lt * 0.08 * sp) % 1.0) * h
            x = bx * w + math.sin(lt * sp + bx * 10) * 20
            a = 0.5 + 0.5 * math.sin(lt * 3 * sp + by * 20)
            cv2.rectangle(img, (int(x), int(y)), (int(x) + 4, int(y) + 4), (int(255 * a), int(120 * a), int(30 * a)), -1)
        # logo con parpadeo
        la = min(1, lt / 1.0) * (0.6 + 0.4 * (math.sin(lt * 37) > -0.7 if lt < 1.6 else 1))
        pegar(img, self.logo, w / 2 + (np.random.randint(-6, 7) if lt < 1.2 else 0), h * 0.34, la)
        if lt > 1.6:
            a = min(1, (lt - 1.6) / 0.4)
            jit = int(8 * max(0, 1 - (lt - 1.6) * 2) * math.sin(lt * 90))
            pegar(img, texto_pixel('BIOHAZARD', 18, 9, (200, 20, 20)), w / 2 + jit, h * 0.62, a)
        if lt > 2.8:
            pegar(img, texto_pixel('SOBREVIVE 3 DÍAS', 11, 4, (230, 230, 230)), w / 2, h * 0.75, min(1, (lt - 2.8) / 0.6))
        if lt > 3.8:
            pegar(img, texto_pixel('EVENTO 2027', 9, 3, (150, 150, 160)), w / 2, h * 0.82, min(1, (lt - 3.8) / 0.6))
        if lt > 6.0:
            img = (img.astype(np.float32) * max(0, 1 - (lt - 6.0) / 0.5)).astype(np.uint8)
        return img
