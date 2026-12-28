"""Copixts Co. - AVIÓN PARA BLENDER (28/12/2026)
Saca dos modelos .glb con bloques de Minecraft (formas y texturas de 16x16 dibujadas aquí, no son las de Mojang):
  avion_intacto.glb  el avión del evento ANTES de estrellarse: mismas piezas, medidas y colores que generar-avion.py
  avion_roto.glb     el del evento tal cual (lee avion.nbt), sin la tierra
Partes separadas: Fuselaje, Techo, Interior, Alas, Cola, Motores, Tren, Ventilador_Izq/Der (giran en su eje).
Uso: python herramientas/avion-blender.py <carpeta de salida>     (pip install nbtlib pillow numpy)"""
import sys, os, math, json, struct, io, random, zlib
import numpy as np, nbtlib
from PIL import Image
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)

# ---------- texturas 16x16 propias ----------
BASE = {'white_concrete': (207, 213, 214), 'light_gray_concrete': (125, 125, 115), 'gray_concrete': (55, 58, 62), 'black_concrete': (12, 14, 18), 'blue_concrete': (45, 47, 143),
 'red_concrete': (142, 33, 33), 'iron_block': (220, 220, 220), 'smooth_quartz': (236, 230, 223), 'quartz': (236, 230, 223), 'white_terracotta': (210, 178, 161), 'dark_prismarine': (52, 92, 76),
 'polished_blackstone': (53, 49, 57), 'blackstone': (42, 36, 41), 'basalt': (74, 72, 78), 'coal_block': (18, 18, 18), 'cracked_deepslate_bricks': (68, 68, 68), 'dark_oak_planks': (67, 43, 20),
 'spruce_planks': (115, 85, 49), 'blue_carpet': (53, 57, 157), 'red_carpet': (161, 39, 35), 'gray_carpet': (63, 68, 72), 'chest': (162, 112, 38), 'barrel': (134, 100, 58), 'smoker': (90, 84, 78),
 'redstone_lamp': (246, 205, 130), 'sea_lantern': (200, 225, 220), 'shroomlight': (240, 146, 70), 'lantern': (240, 170, 80), 'iron_trapdoor': (200, 200, 200), 'iron_door': (195, 195, 195),
 'iron_bars': (136, 139, 135), 'cauldron': (74, 73, 74), 'light_gray_stained_glass': (170, 200, 215), 'black_stained_glass': (25, 28, 36), 'lever': (110, 90, 65), 'daylight_detector': (130, 116, 95),
 'hay_block': (166, 139, 12), 'campfire': (110, 80, 45), 'magma_block': (142, 63, 31), 'cobweb': (225, 228, 230), 'chain': (52, 58, 72), 'brown_wool': (114, 71, 40), 'black_wool': (20, 21, 25), 'gray_wool': (62, 68, 71)}
VIDRIO = {'light_gray_stained_glass': 95, 'black_stained_glass': 170}
LUZ = {'redstone_lamp': 1.0, 'sea_lantern': 1.0, 'shroomlight': 1.0, 'lantern': 1.0}
def textura(n):
    r = np.random.default_rng(zlib.crc32(n.encode())); c = np.array(BASE.get(n, (128, 128, 128)), float)
    a = np.repeat((c + 0)[None, None], 16, 0).repeat(16, 1); ruido = {'concrete': 1.2, 'wool': 9, 'carpet': 9}.get(n.split('_')[-1], 4)
    a = a + r.normal(0, ruido, (16, 16, 1)); al = np.full((16, 16), 255.)
    borde = np.zeros((16, 16), bool); borde[[0, -1]] = True; borde[:, [0, -1]] = True
    if n in ('iron_block',): a[[0, 4, 8, 12]] -= 14; a[:, [0]] -= 16
    if 'planks' in n: a[[3, 7, 11, 15]] *= .72; a[0:3, 7] *= .8; a[4:7, 12] *= .8; a[8:11, 3] *= .8; a[12:15, 9] *= .8
    if n in ('dark_prismarine', 'cracked_deepslate_bricks'): a[[7, 15]] *= .75; a[0:7, 7] *= .78; a[8:15, 15] *= .78
    if n in VIDRIO: al[:] = VIDRIO[n]; al[borde] = 235; a[borde] *= .9; a[range(3, 7), range(6, 2, -1)] += 45
    if n in ('chest', 'barrel', 'smoker', 'iron_trapdoor', 'iron_door', 'redstone_lamp', 'sea_lantern'): a[borde] *= .72
    if n == 'chest': a[5] *= .5; a[4:8, 7:9] = (190, 190, 190)
    if n == 'barrel': a[[4, 11]] *= .55
    if n == 'smoker': a[4:9, 4:12] *= .4
    if n in ('iron_trapdoor', 'iron_door'): a[4:7, 4:7] *= .6; a[4:7, 9:12] *= .6; a[9:12, 4:7] *= .6; a[9:12, 9:12] *= .6
    if n == 'redstone_lamp': a[5:11, 5:11] += 30
    if n == 'magma_block': a[r.random((16, 16)) > .7] = (235, 130, 40)
    return Image.fromarray(np.dstack([a.clip(0, 255), al]).astype('uint8'), 'RGBA')

