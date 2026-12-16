// Copixts Co. — renderizador de video de fondo estilo "Minecraft con shaders".
// Mundo de bloques + jugador con skin. Salida: frames RGB24 por stdout (para ffmpeg).
// Uso: ./render W H FPS SEGUNDOS SPP skin.rgba [frame_inicial frame_final]
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef struct { float x, y, z; } v3;
static inline v3 V(float x, float y, float z) { v3 r = {x, y, z}; return r; }
static inline v3 add(v3 a, v3 b) { return V(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline v3 sub(v3 a, v3 b) { return V(a.x - b.x, a.y - b.y, a.z - b.z); }
static inline v3 mul(v3 a, float s) { return V(a.x * s, a.y * s, a.z * s); }
static inline v3 hadm(v3 a, v3 b) { return V(a.x * b.x, a.y * b.y, a.z * b.z); }
static inline float dot(v3 a, v3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline v3 cross(v3 a, v3 b) { return V(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
static inline v3 norm(v3 a) { float l = sqrtf(dot(a, a)); return mul(a, 1.0f / l); }
static inline v3 mixv(v3 a, v3 b, float t) { return add(mul(a, 1 - t), mul(b, t)); }
static inline float clampf(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
static inline float fractf(float x) { return x - floorf(x); }

static inline uint32_t hash3(int x, int y, int z) {
    uint32_t h = (uint32_t)x * 374761393u + (uint32_t)y * 668265263u + (uint32_t)z * 2147483647u;
    h = (h ^ (h >> 13)) * 1274126177u;
    return h ^ (h >> 16);
}
static inline float h01(int x, int y, int z) { return (hash3(x, y, z) & 0xffffff) / 16777216.0f; }
static float vnoise(float x, float y) {
    int ix = (int)floorf(x), iy = (int)floorf(y);
    float fx = x - ix, fy = y - iy;
    fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
    float a = h01(ix, iy, 7), b = h01(ix + 1, iy, 7), c = h01(ix, iy + 1, 7), d = h01(ix + 1, iy + 1, 7);
    return (a + (b - a) * fx) + ((c + (d - c) * fx) - (a + (b - a) * fx)) * fy;
}
static float fbm(float x, float y) { float s = 0, a = 0.5f; for (int i = 0; i < 5; i++) { s += a * vnoise(x, y); x *= 2.03f; y *= 2.03f; a *= 0.5f; } return s; }

// ------------------------------------------------------------------ mundo
enum { AIR = 0, GRASS, DIRT, STONE, SAND, LOG, LEAVES, WATER, FLOWER_R, FLOWER_B, TALLGRASS };
#define WX 768
#define WY 72
#define WZ 768
#define SEA 20
static uint8_t world[WX][WZ][WY];
static int heightmap[WX][WZ];

static inline int blk(int x, int y, int z) {
    if (y < 0) return STONE;
    if (x < 0 || z < 0 || x >= WX || z >= WZ) return AIR;
    if (y >= WY) return AIR;
    return world[x][z][y];
}

static int terrainH(int x, int z) {
    float b = fbm(x * 0.012f, z * 0.012f);
    float hills = fbm(x * 0.035f + 11.3f, z * 0.035f - 4.1f);
    float ridge = 1.0f - fabsf(vnoise(x * 0.02f + 3, z * 0.02f) * 2 - 1);
    return (int)(8 + b * 26 + hills * 9 + ridge * 5);
}

static void tree(int x, int z, int h) {
    int base = heightmap[x][z];
    for (int y = base + 1; y <= base + h; y++) world[x][z][y] = LOG;
    int top = base + h;
    for (int dy = -2; dy <= 1; dy++) {
        int r = dy <= -1 ? 2 : 1;
        for (int dx = -r; dx <= r; dx++) for (int dz = -r; dz <= r; dz++) {
            if (abs(dx) == r && abs(dz) == r && (dy == 1 || h01(x + dx, top + dy, z + dz) < 0.5f)) continue;
            int X = x + dx, Z = z + dz, Y = top + dy;
            if (X < 0 || Z < 0 || X >= WX || Z >= WZ || Y >= WY) continue;
            if (world[X][Z][Y] == AIR) world[X][Z][Y] = LEAVES;
        }
    }
    if (top + 2 < WY) world[x][z][top + 2] = LEAVES;
}

static int PX, PZ, PY; // posición del jugador (bloque bajo los pies)

static void buildWorld(void) {
    for (int x = 0; x < WX; x++) for (int z = 0; z < WZ; z++) {
        int h = terrainH(x, z); if (h >= WY - 12) h = WY - 12;
        heightmap[x][z] = h;
        for (int y = 0; y < WY; y++) {
            uint8_t b = AIR;
            if (y <= h) b = (y < h - 3) ? STONE : (h <= SEA + 1 ? SAND : (y == h ? GRASS : DIRT));
            else if (y <= SEA) b = WATER;
            world[x][z][y] = b;
        }
    }
    // lugar del jugador: la colina más alta cerca del centro con vista despejada
    int best = -1;
    for (int x = WX / 2 - 50; x < WX / 2 + 50; x++) for (int z = WZ / 2 - 50; z < WZ / 2 + 50; z++) {
        int h = heightmap[x][z];
        int flat = abs(heightmap[x + 1][z] - h) + abs(heightmap[x][z + 1] - h) + abs(heightmap[x - 1][z] - h) + abs(heightmap[x][z - 1] - h);
        int score = h * 4 - flat * 6;
        if (score > best) { best = score; PX = x; PZ = z; }
    }
    PY = heightmap[PX][PZ];
    // árboles (lejos del jugador y de la cámara)
    for (int x = 3; x < WX - 3; x++) for (int z = 3; z < WZ - 3; z++) {
        int h = heightmap[x][z];
        if (h <= SEA + 1) continue;
        float dens = fbm(x * 0.03f + 50, z * 0.03f) > 0.52f ? 0.045f : 0.006f;
        float dpx = (float)(x - PX), dpz = (float)(z - PZ);
        if (dpx * dpx + dpz * dpz < 14 * 14) continue;
        if (h01(x, 1, z) < dens) tree(x, z, 4 + (hash3(x, 2, z) % 3));
    }
    // flores y hierba
    for (int x = 1; x < WX - 1; x++) for (int z = 1; z < WZ - 1; z++) {
        int h = heightmap[x][z];
        if (world[x][z][h] != GRASS || h + 1 >= WY || world[x][z][h + 1] != AIR) continue;
        if ((x - PX) * (x - PX) + (z - PZ) * (z - PZ) < 7 * 7) continue;
        float r = h01(x, 9, z);
        if (r < 0.04f) world[x][z][h + 1] = TALLGRASS;
        else if (r < 0.046f) world[x][z][h + 1] = FLOWER_R;
        else if (r < 0.049f) world[x][z][h + 1] = FLOWER_B;
    }
    // pies del jugador despejados
    for (int y = PY + 1; y < PY + 4 && y < WY; y++) world[PX][PZ][y] = AIR;
}

// ------------------------------------------------------------------ texturas 16x16
static v3 texel(int b, int face /*0 top,1 side,2 bottom*/, int u, int v, int wx, int wy, int wz) {
    float r = h01(u + wx * 16, v + wy * 16, wz * 16 + b * 997);
    float r2 = h01(u * 3 + 1, v * 7 + 2, b);
    v3 grass = V(0.36f, 0.62f, 0.22f), dirt = V(0.52f, 0.36f, 0.24f);
    float k = 0.84f + r * 0.30f;
    switch (b) {
    case GRASS:
        if (face == 0) return mul(grass, 0.80f + r * 0.38f);
        if (face == 2) return mul(dirt, k);
        { int edge = 3 + (int)(h01(u, 77, wx * 31 + wz) * 2.5f); return mul(v < edge ? grass : dirt, k); }
    case DIRT: return mul(dirt, k);
    case STONE: return mul(V(0.52f, 0.52f, 0.53f), (r2 < 0.12f ? 0.72f : 0.88f) + r * 0.18f);
    case SAND: return mul(V(0.86f, 0.80f, 0.58f), 0.90f + r * 0.14f);
    case LOG:
        if (face != 1) { float d = fmaxf(fabsf(u - 7.5f), fabsf(v - 7.5f)); return (d > 6.5f) ? mul(V(0.40f, 0.30f, 0.18f), k) : mul(V(0.70f, 0.56f, 0.34f), ((int)d % 2 ? 0.85f : 1.0f) + r * 0.1f); }
        return mul(V(0.40f, 0.30f, 0.18f), ((u % 4 == 1) ? 0.72f : 0.95f) + r * 0.12f);
    case LEAVES: return mul(V(0.22f, 0.46f, 0.15f), 0.70f + r * 0.50f);
    default: return V(1, 0, 1);
    }
}
static int leafHole(int u, int v, int wx, int wy, int wz) { return h01(u + wx * 16, v + wy * 16, wz * 16 + 5) < 0.06f; }

// ------------------------------------------------------------------ jugador
static uint8_t skin[64 * 64 * 4];
static int slim = 0;
typedef struct {
    v3 pivot;          // punto de giro (en mundo)
    float rx, ry, rz;  // rotaciones (radianes)
    v3 off;            // esquina mínima de la caja relativa al pivote (píxeles de skin)
    v3 size;           // tamaño (píxeles)
    int u, v;          // origen UV en la skin
    float inflate;     // capa exterior
    float m[9];        // rotación local->mundo
} Part;
static Part parts[12];
static int nparts = 0;
static v3 playerMin, playerMax;
#define PXS (0.9375f / 16.0f) // 1 píxel de skin en bloques

static void rotm(float *m, float rx, float ry, float rz) {
    float cx = cosf(rx), sx = sinf(rx), cy = cosf(ry), sy = sinf(ry), cz = cosf(rz), sz = sinf(rz);
    // R = Ry * Rx * Rz
    float Rz[9] = {cz, -sz, 0, sz, cz, 0, 0, 0, 1};
    float Rx[9] = {1, 0, 0, 0, cx, -sx, 0, sx, cx};
    float Ry[9] = {cy, 0, sy, 0, 1, 0, -sy, 0, cy};
    float t[9];
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) { t[i * 3 + j] = 0; for (int k = 0; k < 3; k++) t[i * 3 + j] += Rx[i * 3 + k] * Rz[k * 3 + j]; }
    for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) { m[i * 3 + j] = 0; for (int k = 0; k < 3; k++) m[i * 3 + j] += Ry[i * 3 + k] * t[k * 3 + j]; }
}

static void addPart(v3 pivot, float rx, float ry, float rz, v3 off, v3 size, int u, int v, float inflate) {
    Part *p = &parts[nparts++];
    p->pivot = pivot; p->rx = rx; p->ry = ry; p->rz = rz; p->off = off; p->size = size; p->u = u; p->v = v; p->inflate = inflate;
    rotm(p->m, rx, ry, rz);
}

// pose del jugador en el tiempo t (fase 0..1 del bucle)
static void setupPlayer(float phase, float bodyYaw) {
    nparts = 0;
    float TAU = 6.2831853f;
    v3 feet = V(PX + 0.5f, PY + 1.0f, PZ + 0.5f);
    float breathe = sinf(phase * TAU * 4) * 0.035f;
    float headYaw = sinf(phase * TAU) * 0.22f + sinf(phase * TAU * 3) * 0.05f;
    float headPitch = -0.10f + sinf(phase * TAU * 2) * 0.06f;
    float armSwing = sinf(phase * TAU * 4) * 0.05f;
    int aw = slim ? 3 : 4;
    // rotación del cuerpo alrededor de los pies
    float cy = cosf(bodyYaw), sy = sinf(bodyYaw);
#define LOC(x, y, z) add(feet, V(((x) * cy + (z) * sy) * PXS, (y) * PXS, (-(x) * sy + (z) * cy) * PXS))
    // piernas (pivote en la cadera, y=12). El frente mira a -z local; la derecha del personaje es +x.
    addPart(LOC(2, 12, 0), 0, bodyYaw, 0, V(-2, -12, -2), V(4, 12, 4), 0, 16, 0);   // pierna derecha
    addPart(LOC(-2, 12, 0), 0, bodyYaw, 0, V(-2, -12, -2), V(4, 12, 4), 16, 48, 0); // pierna izquierda
    // cuerpo
    addPart(LOC(0, 24, 0), 0, bodyYaw, 0, V(-4, -12, -2), V(8, 12, 4), 16, 16, 0);
    // brazos (pivote en el hombro, y=22)
    addPart(LOC(4 + aw / 2.0f, 22, 0), armSwing + 0.04f, bodyYaw, 0.06f + breathe, V(-aw / 2.0f, -10, -2), V(aw, 12, 4), 40, 16, 0);   // derecho
    addPart(LOC(-(4 + aw / 2.0f), 22, 0), -armSwing + 0.04f, bodyYaw, -0.06f - breathe, V(-aw / 2.0f, -10, -2), V(aw, 12, 4), 32, 48, 0); // izquierdo
    // cabeza (pivote en el cuello, y=24)
    addPart(LOC(0, 24, 0), headPitch, bodyYaw + headYaw, 0, V(-4, 0, -4), V(8, 8, 8), 0, 0, 0);
    // capas exteriores
    int base = nparts;
    float inf[6] = {0.25f, 0.25f, 0.25f, 0.25f, 0.25f, 0.5f};
    int ou[6] = {0, 0, 16, 40, 48, 32}, ov[6] = {32, 48, 32, 32, 48, 0};
    for (int i = 0; i < 6; i++) {
        Part q = parts[i];
        addPart(q.pivot, q.rx, q.ry, q.rz, q.off, q.size, ou[i], ov[i], inf[i]);
    }
    (void)base;
    playerMin = add(feet, V(-1.0f, -0.1f, -1.0f));
    playerMax = add(feet, V(1.0f, 2.3f, 1.0f));
#undef LOC
}

static inline v3 mvec(const float *m, v3 a) { return V(m[0] * a.x + m[1] * a.y + m[2] * a.z, m[3] * a.x + m[4] * a.y + m[5] * a.z, m[6] * a.x + m[7] * a.y + m[8] * a.z); }
static inline v3 mtvec(const float *m, v3 a) { return V(m[0] * a.x + m[3] * a.y + m[6] * a.z, m[1] * a.x + m[4] * a.y + m[7] * a.z, m[2] * a.x + m[5] * a.y + m[8] * a.z); }

// intersección rayo-jugador; devuelve t y color/normal
static int hitPlayer(v3 ro, v3 rd, float tmax, float *tout, v3 *nout, v3 *cout) {
    // caja envolvente
    float t0 = 0, t1 = tmax;
    for (int a = 0; a < 3; a++) {
        float o = a == 0 ? ro.x : a == 1 ? ro.y : ro.z, d = a == 0 ? rd.x : a == 1 ? rd.y : rd.z;
        float mn = a == 0 ? playerMin.x : a == 1 ? playerMin.y : playerMin.z, mx = a == 0 ? playerMax.x : a == 1 ? playerMax.y : playerMax.z;
        float inv = 1.0f / d, ta = (mn - o) * inv, tb = (mx - o) * inv;
        if (ta > tb) { float s = ta; ta = tb; tb = s; }
        if (ta > t0) t0 = ta; if (tb < t1) t1 = tb;
        if (t0 > t1) return 0;
    }
    int found = 0; float best = tmax;
    for (int i = 0; i < nparts; i++) {
        Part *p = &parts[i];
        // al espacio local en píxeles
        v3 lo = mtvec(p->m, mul(sub(ro, p->pivot), 1.0f / PXS));
        v3 ld = mtvec(p->m, rd);
        float inf = p->inflate;
        v3 mn = sub(p->off, V(inf, inf, inf)), mx = add(add(p->off, p->size), V(inf, inf, inf));
        float ta = -1e9f, tb = 1e9f; int axis = -1; float sgn = 0;
        float o[3] = {lo.x, lo.y, lo.z}, d[3] = {ld.x, ld.y, ld.z}, a0[3] = {mn.x, mn.y, mn.z}, a1[3] = {mx.x, mx.y, mx.z};
        int ok = 1;
        for (int a = 0; a < 3; a++) {
            if (fabsf(d[a]) < 1e-8f) { if (o[a] < a0[a] || o[a] > a1[a]) { ok = 0; break; } continue; }
            float inv = 1.0f / d[a], q0 = (a0[a] - o[a]) * inv, q1 = (a1[a] - o[a]) * inv;
            float s = -1;
            if (q0 > q1) { float tt = q0; q0 = q1; q1 = tt; s = 1; }
            if (q0 > ta) { ta = q0; axis = a; sgn = s; }
            if (q1 < tb) tb = q1;
        }
        if (!ok || ta > tb || tb < 0 || axis < 0) continue;
        float tw = ta * PXS; // distancia en bloques (rd unitario)
        if (tw < 0.0005f || tw >= best) continue;
        v3 hp = add(lo, mul(ld, ta));
        // coordenadas dentro de la caja (sin inflar) para la UV
        float sx = p->size.x, sy = p->size.y, sz = p->size.z;
        float fx = clampf((hp.x - mn.x) / (mx.x - mn.x), 0, 0.9999f) * sx;
        float fy = clampf((hp.y - mn.y) / (mx.y - mn.y), 0, 0.9999f) * sy;
        float fz = clampf((hp.z - mn.z) / (mx.z - mn.z), 0, 0.9999f) * sz;
        int U = p->u, Vv = p->v, W = (int)sx, H = (int)sy, D = (int)sz;
        int tu, tv; v3 ln;
        // caras: frente = -z local (mira hacia +z del mundo si yaw=0 → usamos -z como "frente")
        if (axis == 2 && sgn < 0) { tu = U + D + (W - 1 - (int)fx); tv = Vv + D + (H - 1 - (int)fy); ln = V(0, 0, -1); }      // frente
        else if (axis == 2) { tu = U + 2 * D + W + (int)fx; tv = Vv + D + (H - 1 - (int)fy); ln = V(0, 0, 1); }              // espalda
        else if (axis == 0 && sgn < 0) { tu = U + D + W + (int)fz; tv = Vv + D + (H - 1 - (int)fy); ln = V(-1, 0, 0); }      // lado izquierdo
        else if (axis == 0) { tu = U + (D - 1 - (int)fz); tv = Vv + D + (H - 1 - (int)fy); ln = V(1, 0, 0); }                // lado derecho
        else if (sgn > 0) { tu = U + D + (W - 1 - (int)fx); tv = Vv + (D - 1 - (int)fz); ln = V(0, 1, 0); }                  // arriba
        else { tu = U + D + W + (W - 1 - (int)fx); tv = Vv + (int)fz; ln = V(0, -1, 0); }                                     // abajo
        if (tu < 0 || tu > 63 || tv < 0 || tv > 63) continue;
        uint8_t *px = &skin[(tv * 64 + tu) * 4];
        if (px[3] < 128) continue;
        best = tw; found = 1;
        *nout = mvec(p->m, ln);
        *cout = V(powf(px[0] / 255.0f, 2.2f), powf(px[1] / 255.0f, 2.2f), powf(px[2] / 255.0f, 2.2f));
    }
    if (found) *tout = best;
    return found;
}

// ------------------------------------------------------------------ trazado
static v3 SUN, SUNCOL, AMB_SKY, AMB_GROUND;
static float TIMEPH; // fase del bucle

typedef struct { int b; int cx, cy, cz; v3 n; float t; int face; } Hit;

static int march(v3 ro, v3 rd, float maxd, int stopWater, int plants, Hit *h) {
    int cx = (int)floorf(ro.x), cy = (int)floorf(ro.y), cz = (int)floorf(ro.z);
    int sx = rd.x > 0 ? 1 : -1, sy = rd.y > 0 ? 1 : -1, sz = rd.z > 0 ? 1 : -1;
    float dx = fabsf(1.0f / rd.x), dy = fabsf(1.0f / rd.y), dz = fabsf(1.0f / rd.z);
    float tx = (rd.x > 0 ? (cx + 1 - ro.x) : (ro.x - cx)) * dx;
    float ty = (rd.y > 0 ? (cy + 1 - ro.y) : (ro.y - cy)) * dy;
    float tz = (rd.z > 0 ? (cz + 1 - ro.z) : (ro.z - cz)) * dz;
    v3 n = V(0, 0, 0); float t = 0; int face = 1;
    for (int i = 0; i < 900; i++) {
        int b = blk(cx, cy, cz);
        if (b != AIR && !(b == WATER && !stopWater)) {
            int plant = (b == TALLGRASS || b == FLOWER_R || b == FLOWER_B);
            if (plant) {
                if (plants) {
                    // planta en cruz: dos planos diagonales dentro del bloque
                    for (int k = 0; k < 2; k++) {
                        float nxp = k ? 0.7071f : 0.7071f, nzp = k ? -0.7071f : 0.7071f;
                        float denom = rd.x * nxp + rd.z * nzp;
                        if (fabsf(denom) < 1e-5f) continue;
                        float cxm = cx + 0.5f, czm = cz + 0.5f;
                        float tp = ((cxm - ro.x) * nxp + (czm - ro.z) * nzp) / denom;
                        if (tp < t - 1e-4f || tp > maxd) continue;
                        v3 p = add(ro, mul(rd, tp));
                        if (p.x < cx || p.x > cx + 1 || p.z < cz || p.z > cz + 1 || p.y < cy || p.y > cy + 1) continue;
                        float along = (k ? (p.x - cx) : (p.x - cx));
                        int u = (int)(along * 16), v = (int)((p.y - cy) * 16);
                        float hgt = b == TALLGRASS ? 0.55f + 0.35f * h01(u, cx, cz) : 0.6f;
                        if ((p.y - cy) > hgt) continue;
                        if (b == TALLGRASS && h01(u, 3, cx * 7 + cz) < 0.45f) continue;
                        if (b != TALLGRASS && (p.y - cy) < 0.45f && abs(u - 8) > 1) continue;
                        if (b != TALLGRASS && (p.y - cy) >= 0.45f && (abs(u - 8) > 3)) continue;
                        h->b = b; h->cx = cx; h->cy = cy; h->cz = cz; h->n = V(0, 1, 0); h->t = tp; h->face = v; return 1;
                    }
                }
            } else if (b == LEAVES) {
                v3 p = add(ro, mul(rd, t));
                float uu = face == 0 ? p.x : face == 1 ? (n.x != 0 ? p.z : p.x) : p.x;
                float vv = face == 0 ? p.z : p.y;
                int u = (int)(fractf(uu) * 16), v = (int)(fractf(vv) * 16);
                if (!leafHole(u, v, cx, cy, cz)) { h->b = b; h->cx = cx; h->cy = cy; h->cz = cz; h->n = n; h->t = t; h->face = face; return 1; }
            } else {
                h->b = b; h->cx = cx; h->cy = cy; h->cz = cz; h->n = n; h->t = t; h->face = face; return 1;
            }
        }
        if (tx < ty && tx < tz) { t = tx; tx += dx; cx += sx; n = V(-sx, 0, 0); face = 1; }
        else if (ty < tz) { t = ty; ty += dy; cy += sy; n = V(0, -sy, 0); face = sy < 0 ? 0 : 2; }
        else { t = tz; tz += dz; cz += sz; n = V(0, 0, -sz); face = 1; }
        if (t > maxd || cy >= WY + 2 || cy < -1) break;
    }
    return 0;
}

static float shadowAt(v3 p, v3 n) {
    v3 o = add(p, mul(n, 0.002f));
    Hit h;
    if (march(o, SUN, 140, 0, 0, &h)) return 0;
    float t; v3 nn, cc;
    if (hitPlayer(o, SUN, 140, &t, &nn, &cc)) return 0;
    return 1;
}

static v3 skyColor(v3 rd) {
    float y = fmaxf(rd.y, 0);
    v3 horizon = V(1.00f, 0.50f, 0.26f), mid = V(0.62f, 0.36f, 0.42f), zenith = V(0.07f, 0.10f, 0.22f);
    v3 c = y < 0.18f ? mixv(horizon, mid, y / 0.18f) : mixv(mid, zenith, powf((y - 0.18f) / 0.82f, 0.6f));
    if (rd.y < 0) c = mixv(horizon, V(0.30f, 0.22f, 0.25f), fminf(-rd.y * 4, 1));
    float s = fmaxf(dot(rd, SUN), 0);
    c = add(c, mul(V(1.0f, 0.55f, 0.25f), powf(s, 6) * 0.65f));
    c = add(c, mul(V(1.0f, 0.80f, 0.55f), powf(s, 60) * 1.4f));
    // sol cuadrado
    v3 r = norm(cross(V(0, 1, 0), SUN)), u = cross(SUN, r);
    float qx = dot(rd, r), qy = dot(rd, u);
    if (s > 0.9f && fmaxf(fabsf(qx), fabsf(qy)) < 0.05f) c = add(c, V(6.0f, 4.6f, 3.0f));
    // nubes cuadradas
    if (rd.y > 0.01f) {
        float tc = (110.0f - 40.0f) / rd.y;
        float cxp = rd.x * tc + 37.0f, czp = rd.z * tc + 11.0f;
        int gx = (int)floorf(cxp / 12.0f), gz = (int)floorf(czp / 12.0f);
        float on = vnoise(gx * 0.33f, gz * 0.33f) > 0.60f ? 1.0f : 0.0f;
        float fade = expf(-tc * 0.004f);
        v3 cc = mixv(V(1.0f, 0.70f, 0.55f), V(1.0f, 0.88f, 0.78f), powf(s, 4));
        c = mixv(c, cc, on * 0.55f * fade);
    }
    return c;
}

static float smoothAO(Hit *h, v3 p) {
    // oclusión ambiental de 4 esquinas (iluminación suave de Minecraft)
    int nx = (int)h->n.x, ny = (int)h->n.y, nz = (int)h->n.z;
    int bx = h->cx + nx, by = h->cy + ny, bz = h->cz + nz;
    int ax1, ay1, az1, ax2, ay2, az2; float u, v;
    if (nx) { ax1 = 0; ay1 = 1; az1 = 0; ax2 = 0; ay2 = 0; az2 = 1; u = fractf(p.y); v = fractf(p.z); }
    else if (ny) { ax1 = 1; ay1 = 0; az1 = 0; ax2 = 0; ay2 = 0; az2 = 1; u = fractf(p.x); v = fractf(p.z); }
    else { ax1 = 1; ay1 = 0; az1 = 0; ax2 = 0; ay2 = 1; az2 = 0; u = fractf(p.x); v = fractf(p.y); }
#define SOLID(x, y, z) ({ int _b = blk(x, y, z); (_b != AIR && _b != WATER && _b != TALLGRASS && _b != FLOWER_R && _b != FLOWER_B) ? 1 : 0; })
    float c[4];
    for (int k = 0; k < 4; k++) {
        int s1 = (k & 1) ? 1 : -1, s2 = (k & 2) ? 1 : -1;
        int a = SOLID(bx + ax1 * s1, by + ay1 * s1, bz + az1 * s1);
        int b = SOLID(bx + ax2 * s2, by + ay2 * s2, bz + az2 * s2);
        int cc = SOLID(bx + ax1 * s1 + ax2 * s2, by + ay1 * s1 + ay2 * s2, bz + az1 * s1 + az2 * s2);
        int occ = (a && b) ? 3 : a + b + cc;
        c[k] = 1.0f - occ * 0.19f;
    }
#undef SOLID
    float top = c[0] + (c[1] - c[0]) * u, bot = c[2] + (c[3] - c[2]) * u;
    return top + (bot - top) * v;
}

static v3 shadeHit(Hit *h, v3 ro, v3 rd, v3 *posOut) {
    v3 p = add(ro, mul(rd, h->t));
    *posOut = p;
    v3 alb, n = h->n;
    if (h->b == TALLGRASS || h->b == FLOWER_R || h->b == FLOWER_B) {
        float r = h01(h->face, h->cx, h->cz);
        if (h->b == TALLGRASS) alb = mul(V(0.26f, 0.48f, 0.16f), 0.65f + r * 0.3f);
        else if ((p.y - h->cy) >= 0.45f) alb = h->b == FLOWER_R ? V(0.85f, 0.10f, 0.10f) : V(0.20f, 0.35f, 0.95f);
        else alb = V(0.20f, 0.45f, 0.12f);
        n = V(0, 1, 0);
        float sh = shadowAt(p, V(0, 1, 0));
        return hadm(alb, add(mul(SUNCOL, 0.30f * sh), mul(AMB_SKY, 0.8f)));
    }
    int face = h->face;
    float uu, vv;
    if (face == 0 || face == 2) { uu = p.x; vv = p.z; }
    else if (n.x != 0) { uu = p.z; vv = p.y; }
    else { uu = p.x; vv = p.y; }
    int u = (int)(fractf(uu) * 16), v = 15 - (int)(fractf(vv) * 16);
    if (face == 0 || face == 2) v = (int)(fractf(vv) * 16);
    alb = texel(h->b, face == 0 ? 0 : face == 2 ? 2 : 1, u, v, h->cx, h->cy, h->cz);
    float ndl = fmaxf(dot(n, SUN), 0);
    float sh = ndl > 0 ? shadowAt(p, n) : 0;
    float ao = smoothAO(h, p);
    v3 amb = mixv(AMB_GROUND, AMB_SKY, n.y * 0.5f + 0.5f);
    v3 light = add(mul(SUNCOL, ndl * sh), mul(amb, ao));
    if (h->b == LEAVES) light = add(light, mul(SUNCOL, 0.12f * sh)); // luz que atraviesa las hojas
    return hadm(alb, light);
}

static v3 applyFog(v3 c, v3 rd, float t, float y) {
    float dens = 0.0055f + 0.010f * expf(-(y - SEA) * 0.12f);
    float f = 1 - expf(-t * dens) * (t > 170 ? expf(-(t - 170) * 0.03f) : 1);
    float s = powf(fmaxf(dot(rd, SUN), 0), 5);
    v3 fc = mixv(V(0.34f, 0.27f, 0.33f), V(1.05f, 0.58f, 0.30f), s);
    return mixv(c, fc, clampf(f, 0, 1));
}

static v3 trace(v3 ro, v3 rd) {
    Hit h; v3 col; float tp; v3 pn, pc;
    int hw = march(ro, rd, 330, 1, 1, &h);
    float tw = hw ? h.t : 1e9f;
    int hp = hitPlayer(ro, rd, tw, &tp, &pn, &pc);
    if (hp) {
        v3 p = add(ro, mul(rd, tp));
        float ndl = fmaxf(dot(pn, SUN), 0);
        float sh = ndl > 0 ? shadowAt(p, pn) : 0;
        v3 amb = mixv(AMB_GROUND, AMB_SKY, pn.y * 0.5f + 0.5f);
        // luz de borde (contraluz del atardecer)
        float rim = powf(1 - fabsf(dot(pn, mul(rd, -1))), 3) * fmaxf(dot(rd, SUN) * 0.5f + 0.5f, 0);
        float fill = fmaxf(dot(pn, mul(rd, -1)), 0) * 0.30f; // luz de relleno desde la cámara
        col = hadm(pc, add(add(add(mul(SUNCOL, ndl * sh), mul(amb, 1.05f)), mul(SUNCOL, rim * 0.7f)), V(fill, fill * 0.85f, fill * 0.8f)));
        return applyFog(col, rd, tp, p.y);
    }
    if (!hw) return skyColor(rd);
    if (h.b == WATER) {
        v3 p = add(ro, mul(rd, h.t));
        float ph = TIMEPH * 6.2831853f;
        float wx = sinf(p.x * 0.9f + ph * 3) * 0.5f + sinf(p.z * 1.3f - ph * 2 + p.x * 0.4f) * 0.5f;
        float wz = cosf(p.z * 0.8f + ph * 2) * 0.5f + sinf(p.x * 1.1f + ph * 4) * 0.5f;
        v3 wn = norm(V(wx * 0.06f, 1, wz * 0.06f));
        v3 rf = sub(rd, mul(wn, 2 * dot(rd, wn)));
        if (rf.y < 0.02f) rf.y = 0.02f;
        rf = norm(rf);
        float fr = 0.04f + 0.96f * powf(1 - fmaxf(dot(mul(rd, -1), wn), 0), 5);
        v3 refl; Hit hr; v3 pp;
        if (march(add(p, V(0, 0.01f, 0)), rf, 160, 0, 0, &hr)) refl = applyFog(shadeHit(&hr, p, rf, &pp), rf, hr.t, pp.y);
        else refl = skyColor(rf);
        // fondo bajo el agua
        Hit hu; v3 below = V(0.02f, 0.07f, 0.11f);
        if (march(add(p, mul(rd, 0.01f)), rd, 24, 0, 0, &hu)) {
            v3 q; v3 bc = shadeHit(&hu, p, rd, &q);
            float depth = hu.t;
            below = mixv(hadm(bc, V(0.45f, 0.75f, 0.85f)), below, clampf(depth * 0.28f, 0, 1));
        }
        float sh = shadowAt(p, V(0, 1, 0));
        col = mixv(below, refl, fr);
        col = add(col, mul(V(1.2f, 0.85f, 0.55f), powf(fmaxf(dot(rf, SUN), 0), 180) * 5.0f * sh));
        return applyFog(col, rd, h.t, p.y);
    }
    v3 pos; col = shadeHit(&h, ro, rd, &pos);
    return applyFog(col, rd, h.t, pos.y);
}

// ------------------------------------------------------------------ cámara y post
static inline float aces(float x) { return clampf((x * (2.51f * x + 0.03f)) / (x * (2.43f * x + 0.59f) + 0.14f), 0, 1); }

int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "uso: render W H FPS SEG SPP skin.rgba [f0 f1] [slim]\n"); return 1; }
    int W = atoi(argv[1]), H = atoi(argv[2]), FPS = atoi(argv[3]); float SEC = atof(argv[4]); int SPP = atoi(argv[5]);
    FILE *sf = fopen(argv[6], "rb"); if (!sf || fread(skin, 1, sizeof skin, sf) != sizeof skin) { fprintf(stderr, "skin?\n"); return 1; }
    fclose(sf);
    int total = (int)(FPS * SEC);
    int f0 = argc > 7 ? atoi(argv[7]) : 0, f1 = argc > 8 ? atoi(argv[8]) : total;
    slim = argc > 9 ? atoi(argv[9]) : 0;
    buildWorld();
    fprintf(stderr, "jugador en %d %d %d\n", PX, PY, PZ);

    // dirección base: la cámara mira hacia +x+z; el sol queda a la izquierda, al frente
    v3 baseF = norm(V(0.62f, 0, 0.78f));
    v3 baseR = norm(cross(baseF, V(0, 1, 0)));
    SUN = norm(add(add(mul(baseF, 0.80f), mul(baseR, -0.55f)), V(0, 0.17f, 0)));
    SUNCOL = V(2.6f, 1.55f, 0.85f);
    AMB_SKY = V(0.20f, 0.22f, 0.36f);
    AMB_GROUND = V(0.16f, 0.12f, 0.12f);

    float *acc = malloc(sizeof(float) * 3 * W * H);
    float *bloom = malloc(sizeof(float) * 3 * W * H);
    float *tmp = malloc(sizeof(float) * 3 * W * H);
    uint8_t *out = malloc(3 * W * H);

    for (int f = f0; f < f1; f++) {
        float ph = (float)f / total;
        TIMEPH = ph;
        float TAU = 6.2831853f;
        // jugador mirando hacia la cámara en 3/4
        float bodyYaw = atan2f(baseF.x, baseF.z) + 0.38f;
        setupPlayer(ph, bodyYaw);
        // cámara: arco suave alrededor del jugador (bucle perfecto)
        float arc = sinf(ph * TAU) * 0.20f;
        float dist = 4.7f + sinf(ph * TAU * 2) * 0.20f;
        v3 target = V(PX + 0.5f, PY + 2.2f, PZ + 0.5f);
        v3 dirToCam = norm(add(mul(baseF, -cosf(arc)), mul(baseR, -sinf(arc))));
        v3 cam = add(add(target, mul(dirToCam, dist)), V(0, 0.55f + sinf(ph * TAU) * 0.15f, 0));
        // mirar a la izquierda del jugador para que quede en el tercio derecho
        v3 fw = norm(sub(target, cam));
        v3 rt = norm(cross(fw, V(0, 1, 0)));
        v3 look = add(target, mul(rt, -2.4f));
        look = add(look, V(0, 0.5f, 0));
        fw = norm(sub(look, cam)); rt = norm(cross(fw, V(0, 1, 0))); v3 up = cross(rt, fw);
        float fov = tanf(0.5f * 62.0f * 3.14159f / 180.0f);

        #pragma omp parallel for schedule(dynamic, 2)
        for (int y = 0; y < H; y++) {
            for (int x = 0; x < W; x++) {
                v3 c = V(0, 0, 0);
                for (int s = 0; s < SPP; s++) {
                    float jx = SPP == 1 ? 0.5f : ((s % 2) + 0.5f) / 2.0f + (h01(x, y, s + f * 7) - 0.5f) * 0.35f;
                    float jy = SPP == 1 ? 0.5f : ((s / 2 % 2) + 0.5f) / 2.0f + (h01(y, x, s + f * 13) - 0.5f) * 0.35f;
                    float u = ((x + jx) / W * 2 - 1) * fov * W / H;
                    float v = (1 - (y + jy) / H * 2) * fov;
                    v3 rd = norm(add(add(fw, mul(rt, u)), mul(up, v)));
                    c = add(c, trace(cam, rd));
                }
                c = mul(c, 1.0f / SPP);
                float *a = &acc[(y * W + x) * 3];
                a[0] = c.x; a[1] = c.y; a[2] = c.z;
            }
        }
        // bloom: brillo por encima del umbral, desenfoque separable grande
        for (int i = 0; i < W * H; i++) {
            float *a = &acc[i * 3], *b = &bloom[i * 3];
            float l = 0.2126f * a[0] + 0.7152f * a[1] + 0.0722f * a[2];
            float k = l > 1.1f ? (l - 1.1f) / l : 0;
            b[0] = a[0] * k; b[1] = a[1] * k; b[2] = a[2] * k;
        }
        int R = W / 48;
        for (int pass = 0; pass < 3; pass++) {
            #pragma omp parallel for
            for (int y = 0; y < H; y++) {
                float s0 = 0, s1 = 0, s2 = 0; int cnt = 0;
                for (int x = -R; x < W + R; x++) {
                    int xa = x + R, xr = x - R - 1;
                    if (xa >= 0 && xa < W) { float *b = &bloom[(y * W + xa) * 3]; s0 += b[0]; s1 += b[1]; s2 += b[2]; cnt++; }
                    if (xr >= 0 && xr < W) { float *b = &bloom[(y * W + xr) * 3]; s0 -= b[0]; s1 -= b[1]; s2 -= b[2]; cnt--; }
                    if (x >= 0 && x < W) { float *t = &tmp[(y * W + x) * 3]; t[0] = s0 / cnt; t[1] = s1 / cnt; t[2] = s2 / cnt; }
                }
            }
            #pragma omp parallel for
            for (int x = 0; x < W; x++) {
                float s0 = 0, s1 = 0, s2 = 0; int cnt = 0;
                for (int y = -R; y < H + R; y++) {
                    int ya = y + R, yr = y - R - 1;
                    if (ya >= 0 && ya < H) { float *b = &tmp[(ya * W + x) * 3]; s0 += b[0]; s1 += b[1]; s2 += b[2]; cnt++; }
                    if (yr >= 0 && yr < H) { float *b = &tmp[(yr * W + x) * 3]; s0 -= b[0]; s1 -= b[1]; s2 -= b[2]; cnt--; }
                    if (y >= 0 && y < H) { float *t = &bloom[(y * W + x) * 3]; t[0] = s0 / cnt; t[1] = s1 / cnt; t[2] = s2 / cnt; }
                }
            }
        }
        #pragma omp parallel for
        for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
            int i = y * W + x;
            float *a = &acc[i * 3], *b = &bloom[i * 3];
            float qx = (float)x / W, qy = (float)y / H;
            float vig = 0.30f + 0.70f * powf(16 * qx * qy * (1 - qx) * (1 - qy), 0.25f);
            float grain = (h01(x, y, f) - 0.5f) * 0.012f;
            for (int c = 0; c < 3; c++) {
                float vcol = (a[c] + b[c] * 0.9f) * 0.78f;
                vcol = aces(vcol);
                vcol = powf(vcol, 1.0f / 2.2f);
                vcol = vcol * vig + grain;
                out[i * 3 + c] = (uint8_t)(clampf(vcol, 0, 1) * 255.0f + 0.5f);
            }
            // gradación: un poco más de contraste
            float l = (out[i * 3] * 0.299f + out[i * 3 + 1] * 0.587f + out[i * 3 + 2] * 0.114f);
            for (int c = 0; c < 3; c++) { float v = l + (out[i * 3 + c] - l) * 1.12f; out[i * 3 + c] = (uint8_t)clampf(v, 0, 255); }
        }
        fwrite(out, 1, 3 * W * H, stdout);
        fflush(stdout);
        fprintf(stderr, "frame %d/%d\n", f + 1, f1);
    }
    return 0;
}
