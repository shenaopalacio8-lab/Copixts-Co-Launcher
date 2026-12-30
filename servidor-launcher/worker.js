/**
 * Copixts Co. — servidor del launcher (Cloudflare Worker + KV, gratis).
 *
 *  Launcher:
 *    GET  /launcher/config.json        configuración (mantenimiento, cuentas, skins)
 *    GET  /launcher/instancias.json    eventos (versión, servidor, archivos)
 *    GET  /launcher/noticias.json      noticias de la pantalla principal
 *  Página web (con CORS, para copixts-co.pages.dev):
 *    GET  /launcher/estado.json        servidor en línea y jugadores (sin la dirección), caché 60 s
 *    GET  /launcher/youtube.json       últimos videos del canal de YouTube, caché 30 min
 *  Panel de administración:
 *    GET  /admin                       página para editar noticias y mantenimiento
 *    GET/PUT /api/<config|instancias|noticias>   (requiere ADMIN_KEY)
 *    GET  /api/skins                   lista de skins subidas (requiere ADMIN_KEY)
 *    GET/PUT /api/respaldo             todo junto (config, instancias, noticias) para respaldar o restaurar
 *    GET  /grande/<sha1>               archivo de más de 25 MB: une sus pedazos guardados en Cloudflare Pages
 *    GET  /api/fallos                  informes de fallos recibidos (requiere ADMIN_KEY)
 *    GET/DELETE /api/fallos/<id>       ver o borrar un informe; DELETE /api/fallos borra todos
 *  Informes de fallos (los envía el launcher solo cuando el juego se cierra inesperadamente):
 *    POST /fallos                      { jugador, version, so, ram, codigo, diagnostico, informe }
 *  Skins de jugadores no premium:
 *    GET  /skins/<nombre>.png | .json
 *    POST /skins/<nombre>   { token, slim, png(base64) }
 *    DELETE /skins/<nombre> (dueño con su token, o staff con ADMIN_KEY)
 */
import configBase from './predeterminado/config.json';
import instanciasBase from './predeterminado/instancias.json';
import noticiasBase from './predeterminado/noticias.json';
import ADMIN_HTML from './admin.html';

const NAME = /^[A-Za-z0-9_]{3,16}$/;
const BASES = { config: configBase, instancias: instanciasBase, noticias: noticiasBase };

const json = (data, status = 200, extra = {}) => new Response(JSON.stringify(data, null, 2), {
    status, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', ...extra }
});

async function sha256(text) {
    const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
    return [...new Uint8Array(buf)].map(b => b.toString(16).padStart(2, '0')).join('');
}

async function isAdmin(request, env) {
    if (!env.ADMIN_KEY) return false;
    const auth = request.headers.get('Authorization') || '';
    const given = auth.startsWith('Bearer ') ? auth.slice(7) : '';
    if (!given) return false;
    // anti fuerza bruta: 10 claves equivocadas seguidas desde la misma IP = bloqueada 15 minutos
    const ip = request.headers.get('CF-Connecting-IP') || 'desconocida';
    // (el panel hace varias peticiones a la vez con la misma clave: solo cuenta cada clave equivocada DISTINTA)
    const rl = `rl:admin:${ip}`;
    const reg = (await env.DATOS.get(rl, 'json')) || { n: 0, ultima: '' };
    if (reg.n >= 10) return false;
    const h = await sha256(given);
    const ok = h === (await sha256(env.ADMIN_KEY));
    if (!ok && reg.ultima !== h) await env.DATOS.put(rl, JSON.stringify({ n: reg.n + 1, ultima: h }), { expirationTtl: 900 });
    return ok;
}

// para las rutas /api: null si la clave es buena; si no, la respuesta de error (con aviso claro si está bloqueada)
async function sinPermiso(request, env) {
    if (await isAdmin(request, env)) return null;
    const ip = request.headers.get('CF-Connecting-IP') || 'desconocida';
    const reg = (await env.DATOS.get(`rl:admin:${ip}`, 'json')) || { n: 0 };
    if (reg.n >= 10) return json({ error: 'Demasiadas claves equivocadas desde esta conexión. Espera 15 minutos.' }, 429);
    return json({ error: 'Clave incorrecta' }, 401);
}

async function readDoc(env, name, origin) {
    const stored = await env.DATOS.get(`doc:${name}`, 'json');
    const doc = stored ?? structuredClone(BASES[name]);
    if (name === 'config' && !doc.skinServer) doc.skinServer = origin; // las skins viven en este mismo servidor
    return doc;
}

