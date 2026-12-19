"""Copixts Co. - VOCES DE LA RADIO del Día 2 («La señal de radio»).
Genera con Piper (voz en español es-carlfm) cada mensaje y le pone efecto de radio vieja:
  - voz lenta, un poco más grave y temblorosa (cansado y con miedo), con respiraciones entre frases
  - banda estrecha de radio (350-2800 Hz), algo de distorsión, estática de fondo que sube y baja,
    chasquidos, cortes de señal y el "kssh" + pitido al empezar y terminar.
Salida: servidor-archivos/extras/biohazard/kubejs/assets/copixts/sounds/radio/*.ogg y sounds.json
        (el launcher los reparte a los jugadores al publicar con PUBLICAR-ARCHIVOS.bat).
Uso: python herramientas/generar-voces-radio.py  (pip install piper-tts numpy; ffmpeg; voz es-carlfm-x-low)"""
import os, subprocess, json, wave, tempfile, sys
import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOZ = os.environ.get('VOZ_PIPER', '/tmp/tts/es-carlfm-x-low.onnx')
SAL = os.path.join(RAIZ, 'servidor-archivos', 'extras', 'biohazard', 'kubejs', 'assets', 'copixts')
SR = 22050
rng = np.random.default_rng(2027)

# frases de cada mensaje (los "..." son pausas; las respiraciones van entre frases)
MENSAJES = {
    'senal': ['Atención... sobrevivientes.', '¿Me escuchan?', 'Hemos interceptado una señal de rescate.',
              'La transmisión viene de las coordenadas... que aparecen en su pantalla.',
              'Hay una instalación... con suministros de emergencia.', 'Repito... hay suministros disponibles.',
              'Si alguien recibe este mensaje... diríjase a esas coordenadas.',
              'No sabemos... cuánto tiempo permanecerán seguros.'],
    'confirmacion': ['Se ha confirmado... una transmisión de emergencia.', 'Coordenadas recibidas.', 'Hay suministros militares en la zona.'],
    'aviso': ['Atención...', 'La señal está perdiendo intensidad.', 'Se detecta una concentración anormal de infectados... alrededor de la instalación.',
              'Tengan... mucho cuidado.'],
    'llegada': ['Han llegado a la zona de operaciones.', 'La instalación sigue activa... pero algo ha salido mal.', 'Mantengan la formación.'],
    'lanzamiento': ['Lanzamiento de suministros... en el helipuerto.', 'El contenedor está sellado.', 'No se abrirá... hasta que caigan los tres.',
                    'Algo enorme... lo está protegiendo.'],
    'asegurado': ['Se ha confirmado actividad en la instalación.', 'Los suministros han sido localizados.', 'Buena suerte... supervivientes.'],
    'luna': ['Alerta mundial.', 'Los sistemas de vigilancia han detectado... una alteración atmosférica.',
             'Los infectados están mostrando un comportamiento... extremadamente agresivo.', 'Refúgiense inmediatamente.',
             'Se aproxima... una luna de sangre.'],
    'fin': ['Amanece...', 'Si están escuchando esto... sobrevivieron al segundo día.', 'Mañana será peor.', 'Fin de la transmisión.'],
}


def ff(args, entrada=None):
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + args, input=entrada, capture_output=True)
    if r.returncode != 0:
        sys.exit(r.stderr.decode())
    return r.stdout


def leer_wav(p):
    with wave.open(p) as w:
        sr = w.getframerate(); d = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    return d, sr


def tts(frase, tmp, i):
    p = os.path.join(tmp, 'f%d.wav' % i)
    # voz lenta (cansado) y con variación (nervios)
    subprocess.run([sys.executable, '-m', 'piper', '-m', VOZ, '-f', p, '--length-scale', str(rng.uniform(1.12, 1.24)),
                    '--noise-scale', '0.78', '--noise-w', '0.95', '--sentence-silence', '0.25'],
                   input=frase.encode('utf-8'), capture_output=True, check=True)
    # más grave y temblorosa: tono -4 %, vibrato y trémolo suaves (miedo), en 22,05 kHz
    out = os.path.join(tmp, 'g%d.wav' % i)
    ff(['-i', p, '-af', 'asetrate=16000*0.955,aresample=%d,atempo=1.02,vibrato=f=5.3:d=0.07,tremolo=f=4.1:d=0.18,highpass=f=90' % SR, out])
    return leer_wav(out)[0]


def respiracion(larga=False):
    n = int(SR * (rng.uniform(0.45, 0.7) if larga else rng.uniform(0.25, 0.4)))
    ruido = rng.standard_normal(n).astype(np.float32)
    # ruido de aire filtrado a mano (paso banda suave 400-2500 Hz con medias móviles)
    lento = np.convolve(ruido, np.ones(18) / 18, 'same')
    muy = np.convolve(ruido, np.ones(4) / 4, 'same')
    aire = muy - lento
    t = np.linspace(0, 1, n)
    env = np.sin(np.pi * t) ** 1.6 * (0.9 + 0.1 * np.sin(2 * np.pi * 7 * t))
    return aire * env * (0.10 if larga else 0.07)


def silencio(seg):
    return np.zeros(int(SR * seg), dtype=np.float32)


