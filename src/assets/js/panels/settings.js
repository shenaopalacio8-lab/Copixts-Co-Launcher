/**
 * @author Luuxis
 * Luuxis License v1.0 (voir fichier LICENSE pour les détails en FR/EN)
 */

import shaderBackground from '../utils/videoBackground.js';
import { resolveSkin, isPremium, validateSkin, guessSlim, bodyDataURL, publicarSkin, quitarSkinServidor, hasSkinServer } from '../utils/skins.js';
import { changePanel, accountSelect, headplayer, database, Slider, config, setStatus, popup, appdata, setBackground } from '../utils.js'
import { modoLigero, repararInstalacion, carpetaDatos, carpetaJuego, RAM_TOTAL_GB } from '../utils/copixts.js';
const { ipcRenderer } = require('electron');
const os = require('os');

class Settings {
    static id = "settings";
    async init(config) {
        this.config = config;
        this.db = new database();
        this.navBTN()
        this.accounts()
        this.ram()
        this.javaPath()
        this.resolution()
        this.launcher()
        this.skins()
    }

    navBTN() {
        document.querySelector('.nav-box').addEventListener('click', e => {
            if (e.target.classList.contains('nav-settings-btn')) {
                let id = e.target.id

                let activeSettingsBTN = document.querySelector('.active-settings-BTN')
                let activeContainerSettings = document.querySelector('.active-container-settings')

                if (id == 'save') {
                    if (activeSettingsBTN) activeSettingsBTN.classList.toggle('active-settings-BTN');
                    document.querySelector('#account').classList.add('active-settings-BTN');

                    if (activeContainerSettings) activeContainerSettings.classList.toggle('active-container-settings');
                    document.querySelector(`#account-tab`).classList.add('active-container-settings');
                    return changePanel('home')
                }

                if (activeSettingsBTN) activeSettingsBTN.classList.toggle('active-settings-BTN');
                e.target.classList.add('active-settings-BTN');

                if (activeContainerSettings) activeContainerSettings.classList.toggle('active-container-settings');
                document.querySelector(`#${id}-tab`).classList.add('active-container-settings');
                if (id == 'skins') this.loadSkinTab();
            }
        })
    }

    accounts() {
        document.querySelector('.accounts-list').addEventListener('click', async e => {
            let popupAccount = new popup()
            try {
                let id = e.target.id
                if (e.target.classList.contains('account')) {
                    popupAccount.openPopup({
                        title: 'Conectando',
                        content: 'Espera un momento...',
                        color: 'var(--color)'
                    })

                    if (id == 'add') {
                        document.querySelector('.cancel-home').style.display = 'inline'
                        return changePanel('login')
                    }

                    let account = await this.db.readData('accounts', id);
                    let configClient = await this.setInstance(account);
                    await accountSelect(account);
                    configClient.account_selected = account.ID;
                    return await this.db.updateData('configClient', configClient);
                }

                if (e.target.classList.contains("delete-profile")) {
                    popupAccount.openPopup({
                        title: 'Conectando',
                        content: 'Espera un momento...',
                        color: 'var(--color)'
                    })
                    await this.db.deleteData('accounts', id);
                    let deleteProfile = document.getElementById(`${id}`);
                    let accountListElement = document.querySelector('.accounts-list');
                    accountListElement.removeChild(deleteProfile);

                    if (accountListElement.children.length == 1) return changePanel('login');

                    let configClient = await this.db.readData('configClient');

                    if (configClient.account_selected == id) {
                        let allAccounts = await this.db.readAllData('accounts');
                        configClient.account_selected = allAccounts[0].ID
                        accountSelect(allAccounts[0]);
                        let newInstanceSelect = await this.setInstance(allAccounts[0]);
                        configClient.instance_select = newInstanceSelect.instance_select
                        return await this.db.updateData('configClient', configClient);
                    }
                }
            } catch (err) {
                console.error(err)
            } finally {
                popupAccount.closePopup();
            }
        })
    }

