/**
 * @author Luuxis
 * Luuxis License v1.0 (voir fichier LICENSE pour les détails en FR/EN)
 */
// import panel
import Login from './panels/login.js';
import Home from './panels/home.js';
import Settings from './panels/settings.js';

// import modules
import shaderBackground from './utils/videoBackground.js';
import { setGraficaIntegrada } from './utils/copixts.js';
import { setSkinConfig, subirSkinPendiente } from './utils/skins.js';
import { logger, config, changePanel, database, popup, setBackground, accountSelect, addAccount, pkg } from './utils.js';
const { AZauth, Microsoft, Mojang } = require('minecraft-java-core');

// libs
const { ipcRenderer } = require('electron');
const fs = require('fs');
const os = require('os');

class Launcher {
    async init() {
        this.initLog();
        console.log('Initializing Launcher...');
        this.shortcut()
        await setBackground()
        this.initFrame();
        this.config = await config.GetConfig().then(res => res).catch(err => err);
        if (await this.config.error) return this.errorConnect()
        setSkinConfig(this.config);
        this.db = new database();
        try { setGraficaIntegrada(await ipcRenderer.invoke('grafica-integrada')); } catch (e) { console.warn('No se pudo detectar la gráfica', e); }
        await this.initConfigClient();
        let configClient = await this.db.readData('configClient');
        shaderBackground.init(configClient?.launcher_config?.shader || 'on');
        this.createPanels(Login, Home, Settings);
        document.querySelectorAll('.enlace-legal').forEach(a => a.addEventListener('click', () => require('electron').shell.openExternal('https://copixts-co.pages.dev/legal')));
        document.querySelectorAll('.enlace-ayuda').forEach(a => a.addEventListener('click', () => require('electron').shell.openExternal('https://discord.gg/kaXSKQ5ZnJ')));
        await this.startLauncher();
        subirSkinPendiente(this.db); // skins que no llegaron al servidor la vez anterior
    }

    initLog() {
        document.addEventListener('keydown', e => {
            if (e.ctrlKey && e.shiftKey && e.keyCode == 73 || e.keyCode == 123) {
                ipcRenderer.send('main-window-dev-tools-close');
                ipcRenderer.send('main-window-dev-tools');
            }
        })
        new logger(pkg.name, '#7289da')
    }

    shortcut() {
        document.addEventListener('keydown', e => {
            if (e.ctrlKey && e.keyCode == 87) {
                ipcRenderer.send('main-window-close');
            }
        })
    }


    errorConnect() {
        new popup().openPopup({
            title: this.config.error.code,
            content: this.config.error.message,
            color: 'red',
            exit: true,
            options: true
        });
    }

    initFrame() {
        console.log('Initializing Frame...')
        const platform = os.platform() === 'darwin' ? "darwin" : "other";

        document.querySelector(`.${platform} .frame`).classList.toggle('hide')

        document.querySelector(`.${platform} .frame #minimize`).addEventListener('click', () => {
            ipcRenderer.send('main-window-minimize');
        });

        let maximized = false;
        let maximize = document.querySelector(`.${platform} .frame #maximize`);
        maximize.addEventListener('click', () => {
            if (maximized) ipcRenderer.send('main-window-maximize')
            else ipcRenderer.send('main-window-maximize');
            maximized = !maximized
            maximize.classList.toggle('icon-maximize')
            maximize.classList.toggle('icon-restore-down')
        });

        document.querySelector(`.${platform} .frame #close`).addEventListener('click', () => {
            ipcRenderer.send('main-window-close');
        })
    }