def voz_completa(frases, tmp):
    partes = [silencio(0.15), respiracion(True)]
    for i, f in enumerate(frases):
        partes.append(tts(f, tmp, i))
        partes.append(silencio(rng.uniform(0.08, 0.2)))
        if i < len(frases) - 1:
            partes.append(respiracion(rng.random() < 0.35))
            partes.append(silencio(rng.uniform(0.1, 0.35)))
    v = np.concatenate(partes)
    return v / (np.max(np.abs(v)) + 1e-6) * 0.8


def radio(v, tmp):
    n = len(v)
    # banda de radio + distorsión
    p_in = os.path.join(tmp, 'v.wav'); p_out = os.path.join(tmp, 'r.wav')
    guardar_wav(p_in, v)
    ff(['-i', p_in, '-af', 'highpass=f=350,highpass=f=350,lowpass=f=2800,lowpass=f=2800,acompressor=threshold=0.08:ratio=6:attack=5:release=80,volume=2.2', p_out])
    r = leer_wav(p_out)[0][:n]
    r = r / (np.percentile(np.abs(r), 99.7) + 1e-6) * 0.7      # la voz bien alta
    r = np.tanh(r * 1.6) * 0.8
    # la señal se debilita a ratos (ondas lentas) y hay cortes
    t = np.arange(n) / SR
    debil = 0.82 + 0.18 * np.sin(2 * np.pi * 0.23 * t + 1.3) * np.sin(2 * np.pi * 0.07 * t)
    r *= debil
    estatica_extra = np.zeros(n, dtype=np.float32)
    for _ in range(max(2, int(n / SR / 6))):
        c = rng.integers(int(SR * 1.2), max(int(SR * 1.3), n - int(SR * 0.5)))
        largo = int(SR * rng.uniform(0.07, 0.22))
        r[c:c + largo] *= rng.uniform(0.0, 0.25)
        estatica_extra[c:c + largo] += 0.12
    # estática de fondo (blanco filtrado) que sube y baja + chasquidos
    ruido = rng.standard_normal(n).astype(np.float32)
    ruido = np.convolve(ruido - np.convolve(ruido, np.ones(8) / 8, 'same'), np.ones(2) / 2, 'same')   # siseo de radio (sin agudos extremos)
    nivel = 0.04 + 0.025 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.31 * t)) + estatica_extra
    r += ruido * nivel
    for _ in range(int(n / SR * 3)):
        c = rng.integers(0, n - 50)
        r[c:c + rng.integers(5, 40)] += rng.uniform(-0.3, 0.3)
    # entrada: chasquido + "kssshh" ; salida: pitido de fin de mensaje + cola de estática
    def ksh(seg, vol):
        m = int(SR * seg); z = rng.standard_normal(m).astype(np.float32)
        z = z - np.convolve(z, np.ones(5) / 5, 'same')
        return z * vol * np.linspace(1, 0.2, m)
    inicio = np.concatenate([np.full(30, 0.5, dtype=np.float32), ksh(0.45, 0.3)])
    tb = np.arange(int(SR * 0.14)) / SR
    pitido = (0.25 * np.sin(2 * np.pi * 1250 * tb)).astype(np.float32)
    fin = np.concatenate([silencio(0.1), pitido, ksh(0.35, 0.25), np.full(20, -0.5, dtype=np.float32), silencio(0.1)])
    out = np.concatenate([inicio, r, fin])
    return np.clip(out / (np.percentile(np.abs(out), 99.9) + 1e-6) * 0.9, -1, 1)


def guardar_wav(p, d):
    with wave.open(p, 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(d, -1, 1) * 32767).astype(np.int16).tobytes())


os.makedirs(os.path.join(SAL, 'sounds', 'radio'), exist_ok=True)
sonidos = {}
with tempfile.TemporaryDirectory() as tmp:
    for nombre, frases in MENSAJES.items():
        v = voz_completa(frases, tmp)
        r = radio(v, tmp)
        w = os.path.join(tmp, nombre + '.wav'); guardar_wav(w, r)
        ogg = os.path.join(SAL, 'sounds', 'radio', nombre + '.ogg')
        ff(['-i', w, '-c:a', 'libvorbis', '-q:a', '3', '-ac', '1', ogg])
        sonidos['radio.' + nombre] = {'category': 'master', 'subtitle': 'copixts.radio',
                                      'sounds': [{'name': 'copixts:radio/' + nombre, 'stream': True}]}
        print('%-13s %5.1f s  %6.0f KB' % (nombre, len(r) / SR, os.path.getsize(ogg) / 1024))
json.dump(sonidos, open(os.path.join(SAL, 'sounds.json'), 'w', encoding='utf-8'), indent=2)
os.makedirs(os.path.join(SAL, 'lang'), exist_ok=True)
json.dump({'copixts.radio': 'Transmisión de radio'}, open(os.path.join(SAL, 'lang', 'es_es.json'), 'w', encoding='utf-8'), ensure_ascii=False)
json.dump({'copixts.radio': 'Radio transmission'}, open(os.path.join(SAL, 'lang', 'en_us.json'), 'w', encoding='utf-8'))
print('Listo:', SAL)