    async setInstance(auth) {
        let configClient = await this.db.readData('configClient')
        let instanceSelect = configClient.instance_select
        let instancesList = await config.getInstanceList()

        for (let instance of instancesList) {
            if (instance.whitelistActive) {
                let whitelist = instance.whitelist.find(whitelist => whitelist == auth.name)
                if (whitelist !== auth.name) {
                    if (instance.name == instanceSelect) {
                        let newInstanceSelect = instancesList.find(i => i.whitelistActive == false)
                        configClient.instance_select = newInstanceSelect.name
                        await setStatus(newInstanceSelect.status)
                    }
                }
            }
        }
        return configClient
    }

    async ram() {
        let config = await this.db.readData('configClient');
        let totalMem = Math.trunc(os.totalmem() / 1073741824 * 10) / 10;
        let freeMem = Math.trunc(os.freemem() / 1073741824 * 10) / 10;

        document.getElementById("total-ram").textContent = `${totalMem} GB`;
        document.getElementById("free-ram").textContent = `${freeMem} GB`;

        let sliderDiv = document.querySelector(".memory-slider");
        sliderDiv.setAttribute("max", Math.trunc((80 * totalMem) / 100));

        let ram = config?.java_config?.java_memory ? {
            ramMin: config.java_config.java_memory.min,
            ramMax: config.java_config.java_memory.max
        } : { ramMin: "1", ramMax: "2" };

        if (totalMem < ram.ramMin) {
            config.java_config.java_memory = { min: 1, max: 2 };
            this.db.updateData('configClient', config);
            ram = { ramMin: "1", ramMax: "2" }
        };

        let slider = new Slider(".memory-slider", parseFloat(ram.ramMin), parseFloat(ram.ramMax));

        let minSpan = document.querySelector(".slider-touch-left span");
        let maxSpan = document.querySelector(".slider-touch-right span");

        minSpan.setAttribute("value", `${ram.ramMin} GB`);
        maxSpan.setAttribute("value", `${ram.ramMax} GB`);

        slider.on("change", async (min, max) => {
            let config = await this.db.readData('configClient');
            minSpan.setAttribute("value", `${min} GB`);
            maxSpan.setAttribute("value", `${max} GB`);
            config.java_config.java_memory = { min: min, max: max };
            this.db.updateData('configClient', config);
        });
    }

    async javaPath() {
        let javaPathText = document.querySelector(".java-path-txt")
        javaPathText.textContent = `${await appdata()}/${process.platform == 'darwin' ? this.config.dataDirectory : `.${this.config.dataDirectory}`}/runtime`;

        let configClient = await this.db.readData('configClient')
        let javaPath = configClient?.java_config?.java_path || 'El Java que trae el launcher (recomendado)';
        let javaPathInputTxt = document.querySelector(".java-path-input-text");
        let javaPathInputFile = document.querySelector(".java-path-input-file");
        javaPathInputTxt.value = javaPath;

        document.querySelector(".java-path-set").addEventListener("click", () => {
            javaPathInputFile.value = '';
            javaPathInputFile.click();
        });
        // Copixts Co.: con Electron 32 o más nuevo un archivo ya no dice su ruta (file.path), y elegir un Java dejaba el ajuste vacío
        javaPathInputFile.addEventListener('change', async () => {
            const elegido = javaPathInputFile.files[0];
            if (!elegido) return;
            const file = require('electron').webUtils.getPathForFile(elegido);
            if (!/(^|[\\/])javaw?(\.exe)?$/i.test(file)) {
                return new popup().openPopup({ title: 'Ese archivo no es Java', content: 'Elige el archivo <b>java</b> o <b>javaw</b> (está en la carpeta "bin" de Java 17).', options: true });
            }
            let configClient = await this.db.readData('configClient')
            javaPathInputTxt.value = file;
            configClient.java_config.java_path = file
            await this.db.updateData('configClient', configClient);
        });

        document.querySelector(".java-path-reset").addEventListener("click", async () => {
            let configClient = await this.db.readData('configClient')
            javaPathInputTxt.value = 'El Java que trae el launcher (recomendado)';
            configClient.java_config.java_path = null
            await this.db.updateData('configClient', configClient);
        });
    }