    async initConfigClient() {
        console.log('Initializing Config Client...')
        let configClient = await this.db.readData('configClient')

        if (!configClient) {
            await this.db.createData('configClient', {
                account_selected: null,
                ram_6gb_v1: true,
                instance_select: null,
                java_config: {
                    java_path: null,
                    java_memory: {
                        min: 2,
                        max: os.totalmem() >= 12 * 1024 ** 3 ? 6 : 5
                    }
                },
                game_config: {
                    screen_size: {
                        width: 1280,
                        height: 720
                    }
                },
                launcher_config: {
                    download_multi: 10,
                    theme: 'dark',
                    shader: 'on',
                    closeLauncher: 'close-launcher',
                    intelEnabledMac: false
                }
            })
        } else if (!configClient.ram_biohazard && configClient.java_config?.java_memory) {
            // con el modpack aligerado bastan 6 GB (antes se subía a 8)
            if (configClient.java_config.java_memory.max < 6 && os.totalmem() >= 12 * 1024 ** 3) configClient.java_config.java_memory.max = 6;
            configClient.ram_biohazard = true;
            await this.db.updateData('configClient', configClient);
        }
        // Descargas en paralelo: 10 (el modpack tiene ~8000 archivos pequeños)
        if (configClient?.launcher_config && !configClient.dl_multi_v1) {
            if (!configClient.launcher_config.download_multi || configClient.launcher_config.download_multi == 5) configClient.launcher_config.download_multi = 10;
            configClient.dl_multi_v1 = true;
            await this.db.updateData('configClient', configClient);
        }
        // Nunca dejar al juego con más RAM de la que el PC puede dar (deja ~3 GB para Windows)
        // (Windows dice ~7,7 GB en un PC de 8 GB: se redondea, si no el tope quedaba en 4 GB y con
        // este modpack el juego se congelaba al cargar.)
        if (configClient?.java_config?.java_memory) {
            const totalGB = Math.round(os.totalmem() / 1024 ** 3);
            const tope = Math.max(4, totalGB - 3);
            const mem = configClient.java_config.java_memory;
            let cambio = false;
            // Una vez (28/12/2026): los 8 GB que ponía el launcher bajan a 6 en PCs de hasta 16 GB, para que
            // queden libres para Windows, Discord u OBS. Quien quiera más lo sube en Ajustes → Java.
            if (!configClient.ram_6gb_v1) {
                if (mem.max === 8 && totalGB <= 16 && totalGB >= 12) mem.max = 6;
                configClient.ram_6gb_v1 = true; cambio = true;
            }
            // Una vez: los PCs de 8 GB que quedaron en 4 GB por el error anterior suben a 5 GB
            if (!configClient.ram_8gb_v1) {
                if (mem.max < 5 && tope >= 5) { mem.max = 5; cambio = true; }
                configClient.ram_8gb_v1 = true; cambio = true;
            }
            if (mem.max > tope || mem.min > mem.max) {
                mem.max = Math.min(mem.max, tope); mem.min = Math.min(mem.min, mem.max); cambio = true;
            }
            if (cambio) await this.db.updateData('configClient', configClient);
        }
    }

    createPanels(...panels) {
        let panelsElem = document.querySelector('.panels')
        for (let panel of panels) {
            console.log(`Initializing ${panel.name} Panel...`);
            let div = document.createElement('div');
            div.classList.add('panel', panel.id)
            div.innerHTML = fs.readFileSync(`${__dirname}/panels/${panel.id}.html`, 'utf8');
            panelsElem.appendChild(div);
            new panel().init(this.config);
        }
    }

