/**
 * Copixts Co.: utilidades propias del launcher
 *  - Modo PC de 8 GB (ajustes ligeros para PCs con poca RAM)
 *  - Reparar instalación (borra los archivos del evento y fuerza una revisión completa)
 *  - Cuenta regresiva / bloqueo de JUGAR hasta que empiece el evento
 *  - Envío automático de informes de fallos al panel de administración
 */
const fs = require('fs');
const path = require('path');
const os = require('os');

export const RAM_TOTAL_GB = os.totalmem() / 1024 ** 3;

// ---------- Carpetas ----------
export function carpetaDatos(appdataDir, dataDirectory) {
    return path.join(appdataDir, process.platform == 'darwin' ? dataDirectory : `.${dataDirectory}`);
}
export function carpetaJuego(appdataDir, dataDirectory, instancia) {
    return path.join(carpetaDatos(appdataDir, dataDirectory), 'instances', instancia);
}

// ---------- Modo PC de 8 GB ----------
// 'auto' (por defecto): se activa solo en PCs con 10 GB de RAM o menos.
export function modoLigero(configClient) {
    const m = configClient?.launcher_config?.modo_ligero || 'auto';
    if (m === 'on') return true;
    if (m === 'off') return false;
    return RAM_TOTAL_GB <= 10.5;
}

// Ajustes de video ligeros (options.txt de Minecraft 1.20.1)
export const AJUSTES_LIGEROS = {
    renderDistance: '6',
    simulationDistance: '5',
    graphicsMode: '0',            // rápido
    particles: '1',               // reducidas
    mipmapLevels: '0',
    entityDistanceScaling: '0.5',
    maxFps: '60',
    renderClouds: '"false"',
    biomeBlendRadius: '0',
    entityShadows: 'false'
};

export function parchearOpciones(archivo, cambios) {
    const lineas = fs.readFileSync(archivo, 'utf8').split(/\r?\n/);
    const pendientes = new Set(Object.keys(cambios));
    const nuevas = lineas.map(l => {
        const k = l.slice(0, l.indexOf(':'));
        if (l.includes(':') && pendientes.has(k)) { pendientes.delete(k); return `${k}:${cambios[k]}`; }
        return l;
    });
    while (nuevas.length && nuevas[nuevas.length - 1] === '') nuevas.pop();
    for (const k of pendientes) nuevas.push(`${k}:${cambios[k]}`);
    fs.writeFileSync(archivo, nuevas.join('\n') + '\n', 'utf8');
}

// Aplica los ajustes ligeros a la partida del jugador (o a las opciones por defecto si
// todavía no ha jugado nunca) y apaga los shaders. Devuelve el archivo tocado o null.
export function aplicarAjustesLigeros(gameDir) {
    let tocado = null;
    const opciones = path.join(gameDir, 'options.txt');
    const porDefecto = path.join(gameDir, 'config', 'defaultoptions', 'options.txt');
    try {
        if (fs.existsSync(opciones)) { parchearOpciones(opciones, AJUSTES_LIGEROS); tocado = opciones; }
        else if (fs.existsSync(porDefecto)) { parchearOpciones(porDefecto, AJUSTES_LIGEROS); tocado = porDefecto; }
    } catch (e) { console.warn('No se pudieron aplicar los ajustes ligeros', e); }
    try {
        const oculus = path.join(gameDir, 'config', 'oculus.properties');
        if (fs.existsSync(oculus)) fs.writeFileSync(oculus, fs.readFileSync(oculus, 'utf8').replace(/^enableShaders=true/m, 'enableShaders=false'));
    } catch (e) { }
    return tocado;
}

// ---------- Reparar instalación ----------
// Lo personal del jugador se conserva: opciones de video/controles, servidores, capturas,
// mundos, mapas, paquetes de texturas/shaders propios y los ajustes del micrófono.
const CONSERVAR = new Set([
    'options.txt', 'optionsof.txt', 'optionsshaders.txt', 'servers.dat', 'servers.dat_old',
    'saves', 'screenshots', 'resourcepacks', 'shaderpacks', 'schematics', 'xaero', 'journeymap',
    'emotes', 'informe-copixts.txt'
]);
const CONSERVAR_CONFIG = new Set(['voicechat']);

