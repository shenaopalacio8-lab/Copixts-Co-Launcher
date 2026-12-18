// Motor de bloques para la intro: cajas texturizadas (estilo Minecraft), z-buffer, luces puntuales, niebla.
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef struct {
    float m[12];        // mundo = R(3x3, filas) * local + t ; m = r00 r01 r02 t0 r10 r11 r12 t1 r20 r21 r22 t2
    float lo[3], hi[3];
    int tex, texb;      // texb = -1 sin mezcla
    float mix;
    float uv[6][4];     // caras: 0 +x, 1 -x, 2 +y, 3 -y, 4 +z, 5 -z ; u0 v0 u1 v1 (texeles); u0<0 = cara invisible
    float tint[3];
    float emit;         // 0..1 luz propia
    float alpha;        // 1 = opaco; <1 = trama
    int flags;          // 1 alpha test, 2 doble cara, 4 repetir textura, 8 sin luz (cielo/fuego)
} Box;

typedef struct { float p[3]; float c[3]; float r; } Light;

static int W, H;
static uint8_t *img;
static float *zb;
static struct { int w, h; uint8_t *d; } T[512];

static float cam[3], fwd[3], up[3], rgt[3], focal;
static float amb[3], fogc[3], fogd;
static float sund[3], sunc[3];
static Light L[64]; static int NL;

void set_texture(int id, int w, int h, const uint8_t *rgba) {
    free(T[id].d); T[id].w = w; T[id].h = h; T[id].d = malloc(w * h * 4); memcpy(T[id].d, rgba, w * h * 4);
}

void begin(int w, int h, const uint8_t *bg, const float *camera, const float *env, const float *lights, int nl) {
    if (w != W || h != H) { free(img); free(zb); W = w; H = h; img = malloc(W * H * 3); zb = malloc(W * H * 4); }
    memcpy(img, bg, W * H * 3);
    for (int i = 0; i < W * H; i++) zb[i] = 0;
    // camera: pos(3) yaw pitch roll fovDeg
    cam[0] = camera[0]; cam[1] = camera[1]; cam[2] = camera[2];
    float yaw = camera[3], pit = camera[4], rol = camera[5];
    float cy = cosf(yaw), sy = sinf(yaw), cp = cosf(pit), sp = sinf(pit);
    fwd[0] = sy * cp; fwd[1] = sp; fwd[2] = cy * cp;                 // yaw 0 = mira hacia +z
    float wu[3] = {0, 1, 0};
    // derecha = fwd x up
    rgt[0] = fwd[1] * wu[2] - fwd[2] * wu[1]; rgt[1] = fwd[2] * wu[0] - fwd[0] * wu[2]; rgt[2] = fwd[0] * wu[1] - fwd[1] * wu[0];
    float n = sqrtf(rgt[0]*rgt[0] + rgt[1]*rgt[1] + rgt[2]*rgt[2]); for (int i = 0; i < 3; i++) rgt[i] /= n;
    up[0] = rgt[1]*fwd[2] - rgt[2]*fwd[1]; up[1] = rgt[2]*fwd[0] - rgt[0]*fwd[2]; up[2] = rgt[0]*fwd[1] - rgt[1]*fwd[0];
    float cr = cosf(rol), sr = sinf(rol), r2[3], u2[3];
    for (int i = 0; i < 3; i++) { r2[i] = rgt[i] * cr + up[i] * sr; u2[i] = up[i] * cr - rgt[i] * sr; }
    memcpy(rgt, r2, 12); memcpy(up, u2, 12);
    focal = (H * 0.5f) / tanf(camera[6] * 0.5f * 3.14159265f / 180.f);
    // env: amb(3) fog(3) fogd sundir(3) suncol(3)
    memcpy(amb, env, 12); memcpy(fogc, env + 3, 12); fogd = env[6]; memcpy(sund, env + 7, 12); memcpy(sunc, env + 10, 12);
    NL = nl; for (int i = 0; i < nl; i++) { memcpy(L[i].p, lights + i * 7, 12); memcpy(L[i].c, lights + i * 7 + 3, 12); L[i].r = lights[i * 7 + 6]; }
}

typedef struct { float x, y, z; float u, v; float l[3]; } V;  // z = profundidad cámara