    async resolution() {
        let configClient = await this.db.readData('configClient')
        let resolution = configClient?.game_config?.screen_size || { width: 1920, height: 1080 };

        let width = document.querySelector(".width-size");
        let height = document.querySelector(".height-size");
        let resolutionReset = document.querySelector(".size-reset");

        width.value = resolution.width;
        height.value = resolution.height;

        // una medida vacía o absurda hacía que Minecraft no abriera
        const medida = (campo, min, max, normal) => { const n = parseInt(campo.value, 10); campo.value = n ? Math.min(max, Math.max(min, n)) : normal; };
        width.addEventListener("change", async () => {
            medida(width, 640, 7680, 1280);
            let configClient = await this.db.readData('configClient')
            configClient.game_config.screen_size.width = width.value;
            await this.db.updateData('configClient', configClient);
        })

        height.addEventListener("change", async () => {
            medida(height, 480, 4320, 720);
            let configClient = await this.db.readData('configClient')
            configClient.game_config.screen_size.height = height.value;
            await this.db.updateData('configClient', configClient);
        })

        resolutionReset.addEventListener("click", async () => {
            let configClient = await this.db.readData('configClient')
            configClient.game_config.screen_size = { width: '1280', height: '720' };
            width.value = '1280';
            height.value = '720';
            await this.db.updateData('configClient', configClient);
        })
    }