export function repararInstalacion(dataDir, gameDir) {
    const borrar = p => fs.rmSync(p, { recursive: true, force: true, maxRetries: 3, retryDelay: 300 });
    let borrados = 0;
    if (fs.existsSync(gameDir)) {
        for (const n of fs.readdirSync(gameDir)) {
            if (CONSERVAR.has(n)) continue;
            const p = path.join(gameDir, n);
            if (n === 'config' && fs.statSync(p).isDirectory()) {
                for (const c of fs.readdirSync(p)) if (!CONSERVAR_CONFIG.has(c)) { borrar(path.join(p, c)); borrados++; }
                continue;
            }
            borrar(p); borrados++;
        }
    }
    // Sin la caché de hashes, el próximo JUGAR revisa TODO (librerías, Java, assets) y vuelve a
    // bajar lo que esté dañado.
    borrar(path.join(dataDir, '.copixts-hash-cache.json'));
    return borrados;
}

// ---------- Evento: cuenta regresiva y bloqueo ----------
export function estadoEvento(cfg, nombreJugador) {
    const ev = cfg?.evento;
    if (!ev || !ev.activo || !ev.inicio) return null;
    const inicio = new Date(ev.inicio).getTime();
    if (isNaN(inicio)) return null;
    const falta = inicio - Date.now();
    const yo = String(nombreJugador || '').toLowerCase();
    const exento = (Array.isArray(ev.exentos) ? ev.exentos : []).some(n => String(n).trim().toLowerCase() === yo && yo);
    return {
        titulo: String(ev.titulo || 'El evento'),
        inicio, falta, exento,
        bloqueado: !!ev.bloquear && falta > 0 && !exento
    };
}

export function textoFalta(ms) {
    const s = Math.max(0, Math.floor(ms / 1000));
    const d = Math.floor(s / 86400), h = Math.floor(s % 86400 / 3600), m = Math.floor(s % 3600 / 60), seg = s % 60;
    const p = n => String(n).padStart(2, '0');
    return (d ? `${d}d ` : '') + `${p(h)}:${p(m)}:${p(seg)}`;
}

const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
export function fechaBonita(ms) {
    const d = new Date(ms);
    let h = d.getHours(); const ampm = h >= 12 ? 'p. m.' : 'a. m.'; h = h % 12 || 12;
    return `${d.getDate()} de ${MESES[d.getMonth()]} a las ${h}:${String(d.getMinutes()).padStart(2, '0')} ${ampm}`;
}

