/**
 * Copixts Co. — skins.
 *  - Premium (Microsoft): la skin se lee de los servidores de Mojang.
 *  - No premium: el jugador elige un PNG en Ajustes → Skins; se guarda en el
 *    launcher y se sube al servidor de skins de Copixts Co. (config.json → "skinServer")
 *    para que los demás la vean dentro del juego con CustomSkinLoader.
 */
const nodeFetch = require('node-fetch');
const crypto = require('crypto');

let skinServer = '';
export function setSkinConfig(cfg) {
    skinServer = (cfg?.skinServer || '').replace(/\/+$/, '');
}
export function hasSkinServer() { return !!skinServer; }

export function isPremium(account) {
    return account?.meta?.type === 'Xbox';
}

async function toDataURL(url) {
    const res = await nodeFetch(url, { timeout: 8000 });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const buf = await res.buffer();
    return `data:image/png;base64,${buf.toString('base64')}`;
}

const validData = d => typeof d === 'string' && d.startsWith('data:image/png;base64,') && d.length > 60;

/** Skin premium desde Mojang (por UUID). */
export async function premiumSkin(account) {
    const own = account?.profile?.skins?.find(s => s.state === 'ACTIVE') || account?.profile?.skins?.[0];
    if (own && validData(own.base64)) return { data: own.base64, slim: own.variant === 'SLIM' };
    const uuid = (account?.uuid || account?.profile?.id || '').replace(/-/g, '');
    if (!uuid) return null;
    const res = await nodeFetch(`https://sessionserver.mojang.com/session/minecraft/profile/${uuid}`, { timeout: 8000 });
    if (!res.ok) return null;
    const json = await res.json();
    const prop = json.properties?.find(p => p.name === 'textures');
    if (!prop) return null;
    const tex = JSON.parse(Buffer.from(prop.value, 'base64').toString('utf8'));
    const skin = tex?.textures?.SKIN;
    if (!skin?.url) return null;
    return { data: await toDataURL(skin.url.replace('http://', 'https://')), slim: skin.metadata?.model === 'slim' };
}

/** Skin subida al servidor de skins de Copixts Co. */
export async function serverSkin(name) {
    if (!skinServer || !name) return null;
    try {
        const meta = await nodeFetch(`${skinServer}/skins/${encodeURIComponent(name)}.json`, { timeout: 6000 });
        if (!meta.ok) return null;
        const info = await meta.json();
        return { data: await toDataURL(`${skinServer}/skins/${encodeURIComponent(name)}.png?t=${info.updated || Date.now()}`), slim: !!info.slim };
    } catch { return null; }
}

/** Devuelve la skin que corresponde a una cuenta: { data, slim, source } o null. */
export async function resolveSkin(account) {
    try {
        if (isPremium(account)) {
            const s = await premiumSkin(account);
            if (s) return { ...s, source: 'premium' };
        }
        if (account?.customSkin && validData(account.customSkin.data)) return { ...account.customSkin, source: 'local' };
        if (!isPremium(account)) {
            const s = await serverSkin(account?.name);
            if (s) return { ...s, source: 'servidor' };
        }
    } catch (e) { console.warn('No se pudo cargar la skin', e); }
    return null;
}

export function loadImage(src) {
    return new Promise((resolve, reject) => {
        const img = new Image();
        img.onload = () => resolve(img);
        img.onerror = () => reject(new Error('Imagen no válida'));
        img.src = src;
    });
}

/** Comprueba que el PNG sea una skin de Minecraft (64x64 o 64x32). */
export async function validateSkin(dataURL) {
    const img = await loadImage(dataURL);
    if (img.width !== 64 || (img.height !== 64 && img.height !== 32)) {
        throw new Error(`La skin debe medir 64x64 píxeles (la tuya mide ${img.width}x${img.height}).`);
    }
    return img;
}

/** Detecta si una skin 64x64 es de brazos finos (slim). */
export async function guessSlim(dataURL) {
    const img = await loadImage(dataURL);
    if (img.height !== 64) return false;
    const c = document.createElement('canvas'); c.width = 64; c.height = 64;
    const ctx = c.getContext('2d'); ctx.drawImage(img, 0, 0);
    const px = ctx.getImageData(54, 20, 2, 12).data; // columna extra que solo usan los brazos clásicos
    for (let i = 3; i < px.length; i += 4) if (px[i] > 0) return false;
    return true;
}

/** Cabeza 8x8 (con la capa del sombrero). */
export async function headDataURL(dataURL) {
    const img = await loadImage(dataURL);
    const c = document.createElement('canvas'); c.width = 8; c.height = 8;
    const ctx = c.getContext('2d');
    ctx.drawImage(img, 8, 8, 8, 8, 0, 0, 8, 8);
    ctx.drawImage(img, 40, 8, 8, 8, 0, 0, 8, 8);
    return c.toDataURL();
}