# ---------- forma de cada bloque: cajas en 1/16 (x0,y0,z0,x1,y1,z1,textura) ----------
def formas(n, p):
    f = p.get('facing', 'north')
    def gira(c):            # cajas dibujadas mirando al norte (frente = -z)
        x0, y0, z0, x1, y1, z1 = c
        return {'north': c, 'south': (16-x1, y0, 16-z1, 16-x0, y1, 16-z0), 'east': (16-z1, y0, x0, 16-z0, y1, x1), 'west': (z0, y0, 16-x1, z1, y1, 16-x0)}.get(f, c)
    if n.endswith('_stairs'):
        t = {'dark_prismarine_stairs': 'dark_prismarine', 'quartz_stairs': 'quartz', 'polished_blackstone_stairs': 'polished_blackstone'}.get(n, 'smooth_quartz')
        return [(0, 0, 0, 16, 8, 16, t), gira((0, 8, 0, 16, 16, 8)) + (t,)]
    if n.endswith('_carpet'): return [(0, 0, 0, 16, 1, 16, n)]
    if n.endswith('_slab'): return [(0, 0, 0, 16, 8, 16, 'quartz')]
    if n.endswith('trapdoor'):
        t = 'spruce_planks' if 'spruce' in n else 'iron_trapdoor'
        if p.get('open') == 'true': return [gira((0, 0, 13, 16, 16, 16)) + (t,)]
        return [(0, 13, 0, 16, 16, 16, t) if p.get('half') == 'top' else (0, 0, 0, 16, 3, 16, t)]
    if n == 'iron_door':
        c = gira((0, 0, 13, 16, 16, 16))
        if p.get('open') == 'true': c = (0, 0, 0, 16, 16, 3) if f in ('east', 'west') else (0, 0, 0, 3, 16, 16)
        return [c + (n,)]
    if n.endswith('_button'): return [(5, 0, 6, 11, 2, 10, 'iron_block')]
    if n == 'lever': return [(4, 0, 5, 12, 3, 11, 'gray_concrete'), (7, 3, 7, 9, 12, 9, 'lever')]
    if n == 'daylight_detector': return [(0, 0, 0, 16, 6, 16, n)]
    if n == 'lantern': return [(5, 0, 5, 11, 7, 11, n), (6, 7, 6, 10, 9, 10, 'chain')]
    if n == 'chain': return [(0, 7, 7, 16, 9, 9, n)]
    if n == 'iron_bars': return [(7, 0, 0, 9, 16, 16, n), (0, 0, 7, 16, 16, 9, n)] if not p.get('aspa') else []
    if n == 'chest': return [(1, 0, 1, 15, 14, 15, n)]
    if n == 'cauldron': return [(0, 3, 0, 16, 16, 2, n), (0, 3, 14, 16, 16, 16, n), (0, 3, 2, 2, 16, 14, n), (14, 3, 2, 16, 16, 14, n), (2, 3, 2, 14, 5, 14, n)]
    if n == 'campfire': return [(1, 0, 0, 5, 4, 16, n), (11, 0, 0, 15, 4, 16, n), (0, 3, 1, 16, 7, 5, n), (0, 3, 11, 16, 7, 15, n)]
    if n == 'cobweb': return []
    return None     # cubo completo