// ---------- Informes de fallos ----------
// Se envía solo cuando el juego se cierra inesperadamente. No incluye contraseñas ni tokens:
// es el mismo texto que el jugador puede ver con "Copiar informe".
export async function enviarInforme(servidor, datos) {
    if (!servidor || !/^https:\/\//.test(servidor)) throw new Error('sin servidor');
    const ctrl = new AbortController();
    const t = setTimeout(() => ctrl.abort(), 15000);
    try {
        const res = await fetch(`${servidor.replace(/\/+$/, '')}/fallos`, {
            method: 'POST', signal: ctrl.signal,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(datos)
        });
        const r = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(r.error || `HTTP ${res.status}`);
        return r.id;
    } finally { clearTimeout(t); }
}

// ---------- Servidor del evento en la lista de Multijugador (servers.dat) ----------
// JUGAR entra directo con Quick Play, pero ese modo NO guarda el servidor en la lista. Si la primera
// conexión falla (el servidor tarda en cargar, se corta el internet...), el juego te deja en la lista
// de servidores y no aparecía el del evento para volver a intentarlo. Esto lo añade arriba del todo.
// servers.dat es NBT sin comprimir: { servers: [ {name, ip, hidden?, acceptTextures?, icon?}, ... ] }
function nbtLeer(buf) {
    let o = 0;
    const u8 = () => buf.readUInt8(o++), i16 = () => { const v = buf.readInt16BE(o); o += 2; return v; };
    const i32 = () => { const v = buf.readInt32BE(o); o += 4; return v; };
    const str = () => { const n = buf.readUInt16BE(o); o += 2; const s = buf.toString('utf8', o, o + n); o += n; return s; };
    function valor(t) {
        switch (t) {
            case 1: return { t, v: buf.readInt8(o++) };
            case 2: return { t, v: i16() };
            case 3: return { t, v: i32() };
            case 4: { const v = buf.readBigInt64BE(o); o += 8; return { t, v }; }
            case 5: { const v = buf.readFloatBE(o); o += 4; return { t, v }; }
            case 6: { const v = buf.readDoubleBE(o); o += 8; return { t, v }; }
            case 7: { const n = i32(); const v = buf.subarray(o, o + n); o += n; return { t, v }; }
            case 8: return { t, v: str() };
            case 9: { const et = u8(), n = i32(), v = []; for (let i = 0; i < n; i++) v.push(valor(et)); return { t, et, v }; }
            case 10: { const v = {}; for (;;) { const ct = u8(); if (ct === 0) break; const k = str(); v[k] = valor(ct); } return { t, v }; }
            case 11: { const n = i32(), v = []; for (let i = 0; i < n; i++) v.push(i32()); return { t, v }; }
            case 12: { const n = i32(), v = []; for (let i = 0; i < n; i++) { v.push(buf.readBigInt64BE(o)); o += 8; } return { t, v }; }
            default: throw new Error('NBT: etiqueta desconocida ' + t);
        }
    }
    const t = u8(); str();
    return valor(t);
}
function nbtEscribir(raiz) {
    const partes = [];
    const b = (n, f) => { const x = Buffer.alloc(n); f(x); partes.push(x); };
    const str = s => { const d = Buffer.from(s, 'utf8'); b(2, x => x.writeUInt16BE(d.length)); partes.push(d); };
    function valor(n) {
        switch (n.t) {
            case 1: return b(1, x => x.writeInt8(n.v));
            case 2: return b(2, x => x.writeInt16BE(n.v));
            case 3: return b(4, x => x.writeInt32BE(n.v));
            case 4: return b(8, x => x.writeBigInt64BE(n.v));
            case 5: return b(4, x => x.writeFloatBE(n.v));
            case 6: return b(8, x => x.writeDoubleBE(n.v));
            case 7: b(4, x => x.writeInt32BE(n.v.length)); return partes.push(Buffer.from(n.v));
            case 8: return str(n.v);
            case 9: b(1, x => x.writeUInt8(n.v.length ? n.v[0].t : (n.et || 0))); b(4, x => x.writeInt32BE(n.v.length)); return n.v.forEach(valor);
            case 10: for (const [k, c] of Object.entries(n.v)) { b(1, x => x.writeUInt8(c.t)); str(k); valor(c); } return b(1, x => x.writeUInt8(0));
            case 11: b(4, x => x.writeInt32BE(n.v.length)); return n.v.forEach(i => b(4, x => x.writeInt32BE(i)));
            case 12: b(4, x => x.writeInt32BE(n.v.length)); return n.v.forEach(i => b(8, x => x.writeBigInt64BE(i)));
        }
    }
    b(1, x => x.writeUInt8(10)); str(''); valor(raiz);
    return Buffer.concat(partes);
}
export function asegurarServidorEnLista(gameDir, nombre, direccion) {
    if (!gameDir || !direccion) return false;
    const archivo = path.join(gameDir, 'servers.dat');
    let raiz = { t: 10, v: {} };
    try { if (fs.existsSync(archivo)) raiz = nbtLeer(fs.readFileSync(archivo)); }
    catch (e) { console.warn('servers.dat dañado, se crea de nuevo', e); raiz = { t: 10, v: {} }; }
    if (!raiz.v.servers || raiz.v.servers.t !== 9) raiz.v.servers = { t: 9, et: 10, v: [] };
    const lista = raiz.v.servers.v;
    const ipDe = s => (s.v.ip && s.v.ip.v || '').toLowerCase();
    const esNuestro = s => ipDe(s) === direccion.toLowerCase() || /^copixts co\./i.test(s.v.name && s.v.name.v || '');
    const i = lista.findIndex(esNuestro);
    if (i === 0 && ipDe(lista[0]) === direccion.toLowerCase() && lista[0].v.name.v === nombre) return false; // ya está bien
    const viejo = i >= 0 ? lista.splice(i, 1)[0] : null;
    for (let j = lista.length - 1; j >= 0; j--) if (esNuestro(lista[j])) lista.splice(j, 1); // duplicados
    const entrada = { t: 10, v: { name: { t: 8, v: nombre }, ip: { t: 8, v: direccion }, hidden: { t: 1, v: 0 } } };
    if (viejo && viejo.v.icon && ipDe(viejo) === direccion.toLowerCase()) entrada.v.icon = viejo.v.icon;
    lista.unshift(entrada);
    fs.mkdirSync(gameDir, { recursive: true });
    fs.writeFileSync(archivo, nbtEscribir(raiz));
    return true;
}