    async launcher() {
        let configClient = await this.db.readData('configClient');

        let maxDownloadFiles = configClient?.launcher_config?.download_multi || 10;
        let maxDownloadFilesInput = document.querySelector(".max-files");
        let maxDownloadFilesReset = document.querySelector(".max-files-reset");
        maxDownloadFilesInput.value = maxDownloadFiles;

        maxDownloadFilesInput.addEventListener("change", async () => {
            maxDownloadFilesInput.value = Math.min(30, Math.max(1, parseInt(maxDownloadFilesInput.value, 10) || 10));
            let configClient = await this.db.readData('configClient')
            configClient.launcher_config.download_multi = Number(maxDownloadFilesInput.value);
            await this.db.updateData('configClient', configClient);
        })

        maxDownloadFilesReset.addEventListener("click", async () => {
            let configClient = await this.db.readData('configClient')
            maxDownloadFilesInput.value = 10
            configClient.launcher_config.download_multi = 10;
            await this.db.updateData('configClient', configClient);
        })

        // Copixts Co.: calidad del fondo animado
        let shaderQuality = (configClient?.launcher_config?.shader === 'off') ? 'off' : 'on';
        document.querySelector(`.shader-btn[data-shader="${shaderQuality}"]`)?.classList.add('active-shader');
        document.querySelector('.shader-box').addEventListener('click', async e => {
            let q = e.target.dataset?.shader;
            if (!q) return;
            document.querySelector('.active-shader')?.classList.remove('active-shader');
            e.target.classList.add('active-shader');
            shaderBackground.setQuality(q);
            let cfg = await this.db.readData('configClient');
            cfg.launcher_config.shader = q;
            await this.db.updateData('configClient', cfg);
        });

        // Copixts Co.: modo PC de 8 GB
        const pintarLigero = (cfg) => {
            const m = cfg?.launcher_config?.modo_ligero || 'auto';
            document.querySelectorAll('.ligero-btn').forEach(b => b.classList.toggle('active-ligero', b.dataset.ligero === m));
            const activo = modoLigero(cfg);
            document.querySelector('.ligero-estado').textContent =
                `Tu PC tiene ${RAM_TOTAL_GB.toFixed(1)} GB de RAM: el modo está ${activo ? 'ACTIVADO' : 'apagado'}.`;
        };
        pintarLigero(configClient);
        document.querySelector('.ligero-box').addEventListener('click', async e => {
            const m = e.target.dataset?.ligero;
            if (!m) return;
            const cfg = await this.db.readData('configClient');
            const antes = modoLigero(cfg);
            cfg.launcher_config.modo_ligero = m;
            // si se acaba de encender, se vuelven a aplicar los ajustes ligeros en el próximo JUGAR
            if (!antes && modoLigero(cfg)) cfg.ligero_aplicado_v1 = false, cfg.rendimiento_v1 = false;
            await this.db.updateData('configClient', cfg);
            pintarLigero(cfg);
        });

        // Copixts Co.: reparar instalación
        document.querySelector('.reparar-btn').addEventListener('click', () => this.reparar());

        let themeBox = document.querySelector(".theme-box");
        let theme = configClient?.launcher_config?.theme || "dark";

        if (theme == "auto") {
            document.querySelector('.theme-btn-auto').classList.add('active-theme');
        } else if (theme == "dark") {
            document.querySelector('.theme-btn-sombre').classList.add('active-theme');
        } else if (theme == "light") {
            document.querySelector('.theme-btn-clair').classList.add('active-theme');
        }

        themeBox.addEventListener("click", async e => {
            if (e.target.classList.contains('theme-btn')) {
                let activeTheme = document.querySelector('.active-theme');
                if (e.target.classList.contains('active-theme')) return
                activeTheme?.classList.remove('active-theme');

                if (e.target.classList.contains('theme-btn-auto')) {
                    setBackground();
                    theme = "auto";
                    e.target.classList.add('active-theme');
                } else if (e.target.classList.contains('theme-btn-sombre')) {
                    setBackground(true);
                    theme = "dark";
                    e.target.classList.add('active-theme');
                } else if (e.target.classList.contains('theme-btn-clair')) {
                    setBackground(false);
                    theme = "light";
                    e.target.classList.add('active-theme');
                }

                let configClient = await this.db.readData('configClient')
                configClient.launcher_config.theme = theme;
                await this.db.updateData('configClient', configClient);
            }
        })

        let closeBox = document.querySelector(".close-box");
        let closeLauncher = configClient?.launcher_config?.closeLauncher || "close-launcher";

        if (closeLauncher == "close-launcher") {
            document.querySelector('.close-launcher').classList.add('active-close');
        } else if (closeLauncher == "close-all") {
            document.querySelector('.close-all').classList.add('active-close');
        } else if (closeLauncher == "close-none") {
            document.querySelector('.close-none').classList.add('active-close');
        }

        closeBox.addEventListener("click", async e => {
            if (e.target.classList.contains('close-btn')) {
                let activeClose = document.querySelector('.active-close');
                if (e.target.classList.contains('active-close')) return
                activeClose?.classList.toggle('active-close');

                let configClient = await this.db.readData('configClient')

                if (e.target.classList.contains('close-launcher')) {
                    e.target.classList.toggle('active-close');
                    configClient.launcher_config.closeLauncher = "close-launcher";
                    await this.db.updateData('configClient', configClient);
                } else if (e.target.classList.contains('close-all')) {
                    e.target.classList.toggle('active-close');
                    configClient.launcher_config.closeLauncher = "close-all";
                    await this.db.updateData('configClient', configClient);
                } else if (e.target.classList.contains('close-none')) {
                    e.target.classList.toggle('active-close');
                    configClient.launcher_config.closeLauncher = "close-none";
                    await this.db.updateData('configClient', configClient);
                }
            }
        })
    }