CARAS = [((1, 0, 0), lambda c: [(c[3], c[1], c[5]), (c[3], c[1], c[2]), (c[3], c[4], c[2]), (c[3], c[4], c[5])], (2, 1, -1)), ((-1, 0, 0), lambda c: [(c[0], c[1], c[2]), (c[0], c[1], c[5]), (c[0], c[4], c[5]), (c[0], c[4], c[2])], (2, 1, 1)),
         ((0, 1, 0), lambda c: [(c[0], c[4], c[5]), (c[3], c[4], c[5]), (c[3], c[4], c[2]), (c[0], c[4], c[2])], (0, 2, 1)), ((0, -1, 0), lambda c: [(c[0], c[1], c[2]), (c[3], c[1], c[2]), (c[3], c[1], c[5]), (c[0], c[1], c[5])], (0, 2, 1)),
         ((0, 0, 1), lambda c: [(c[0], c[1], c[5]), (c[3], c[1], c[5]), (c[3], c[4], c[5]), (c[0], c[4], c[5])], (0, 1, 1)), ((0, 0, -1), lambda c: [(c[3], c[1], c[2]), (c[0], c[1], c[2]), (c[0], c[4], c[2]), (c[3], c[4], c[2])], (0, 1, -1))]
def malla(bloques, vecinos, origen):
    """bloques: {(x,y,z): (nombre, props)} -> {textura: (pos, nor, uv, idx)}"""
    m = {}
    def cara(c, t, k, d, fn, ej):
        P, N, U, I = m.setdefault(t, ([], [], [], [])); b = len(P)
        for q in fn(c):
            P.append([k[i] + q[i] / 16 - origen[i] for i in range(3)]); N.append(d)
            u = q[ej[0]] / 16; U.append([u if ej[2] > 0 else 1 - u, 1 - q[ej[1]] / 16 if ej[1] == 1 else q[2] / 16])
        I += [b, b+1, b+2, b, b+2, b+3]
    for k, (n, p) in bloques.items():
        fs = formas(n, p)
        if fs is None:
            for d, fn, ej in CARAS:
                v = vecinos.get((k[0]+d[0], k[1]+d[1], k[2]+d[2]))
                if v and formas(*v) is None and (v[0] not in VIDRIO or v[0] == n): continue
                cara((0, 0, 0, 16, 16, 16), n, k, d, fn, ej)
        else:
            for c in fs:
                for d, fn, ej in CARAS: cara(c[:6], c[6], k, d, fn, ej)
    return m

def glb(ruta, partes, centro):
    bin_ = bytearray(); views, accs, mats, texs, imgs, meshes, nodes, mi = [], [], [], [], [], [], [], {}
    def vista(b, target=None):
        while len(bin_) % 4: bin_.append(0)
        views.append({'buffer': 0, 'byteOffset': len(bin_), 'byteLength': len(b), **({'target': target} if target else {})}); bin_.extend(b); return len(views) - 1
    def material(t):
        if t not in mi:
            o = io.BytesIO(); textura(t).save(o, 'PNG'); imgs.append({'name': t, 'mimeType': 'image/png', 'bufferView': vista(o.getvalue())}); texs.append({'source': len(imgs)-1, 'sampler': 0})
            x = {'name': t, 'pbrMetallicRoughness': {'baseColorTexture': {'index': len(texs)-1}, 'metallicFactor': 0, 'roughnessFactor': .25 if t in VIDRIO else .85}}
            if t in VIDRIO: x['alphaMode'] = 'BLEND'
            if t in LUZ: x['emissiveTexture'] = {'index': len(texs)-1}; x['emissiveFactor'] = [1, 1, 1]
            mi[t] = len(mats); mats.append(x)
        return mi[t]
    todos = {k: v for _, b, _ in partes for k, v in b.items()}; total = 0
    for nombre, b, piv in partes:
        if not b: continue
        o = piv or centro; pr = []
        for t, (P, N, U, I) in sorted(malla(b, todos if not nombre.startswith('Ventilador') else b, o).items()):
            P = np.array(P, 'f4'); a = {}
            for key, arr, ty in (('POSITION', P, 'VEC3'), ('NORMAL', np.array(N, 'f4'), 'VEC3'), ('TEXCOORD_0', np.array(U, 'f4'), 'VEC2')):
                accs.append({'bufferView': vista(arr.tobytes(), 34962), 'componentType': 5126, 'count': len(arr), 'type': ty, **({'min': P.min(0).tolist(), 'max': P.max(0).tolist()} if key == 'POSITION' else {})}); a[key] = len(accs)-1
            accs.append({'bufferView': vista(np.array(I, 'u4').tobytes(), 34963), 'componentType': 5125, 'count': len(I), 'type': 'SCALAR'}); total += len(I)//3
            pr.append({'attributes': a, 'indices': len(accs)-1, 'material': material(t)})
        meshes.append({'name': nombre, 'primitives': pr}); nodes.append({'name': nombre, 'mesh': len(meshes)-1, 'translation': [float(o[i]-centro[i]) for i in range(3)]})
    raiz = {'name': 'Avion', 'children': list(range(len(nodes)))}; nodes.append(raiz)
    while len(bin_) % 4: bin_.append(0)
    j = json.dumps({'asset': {'version': '2.0', 'generator': 'Copixts Co.'}, 'scene': 0, 'scenes': [{'nodes': [len(nodes)-1]}], 'nodes': nodes, 'meshes': meshes, 'materials': mats, 'textures': texs, 'images': imgs,
        'samplers': [{'magFilter': 9728, 'minFilter': 9728}], 'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': len(bin_)}]}).encode(); j += b' ' * (-len(j) % 4)
    open(ruta, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(bin_)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(bin_), 0x004E4942) + bin_)
    print(os.path.basename(ruta), sum(len(b) for _, b, _ in partes), 'bloques', total, 'triángulos', [n['name'] for n in nodes])

