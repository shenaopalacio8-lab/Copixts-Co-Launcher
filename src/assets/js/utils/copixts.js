/**
 * Copixts Co.: utilidades propias del launcher
 *  - Modo rendimiento (ajustes ligeros para PCs con poca RAM)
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

// ---------- Modo rendimiento (antes "Modo PC de 8 GB") ----------
// 'auto' (por defecto): se activa solo en PCs con 10 GB de RAM o menos, o con gráfica integrada Intel.
let graficaIntegrada = false;
export function setGraficaIntegrada(v) { graficaIntegrada = !!v; }
export function modoLigero(configClient) {
    const m = configClient?.launcher_config?.modo_ligero || 'auto';
    if (m === 'on') return true;
    if (m === 'off') return false;
    return RAM_TOTAL_GB <= 10.5 || graficaIntegrada;
}

// Ajustes de video ligeros (options.txt de Minecraft 1.20.1)
export const AJUSTES_LIGEROS = {
    renderDistance: '6',
    simulationDistance: '5',
    graphicsMode: '1',            // detallado. NO poner 0 (rápido): pinta las hojas sin transparencia y con el paquete Stay True salen NEGRAS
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

// Ajustes de los mods de rendimiento que YA trae el modpack (no se añade ni se quita ningún mod).
// Devuelve true si encontró alguno de los archivos (la primera vez, antes de descargar, no existen).
export function aplicarRendimiento(gameDir) {
    const c = n => path.join(gameDir, 'config', n);
    let hecho = false;
    const json = (n, f) => {
        try {
            if (!fs.existsSync(c(n))) return;
            const d = JSON.parse(fs.readFileSync(c(n), 'utf8')); f(d);
            fs.writeFileSync(c(n), JSON.stringify(d, null, 2), 'utf8'); hecho = true;
        } catch (e) { console.warn('Modo rendimiento:', n, e); }
    };
    // clima rápido (Embeddium). Las hojas siguen el ajuste de gráficos del jugador
    json('embeddium-options.json', d => { if (d.quality) { d.quality.leaves_quality = 'DEFAULT'; d.quality.weather_quality = 'FAST'; } });
    // los zombis lejanos se animan con menos detalle; de cerca se ven igual (Entity Model Features)
    json('entity_model_features.json', d => { d.animationLODDistance = 12; });
    // cofres, carteles y similares a más de 64 bloques no se dibujan (Sodium Extras). Los zombis y jugadores NO se tocan
    try {
        const f = c('sodiumextras-client.toml');
        if (fs.existsSync(f)) {
            const s = fs.readFileSync(f, 'utf8');
            const n = s.replace(/(\[embeddiumextras\.performance\.distanceCulling\.tileEntities\][^\[]*?\benable\s*=\s*)false/, '$1true');
            if (n !== s) fs.writeFileSync(f, n, 'utf8');
            hecho = true;
        }
    } catch (e) { console.warn('Modo rendimiento: sodiumextras', e); }
    return hecho;
}

// Hasta la 1.1.15 el modo rendimiento ponía "gráficos rápidos" y los árboles salían negros (28/12/2026).
// Lo corrige UNA vez a quien ya lo tenía así. Devuelve true cuando ya no hace falta repetirlo.
export function arreglarHojasNegras(gameDir) {
    let visto = false;
    for (const f of [path.join(gameDir, 'options.txt'), path.join(gameDir, 'config', 'defaultoptions', 'options.txt')]) {
        try {
            if (!fs.existsSync(f)) continue;
            visto = true;
            if (/^graphicsMode:0\s*$/m.test(fs.readFileSync(f, 'utf8'))) parchearOpciones(f, { graphicsMode: '1' });
        } catch (e) { console.warn('Hojas negras:', e); return false; }
    }
    try {
        const e = path.join(gameDir, 'config', 'embeddium-options.json');
        if (fs.existsSync(e)) {
            const d = JSON.parse(fs.readFileSync(e, 'utf8'));
            if (d.quality?.leaves_quality === 'FAST') { d.quality.leaves_quality = 'DEFAULT'; fs.writeFileSync(e, JSON.stringify(d, null, 2), 'utf8'); }
        }
    } catch (e) { console.warn('Hojas negras (embeddium):', e); }
    return visto;
}

// ---------- Paquetes de texturas del evento ----------
// Los zombis del evento se ven con Tissou's Zombie Pack (TZP). Si el options.txt del jugador se creó
// antes de que llegaran las opciones por defecto del modpack, el juego arrancaba SIN ningún paquete
// y los zombis salían con la skin normal. Esto activa (una vez) los paquetes que trae el modpack en
// config/defaultoptions/options.txt y, en cada inicio, se asegura de que TZP siga activo y arriba
// del todo (máxima prioridad). Solo toca paquetes que de verdad existen en resourcepacks/.
const PAQUETES_SIEMPRE = ['file/TZP_1.20.1_2.7.zip', 'file/TZP Mutant 1.20.1-1.3.zip'];

function leerLista(linea) {
    try { return JSON.parse(linea.slice(linea.indexOf(':') + 1)); } catch (e) { return null; }
}

export function asegurarPaquetes(gameDir, primeraVez) {
    const opciones = path.join(gameDir, 'options.txt');
    if (!fs.existsSync(opciones)) return false;          // primera vez: las pone DefaultOptions solo
    const existe = p => !p.startsWith('file/') || fs.existsSync(path.join(gameDir, 'resourcepacks', p.slice(5)));
    const lineas = fs.readFileSync(opciones, 'utf8').split(/\r?\n/);
    const i = lineas.findIndex(l => l.startsWith('resourcePacks:'));
    let actual = i >= 0 ? (leerLista(lineas[i]) || []) : [];
    const antes = JSON.stringify(actual);
    if (primeraVez) {
        const def = path.join(gameDir, 'config', 'defaultoptions', 'options.txt');
        if (fs.existsSync(def)) {
            const l = fs.readFileSync(def, 'utf8').split(/\r?\n/).find(x => x.startsWith('resourcePacks:'));
            const lista = l ? leerLista(l) : null;
            if (lista) for (const p of lista) if (!actual.includes(p) && existe(p)) actual.push(p);
        }
    }
    actual = actual.filter(p => !PAQUETES_SIEMPRE.includes(p));
    for (const p of PAQUETES_SIEMPRE) if (existe(p)) actual.push(p);   // al final = más prioridad
    if (JSON.stringify(actual) === antes) return false;
    const linea = 'resourcePacks:' + JSON.stringify(actual);
    if (i >= 0) lineas[i] = linea; else lineas.push(linea);
    const j = lineas.findIndex(l => l.startsWith('incompatibleResourcePacks:'));
    if (j >= 0) {
        const inc = (leerLista(lineas[j]) || []).filter(p => !PAQUETES_SIEMPRE.includes(p));
        lineas[j] = 'incompatibleResourcePacks:' + JSON.stringify(inc);
    }
    while (lineas.length && lineas[lineas.length - 1] === '') lineas.pop();
    fs.writeFileSync(opciones, lineas.join('\n') + '\n', 'utf8');
    return true;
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
// El nombre de usuario de Windows/Mac sale en las rutas (C:\\Users\\Nombre): se quita antes de enviar.
export function sinDatosPersonales(texto) {
    let t = String(texto || '');
    const casa = os.homedir();
    if (casa && casa.length > 3) for (const v of new Set([casa, casa.replace(/\\/g, '/'), casa.replace(/\\/g, '\\\\')])) t = t.split(v).join('~');
    return t.replace(/([\\/]+Users[\\/]+)[^\\/\r\n"']+/gi, '$1usuario').replace(/(\/home\/)[^\/\s"']+/g, '$1usuario');
}
export async function enviarInforme(servidor, datos) {
    datos = { ...datos, informe: sinDatosPersonales(datos.informe) };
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
// Icono 64x64 de Copixts Co. para la lista de servidores (el mismo que server-icon.png del servidor)
const ICONO_SERVIDOR = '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';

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
    if (i === 0 && ipDe(lista[0]) === direccion.toLowerCase() && lista[0].v.name.v === nombre && lista[0].v.icon && lista[0].v.icon.v === ICONO_SERVIDOR) return false; // ya está bien
    const viejo = i >= 0 ? lista.splice(i, 1)[0] : null;
    for (let j = lista.length - 1; j >= 0; j--) if (esNuestro(lista[j])) lista.splice(j, 1); // duplicados
    const entrada = { t: 10, v: { name: { t: 8, v: nombre }, ip: { t: 8, v: direccion }, hidden: { t: 1, v: 0 } } };
    // Siempre el logo de Copixts Co. (antes se quedaba guardado el de BIOHAZARD del modpack)
    entrada.v.icon = { t: 8, v: ICONO_SERVIDOR };
    lista.unshift(entrada);
    fs.mkdirSync(gameDir, { recursive: true });
    fs.writeFileSync(archivo, nbtEscribir(raiz));
    return true;
}
