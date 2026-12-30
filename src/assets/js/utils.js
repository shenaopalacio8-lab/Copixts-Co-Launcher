/**
 * @author Luuxis
 * Luuxis License v1.0 (voir fichier LICENSE pour les détails en FR/EN)
 */

const { ipcRenderer } = require('electron')
const { Status } = require('minecraft-java-core')
const fs = require('fs');
const pkg = require('../package.json');

import config from './utils/config.js';
import database from './utils/database.js';
import logger from './utils/logger.js';
import popup from './utils/popup.js';
import { skin2D } from './utils/skin.js';
import slider from './utils/slider.js';
import { resolveSkin, headDataURL } from './utils/skins.js';

async function setBackground(theme) {
    if (typeof theme == 'undefined') {
        let databaseLauncher = new database();
        let configClient = await databaseLauncher.readData('configClient');
        theme = configClient?.launcher_config?.theme || "dark"
        theme = await ipcRenderer.invoke('is-dark-theme', theme).then(res => res)
    }
    let background
    let body = document.body;
    body.className = theme ? 'dark global' : 'light global';
    if (fs.existsSync(`${__dirname}/assets/images/background/easterEgg`) && Math.random() < 0.005) {
        let backgrounds = fs.readdirSync(`${__dirname}/assets/images/background/easterEgg`);
        let Background = backgrounds[Math.floor(Math.random() * backgrounds.length)];
        background = `url(./assets/images/background/easterEgg/${Background})`;
    } else if (fs.existsSync(`${__dirname}/assets/images/background/${theme ? 'dark' : 'light'}`)) {
        let backgrounds = fs.readdirSync(`${__dirname}/assets/images/background/${theme ? 'dark' : 'light'}`);
        let Background = backgrounds[Math.floor(Math.random() * backgrounds.length)];
        background = `linear-gradient(#00000080, #00000080), url(./assets/images/background/${theme ? 'dark' : 'light'}/${Background})`;
    }
    body.style.backgroundImage = background ? background : theme ? '#000' : '#fff';
    body.style.backgroundSize = 'cover';
}

async function changePanel(id) {
    let panel = document.querySelector(`.${id}`);
    let active = document.querySelector(`.active`)
    if (active) active.classList.toggle("active");
    panel.classList.add("active");
}

async function appdata() {
    return await ipcRenderer.invoke('appData').then(path => path)
}

async function addAccount(data) {
    let skin = false
    let found = await resolveSkin(data);
    if (found) skin = await headDataURL(found.data).catch(() => false);
    let div = document.createElement("div");
    div.classList.add("account");
    div.id = data.ID;
    div.innerHTML = `
        <div class="profile-image" ${skin ? 'style="background-image: url(' + skin + ');"' : ''}></div>
        <div class="profile-infos">
            <div class="profile-pseudo">${data.name}</div>
            <div class="profile-uuid">${data.uuid}</div>
        </div>
        <div class="delete-profile" id="${data.ID}">
            <div class="icon-account-delete delete-profile-icon"></div>
        </div>
    `
    return document.querySelector('.accounts-list').appendChild(div);
}

async function accountSelect(data) {
    let account = document.getElementById(`${data.ID}`);
    let activeAccount = document.querySelector('.account-select')

    if (activeAccount) activeAccount.classList.toggle('account-select');
    account.classList.add('account-select');
    await headplayer(data);
}

// Copixts Co.: cabeza del jugador (premium desde Mojang, no premium desde su skin elegida)
async function headplayer(account) {
    let el = document.querySelector(".player-head");
    let nombre = document.querySelector(".player-nombre");
    if (nombre) { nombre.textContent = account?.name || ''; let t = document.createElement('small'); t.textContent = account?.meta?.type === 'Xbox' ? 'PREMIUM' : 'NO PREMIUM'; if (account?.name) nombre.appendChild(t); }
    let found = await resolveSkin(account);
    let head = found ? await headDataURL(found.data).catch(() => null) : null;
    el.style.backgroundImage = head ? `url(${head})` : '';
    let profile = document.querySelector(`[id="${account.ID}"] .profile-image`);
    if (profile) profile.style.backgroundImage = head ? `url(${head})` : '';
}

// Estado del servidor en la barra de arriba: se vuelve a medir cada 5 s (ping y jugadores en vivo)
let statusOpt = null, statusTimer = null, statusBusy = false;
const srvCache = new Map();

async function setStatus(opt) {
    statusOpt = opt || null;
    clearInterval(statusTimer);
    await refreshStatus();
    if (statusOpt) statusTimer = setInterval(() => { if (!document.hidden) refreshStatus(); }, 5000);
}