# ---------- AVIÓN INTACTO: reutiliza la clase Seccion del avión del evento, sin daños ----------
src = open(os.path.join(AQUI, 'generar-avion.py'), encoding='utf-8').read().split('# =====================================================================  SUELO')[0]
G = {'__file__': os.path.join(AQUI, 'generar-avion.py'), '__name__': 'avion'}; exec(src, G)
class Fijo:                    # "azar" fijo: nada roto, quemado ni manchado
    i = 0
    def random(self): return .5
    def uniform(self, a, b): return (a + b) / 2
    def choice(self, l): Fijo.i += 1; return l[Fijo.i % len(l)]
G['random'] = Fijo(); G['mezcla'] = lambda op: 'white_concrete'
L = 88; s = G['Seccion'](L, nariz=True, cola=True, quemado=0); PISO = G['PISO']
s.casco(); 
# el fuselaje es un tubo: se cierra todo hueco que dé al exterior (punta, cola y escalones de la nariz)
VEC = [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]
for k in [k for k, v in s.b.items() if v[0] == 'air' and any((k[0]+a, k[1]+b, k[2]+c) not in s.b for a, b, c in VEC)]:
    s.set(*k, 'blue_concrete' if k[1] - round(s.centro_v(k[0])) == 0 else 'white_concrete')
casco = {k for k, v in s.b.items() if v[0] != 'air'}
for k in casco:                                             # parabrisas corrido en vez de vidrios sueltos
    if k[0] < 9: s.set(*k, 'black_stained_glass' if 2 <= k[0] <= 6 and k[1] in (2, 3) else 'white_concrete' if s.b[k][0] == 'black_stained_glass' else s.b[k][0])
s.piso_y_techo(4, 79); s.cabina(); s.asientos(12, 23, 'ejecutiva'); s.cocina(24, 27); s.asientos(28, 68, 'turista'); s.cocina(69, 73); s.banos(74); s.bodega([14, 22, 32, 42, 52, 62])
s.b.pop((10, PISO+1, 2), None)
P = {}
for (u, v, w), (b, _) in s.b.items():
    n, p = G['parse'](b); n = n.split(':')[1]
    if n == 'air': continue
    if n == 'spruce_trapdoor' and v == PISO: n, p = 'light_gray_concrete', {}               # escotilla cerrada
    if n == 'iron_door' : p = dict(p, open='false', facing='south' if w < 0 else 'north')
    if (u, v, w) in casco and n == 'white_concrete' and (v - s.centro_v(u)) / s.radio(u) < -.5: n = 'light_gray_concrete'    # panza gris
    P[(u, v, w)] = (n, p)
for v in range(PISO+1, PISO+4):                                                            # puerta de la cabina de pilotos
    for w in (-1, 0, 1): P[(8, v, w)] = ('light_gray_concrete', {}) if w or v == PISO+3 else ('iron_door', {'facing': 'east'})
for u in (10, 26, 71):                                                                     # puertas de pasajeros (marco gris)
    for lado in (-1, 1):
        for v in range(PISO+1, PISO+5):
            for du in (0, 1):
                c = [w for w in range(3, 8) if (u+du, v, lado*w) in casco]
                for w in c: P[(u+du, v, lado*w)] = ('iron_block', {})
