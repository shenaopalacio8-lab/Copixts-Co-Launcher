/**
 * Copixts Co. — servidor del launcher (Cloudflare Worker + KV, gratis).
 *
 *  Launcher:
 *    GET  /launcher/config.json        configuración (mantenimiento, cuentas, skins)
 *    GET  /launcher/instancias.json    eventos (versión, servidor, archivos)
 *    GET  /launcher/noticias.json      noticias de la pantalla principal
 *  Panel de administración:
 *    GET  /admin                       página para editar noticias y mantenimiento
 *    GET/PUT /api/<config|instancias|noticias>   (requiere ADMIN_KEY)
 *    GET  /api/skins                   lista de skins subidas (requiere ADMIN_KEY)
 *    GET/PUT /api/respaldo             todo junto (config, instancias, noticias) para respaldar o restaurar
 *    GET  /grande/<sha1>               archivo de más de 25 MB: une sus pedazos guardados en Cloudflare Pages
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
    return (await sha256(given)) === (await sha256(env.ADMIN_KEY));
}

async function readDoc(env, name, origin) {
    const stored = await env.DATOS.get(`doc:${name}`, 'json');
    const doc = stored ?? structuredClone(BASES[name]);
    if (name === 'config' && !doc.skinServer) doc.skinServer = origin; // las skins viven en este mismo servidor
    return doc;
}

function validDoc(name, doc) {
    if (name === 'noticias') {
        if (!Array.isArray(doc)) return 'Las noticias deben ser una lista.';
        for (const n of doc) if (typeof n?.title !== 'string' || typeof n?.content !== 'string') return 'Cada noticia necesita título y texto.';
        return null;
    }
    if (typeof doc !== 'object' || doc === null || Array.isArray(doc)) return 'Formato no válido.';
    if (name === 'instancias') {
        for (const [k, v] of Object.entries(doc)) {
            if (typeof v !== 'object' || !v) return `La instancia ${k} no es válida.`;
            if (!v.loader?.minecraft_version || !v.loader?.loader_type) return `A la instancia ${k} le falta la versión de Minecraft o el tipo de loader.`;
        }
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
            if (!png) return new Response('No hay skin', { status: 404 });
            return new Response(png, { headers: { 'Content-Type': 'image/png', 'Cache-Control': 'public, max-age=60' } });
        }
        const meta = await env.DATOS.get(`meta:${key}`, 'json');
        if (!meta) return json({ error: 'No hay skin' }, 404);
        return json({ slim: !!meta.slim, updated: meta.updated });
    }
    if (request.method === 'POST' && !m[2]) {
        let body;
        try { body = await request.json(); } catch { return json({ error: 'Datos no válidos' }, 400); }
        if (typeof body.token !== 'string' || body.token.length < 32) return json({ error: 'Falta el token' }, 400);
        const bytes = Uint8Array.from(atob(body.png || ''), c => c.charCodeAt(0));
        const bad = checkPng(bytes);
        if (bad) return json({ error: bad }, 400);
        const meta = await env.DATOS.get(`meta:${key}`, 'json');
        const hash = await sha256(body.token);
        if (meta && meta.tokenHash !== hash) return json({ error: 'Ese nombre ya tiene una skin guardada desde otro launcher.' }, 403);
        await env.DATOS.put(`png:${key}`, bytes);
        await env.DATOS.put(`meta:${key}`, JSON.stringify({ tokenHash: hash, slim: !!body.slim, updated: Date.now() }));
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

export default {
    async fetch(request, env, ctx) {
        const url = new URL(request.url);
        const path = url.pathname.replace(/\/+$/, '') || '/';

        if (path === '/') return Response.redirect(`${url.origin}/admin`, 302);
        if (path === '/admin') return new Response(ADMIN_HTML, { headers: { 'Content-Type': 'text/html; charset=utf-8' } });

        const pub = path.match(/^\/launcher\/(config|instancias|noticias)\.json$/);
        if (pub && request.method === 'GET') return json(await readDoc(env, pub[1], url.origin));

        if (path === '/api/skins' || path === '/api/respaldo') {
            if (!(await isAdmin(request, env))) return json({ error: 'Clave incorrecta' }, 401);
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
            if (!(await isAdmin(request, env))) return json({ error: 'Clave incorrecta' }, 401);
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
};