async function resolveAddress(ip, port) {
    // Copixts Co.: direcciones sin puerto (playit, dominios) usan un registro SRV (se guarda 5 min)
    const c = srvCache.get(ip);
    if (c && Date.now() - c.t < 300000) return c.v ?? { ip, port };
    let v = null;
    try {
        const srv = await require('dns').promises.resolveSrv(`_minecraft._tcp.${ip}`);
        if (srv && srv[0]) v = { ip: srv[0].name, port: srv[0].port };
    } catch (e) { /* sin SRV: se usa el puerto configurado */ }
    srvCache.set(ip, { t: Date.now(), v });
    return v ?? { ip, port };
}


// Ping real estilo Minecraft: pide el estado y luego mide un paquete ping/pong de ida y vuelta.
// (El "ms" de minecraft-java-core incluye el tiempo de enviar la lista de ~500 mods y sale inflado.)
function mcPing(host, port, timeout = 5000) {
    const net = require('net');
    const varint = n => { const b = []; n >>>= 0; do { let x = n & 0x7f; n >>>= 7; if (n) x |= 0x80; b.push(x); } while (n); return Buffer.from(b); };
    const packet = (id, ...parts) => { const body = Buffer.concat([varint(id), ...parts]); return Buffer.concat([varint(body.length), body]); };
    const readVarint = (buf, off) => { let n = 0, s = 0, b; do { if (off >= buf.length) return null; b = buf[off++]; n |= (b & 0x7f) << s; s += 7; } while (b & 0x80 && s < 35); return [n, off]; };
    return new Promise((resolve, reject) => {
        let data = Buffer.alloc(0), info = null, t0 = 0, done = false;
        const end = (err, val) => { if (done) return; done = true; sock.destroy(); err ? reject(err) : resolve(val); };
        const sock = net.connect({ host, port }, () => {
            const h = Buffer.from(host, 'utf8'), p = Buffer.alloc(2); p.writeUInt16BE(port);
            sock.write(packet(0, varint(763), varint(h.length), h, p, varint(1)));
            sock.write(packet(0));
        });
        sock.setTimeout(timeout, () => end(new Error('timeout')));
        sock.on('error', e => end(e));
        sock.on('data', chunk => {
            data = Buffer.concat([data, chunk]);
            for (;;) {
                const L = readVarint(data, 0); if (!L) return;
                const [len, off] = L; if (data.length < off + len) return;
                const pkt = data.subarray(off, off + len); data = data.subarray(off + len);
                const I = readVarint(pkt, 0); if (!I) return end(new Error('paquete raro'));
                const [id, o2] = I;
                if (id === 0 && !info) {
                    const S = readVarint(pkt, o2);
                    try { const j = JSON.parse(pkt.subarray(S[1], S[1] + S[0]).toString('utf8')); info = { players: j.players?.online ?? 0, max: j.players?.max ?? 0 }; }
                    catch (e) { return end(e); }
                    const payload = Buffer.alloc(8); payload.writeBigInt64BE(BigInt(Date.now()));
                    t0 = performance.now(); sock.write(packet(1, payload));
                } else if (id === 1 && info) {
                    return end(null, { ...info, ms: Math.round(performance.now() - t0) });
                }
            }
        });
    });
}

// ¿respondió el servidor la última vez? null = todavía no se sabe
let ultimoEstado = null;
function servidorEncendido() { return ultimoEstado; }

function paintStatus(online, ms, players) {
    ultimoEstado = !!online;
    let statusServerElement = document.querySelector('.server-status-text')
    let playersBox = document.querySelector('.status-player-count')
    let playersOnline = document.querySelector('.status-player-count .player-count')
    if (!statusServerElement || !playersBox || !playersOnline) return
    statusServerElement.classList.toggle('red', !online)
    playersBox.classList.toggle('red', !online)
    statusServerElement.innerHTML = online ? `En línea - ${ms} ms` : `Apagado ahora`
    playersOnline.innerHTML = online ? String(players) : '0'
}

async function refreshStatus() {
    if (statusBusy) return;
    const opt = statusOpt;
    if (!opt) return paintStatus(false);
    statusBusy = true;
    try {
        let nameServerElement = document.querySelector('.server-status-name')
        if (nameServerElement) nameServerElement.textContent = opt.nameServer ?? ''
        const { ip, port } = await resolveAddress(opt.ip, opt.port);
        const r = await mcPing(ip, port).catch(() => null);
        if (opt !== statusOpt) return; // cambió de instancia mientras se medía
        if (r) paintStatus(true, r.ms, r.players);
        else paintStatus(false);
    } finally {
        statusBusy = false;
    }
}


export {
    appdata as appdata,
    changePanel as changePanel,
    config as config,
    database as database,
    logger as logger,
    popup as popup,
    setBackground as setBackground,
    skin2D as skin2D,
    headplayer as headplayer,
    addAccount as addAccount,
    accountSelect as accountSelect,
    slider as Slider,
    pkg as pkg,
    setStatus as setStatus,
    servidorEncendido as servidorEncendido
}