    async reparar() {
        const cfg = await this.db.readData('configClient');
        const instancia = cfg?.instance_select;
        if (!instancia) return;
        const base = await appdata();
        const dataDir = carpetaDatos(base, this.config.dataDirectory);
        const gameDir = carpetaJuego(base, this.config.dataDirectory, instancia);
        const p = new popup();
        p.openPopup({
            title: 'Reparar instalación',
            content: `<div style="text-align:left">Se borrarán los archivos de <b>${instancia}</b> (mods, configuración del modpack, librerías dañadas…) y se descargarán de nuevo al pulsar JUGAR.<br><br>Tus opciones, mundos, capturas, mapas y micrófono se conservan.<br><br>Cierra Minecraft antes de continuar.
                <div style="display:flex;gap:10px;margin-top:16px">
                  <button id="reparar-si" class="boton-informe" style="flex:1;cursor:pointer;padding:10px 14px;border-radius:10px;border:2px solid currentColor;background:transparent;color:inherit;font:inherit;font-weight:700">Reparar</button>
                </div></div>`,
            color: 'var(--color)',
            options: true
        });
        document.getElementById('reparar-si')?.addEventListener('click', async () => {
            const r = new popup();
            r.openPopup({ title: 'Reparando…', content: 'Borrando archivos del evento, espera un momento…', color: 'var(--color)' });
            await new Promise(res => setTimeout(res, 50));
            try {
                const n = repararInstalacion(dataDir, gameDir);
                cfg.ligero_aplicado_v1 = false, cfg.rendimiento_v1 = false;
                await this.db.updateData('configClient', cfg);
                r.closePopup();
                new popup().openPopup({
                    title: 'Listo',
                    content: `Se borraron ${n} elementos. Ahora ve a INICIO y dale a <b>JUGAR</b>: el launcher descargará y revisará todo de nuevo (puede tardar unos minutos).`,
                    color: 'var(--color)', options: true
                });
            } catch (e) {
                r.closePopup();
                new popup().openPopup({
                    title: 'No se pudo reparar',
                    content: `Parece que Minecraft sigue abierto o el antivirus bloquea la carpeta. Cierra el juego y vuelve a intentarlo.<br><br><small style="opacity:.75">${String(e?.message || e).replace(/[<>&]/g, '')}</small>`,
                    color: 'red', options: true
                });
            }
        });
    }