// Lo que piden el launcher y la página web. Si la base de datos de Cloudflare falla o se acaba su cupo diario, se entrega
// la última copia buena en vez de un error (30/12/2026): el día del evento nadie se queda sin entrar por eso.
// El panel NO usa esto: ahí un dato viejo se podría guardar encima del bueno.
const COPIAS = {};
async function docPublico(env, ctx, name, origin) {
    const clave = new Request(`${origin}/_copia/${name}`);
    try {
        const doc = await readDoc(env, name, origin);
        const texto = JSON.stringify(doc);
        if (COPIAS[name]?.texto !== texto || Date.now() - COPIAS[name].ms > 3600000) {
            COPIAS[name] = { texto, ms: Date.now() };
            ctx.waitUntil(caches.default.put(clave, new Response(texto, { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'public, max-age=604800' } })).catch(() => {}));
        }
        return doc;
    } catch (e) {
        console.error(`KV no respondió (${name}):`, e);
        if (COPIAS[name]) return JSON.parse(COPIAS[name].texto);
        const r = await caches.default.match(clave).catch(() => null);
        if (r) return r.json();
        throw e;                                                  // el launcher usa entonces su propia copia
    }
}

function validDoc(name, doc) {
    if (name === 'noticias') {
        if (!Array.isArray(doc)) return 'Las noticias deben ser una lista.';
        for (const n of doc) if (typeof n?.title !== 'string' || typeof n?.content !== 'string') return 'Cada noticia necesita título y texto.';
        return null;
    }
    if (typeof doc !== 'object' || doc === null || Array.isArray(doc)) return 'Formato no válido.';
    if (name === 'config') {
        if (!(doc.online === 'both' || typeof doc.online === 'boolean' || /^https?:\/\//.test(doc.online || ''))) return 'El tipo de cuentas no es válido.';
        const ev = doc.evento;
        if (ev !== undefined && ev !== null) {
            if (typeof ev !== 'object' || Array.isArray(ev)) return 'Los datos del evento no son válidos.';
            if (ev.inicio && isNaN(new Date(ev.inicio).getTime())) return 'La fecha del evento no es válida.';
            if (ev.activo && !ev.inicio) return 'Falta la fecha del evento.';
            for (const k of ['exentos', 'reglas', 'participantes']) if (ev[k] !== undefined && (!Array.isArray(ev[k]) || ev[k].some(x => typeof x !== 'string'))) return `La lista "${k}" del evento no es válida.`;
        }
    }
    if (name === 'instancias') {
        for (const [k, v] of Object.entries(doc)) {
            if (typeof v !== 'object' || !v) return `La instancia ${k} no es válida.`;
            if (!v.loader?.minecraft_version || !v.loader?.loader_type) return `A la instancia ${k} le falta la versión de Minecraft o el tipo de loader.`;
        }
        if (!Object.keys(doc).length) return 'Tiene que haber al menos una instancia: sin ella nadie podría jugar.';
    }
    return null;
}

function checkPng(bytes) {
    const sig = [137, 80, 78, 71, 13, 10, 26, 10];
    if (bytes.length < 33 || bytes.length > 64 * 1024) return 'La skin pesa demasiado o está vacía.';
    for (let i = 0; i < 8; i++) if (bytes[i] !== sig[i]) return 'El archivo no es un PNG.';
    const dv = new DataView(bytes.buffer, bytes.byteOffset);
    const w = dv.getUint32(16), h = dv.getUint32(20);
    if (w !== 64 || (h !== 64 && h !== 32)) return `La skin debe medir 64x64 (mide ${w}x${h}).`;
    return null;
}

async function skins(request, env, url) {
    const m = url.pathname.match(/^\/skins\/([^/.]+)(\.png|\.json)?$/);
    if (!m) return json({ error: 'No encontrado' }, 404);
    const name = decodeURIComponent(m[1]);
    if (!NAME.test(name)) return json({ error: 'Nombre no válido' }, 400);
    const key = name.toLowerCase();

    if (request.method === 'GET') {
        if (m[2] === '.png') {
            const png = await env.DATOS.get(`png:${key}`, 'arrayBuffer');
            if (!png) return new Response('No hay skin', { status: 404, headers: { 'Cache-Control': 'no-store', ...CORS } });
            return new Response(png, { headers: { 'Content-Type': 'image/png', 'Cache-Control': 'public, max-age=60', 'X-Content-Type-Options': 'nosniff', ...CORS } });   // CORS: la web pinta las caras de los participantes
        }
        const meta = await env.DATOS.get(`meta:${key}`, 'json');
        if (!meta) return json({ error: 'No hay skin' }, 404, CORS);
        return json({ slim: !!meta.slim, updated: meta.updated }, 200, CORS);
    }
    if (request.method === 'POST' && !m[2]) {
        let body;
        try { body = await request.json(); } catch { return json({ error: 'Datos no válidos' }, 400); }
        if (typeof body.token !== 'string' || body.token.length < 32 || body.token.length > 200) return json({ error: 'Falta el token' }, 400);
        // SIN límite por conexión (IP): varios amigos en la misma casa/red se bloqueaban entre ellos (27/12/2026).
        let bytes;
        try { bytes = Uint8Array.from(atob(String(body.png || '')), c => c.charCodeAt(0)); } catch { return json({ error: 'El archivo no es un PNG.' }, 400); }
        const bad = checkPng(bytes);
        if (bad) return json({ error: bad }, 400);
        // nombres del staff/premium protegidos: nadie puede subir una skin con ellos para hacerse pasar por ellos
        // (CustomSkinLoader mira primero este servidor). Lista en config.json -> "skinsReservadas".
        const cfg = await readDoc(env, 'config', url.origin);
        const reservadas = (Array.isArray(cfg.skinsReservadas) ? cfg.skinsReservadas : ['Copixts_By']).map(n => String(n).toLowerCase());
        if (reservadas.includes(key)) return json({ error: 'Ese nombre está reservado (cuenta premium del staff).' }, 403);
        const meta = await env.DATOS.get(`meta:${key}`, 'json');
        const hash = await sha256(body.token);
        if (meta && meta.tokenHash !== hash) return json({ error: 'Ese nombre ya tiene una skin guardada desde otro launcher (otra PC o una reinstalación). Pide al staff que la borre en el panel y vuelve a guardarla.' }, 403);
        // la misma skin otra vez: no se escribe nada (el plan gratis de Cloudflare deja 1.000 escrituras al día para todo)
        const huella = await sha256(String(body.png));
        if (meta && meta.huella === huella && !!meta.slim === !!body.slim) return json({ ok: true, igual: true });
        // tope de todos juntos (no por persona): si alguien subiera skins sin parar gastaría el cupo del día y el panel no podría guardar
        const dia = `rl:skins:${Math.floor(Date.now() / 86400000)}`, hoy = parseInt(await env.DATOS.get(dia) || '0', 10);
        if (hoy >= 250) return json({ error: 'Hoy ya se subieron muchas skins. Prueba otra vez mañana.' }, 429);
        await env.DATOS.put(`png:${key}`, bytes);
        await env.DATOS.put(`meta:${key}`, JSON.stringify({ tokenHash: hash, slim: !!body.slim, updated: Date.now(), huella }));
        await env.DATOS.put(dia, String(hoy + 1), { expirationTtl: 172800 });
        return json({ ok: true });
    }
    if (request.method === 'DELETE' && !m[2]) {
        const auth = request.headers.get('Authorization') || '';
        const meta = await env.DATOS.get(`meta:${key}`, 'json');
        const owner = meta && auth.startsWith('Token ') && meta.tokenHash === await sha256(auth.slice(6));
        if (!owner && !(await isAdmin(request, env))) return json({ error: 'Sin permiso' }, 403);
        await env.DATOS.delete(`png:${key}`);
        await env.DATOS.delete(`meta:${key}`);
        return json({ ok: true });
    }
    return json({ error: 'Método no permitido' }, 405);
}

// ---------- Para la página web ----------
const CORS = { 'Access-Control-Allow-Origin': '*' };
const CANAL_YOUTUBE = 'UCq2MPWh2UGYzwIyC-VV9p3A'; // @Copixts_ (se puede cambiar con "youtubeCanal" en config)

async function cacheado(request, ctx, segundos, generar) {
    const u = new URL(request.url);
    const clave = new Request(u.origin + u.pathname);
    const cache = caches.default;
    const hit = await cache.match(clave);
    if (hit) return hit;
    const datos = await generar();
    const r = new Response(JSON.stringify(datos), {
        headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': `public, max-age=${segundos}`, ...CORS }
    });
    ctx.waitUntil(cache.put(clave, r.clone()));
    return r;
}

// Se consulta desde aquí para que la página web no tenga que llevar la dirección del servidor. OJO: la dirección
// (el túnel de playit) SÍ es pública en /launcher/instancias.json porque el launcher la necesita para conectar a los
// jugadores; es la misma que se reparte para jugar. Lo que nunca se publica es la IP de la casa (playit la oculta).
async function estadoServidor(env, origin) {
    const inst = await readDoc(env, 'instancias', origin).catch(() => COPIAS.instancias ? JSON.parse(COPIAS.instancias.texto) : {});
    const s = Object.values(inst)[0]?.status || {};
    if (!s.ip) return { online: false, configurado: false };
    const host = s.port && s.port != 25565 ? `${s.ip}:${s.port}` : s.ip;
    try {
        const r = await fetch('https://api.mcsrvstat.us/3/' + encodeURIComponent(host), { headers: { 'User-Agent': 'CopixtsCo-Launcher (copixts-co.pages.dev)' } });
        const d = await r.json();
        return { online: !!d.online, jugadores: d.players?.online ?? 0, max: d.players?.max ?? 0, nombre: s.nameServer || 'Biohazard', comprobado: Date.now() };
    } catch (e) { return { online: null, comprobado: Date.now() }; }
}

const desentidad = s => String(s || '').replace(/&quot;/g, '"').replace(/&#39;|&apos;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
export function parsearFeed(xml, max = 6) {
    const out = [];
    for (const m of xml.matchAll(/<entry>([\s\S]*?)<\/entry>/g)) {
        const e = m[1];
        const id = (e.match(/<yt:videoId>([^<]+)<\/yt:videoId>/) || [])[1];
        if (!id || !/^[\w-]{11}$/.test(id)) continue;
        out.push({
            id,
            titulo: desentidad((e.match(/<title>([^<]*)<\/title>/) || [])[1]),
            fecha: (e.match(/<published>([^<]+)<\/published>/) || [])[1] || null,
            corto: /youtube\.com\/shorts\//.test(e)
        });
        if (out.length >= max) break;
    }
    return out;
}
async function videosYoutube(env, origin) {
    const cfg = await readDoc(env, 'config', origin).catch(() => ({}));
    const canal = /^UC[\w-]{22}$/.test(cfg.youtubeCanal || '') ? cfg.youtubeCanal : CANAL_YOUTUBE;
    try {
        const r = await fetch(`https://www.youtube.com/feeds/videos.xml?channel_id=${canal}`);
        if (!r.ok) return [];
        return parsearFeed(await r.text());
    } catch (e) { return []; }
}

// ---------- Informes de fallos ----------
// Se guardan 30 días. Clave "fallo:<tiempo invertido>-<azar>" para que la lista salga del más nuevo al más viejo;
// los datos básicos van en la metadata para listar sin leer cada informe.
const FALLO_TTL = 30 * 24 * 3600;
const MAX_INFORME = 200 * 1024;
const recorta = (v, n) => String(v ?? '').slice(0, n);

async function recibirFallo(request, env) {
    const ip = request.headers.get('CF-Connecting-IP') || 'desconocida';
    const rlKey = `rl:fallo:${ip}`;
    const usados = parseInt(await env.DATOS.get(rlKey) || '0', 10);
    if (usados >= 6) return json({ error: 'Demasiados informes seguidos; espera unos minutos.' }, 429);
    // tope global (por si llegan desde muchas IP): como mucho 120 informes por hora en total
    const hora = Math.floor(Date.now() / 3600000);
    const glKey = `rl:fallo:todos:${hora}`;
    const totalHora = parseInt(await env.DATOS.get(glKey) || '0', 10);
    if (totalHora >= 120) return json({ error: 'Demasiados informes ahora mismo; prueba más tarde.' }, 429);
    const largo = parseInt(request.headers.get('Content-Length') || '0', 10);
    if (largo > MAX_INFORME + 8192) return json({ error: 'Informe demasiado grande' }, 413);
    // se lee el cuerpo con tope REAL (no se confía en Content-Length)
    let texto;
    try { texto = await leerConTope(request, MAX_INFORME + 8192); } catch { return json({ error: 'Informe demasiado grande' }, 413); }
    let b;
    try { b = JSON.parse(texto); } catch { return json({ error: 'Datos no válidos' }, 400); }
    if (typeof b !== 'object' || !b || typeof b.informe !== 'string' || !b.informe.trim()) return json({ error: 'Falta el informe' }, 400);
    const fecha = Date.now();
    const id = `${String(9999999999999 - fecha).padStart(13, '0')}-${crypto.randomUUID().slice(0, 8)}`;
    const meta = {
        fecha,
        jugador: recorta(b.jugador, 32) || '?',
        version: recorta(b.version, 20),
        so: recorta(b.so, 60),
        ram: recorta(b.ram, 60),
        diagnostico: recorta(b.diagnostico, 180)
    };
    const doc = { ...meta, codigo: recorta(b.codigo, 40), informe: b.informe.slice(-MAX_INFORME) };
    await env.DATOS.put(`fallo:${id}`, JSON.stringify(doc), { expirationTtl: FALLO_TTL, metadata: meta });
    await env.DATOS.put(rlKey, String(usados + 1), { expirationTtl: 600 });
    await env.DATOS.put(glKey, String(totalHora + 1), { expirationTtl: 7200 });
    return json({ ok: true, id });
}
async function leerConTope(request, max) {
    if (!request.body) return '';
    const reader = request.body.getReader(), partes = []; let total = 0;
    for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        total += value.byteLength;
        if (total > max) { try { await reader.cancel(); } catch { } throw new Error('demasiado grande'); }
        partes.push(value);
    }
    const out = new Uint8Array(total); let o = 0;
    for (const p of partes) { out.set(p, o); o += p.byteLength; }
    return new TextDecoder().decode(out);
}

async function adminFallos(request, env, id) {
    if (request.method === 'GET' && !id) {
        const out = []; let cursor;
        do {
            const r = await env.DATOS.list({ prefix: 'fallo:', cursor });
            for (const k of r.keys) out.push({ id: k.name.slice(6), ...(k.metadata || {}) });
            cursor = r.list_complete ? null : r.cursor;
        } while (cursor && out.length < 300);
        return json(out);
    }
    if (request.method === 'GET') {
        const d = await env.DATOS.get(`fallo:${id}`, 'json');
        return d ? json(d) : json({ error: 'No encontrado (puede que ya se haya borrado)' }, 404);
    }
    if (request.method === 'DELETE' && id) { await env.DATOS.delete(`fallo:${id}`); return json({ ok: true }); }
    if (request.method === 'DELETE') {
        let borrados = 0, cursor;
        do {
            const r = await env.DATOS.list({ prefix: 'fallo:', cursor });
            for (const k of r.keys) { await env.DATOS.delete(k.name); borrados++; }
            cursor = r.list_complete ? null : r.cursor;
        } while (cursor);
        return json({ ok: true, borrados });
    }
    return json({ error: 'Método no permitido' }, 405);
}

// Archivos de más de 25 MB (límite de Cloudflare Pages): se guardan partidos en
// <ARCHIVOS_URL>/p/<sha1>.0, .1, ... con un índice <sha1>.json, y aquí se entregan unidos.
async function grande(sha, env, ctx, method) {
    const base = (env.ARCHIVOS_URL || 'https://copixts-archivos.pages.dev').replace(/\/+$/, '');
    const idx = await fetch(`${base}/p/${sha}.json`, { cf: { cacheTtl: 300 } });
    if (!idx.ok) return json({ error: 'No encontrado' }, 404);
    const info = await idx.json();
    if (method === 'HEAD') return new Response(null, { headers: { 'Content-Type': 'application/octet-stream', 'Content-Length': String(info.size) } });
    const { readable, writable } = new FixedLengthStream(info.size);
    ctx.waitUntil((async () => {
        try {
            for (let i = 0; i < info.parts; i++) {
                const r = await fetch(`${base}/p/${sha}.${i}`, { cf: { cacheEverything: true, cacheTtl: 86400 } });
                if (!r.ok) throw new Error(`Falta el pedazo ${i}`);
                await r.body.pipeTo(writable, { preventClose: true });
            }
            await writable.close();
        } catch (e) { await writable.abort(e); }
    })());
    return new Response(readable, { headers: { 'Content-Type': 'application/octet-stream', 'Cache-Control': 'public, max-age=86400' } });
}

// Cualquier fallo inesperado contesta un error claro en JSON (antes salía la página de error 1101 de Cloudflare)
export default {
    async fetch(request, env, ctx) {
        try { return await atender(request, env, ctx); }
        catch (e) {
            console.error('Error sin controlar:', e);
            return json({ error: 'El servidor del launcher tuvo un problema. Prueba otra vez en un momento.' }, 503, { ...CORS, 'Retry-After': '30' });
        }
    }
};

async function atender(request, env, ctx) {
        const url = new URL(request.url);
        const path = url.pathname.replace(/\/+$/, '') || '/';

        if (path === '/') return Response.redirect(`${url.origin}/admin`, 302);
        if (path === '/admin') return new Response(ADMIN_HTML, { headers: {
            'Content-Type': 'text/html; charset=utf-8',
            'Cache-Control': 'no-store',
            'X-Content-Type-Options': 'nosniff',
            'X-Frame-Options': 'DENY',                                  // nadie puede meter el panel dentro de otra página
            // solo puede hablar con lo que usa: aunque se colara código ajeno, no podría mandar la clave a otro sitio
            'Content-Security-Policy': "default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; " +
                "img-src 'self' data: blob: https://mc-heads.net; connect-src 'self' https://api.github.com https://api.mcsrvstat.us https://copixts-archivos.pages.dev; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
            'Strict-Transport-Security': 'max-age=31536000',
            'Permissions-Policy': 'camera=(), microphone=(), geolocation=()',
            'Referrer-Policy': 'no-referrer'
        } });

        const pub = path.match(/^\/launcher\/(config|instancias|noticias)\.json$/);
        if (pub && (request.method === 'GET' || request.method === 'HEAD')) return json(await docPublico(env, ctx, pub[1], url.origin), 200, CORS);
        if (path === '/launcher/estado.json' && request.method === 'GET') return cacheado(request, ctx, 60, () => estadoServidor(env, url.origin));
        if (path === '/launcher/youtube.json' && request.method === 'GET') return cacheado(request, ctx, 1800, () => videosYoutube(env, url.origin));

        if (path === '/fallos' && request.method === 'POST') return recibirFallo(request, env);
        const fa = path.match(/^\/api\/fallos(?:\/([0-9a-f-]{20,40}))?$/);
        if (fa) {
            { const no = await sinPermiso(request, env); if (no) return no; }
            return adminFallos(request, env, fa[1]);
        }

        if (path === '/api/skins' || path === '/api/respaldo') {
            { const no = await sinPermiso(request, env); if (no) return no; }
            if (path === '/api/skins' && request.method === 'GET') {
                const out = []; let cursor;
                do {
                    const r = await env.DATOS.list({ prefix: 'meta:', cursor });
                    for (const k of r.keys) out.push(k.name.slice(5));
                    cursor = r.list_complete ? null : r.cursor;
                } while (cursor && out.length < 1000);
                return json(out.sort());
            }
            if (path === '/api/respaldo' && request.method === 'GET') {
                const o = {};
                for (const n of ['config', 'instancias', 'noticias']) o[n] = await readDoc(env, n, url.origin);
                return json({ fecha: new Date().toISOString(), ...o });
            }
            if (path === '/api/respaldo' && request.method === 'PUT') {
                let doc;
                try { doc = await request.json(); } catch { return json({ error: 'JSON no válido' }, 400); }
                for (const n of ['config', 'instancias', 'noticias']) {
                    if (doc[n] === undefined) continue;
                    const bad = validDoc(n, doc[n]);
                    if (bad) return json({ error: `${n}: ${bad}` }, 400);
                }
                for (const n of ['config', 'instancias', 'noticias']) if (doc[n] !== undefined) await env.DATOS.put(`doc:${n}`, JSON.stringify(doc[n]));
                return json({ ok: true });
            }
            return json({ error: 'Método no permitido' }, 405);
        }

        const api = path.match(/^\/api\/(config|instancias|noticias)$/);
        if (api) {
            { const no = await sinPermiso(request, env); if (no) return no; }
            if (request.method === 'GET') return json(await readDoc(env, api[1], url.origin));
            if (request.method === 'PUT') {
                let doc;
                try { doc = await request.json(); } catch { return json({ error: 'JSON no válido' }, 400); }
                const bad = validDoc(api[1], doc);
                if (bad) return json({ error: bad }, 400);
                await env.DATOS.put(`doc:${api[1]}`, JSON.stringify(doc));
                return json({ ok: true });
            }
            return json({ error: 'Método no permitido' }, 405);
        }

        if (path.startsWith('/skins/')) return skins(request, env, url);
        const g = path.match(/^\/grande\/([0-9a-f]{40})$/);
        if (g && (request.method === 'GET' || request.method === 'HEAD')) return grande(g[1], env, ctx, request.method);
        return json({ error: 'No encontrado' }, 404);
}