techo = {k: v for k, v in P.items() if k in casco and k[1] >= 3 and 8 < k[0] < 77}
inter = {k: v for k, v in P.items() if k not in casco}; fus = {k: v for k, v in P.items() if k in casco and k not in techo}
alas, colaP, mot, tren, fan = {}, {}, {}, {}, {-1: {}, 1: {}}
W = ('white_concrete', {}); GR = ('light_gray_concrete', {}); HI = ('iron_block', {}); RO = ('red_concrete', {}); AZ = ('blue_concrete', {})
def alaI(d, x0, w0, largo, ancho, v, bar, dic):
    for i in range(largo):
        c = ancho * (1 - .55 * i / largo); xs = math.floor(x0 + bar * i + .5)
        for j in range(int(c)):
            for g in ((0, 1) if i < largo * .35 and 1 <= j < int(c) - 2 else (0,)): dic.setdefault((xs + j, v + g + (i // 9 if dic is alas else 0), d * (w0 + i)), GR if j < c - 1 else HI)
    return math.floor(x0 + bar * (largo - 1) + .5), int(ancho * .47), v + ((largo - 1) // 9 if dic is alas else 0), d * (w0 + largo - 1)
for d in (-1, 1):
    x, c, v, w = alaI(d, 34, 5, 28, 14, -3, .55, alas)
    for j in range(1, c + 1):
        for h in range(1, 4 if j > 1 else 3): alas[(x + j, v + h, w)] = RO if h > 1 else W          # punta de ala
    alaI(d, L - 9, 2, 10, 6, 3, .6, colaP)
    mz = d * 14; my = -6; mx = 34
    for x in range(mx, mx + 9):
        r = 2.4 if x < mx + 7 else 1.7
        for y in range(-3, 4):
            for z in range(-3, 4):
                h = math.hypot(y, z)
                if r - .75 < h <= r + .35: mot[(x, my + y, mz + z)] = HI if x == mx else (AZ if x == mx + 3 else (W if x < mx + 7 else GR))
                elif h <= r - .75 and x == mx + 5: mot[(x, my + y, mz + z)] = ('black_concrete', {})
    for x in range(mx + 4, mx + 9): mot.setdefault((x, my + 3, mz), GR)
    for a, b in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]: fan[d][(mx + 1, my + a, mz + b)] = ('gray_concrete', {}) if a or b else W
    for x in (46, 47, 49, 50):                                                              # tren principal
        for y in (-10, -9): tren[(x, y, d * 5)] = ('black_wool', {}); tren[(x, y, d * 4)] = ('black_wool', {})
    for y in range(-8, -3): tren[(48, y, d * 4)] = HI
    for x in range(46, 51): tren.setdefault((x, -9, d * 4), HI)
for y in range(-8, -4): tren[(9, y, 0)] = HI
for d in (-1, 1):
    for x in (9, 10):
        for y in (-10, -9): tren[(x, y, d)] = ('black_wool', {})
tren[(9, -9, 0)] = HI
base = int(round(s.centro_v(L - 6) + s.radio(L - 6)))
for i in range(12):                                                                         # timón, como el del evento: blanco, azul arriba y marca roja
    for y in range(3, base + 2 + int((i + 1) * 1.15)): 
        k = (L - 13 + i, y, 0)
        if k not in casco and (y > s.centro_v(k[0]) + s.radio(min(k[0], L-1)) - 1): colaP[k] = AZ if y >= base + 9 else W
for y in range(base + 4, base + 8):
    for x in (L - 5, L - 4): colaP[(x, y, 0)] = RO
ocup = set(P)
for dic in (alas, colaP): 
    for k in [k for k in dic if k in ocup]: dic.pop(k)
C = (L / 2, 0, .5)
glb(os.path.join(OUT, 'avion_intacto.glb'), [('Fuselaje', fus, None), ('Techo', techo, None), ('Interior', inter, None), ('Alas', alas, None), ('Cola', colaP, None), ('Motores', mot, None), ('Tren', tren, None),
    ('Ventilador_Izq', fan[-1], (35.5, -5.5, -13.5)), ('Ventilador_Der', fan[1], (35.5, -5.5, 14.5))], C)

# ---------- AVIÓN ROTO: el del evento tal cual, sin la tierra ----------
f = nbtlib.load(os.path.join(RAIZ, 'servidor-minecraft/datapacks/copixts-evento/data/copixts/structures/avion.nbt'))
pal = [(str(q['Name']).split(':')[1], {k: str(v) for k, v in q.get('Properties', {}).items()}) for q in f['palette']]
TIERRA = {'air', 'coarse_dirt', 'gravel', 'sand', 'rooted_dirt', 'tuff', 'black_concrete_powder', 'magma_block', 'hay_block', 'campfire', 'cobweb'}
roto = {tuple(int(c) for c in b['pos']): pal[int(b['state'])] for b in f['blocks'] if pal[int(b['state'])][0] not in TIERRA}
glb(os.path.join(OUT, 'avion_roto.glb'), [('Avion_Roto', roto, None)], (56, 4, 32))