static const float bayer[16] = {0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5};

static void tri(const V *a, const V *b, const V *c, const Box *bx, int tw, int th, const uint8_t *td, const uint8_t *tdb, float ur[4]) {
    float area = (b->x - a->x) * (c->y - a->y) - (b->y - a->y) * (c->x - a->x);
    if (fabsf(area) < 1e-6f) return;
    int minx = (int)floorf(fminf(a->x, fminf(b->x, c->x))), maxx = (int)ceilf(fmaxf(a->x, fmaxf(b->x, c->x)));
    int miny = (int)floorf(fminf(a->y, fminf(b->y, c->y))), maxy = (int)ceilf(fmaxf(a->y, fmaxf(b->y, c->y)));
    if (minx < 0) minx = 0; if (miny < 0) miny = 0; if (maxx > W - 1) maxx = W - 1; if (maxy > H - 1) maxy = H - 1;
    if (minx > maxx || miny > maxy) return;
    float iza = 1.f / a->z, izb = 1.f / b->z, izc = 1.f / c->z;
    float ia = 1.f / area;
    int wrap = bx->flags & 4, atest = bx->flags & 1;
    float umin = fminf(ur[0], ur[2]), umax = fmaxf(ur[0], ur[2]), vmin = fminf(ur[1], ur[3]), vmax = fmaxf(ur[1], ur[3]);
    for (int y = miny; y <= maxy; y++) {
        float py = y + 0.5f;
        for (int x = minx; x <= maxx; x++) {
            float px = x + 0.5f;
            float w0 = ((b->x - px) * (c->y - py) - (b->y - py) * (c->x - px)) * ia;
            float w1 = ((c->x - px) * (a->y - py) - (c->y - py) * (a->x - px)) * ia;
            float w2 = 1.f - w0 - w1;
            if (w0 < 0 || w1 < 0 || w2 < 0) continue;
            float iz = w0 * iza + w1 * izb + w2 * izc;
            int idx = y * W + x;
            if (iz <= zb[idx]) continue;
            if (bx->alpha < 0.999f && bayer[(y & 3) * 4 + (x & 3)] / 16.f >= bx->alpha) continue;
            float zz = 1.f / iz;
            float u = (w0 * a->u * iza + w1 * b->u * izb + w2 * c->u * izc) * zz;
            float v = (w0 * a->v * iza + w1 * b->v * izb + w2 * c->v * izc) * zz;
            int tu, tv;
            if (wrap) { tu = ((int)floorf(u) % tw + tw) % tw; tv = ((int)floorf(v) % th + th) % th; }
            else {
                if (u < umin) u = umin; if (u > umax - 0.001f) u = umax - 0.001f;
                if (v < vmin) v = vmin; if (v > vmax - 0.001f) v = vmax - 0.001f;
                tu = (int)u; tv = (int)v; if (tu >= tw) tu = tw - 1; if (tv >= th) tv = th - 1; if (tu < 0) tu = 0; if (tv < 0) tv = 0;
            }
            const uint8_t *t = td + (tv * tw + tu) * 4;
            if (atest && t[3] < 128) continue;
            float r = t[0], g = t[1], bb = t[2];
            if (tdb && bx->mix > 0) {
                const uint8_t *t2 = tdb + (tv * tw + tu) * 4;
                if (t2[3] >= 128 || !atest) { r += (t2[0] - r) * bx->mix; g += (t2[1] - g) * bx->mix; bb += (t2[2] - bb) * bx->mix; }
            }
            float lr = (w0 * a->l[0] * iza + w1 * b->l[0] * izb + w2 * c->l[0] * izc) * zz;
            float lg = (w0 * a->l[1] * iza + w1 * b->l[1] * izb + w2 * c->l[1] * izc) * zz;
            float lb = (w0 * a->l[2] * iza + w1 * b->l[2] * izb + w2 * c->l[2] * izc) * zz;
            r *= lr * bx->tint[0]; g *= lg * bx->tint[1]; bb *= lb * bx->tint[2];
            float f = 1.f - expf(-zz * fogd);
            r += (fogc[0] - r) * f; g += (fogc[1] - g) * f; bb += (fogc[2] - bb) * f;
            uint8_t *o = img + idx * 3;
            o[0] = r > 255 ? 255 : (r < 0 ? 0 : (uint8_t)r);
            o[1] = g > 255 ? 255 : (g < 0 ? 0 : (uint8_t)g);
            o[2] = bb > 255 ? 255 : (bb < 0 ? 0 : (uint8_t)bb);
            zb[idx] = iz;
        }
    }
}