    async startLauncher() {
        let accounts = await this.db.readAllData('accounts')
        let configClient = await this.db.readData('configClient')
        let account_selected = configClient ? configClient.account_selected : null
        let popupRefresh = new popup();
        const caducadas = [];

        if (accounts?.length) {
            for (let account of accounts) {
                let account_ID = account.ID
                if (account.error) {
                    await this.db.deleteData('accounts', account_ID)
                    continue
                }
                if (account.meta.type === 'Xbox') {
                    console.log(`Account Type: ${account.meta.type} | Usuario: ${account.name}`);
                    popupRefresh.openPopup({
                        title: 'Conectando',
                        content: `Actualizando cuenta. Tipo: ${account.meta.type} | Usuario: ${account.name}`,
                        color: 'var(--color)',
                        background: false
                    });

                    // Copixts Co. (30/12/2026): antes, si Microsoft o el internet fallaban un momento, el launcher BORRABA la cuenta
                    // premium o se quedaba trabado en "Conectando". Ahora solo se quita si Microsoft dice que la sesión ya no
                    // vale; con cualquier otro fallo se conserva (al pulsar JUGAR se vuelve a renovar).
                    let refresh_accounts = await conTope(new Microsoft(this.config.client_id).refresh(account), 20000)
                        .catch(e => ({ error: String(e?.message || e), errorType: 'network' }));

                    if (refresh_accounts?.error && !sesionCaducada(refresh_accounts)) {
                        console.warn(`[Account] ${account.name}: no se pudo renovar ahora, se conserva la cuenta`, refresh_accounts);
                        await addAccount(account)
                        if (account_ID == account_selected) await accountSelect(account)
                        continue;
                    }

                    if (refresh_accounts.error) {
                        await this.db.deleteData('accounts', account_ID)
                        caducadas.push(account.name);
                        if (account_ID == account_selected) {
                            configClient.account_selected = null
                            await this.db.updateData('configClient', configClient)
                        }
                        console.error(`[Account] ${account.name}: ${refresh_accounts.errorMessage || refresh_accounts.error}`);
                        continue;
                    }

                    refresh_accounts.ID = account_ID
                    await this.db.updateData('accounts', refresh_accounts, account_ID)
                    await addAccount(refresh_accounts)
                    if (account_ID == account_selected) accountSelect(refresh_accounts)
                } else if (account.meta.type == 'AZauth') {
                    console.log(`Account Type: ${account.meta.type} | Usuario: ${account.name}`);
                    popupRefresh.openPopup({
                        title: 'Conectando',
                        content: `Actualizando cuenta. Tipo: ${account.meta.type} | Usuario: ${account.name}`,
                        color: 'var(--color)',
                        background: false
                    });
                    let refresh_accounts = await new AZauth(this.config.online).verify(account);

                    if (refresh_accounts.error) {
                        this.db.deleteData('accounts', account_ID)
                        if (account_ID == account_selected) {
                            configClient.account_selected = null
                            this.db.updateData('configClient', configClient)
                        }
                        console.error(`[Account] ${account.name}: ${refresh_accounts.message}`);
                        continue;
                    }

                    refresh_accounts.ID = account_ID
                    this.db.updateData('accounts', refresh_accounts, account_ID)
                    await addAccount(refresh_accounts)
                    if (account_ID == account_selected) accountSelect(refresh_accounts)
                } else if (account.meta.type == 'Mojang') {
                    console.log(`Account Type: ${account.meta.type} | Usuario: ${account.name}`);
                    popupRefresh.openPopup({
                        title: 'Conectando',
                        content: `Actualizando cuenta. Tipo: ${account.meta.type} | Usuario: ${account.name}`,
                        color: 'var(--color)',
                        background: false
                    });
                    if (account.meta.online == false) {
                        let refresh_accounts = await Mojang.login(account.name);

                        refresh_accounts.ID = account_ID
                        await addAccount(refresh_accounts)
                        this.db.updateData('accounts', refresh_accounts, account_ID)
                        if (account_ID == account_selected) accountSelect(refresh_accounts)
                        continue;
                    }

                    let refresh_accounts = await Mojang.refresh(account);

                    if (refresh_accounts.error) {
                        this.db.deleteData('accounts', account_ID)
                        if (account_ID == account_selected) {
                            configClient.account_selected = null
                            this.db.updateData('configClient', configClient)
                        }
                        console.error(`[Account] ${account.name}: ${refresh_accounts.errorMessage}`);
                        continue;
                    }

                    refresh_accounts.ID = account_ID
                    this.db.updateData('accounts', refresh_accounts, account_ID)
                    await addAccount(refresh_accounts)
                    if (account_ID == account_selected) accountSelect(refresh_accounts)
                } else {
                    console.error(`[Account] ${account.name}: Account Type Not Found`);
                    this.db.deleteData('accounts', account_ID)
                    if (account_ID == account_selected) {
                        configClient.account_selected = null
                        this.db.updateData('configClient', configClient)
                    }
                }
            }

            accounts = await this.db.readAllData('accounts')
            configClient = await this.db.readData('configClient')
            account_selected = configClient ? configClient.account_selected : null

            // (antes esto daba error al quedarse sin cuentas y el launcher no pasaba de "Conectando")
            const avisar = () => { if (caducadas.length) new popup().openPopup({
                title: 'Vuelve a iniciar sesión',
                content: `La sesión de Microsoft de <b>${caducadas.join(', ')}</b> caducó. Es normal si llevabas tiempo sin entrar o cambiaste la contraseña.`,
                color: 'var(--color)', options: true
            }); };
            if (!accounts.length) {
                configClient.account_selected = null
                await this.db.updateData('configClient', configClient);
                popupRefresh.closePopup()
                changePanel("login");
                return avisar();
            }

            if (!accounts.some(a => String(a.ID) === String(account_selected))) {
                configClient.account_selected = accounts[0].ID
                await this.db.updateData('configClient', configClient)
                await accountSelect(accounts[0])
            }

            popupRefresh.closePopup()
            changePanel("home");
            avisar();
        } else {
            popupRefresh.closePopup()
            changePanel('login');
        }
    }
}

// Copixts Co.: ¿Microsoft dice claramente que hay que volver a entrar? (contraseña cambiada, permiso retirado, meses sin usarla)
function sesionCaducada(r) {
    return r.errorType === 'oauth2' && /invalid_grant|interaction_required|login_required|consent_required/i.test(String(r.error));
}
function conTope(promesa, ms) {
    return Promise.race([promesa, new Promise((_, no) => setTimeout(() => no(new Error('Microsoft tardó demasiado en responder')), ms))]);
}

// Si algo falla al arrancar, se ve un aviso en vez de una ventana trabada
new Launcher().init().catch(e => {
    console.error('Error al arrancar el launcher:', e);
    new popup().openPopup({
        title: 'El launcher no pudo abrir bien',
        content: `Ciérralo y vuelve a abrirlo. Si sigue igual, descárgalo de nuevo en copixts-co.pages.dev o pide ayuda en el Discord.<br><br><small style="opacity:.75">${String(e?.message || e).replace(/[<>&]/g, '')}</small>`,
        color: 'red', options: true, exit: true
    });
});
