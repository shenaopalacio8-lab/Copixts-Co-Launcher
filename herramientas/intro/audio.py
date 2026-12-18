"""Banda sonora sintetizada de la intro Biohazard (sin samples externos)."""
import numpy as np, wave, sys

SR = 44100
DUR = 121.5
N = int(SR * DUR)
L = np.zeros(N, np.float32); R = np.zeros(N, np.float32)
rng = np.random.default_rng(7)


def tt(d):
    return np.arange(int(SR * d)) / SR


def env(n, a, r):
    e = np.ones(n, np.float32)
    na, nr = min(n, int(a * SR)), min(n, int(r * SR))
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e


def lp(x, k):  # pasa-bajos simple (media móvil exponencial vía convolución)
    k = max(1, int(k))
    return np.convolve(x, np.ones(k) / k, 'same').astype(np.float32)


def put(t0, sig, vol=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= N: return
    sig = sig[:N - i] * vol
    L[i:i + len(sig)] += sig * (1 - max(0, pan))
    R[i:i + len(sig)] += sig * (1 + min(0, pan))


def ruido(d):
    return rng.standard_normal(int(SR * d)).astype(np.float32)


# ---------- capas continuas
def motor(t0, t1, vol):
    d = t1 - t0; t = tt(d)
    s = lp(ruido(d), 60) * 3 + 0.25 * np.sin(2 * np.pi * 62 * t) + 0.15 * np.sin(2 * np.pi * 124.5 * t)
    s *= 1 + 0.15 * np.sin(2 * np.pi * 0.2 * t)
    put(t0, s * env(len(t), 1.5, 1.0), vol)


motor(0, 9, 0.35)          # exterior
motor(9, 72, 0.18)         # cabina (zumbido apagado)
motor(72, 98, 0.32)        # descontrol

# drone de tensión que va creciendo
def drone(t0, t1, f, vol):
    d = t1 - t0; t = tt(d)
    s = sum(np.sin(2 * np.pi * f * m * t + m) / m for m in (1, 1.5, 2.01, 3))
    s *= np.linspace(0.2, 1, len(t))
    put(t0, s * env(len(t), 3, 2), vol)


drone(9, 40, 55, 0.05)
drone(40, 72, 49, 0.08)
drone(72, 106, 46, 0.1)

# ---------- efectos
def ding(t0):
    t = tt(1.4)
    s = (np.sin(2 * np.pi * 880 * t) + 0.6 * np.sin(2 * np.pi * 660 * t)) * np.exp(-t * 3)
    put(t0, s, 0.12)


def pasos(t0, t1, cada=0.45, vol=0.15):
    t = t0
    while t < t1:
        s = lp(ruido(0.08), 20) * np.exp(-tt(0.08) * 50)
        put(t, s, vol, rng.uniform(-0.2, 0.2)); t += cada


def puerta(t0, vol=0.5):
    t = tt(0.6)
    s = lp(ruido(0.6), 8) * np.exp(-t * 6) + 0.6 * np.sin(2 * np.pi * 90 * t) * np.exp(-t * 10)
    put(t0, s, vol)


def gruñido(t0, d=1.2, f=80, vol=0.35, pan=0.0):
    t = tt(d)
    fm = f * (1 + 0.25 * np.sin(2 * np.pi * 7 * t)) * np.linspace(1.1, 0.8, len(t))
    ph = 2 * np.pi * np.cumsum(fm) / SR
    s = np.sign(np.sin(ph)) * 0.5 + np.sin(ph * 2.03) * 0.4
    s = lp(s, 12) + lp(ruido(d), 4) * 0.3 * np.abs(np.sin(ph * 0.5))
    put(t0, s * env(len(t), 0.08, 0.3), vol, pan)


def mordida(t0, vol=0.6):
    s = ruido(0.25) * np.exp(-tt(0.25) * 25)
    put(t0, s, vol)
    put(t0 + 0.05, lp(ruido(0.4), 30) * np.exp(-tt(0.4) * 8), vol)


def grito(t0, d=0.9, f=420, vol=0.18, pan=0.0):
    t = tt(d)
    fm = f * (1 + 0.06 * np.sin(2 * np.pi * 6 * t)) * np.linspace(1.15, 0.85, len(t))
    ph = 2 * np.pi * np.cumsum(fm) / SR
    s = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * 0.5 + lp(ruido(d), 3) * 0.25
    put(t0, s * env(len(t), 0.05, 0.4), vol, pan)


def golpe(t0, vol=0.8, largo=1.5):
    t = tt(largo)
    s = np.sin(2 * np.pi * 45 * t * np.exp(-t * 0.8)) * np.exp(-t * 3) + lp(ruido(largo), 6) * np.exp(-t * 4) * 0.6
    put(t0, s, vol)


def alarma(t0, t1, vol=0.12):
    d = t1 - t0; t = tt(d)
    on = (np.floor(t * 2.2) % 2 == 0).astype(np.float32)
    s = np.sign(np.sin(2 * np.pi * 700 * t)) * on * 0.5
    put(t0, lp(s, 3) * env(len(t), 0.05, 0.3), vol)


def viento(t0, t1, vol):
    d = t1 - t0; t = tt(d)
    s = lp(ruido(d), 25) * 2 * (1 + 0.5 * np.sin(2 * np.pi * 0.7 * t))
    s *= np.linspace(0.3, 1, len(t))
    put(t0, s * env(len(t), 1, 0.5), vol)


def explosion(t0, vol=1.0):
    d = 4.5; t = tt(d)
    s = lp(ruido(d), 15) * 3 * np.exp(-t * 1.0) + np.sin(2 * np.pi * 35 * t * np.exp(-t * 0.5)) * np.exp(-t * 1.2) * 1.5
    put(t0, s, vol)


def fuego(t0, t1, vol):
    d = t1 - t0
    s = lp(ruido(d), 10)
    cr = (rng.random(len(s)) > 0.9993).astype(np.float32) * rng.standard_normal(len(s)).astype(np.float32) * 4
    put(t0, (s + lp(cr, 3)) * env(len(s), 1, 1), vol)


def golpe_titulo(t0):
    golpe(t0, 0.9, 3)
    t = tt(5)
    s = sum(np.sin(2 * np.pi * f * t) for f in (55, 82.4, 110)) * np.exp(-t * 0.6) / 3
    put(t0, s, 0.4)


ding(10.5)
ding(18.0)
pasos(30, 40, 0.5, 0.12)
puerta(40.4, 0.4)
gruñido(41.6, 1.6, 75, 0.5)
golpe(42.35, 0.5, 0.6)
grito(42.5, 1.1, 480, 0.25)
mordida(43.0)
for k in range(6):
    gruñido(46 + k * 1.5, 1.2, 70 + k * 3, 0.3, rng.uniform(-0.3, 0.3))
    golpe(46.4 + k * 1.5, 0.2, 0.3)
grito(47.5, 1.3, 440, 0.22)
gruñido(54, 2.0, 60, 0.5)            # conversión completa
golpe(55.8, 0.4, 1.0)
for k in range(22):                   # caos: gritos y gruñidos
    t0 = 56.5 + k * 0.7 + rng.uniform(0, 0.4)
    if k % 2:
        grito(t0, rng.uniform(0.5, 1.0), rng.uniform(350, 650), 0.15, rng.uniform(-0.7, 0.7))
    else:
        gruñido(t0, rng.uniform(0.8, 1.4), rng.uniform(65, 95), 0.22, rng.uniform(-0.7, 0.7))
    if k % 3 == 0: mordida(t0 + 0.3, 0.3)
pasos(68, 72, 0.22, 0.2)
golpe(72.2, 0.8, 1.2)                  # puerta de cabina reventada
gruñido(73, 1.5, 70, 0.5)
grito(74.5, 1.4, 300, 0.25)            # piloto
mordida(75.0, 0.6)
alarma(76, 98, 0.1)
viento(78, 98, 0.35)
for k in range(14):
    t0 = 82 + k * 1.1 + rng.uniform(0, 0.5)
    grito(t0, rng.uniform(0.6, 1.2), rng.uniform(350, 700), 0.14, rng.uniform(-0.8, 0.8))
    if k % 2: golpe(t0 + 0.2, 0.25, 0.5)
viento(98, 106.2, 0.5)
explosion(106.2, 1.2)
fuego(107.5, 114.5, 0.25)
gruñido(110, 1.8, 62, 0.3, 0.4)
gruñido(112.5, 1.8, 70, 0.3, -0.3)
golpe_titulo(114.5)

# normalizar + leve limitador
m = np.stack([L, R], 1)
m = np.tanh(m / (np.abs(m).max() * 0.6)) * 0.85
fade = int(1.0 * SR); m[-fade:] *= np.linspace(1, 0, fade)[:, None]
with wave.open(sys.argv[1] if len(sys.argv) > 1 else 'audio.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((m * 32767).astype(np.int16).tobytes())
print('ok')
