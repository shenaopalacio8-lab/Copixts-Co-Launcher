/**
 * @author Luuxis
 * Luuxis License v1.0 (voir fichier LICENSE pour les détails en FR/EN)
 */

const { ipcRenderer, shell } = require('electron');
const pkg = require('../package.json');
const os = require('os');
import { config, database } from './utils.js';
const nodeFetch = require("node-fetch");


class Splash {
    constructor() {
        this.splash = document.querySelector(".splash");
        this.splashMessage = document.querySelector(".splash-message");
        this.splashAuthor = document.querySelector(".splash-author");
        this.message = document.querySelector(".message");
        this.progress = document.querySelector(".progress");
        document.addEventListener('DOMContentLoaded', async () => {
            let databaseLauncher = new database();
            let configClient = await databaseLauncher.readData('configClient');
            let theme = configClient?.launcher_config?.theme || "dark"
            let isDarkTheme = await ipcRenderer.invoke('is-dark-theme', theme).then(res => res)
            document.body.className = isDarkTheme ? 'dark global' : 'light global';
            if (process.platform == 'win32') ipcRenderer.send('update-window-progress-load')
            this.startAnimation()
        });
    }

    async startAnimation() {
        let splashes = [
            { "message": "Los zombies no esperan.", "author": "Copixts Co." },
            { "message": "Cargando suministros...", "author": "Copixts Co." },
            { "message": "Revisa tu munición antes de salir.", "author": "Copixts Co." },
            { "message": "Nadie sale solo de noche.", "author": "Copixts Co." },
            { "message": "Preparando el próximo evento...", "author": "Copixts Co." }
        ];
        let splash = splashes[Math.floor(Math.random() * splashes.length)];
        this.splashMessage.textContent = splash.message;
        this.splashAuthor.children[0].textContent = splash.author;
        await sleep(100);
        document.querySelector("#splash").style.display = "block";
        await sleep(500);
        this.splash.classList.add("opacity");
        await sleep(500);
        this.splash.classList.add("translate");
        this.splashMessage.classList.add("opacity");
        this.splashAuthor.classList.add("opacity");
        this.message.classList.add("opacity");
        await sleep(1000);
        this.checkUpdate();
    }

    async checkUpdate() {
        this.setStatus(`Buscando actualizaciones... (v${pkg.version})`);

        // Copixts Co.: si no se pueden buscar actualizaciones (sin internet o
        // sin repositorio configurado) el launcher abre igual.
        // vigía: si GitHub no contesta o la descarga se para, el launcher abre igual y lo intenta la próxima vez
        let ultimo = Date.now(), espera = 25000;
        const vigia = setInterval(() => {
            if (this.checked) return clearInterval(vigia);
            if (Date.now() - ultimo < espera) return;
            clearInterval(vigia);
            console.warn('La actualización no avanza: se abre el launcher igual');
            this.progress.classList.remove('show');
            this.maintenanceCheck();
        }, 1000);

        ipcRenderer.invoke('update-app').then(res => {
            if (!res) this.maintenanceCheck(); // sin sistema de actualizaciones: abrir igual
        }).catch(err => {
            console.warn('No se pudo buscar actualizaciones', err);
            this.maintenanceCheck();
        });

        ipcRenderer.on('updateAvailable', () => {
            this.setStatus(`¡Actualización disponible!`);
            ultimo = Date.now(); espera = 60000;
            if (os.platform() != 'win32') clearInterval(vigia);        // ahí se espera a que pulse Descargar
            if (os.platform() == 'win32') {
                this.toggleProgress();
                ipcRenderer.send('start-update');
            }
            else return this.dowloadUpdate();
        })

        ipcRenderer.on('error', (event, err) => {
            if (err) console.warn('Error del actualizador', err);
            this.maintenanceCheck();
        })

        ipcRenderer.on('download-progress', (event, progress) => {
            ultimo = Date.now();
            if (progress.percent >= 99.9) { espera = 300000; this.setStatus('Instalando... el launcher se vuelve a abrir solo'); }
            else if (progress.percent) this.setStatus(`Descargando la versión nueva... ${Math.floor(progress.percent)}%`);
            ipcRenderer.send('update-window-progress', { progress: progress.transferred, size: progress.total })
            this.setProgress(progress.transferred, progress.total);
        })

        ipcRenderer.on('update-not-available', () => {
            console.log("Sin actualizaciones");
            this.maintenanceCheck();
        })
    }

    getLatestReleaseForOS(os, preferredFormat, asset) {
        return asset.filter(asset => {
            const name = asset.name.toLowerCase();
            const isOSMatch = name.includes(os);
            const isFormatMatch = name.endsWith(preferredFormat);
            return isOSMatch && isFormatMatch;
        }).sort((a, b) => new Date(b.created_at) - new Date(a.created_at))[0];
    }

    // Mac y Linux: el jugador la descarga. (Antes dependía de tres consultas a GitHub y si una fallaba la ventana se quedaba trabada.)
    async dowloadUpdate() {
        const pagina = 'https://copixts-co.pages.dev/';
        let enlace = pagina;
        try {
            const repo = pkg.repository.url.match(/github\.com\/([^/]+\/[^/.]+)/)[1];
            const rel = await nodeFetch(`https://api.github.com/repos/${repo}/releases/latest`, { timeout: 8000 }).then(res => res.json());
            const archivo = os.platform() == 'darwin' ? this.getLatestReleaseForOS('mac', '.dmg', rel.assets || []) : this.getLatestReleaseForOS('linux', '.appimage', rel.assets || []);
            enlace = archivo?.browser_download_url || pagina;
        } catch (e) { console.warn('No se pudo leer la última versión en GitHub: se abre la página', e?.message || e); }
        this.setStatus(`¡Actualización disponible!<br><div class="download-update">Descargar</div>`);
        document.querySelector(".download-update").addEventListener("click", () => {
            shell.openExternal(enlace);
            return this.shutdown("Descargando...");
        });
    }


    async maintenanceCheck() {
        if (this.checked) return;
        this.checked = true;
        config.GetConfig().then(res => {
            // el mensaje viene del panel: se muestra como texto (nunca como HTML)
            if (res.maintenance) return this.shutdown(String(res.maintenance_message || 'El launcher está en mantenimiento.')
                .replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])).replace(/\n/g, '<br>'));
            this.startLauncher();
        }).catch(e => {
            console.error(e);
            return this.shutdown("No se detectó conexión a internet,<br>inténtalo de nuevo más tarde.");
        })
    }

    startLauncher() {
        this.setStatus(`Iniciando el launcher`);
        ipcRenderer.send('main-window-open');
        ipcRenderer.send('update-window-close');
    }

    shutdown(text) {
        this.setStatus(`${text}<br>Cerrando en 5s`);
        let i = 4;
        setInterval(() => {
            this.setStatus(`${text}<br>Cerrando en ${i--}s`);
            if (i < 0) ipcRenderer.send('update-window-close');
        }, 1000);
    }

    setStatus(text) {
        this.message.innerHTML = text;
    }

    toggleProgress() {
        if (this.progress.classList.toggle("show")) this.setProgress(0, 1);
    }

    setProgress(value, max) {
        this.progress.value = value;
        this.progress.max = max;
    }
}

function sleep(ms) {
    return new Promise(r => setTimeout(r, ms));
}

document.addEventListener("keydown", (e) => {
    if (e.ctrlKey && e.shiftKey && e.keyCode == 73 || e.keyCode == 123) {
        ipcRenderer.send("update-window-dev-tools");
    }
})
new Splash();