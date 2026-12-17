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