/** Vista de cuerpo entero: frente y espalda, lado a lado. */
export async function bodyDataURL(dataURL, slim = false, scale = 10) {
    const img = await loadImage(dataURL);
    const legacy = img.height === 32;
    const aw = slim ? 3 : 4;
    const W = 16, H = 32, GAP = 6;
    const c = document.createElement('canvas');
    c.width = (W * 2 + GAP) * scale; c.height = H * scale;
    const ctx = c.getContext('2d');
    ctx.imageSmoothingEnabled = false;

    const part = (sx, sy, w, h, dx, dy, ox, mirror) => {
        const x = (ox + dx) * scale, y = dy * scale;
        if (mirror) {
            ctx.save(); ctx.translate(x + w * scale, y); ctx.scale(-1, 1);
            ctx.drawImage(img, sx, sy, w, h, 0, 0, w * scale, h * scale); ctx.restore();
        } else ctx.drawImage(img, sx, sy, w, h, x, y, w * scale, h * scale);
    };
    const draw = (ox, back) => {
        const L = [];
        if (!back) {
            L.push([8, 8, 8, 8, 4, 0], [20, 20, 8, 12, 4, 8], [44, 20, aw, 12, 4 - aw, 8], [4, 20, 4, 12, 4, 20]);
            if (legacy) L.push([44, 20, aw, 12, 12, 8, true], [4, 20, 4, 12, 8, 20, true]);
            else L.push([36, 52, aw, 12, 12, 8], [20, 52, 4, 12, 8, 20]);
            for (const p of L) part(p[0], p[1], p[2], p[3], p[4], p[5], ox, p[6]);
            if (!legacy) for (const p of [[40, 8, 8, 8, 4, 0], [20, 36, 8, 12, 4, 8], [44, 36, aw, 12, 4 - aw, 8], [52, 52, aw, 12, 12, 8], [4, 36, 4, 12, 4, 20], [4, 52, 4, 12, 8, 20]]) part(...p, ox);
            else part(40, 8, 8, 8, 4, 0, ox);
        } else {
            const ab = slim ? 51 : 52, lb = slim ? 43 : 44;
            L.push([24, 8, 8, 8, 4, 0], [32, 20, 8, 12, 4, 8], [ab, 20, aw, 12, 12, 8], [12, 20, 4, 12, 8, 20]);
            if (legacy) L.push([ab, 20, aw, 12, 4 - aw, 8, true], [12, 20, 4, 12, 4, 20, true]);
            else L.push([lb, 52, aw, 12, 4 - aw, 8], [28, 52, 4, 12, 4, 20]);
            for (const p of L) part(p[0], p[1], p[2], p[3], p[4], p[5], ox, p[6]);
            if (!legacy) for (const p of [[56, 8, 8, 8, 4, 0], [32, 36, 8, 12, 4, 8], [ab, 36, aw, 12, 12, 8], [lb + 16, 52, aw, 12, 4 - aw, 8], [12, 36, 4, 12, 8, 20], [12, 52, 4, 12, 4, 20]]) part(...p, ox);
            else part(56, 8, 8, 8, 4, 0, ox);
        }
    };
    draw(0, false);
    draw(W + GAP, true);
    return c.toDataURL();
}

/** Sube la skin de un jugador no premium al servidor de skins. */
export async function uploadSkin(name, token, dataURL, slim) {
    if (!skinServer) throw new Error('Todavía no hay servidor de skins configurado.');
    const res = await nodeFetch(`${skinServer}/skins/${encodeURIComponent(name)}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ token, slim: !!slim, png: dataURL.split(',')[1] }),
        timeout: 15000
    });
    const json = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(json.error || `Error ${res.status}`);
    return json;
}

/** Clave de este launcher para un nombre no premium (se crea la primera vez). */
async function tokenDe(db, name) {
    const cfg = await db.readData('configClient');
    cfg.skinTokens = cfg.skinTokens || {};
    const key = name.toLowerCase();
    if (!cfg.skinTokens[key]) {
        cfg.skinTokens[key] = newToken();
        await db.updateData('configClient', cfg);
    }
    return cfg.skinTokens[key];
}

/** Sube la skin guardada de la cuenta y apunta que ya está en el servidor. Lanza un error si no se pudo. */
export async function publicarSkin(db, account) {
    const skin = account.customSkin;
    await uploadSkin(account.name, await tokenDe(db, account.name), skin.data, skin.slim);
    const actual = await db.readData('accounts', account.ID);
    if (actual?.customSkin?.data === skin.data) {
        actual.customSkin.subida = true;
        await db.updateData('accounts', actual, actual.ID);
    }
}

/** Reintenta las skins que se guardaron en el launcher pero no llegaron al servidor (sin molestar al jugador). */
let pendiente = null;
export function subirSkinPendiente(db) {
    if (pendiente) return pendiente;
    pendiente = (async () => {
        try {
            const cfg = await db.readData('configClient');
            const account = cfg?.account_selected ? await db.readData('accounts', cfg.account_selected) : null;
            if (!skinServer || !account || isPremium(account)) return;
            if (!validData(account.customSkin?.data) || account.customSkin.subida) return;
            await publicarSkin(db, account);
            console.log('[Skins] skin pendiente subida:', account.name);
        } catch (e) {
            console.warn('[Skins] sigue pendiente de subir:', e?.message || e);
        }
    })().finally(() => { pendiente = null; });
    return pendiente;
}

/** Quita del servidor la skin de un no premium (solo si se subió desde este launcher). */
export async function quitarSkinServidor(db, name) {
    if (!skinServer) return;
    const cfg = await db.readData('configClient');
    const token = cfg?.skinTokens?.[name.toLowerCase()];
    if (!token) return;
    const res = await nodeFetch(`${skinServer}/skins/${encodeURIComponent(name)}`, {
        method: 'DELETE', headers: { Authorization: `Token ${token}` }, timeout: 15000
    });
    if (!res.ok) throw new Error((await res.json().catch(() => ({}))).error || `Error ${res.status}`);
}

export function newToken() { return crypto.randomBytes(24).toString('hex'); }