    // ---------------- Copixts Co.: pestaña de skins ----------------
    skins() {
        this.pendingSkin = null;
        const fileInput = document.querySelector('.skin-file');
        document.querySelector('.skin-choose').addEventListener('click', () => fileInput.click());
        fileInput.addEventListener('change', async () => {
            const file = fileInput.files[0];
            fileInput.value = '';
            if (!file) return;
            const data = await new Promise((res, rej) => { const fr = new FileReader(); fr.onload = () => res(fr.result); fr.onerror = rej; fr.readAsDataURL(file); });
            try {
                await validateSkin(data);
                this.pendingSkin = { data, slim: await guessSlim(data) };
                this.showSkin(this.pendingSkin, 'Vista previa (aún sin guardar)');
            } catch (err) {
                new popup().openPopup({ title: 'Skin no válida', content: String(err?.message || err).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])), options: true });
            }
        });
        document.querySelector('.skin-model').addEventListener('click', e => {
            const slim = e.target.dataset?.slim;
            if (slim === undefined) return;
            const skin = this.pendingSkin || this.currentSkin;
            if (!skin) return;
            skin.slim = slim === 'true';
            if (!this.pendingSkin) this.pendingSkin = { ...skin };
            this.showSkin(this.pendingSkin, 'Vista previa (aún sin guardar)');
        });
        document.querySelector('.skin-save').addEventListener('click', () => this.saveSkin());
        document.querySelector('.skin-remove').addEventListener('click', () => this.removeSkin());
        document.querySelector('.skin-refresh').addEventListener('click', () => this.loadSkinTab(true));
        document.querySelector('.skin-change').addEventListener('click', () => require('electron').shell.openExternal('https://www.minecraft.net/msaprofile/mygames/editskin'));
    }

    async selectedAccount() {
        const cfg = await this.db.readData('configClient');
        return cfg?.account_selected ? await this.db.readData('accounts', cfg.account_selected) : null;
    }

    async loadSkinTab(force = false) {
        const account = await this.selectedAccount();
        this.pendingSkin = null;
        const premium = isPremium(account);
        document.querySelector('.skin-account-name').textContent = account ? account.name : 'Sin cuenta';
        document.querySelector('.skin-badge').textContent = premium ? 'PREMIUM' : 'NO PREMIUM';
        document.querySelector('.skin-badge').classList.toggle('premium', premium);
        document.querySelector('.skin-actions-free').style.display = premium ? 'none' : 'flex';
        document.querySelector('.skin-actions-premium').style.display = premium ? 'flex' : 'none';
        document.querySelector('.skin-info').innerHTML = premium
            ? 'Tu skin se toma de tu cuenta de Minecraft y todos la verán en el evento.<br>Si la cambiaste en minecraft.net, pulsa "Actualizar mi skin".'
            : `Elige un archivo PNG de 64x64 (el mismo formato de cualquier skin de Minecraft).<br>${hasSkinServer() ? 'Al guardarla, los demás jugadores la verán dentro del juego.' : 'Se guardará en este launcher. Para que otros la vean falta activar el servidor de skins.'}`;
        if (!account) return this.showSkin(null);
        if (force && premium && account.profile?.skins) account.profile.skins.forEach(s => s.base64 = null);
        this.currentSkin = await resolveSkin(account);
        this.showSkin(this.currentSkin);
        if (force) await headplayer(account);
    }

    async showSkin(skin, note) {
        const img = document.querySelector('.skin-preview');
        const empty = document.querySelector('.skin-preview-empty');
        document.querySelectorAll('.skin-model-btn').forEach(b => b.classList.toggle('active-shader', !!skin && String(!!skin.slim) === b.dataset.slim));
        if (!skin) { img.style.display = 'none'; empty.style.display = 'flex'; return; }
        img.src = await bodyDataURL(skin.data, skin.slim, 10);
        img.style.display = 'block'; empty.style.display = 'none';
        img.title = note || '';
    }

    async saveSkin() {
        const account = await this.selectedAccount();
        if (!account || !this.pendingSkin) {
            return new popup().openPopup({ title: 'Skins', content: 'Primero elige un archivo PNG.', options: true });
        }
        const pop = new popup();
        pop.openPopup({ title: 'Guardando skin', content: 'Espera un momento...', color: 'var(--color)' });
        account.customSkin = { data: this.pendingSkin.data, slim: this.pendingSkin.slim };
        await this.db.updateData('accounts', account, account.ID);
        let msg = 'Skin guardada en el launcher.';
        if (hasSkinServer()) {
            try {
                await publicarSkin(this.db, account);
                msg = '¡Listo! Los demás jugadores verán tu skin en el evento.';
            } catch (err) {
                msg = `Se guardó en el launcher, pero aún no se pudo subir (se reintentará solo al abrir el launcher y al pulsar JUGAR): ${String(err?.message || err).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]))}`;
            }
        }
        this.pendingSkin = null;
        await headplayer(account);
        await this.loadSkinTab();
        pop.openPopup({ title: 'Skins', content: msg, options: true });
    }

    async removeSkin() {
        const account = await this.selectedAccount();
        if (!account) return;
        delete account.customSkin;
        await this.db.updateData('accounts', account, account.ID);
        if (!isPremium(account)) await quitarSkinServidor(this.db, account.name).catch(e => console.warn('[Skins] no se pudo quitar del servidor:', e?.message || e));
        await headplayer(account);
        await this.loadSkinTab();
    }
}
export default Settings;