static const float NEAR = 1.0f;

static void face(const Box *bx, int f) {
    const float *uv = bx->uv[f];
    if (uv[0] < 0) return;
    const float *lo = bx->lo, *hi = bx->hi;
    float c[4][3];   // esquinas en orden: (u0,v0) (u1,v0) (u1,v1) (u0,v1)
    switch (f) {
    case 4: { float q[4][3] = {{lo[0],hi[1],hi[2]},{hi[0],hi[1],hi[2]},{hi[0],lo[1],hi[2]},{lo[0],lo[1],hi[2]}}; memcpy(c,q,48); } break; // frente +z
    case 5: { float q[4][3] = {{hi[0],hi[1],lo[2]},{lo[0],hi[1],lo[2]},{lo[0],lo[1],lo[2]},{hi[0],lo[1],lo[2]}}; memcpy(c,q,48); } break; // atrás
    case 1: { float q[4][3] = {{lo[0],hi[1],lo[2]},{lo[0],hi[1],hi[2]},{lo[0],lo[1],hi[2]},{lo[0],lo[1],lo[2]}}; memcpy(c,q,48); } break; // -x
    case 0: { float q[4][3] = {{hi[0],hi[1],hi[2]},{hi[0],hi[1],lo[2]},{hi[0],lo[1],lo[2]},{hi[0],lo[1],hi[2]}}; memcpy(c,q,48); } break; // +x
    case 2: { float q[4][3] = {{lo[0],hi[1],lo[2]},{hi[0],hi[1],lo[2]},{hi[0],hi[1],hi[2]},{lo[0],hi[1],hi[2]}}; memcpy(c,q,48); } break; // arriba
    default:{ float q[4][3] = {{lo[0],lo[1],hi[2]},{hi[0],lo[1],hi[2]},{hi[0],lo[1],lo[2]},{lo[0],lo[1],lo[2]}}; memcpy(c,q,48); } break; // abajo
    }
    const float *m = bx->m;
    float wpt[4][3];
    for (int i = 0; i < 4; i++) for (int k = 0; k < 3; k++) wpt[i][k] = m[k*4] * c[i][0] + m[k*4+1] * c[i][1] + m[k*4+2] * c[i][2] + m[k*4+3];
    // normal
    float e1[3], e2[3], nn[3];
    for (int k = 0; k < 3; k++) { e1[k] = wpt[1][k] - wpt[0][k]; e2[k] = wpt[3][k] - wpt[0][k]; }
    nn[0] = e2[1]*e1[2] - e2[2]*e1[1]; nn[1] = e2[2]*e1[0] - e2[0]*e1[2]; nn[2] = e2[0]*e1[1] - e2[1]*e1[0];
    float nl = sqrtf(nn[0]*nn[0] + nn[1]*nn[1] + nn[2]*nn[2]); if (nl < 1e-9f) return;
    for (int k = 0; k < 3; k++) nn[k] /= nl;
    float tc[3] = {cam[0]-wpt[0][0], cam[1]-wpt[0][1], cam[2]-wpt[0][2]};
    float facing = tc[0]*nn[0] + tc[1]*nn[1] + tc[2]*nn[2];
    if (facing <= 0 && !(bx->flags & 2)) return;
    if (facing <= 0) for (int k = 0; k < 3; k++) nn[k] = -nn[k];
    float u4[4] = {uv[0], uv[2], uv[2], uv[0]}, v4[4] = {uv[1], uv[1], uv[3], uv[3]};
    if (bx->flags & 4) { // repetir: uv en unidades del mundo
        float lu = sqrtf(e1[0]*e1[0]+e1[1]*e1[1]+e1[2]*e1[2]), lv = sqrtf(e2[0]*e2[0]+e2[1]*e2[1]+e2[2]*e2[2]);
        u4[0] = uv[0]; u4[1] = uv[0] + lu * uv[2]; u4[2] = u4[1]; u4[3] = uv[0];
        v4[0] = uv[1]; v4[1] = uv[1]; v4[2] = uv[1] + lv * uv[3]; v4[3] = v4[2];
    }
    V vv[4];
    for (int i = 0; i < 4; i++) {
        float lr, lg, lb;
        if (bx->flags & 8) { lr = lg = lb = 1.f; }
        else {
            float sh = 1.f;   // sombreado tipo Minecraft por cara
            if (fabsf(nn[1]) > 0.7f) sh = nn[1] > 0 ? 1.0f : 0.5f; else sh = fabsf(nn[0]) > fabsf(nn[2]) ? 0.6f : 0.8f;
            lr = amb[0] * sh; lg = amb[1] * sh; lb = amb[2] * sh;
            float d = -(nn[0]*sund[0] + nn[1]*sund[1] + nn[2]*sund[2]); if (d > 0) { lr += sunc[0]*d; lg += sunc[1]*d; lb += sunc[2]*d; }
            for (int j = 0; j < NL; j++) {
                float dx = L[j].p[0]-wpt[i][0], dy = L[j].p[1]-wpt[i][1], dz = L[j].p[2]-wpt[i][2];
                float dist = sqrtf(dx*dx+dy*dy+dz*dz) + 1e-3f;
                if (dist > L[j].r) continue;
                float at = 1.f - dist / L[j].r; at *= at;
                float lam = (dx*nn[0]+dy*nn[1]+dz*nn[2]) / dist; lam = 0.35f + 0.65f * (lam > 0 ? lam : 0);
                lr += L[j].c[0]*at*lam; lg += L[j].c[1]*at*lam; lb += L[j].c[2]*at*lam;
            }
            lr += bx->emit; lg += bx->emit; lb += bx->emit;
        }
        float rx = wpt[i][0]-cam[0], ry = wpt[i][1]-cam[1], rz = wpt[i][2]-cam[2];
        vv[i].x = rx*rgt[0]+ry*rgt[1]+rz*rgt[2];
        vv[i].y = rx*up[0]+ry*up[1]+rz*up[2];
        vv[i].z = rx*fwd[0]+ry*fwd[1]+rz*fwd[2];
        vv[i].u = u4[i]; vv[i].v = v4[i]; vv[i].l[0] = lr; vv[i].l[1] = lg; vv[i].l[2] = lb;
    }
    // recorte contra el plano cercano
    V out[8]; int no = 0;
    for (int i = 0; i < 4; i++) {
        V *A = &vv[i], *B = &vv[(i+1)%4];
        int ina = A->z >= NEAR, inb = B->z >= NEAR;
        if (ina) out[no++] = *A;
        if (ina != inb) {
            float t = (NEAR - A->z) / (B->z - A->z); V r;
            r.x = A->x + (B->x-A->x)*t; r.y = A->y + (B->y-A->y)*t; r.z = NEAR; r.u = A->u + (B->u-A->u)*t; r.v = A->v + (B->v-A->v)*t;
            for (int k = 0; k < 3; k++) r.l[k] = A->l[k] + (B->l[k]-A->l[k])*t;
            out[no++] = r;
        }
    }
    if (no < 3) return;
    for (int i = 0; i < no; i++) { float iz = 1.f / out[i].z; out[i].x = W*0.5f + out[i].x*focal*iz; out[i].y = H*0.5f - out[i].y*focal*iz; }
    int tid = bx->tex; const uint8_t *td = T[tid].d; const uint8_t *tdb = bx->texb >= 0 ? T[bx->texb].d : 0;
    float ur[4] = {uv[0], uv[1], uv[2], uv[3]};
    for (int i = 1; i + 1 < no; i++) tri(&out[0], &out[i], &out[i+1], bx, T[tid].w, T[tid].h, td, tdb, ur);
}

void draw(const Box *boxes, int n) {
    for (int b = 0; b < n; b++) for (int f = 0; f < 6; f++) face(&boxes[b], f);
}

void finish(uint8_t *out) { memcpy(out, img, W * H * 3); }
void depth(float *out) { memcpy(out, zb, W * H * 4); }
