/**
 * @author Luuxis
 * Luuxis License v1.0 (voir fichier LICENSE pour les détails en FR/EN)
 */
import { config, database, logger, changePanel, appdata, setStatus, servidorEncendido, pkg, popup } from '../utils.js'
import videoFondo from '../utils/videoBackground.js'
import { subirSkinPendiente } from '../utils/skins.js'
import { modoLigero, aplicarAjustesLigeros, aplicarRendimiento, arreglarHojasNegras, asegurarPaquetes, asegurarServidorEnLista, estadoEvento, textoFalta, fechaBonita, enviarInforme, RAM_TOTAL_GB } from '../utils/copixts.js'

const { Launch, Microsoft } = require('minecraft-java-core')

// Copixts Co.: igual que Launch, pero solo descarga y revisa los archivos (no abre el juego).
class Predescarga extends Launch {
    async start() {
        try {
            const data = await this.DownloadGame();
            const ok = !!data && typeof data === 'object' && !data.error;
            this.emit('fin', ok, ok ? null : data);
        } catch (e) { this.emit('fin', false, e); }
    }
}
const { shell, ipcRenderer } = require('electron')

class Home {
    static id = "home";
    async init(config) {
        this.config = config;
        this.db = new database();
        this.news()
        this.socialLick()
        this.instancesSelect()
        document.querySelector('.settings-btn').addEventListener('click', e => changePanel('settings'))
        this.mostrarVersion()
        this.cuentaRegresiva()
        setTimeout(() => this.predescargar(), 2500)
    }

    // ---------- Copixts Co.: descarga en segundo plano ----------
    // Al abrir el launcher se revisan y bajan los archivos del evento sin abrir el juego,
    // así al pulsar JUGAR casi no hay que esperar.
    async predescargar() {
        if (this.predescarga) return;
        const estado = document.querySelector('.predescarga-estado');
        try {
            const configClient = await this.db.readData('configClient');
            const authenticator = await this.db.readData('accounts', configClient.account_selected);
            const options = (await config.getInstanceList()).find(i => i.name == configClient.instance_select);
            if (!authenticator || !options?.url) return;
            const { opt } = await this.opcionesJuego(configClient, options, authenticator);
            const p = new Predescarga();
            const pd = this.predescarga = { terminado: false, ok: false, actividad: Date.now(), ui: null, pct: null };
            const pintar = (tipo, a, b) => {
                pd.actividad = Date.now();
                const pct = b ? Math.min(100, Math.floor(a / b * 100)) : 0;
                pd.pct = pct;
                if (estado) { estado.style.display = ''; estado.textContent = `${tipo === 'check' ? 'Revisando' : 'Preparando'} el evento en segundo plano · ${pct}%`; }
                if (pd.ui) {
                    pd.ui.infoStarting.innerHTML = `${tipo === 'check' ? 'Verificando' : 'Descargando'} ${pct}%`;
                    pd.ui.progressBar.value = a; pd.ui.progressBar.max = b;
                    ipcRenderer.send('main-window-progress', { progress: a, size: b });
                }
            };
            p.on('progress', (a, b) => pintar('progress', a, b));
            p.on('check', (a, b) => pintar('check', a, b));
            p.on('extract', () => { pd.actividad = Date.now(); });
            p.on('patch', () => {
                pd.actividad = Date.now();
                if (estado) { estado.style.display = ''; estado.textContent = 'Instalando Forge en segundo plano…'; }
                if (pd.ui) pd.ui.infoStarting.innerHTML = 'Aplicando parches...';
            });
            p.on('error', e => console.warn('Predescarga:', e));
            pd.promesa = new Promise(res => p.on('fin', (ok, err) => {
                pd.terminado = true; pd.ok = ok;
                if (!ok) console.warn('La descarga en segundo plano no terminó; se reintentará al pulsar JUGAR', err);
                if (estado) {
                    if (ok && pd.pct !== null) {
                        estado.textContent = '✓ Listo para jugar';
                        setTimeout(() => { estado.style.display = 'none'; }, 4000);
                    } else estado.style.display = 'none';
                }
                res(ok);
            }));
            p.Launch(opt);
        } catch (e) {
            console.warn('No se pudo iniciar la descarga en segundo plano', e);
            if (this.predescarga) this.predescarga.terminado = true;
            if (estado) estado.style.display = 'none';
        }
    }

    // Si la descarga en segundo plano sigue en marcha, JUGAR la espera (mostrando su progreso)
    // en vez de descargar lo mismo dos veces a la vez.
    async esperarPredescarga(ui) {
        const pd = this.predescarga;
        if (!pd || pd.terminado) return;
        pd.ui = ui;
        ui.infoStarting.innerHTML = pd.pct !== null ? `Descargando ${pd.pct}%` : 'Preparando...';
        await Promise.race([
            pd.promesa,
            new Promise(res => {
                const t = setInterval(() => {
                    // si lleva 90 s sin avanzar, se sigue con el inicio normal
                    if (pd.terminado || Date.now() - pd.actividad > 90000) { clearInterval(t); res(); }
                }, 2000);
            })
        ]);
        pd.ui = null;
        document.querySelector('.predescarga-estado')?.style.setProperty('display', 'none');
    }

    // Copixts Co.: cuenta regresiva del evento y bloqueo de JUGAR (se configura en el panel → Evento)
    async nombreJugador() {
        try {
            const cc = await this.db.readData('configClient');
            return (await this.db.readData('accounts', cc.account_selected))?.name || '';
        } catch (e) { return ''; }
    }

    async cuentaRegresiva() {
        const caja = document.querySelector('.evento-cuenta');
        const titulo = document.querySelector('.evento-titulo');
        const tiempo = document.querySelector('.evento-tiempo');
        const boton = document.querySelector('.play-instance');
        if (!caja) return;
        clearInterval(this.eventoTimer);
        const pintar = async () => {
            const ev = estadoEvento(this.config, await this.nombreJugador());
            boton?.classList.toggle('bloqueado', !!ev?.bloqueado);
            if (!ev || ev.falta < -6 * 3600 * 1000) { caja.style.display = 'none'; return; }
            caja.style.display = '';
            if (ev.falta > 0) {
                titulo.textContent = `${ev.titulo} empieza en`;
                tiempo.textContent = textoFalta(ev.falta);
                caja.title = fechaBonita(ev.inicio) + (ev.bloqueado ? ' · JUGAR se desbloquea a esa hora' : ev.exento ? ' · tu cuenta puede entrar antes' : '');
            } else {
                titulo.textContent = ev.titulo;
                tiempo.textContent = '¡YA EMPEZÓ!';
                caja.title = '';
            }
        };
        await pintar();
        this.eventoTimer = setInterval(pintar, 1000);
        // Se vuelve a leer la configuración cada 2 minutos por si se cambia la hora desde el panel
        clearInterval(this.eventoRefresco);
        this.eventoRefresco = setInterval(async () => {
            const cfg = await config.GetConfig().catch(() => null);
            if (cfg && !cfg.error) this.config.evento = cfg.evento;
        }, 120000);
    }

    // true si se puede jugar; si no, avisa cuánto falta
    async puedeJugar() {
        const cfg = await config.GetConfig().catch(() => null);
        if (cfg && !cfg.error) this.config.evento = cfg.evento;
        const ev = estadoEvento(this.config, await this.nombreJugador());
        if (!ev?.bloqueado) return true;
        new popup().openPopup({
            title: 'Todavía no empieza',
            content: `${escHTML(ev.titulo)} empieza el <b>${escHTML(fechaBonita(ev.inicio))}</b>.<br>Faltan <b>${escHTML(textoFalta(ev.falta))}</b>.<br><br>El botón JUGAR se desbloquea solo a esa hora.`,
            color: 'var(--color)',
            options: true
        });
        return false;
    }

    // Copixts Co.: con el servidor apagado, el juego tardaba minutos en abrir para acabar en "conexión rechazada". Se avisa antes.
    async seguirApagado() {
        if (servidorEncendido() !== false) return true;
        return new Promise(res => {
            const p = new popup();
            p.openPopup({
                title: 'El servidor está apagado',
                content: `<div style="text-align:left">Se enciende para el evento y las pruebas; los avisos salen en el Discord.<br><br>Si abres Minecraft ahora, no podrás entrar hasta que esté encendido.
                    <div style="display:flex;margin-top:16px"><button id="abrir-igual" class="boton-informe" style="flex:1;cursor:pointer;padding:10px 14px;border-radius:10px;border:2px solid currentColor;background:transparent;color:inherit;font:inherit;font-weight:700">Abrir Minecraft igual</button></div></div>`,
                color: 'var(--color)', options: true
            });
            document.getElementById('abrir-igual').addEventListener('click', () => { p.closePopup(); res(true); });
            document.querySelector('.popup-button').addEventListener('click', () => res(false), { once: true });
        });
    }

    // Copixts Co.: muestra la versión instalada y si hay una más nueva en GitHub.
    async mostrarVersion() {
        const num = document.querySelector('.launcher-version-num');
        const estado = document.querySelector('.launcher-version-estado');
        if (!num || !estado) return;
        num.textContent = `Launcher v${pkg.version}`;
        const cmp = (a, b) => {
            const x = String(a).replace(/^v/, '').split('.').map(n => parseInt(n) || 0);
            const y = String(b).replace(/^v/, '').split('.').map(n => parseInt(n) || 0);
            for (let i = 0; i < Math.max(x.length, y.length); i++) {
                if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) - (y[i] || 0);
            }
            return 0;
        };
        try {
            const repo = String(pkg.repository?.url || '').match(/github\.com\/([^/]+\/[^/.]+)/)?.[1];
            if (!repo) throw new Error('sin repositorio');
            const ctrl = new AbortController();
            const t = setTimeout(() => ctrl.abort(), 8000);
            const res = await fetch(`https://api.github.com/repos/${repo}/releases/latest`, { signal: ctrl.signal, cache: 'no-store' });
            clearTimeout(t);
            if (!res.ok) throw new Error('HTTP ' + res.status);
            const rel = await res.json();
            // la versión de Mac se publica aparte y puede tardar: no se avisa hasta que exista
            const lista = process.platform !== 'darwin' || (rel.assets || []).some(a => /mac-universal\.dmg$/i.test(a.name));
            const ultima = lista ? String(rel.tag_name || '').replace(/^v/, '') : '';
            if (ultima && cmp(ultima, pkg.version) > 0) {
                estado.textContent = `Nueva versión v${ultima} · Actualizar`;
                estado.className = 'launcher-version-estado nueva';
                estado.title = 'Descarga e instala la nueva versión (el launcher se reinicia solo)';
                estado.onclick = () => this.actualizarAhora(estado);
            } else {
                estado.textContent = 'Actualizado ✓';
                estado.className = 'launcher-version-estado ok';
            }
        } catch (e) {
            estado.textContent = 'versión instalada';
            estado.className = 'launcher-version-estado';
        }
    }

    actualizarAhora(estado) {
        // En Mac la app no lleva firma de pago de Apple, así que no puede actualizarse sola:
        // se abre la página para descargar la versión nueva.
        if (process.platform === 'darwin') {
            shell.openExternal('https://copixts-co.pages.dev/');
            estado.textContent = 'Descarga la nueva versión en la página';
            return;
        }
        estado.onclick = null;
        estado.className = 'launcher-version-estado';
        estado.textContent = 'Descargando actualización...';
        ipcRenderer.removeAllListeners('main-update-progress');
        ipcRenderer.on('main-update-progress', (_, p) => {
            estado.textContent = `Descargando... ${Math.round(p.percent || 0)}%`;
        });
        ipcRenderer.removeAllListeners('main-update-error');
        ipcRenderer.on('main-update-error', () => {
            estado.textContent = 'Error. Cierra y abre el launcher';
        });
        ipcRenderer.invoke('update-app')
            .then(() => ipcRenderer.send('start-update'))
            .catch(() => { estado.textContent = 'Error. Cierra y abre el launcher'; });
    }

    async news() {
        let newsElement = document.querySelector('.news-list');
        let news = await config.getNews(this.config).then(res => res).catch(err => false);
        if (news) {
            if (!news.length) {
                let blockNews = document.createElement('div');
                const date = this.getdate(new Date())
                blockNews.classList.add('news-block');
                blockNews.innerHTML = `
                    <div class="news-header">
                        <img class="server-status-icon" src="assets/images/icon/emblema.png">
                        <div class="header-text">
                            <div class="title">Todavía no hay noticias.</div>
                        </div>
                        <div class="date">
                            <div class="day">${date.day}</div>
                            <div class="month">${date.month}</div>
                        </div>
                    </div>
                    <div class="news-content">
                        <div class="bbWrapper">
                            <p>Aquí verás los anuncios de los eventos de Copixts Co.</p>
                        </div>
                    </div>`
                newsElement.appendChild(blockNews);
            } else {
                for (let News of news) {
                    let date = this.getdate(News.publish_date)
                    let blockNews = document.createElement('div');
                    blockNews.classList.add('news-block');
                    blockNews.innerHTML = `
                        <div class="news-header">
                            <img class="server-status-icon" src="assets/images/icon/emblema.png">
                            <div class="header-text">
                                <div class="title">${escHTML(News.title ?? '')}</div>
                            </div>
                            <div class="date">
                                <div class="day">${date.day}</div>
                                <div class="month">${date.month}</div>
                            </div>
                        </div>
                        <div class="news-content">
                            <div class="bbWrapper">
                                <p>${escHTML(News.content ?? '').replace(/\n/g, '<br>')}</p>
                                <p class="news-author">Autor - <span>${escHTML(News.author ?? 'Copixts Co.')}</span></p>
                            </div>
                        </div>`
                    newsElement.appendChild(blockNews);
                }
            }
        } else {
            let blockNews = document.createElement('div');
            const date = this.getdate(new Date())
            blockNews.classList.add('news-block');
            blockNews.innerHTML = `
                <div class="news-header">
                        <img class="server-status-icon" src="assets/images/icon/emblema.png">
                        <div class="header-text">
                            <div class="title">Error.</div>
                        </div>
                        <div class="date">
                            <div class="day">${date.day}</div>
                            <div class="month">${date.month}</div>
                        </div>
                    </div>
                    <div class="news-content">
                        <div class="bbWrapper">
                            <p>No se pudieron cargar las noticias.</br>Revisa tu conexión a internet.</p>
                        </div>
                    </div>`
            newsElement.appendChild(blockNews);
        }
    }

    socialLick() {
        document.querySelectorAll('.social-block').forEach(e => {
            e.addEventListener('click', () => {
                const url = e.dataset.url;
                if ('https:' !== new URL(url).protocol) return;
                shell.openExternal(url)
            })
        })
    }

    async instancesSelect() {
        let configClient = await this.db.readData('configClient')
        let auth = await this.db.readData('accounts', configClient.account_selected)
        let instancesList = await config.getInstanceList()
        let instanceSelect = instancesList.find(i => i.name == configClient?.instance_select) ? configClient?.instance_select : null

        let instanceBTN = document.querySelector('.play-instance')
        let instancePopup = document.querySelector('.instance-popup')
        let instancesListPopup = document.querySelector('.instances-List')
        let instanceCloseBTN = document.querySelector('.close-popup')

        if (instancesList.length === 1) {
            document.querySelector('.instance-select').style.display = 'none'
            instanceBTN.style.paddingRight = '0'
        }

        if (!instanceSelect) {
            let newInstanceSelect = instancesList.find(i => i.whitelistActive == false)
            let configClient = await this.db.readData('configClient')
            configClient.instance_select = newInstanceSelect.name
            instanceSelect = newInstanceSelect.name
            await this.db.updateData('configClient', configClient)
        }

        for (let instance of instancesList) {
            if (instance.whitelistActive) {
                let whitelist = instance.whitelist.find(whitelist => whitelist == auth?.name)
                if (whitelist !== auth?.name) {
                    if (instance.name == instanceSelect) {
                        let newInstanceSelect = instancesList.find(i => i.whitelistActive == false)
                        let configClient = await this.db.readData('configClient')
                        configClient.instance_select = newInstanceSelect.name
                        instanceSelect = newInstanceSelect.name
                        setStatus(newInstanceSelect.status)
                        await this.db.updateData('configClient', configClient)
                    }
                }
            } else console.log(`Initializing instance ${instance.name}...`)
            if (instance.name == instanceSelect) setStatus(instance.status)
        }

        instancePopup.addEventListener('click', async e => {
            let configClient = await this.db.readData('configClient')

            if (e.target.classList.contains('instance-elements')) {
                let newInstanceSelect = e.target.id
                let activeInstanceSelect = document.querySelector('.active-instance')

                if (activeInstanceSelect) activeInstanceSelect.classList.toggle('active-instance');
                e.target.classList.add('active-instance');

                configClient.instance_select = newInstanceSelect
                await this.db.updateData('configClient', configClient)
                instanceSelect = instancesList.filter(i => i.name == newInstanceSelect)
                instancePopup.style.display = 'none'
                let instance = await config.getInstanceList()
                let options = instance.find(i => i.name == configClient.instance_select)
                await setStatus(options.status)
            }
        })

        instanceBTN.addEventListener('click', async e => {
            let configClient = await this.db.readData('configClient')
            let instanceSelect = configClient.instance_select
            let auth = await this.db.readData('accounts', configClient.account_selected)

            if (e.target.classList.contains('instance-select')) {
                instancesListPopup.innerHTML = ''
                for (let instance of instancesList) {
                    if (instance.whitelistActive) {
                        instance.whitelist.map(whitelist => {
                            if (whitelist == auth?.name) {
                                if (instance.name == instanceSelect) {
                                    instancesListPopup.innerHTML += `<div id="${escHTML(instance.name)}" class="instance-elements active-instance">${escHTML(instance.name)}</div>`
                                } else {
                                    instancesListPopup.innerHTML += `<div id="${escHTML(instance.name)}" class="instance-elements">${escHTML(instance.name)}</div>`
                                }
                            }
                        })
                    } else {
                        if (instance.name == instanceSelect) {
                            instancesListPopup.innerHTML += `<div id="${escHTML(instance.name)}" class="instance-elements active-instance">${escHTML(instance.name)}</div>`
                        } else {
                            instancesListPopup.innerHTML += `<div id="${escHTML(instance.name)}" class="instance-elements">${escHTML(instance.name)}</div>`
                        }
                    }
                }

                instancePopup.style.display = 'flex'
            }

            if (!e.target.classList.contains('instance-select') && await this.puedeJugar() && await this.seguirApagado()) this.startGame()
        })

        instanceCloseBTN.addEventListener('click', () => instancePopup.style.display = 'none')
    }

    // Copixts Co.: opciones de minecraft-java-core (las usan JUGAR y la descarga en segundo plano)
    async opcionesJuego(configClient, options, authenticator) {
        // Copixts Co.: cuentas no premium. minecraft-java-core les pone de token un UUID inventado; el
        // cliente con TrueUUID lo toma como sesión real, intenta validarla con Mojang, falla y el
        // servidor lo echa ("Offline login was denied to protect your premium save"). Con token "0"
        // TrueUUID sabe que es una cuenta sin sesión y el servidor la deja entrar como no premium.
        if (authenticator?.meta?.type !== 'Xbox' && authenticator?.meta?.online === false) {
            authenticator = { ...authenticator, access_token: '0' };
        }
        const opt = {
            url: options.url,
            authenticator: authenticator,
            timeout: 10000,
            path: `${await appdata()}/${process.platform == 'darwin' ? this.config.dataDirectory : `.${this.config.dataDirectory}`}`,
            instance: options.name,
            version: options.loader.minecraft_version,
            detached: configClient.launcher_config.closeLauncher == "close-all" ? false : true,
            downloadFileMultiple: configClient.launcher_config.download_multi,
            // Copixts Co.: en los Mac con chip Apple (M1 en adelante) se usa el Java de Apple Silicon. Antes se bajaba
            // el de Intel: sin Rosetta instalado el juego no abría, y con Rosetta iba mucho más lento.
            intelEnabledMac: false,

            loader: {
                type: options.loader.loader_type,
                build: options.loader.loader_version,
                enable: options.loader.loader_type == 'none' ? false : true
            },

            verify: options.verify,

            ignored: [...options.ignored],

            java: {
                path: configClient.java_config.java_path,
            },

            // Copixts Co.: recolector de basura afinado para modpacks grandes (menos tirones)
            JVM_ARGS: [
                '-XX:+UseG1GC', '-XX:+ParallelRefProcEnabled', '-XX:MaxGCPauseMillis=200',
                '-XX:+UnlockExperimentalVMOptions', '-XX:+DisableExplicitGC', '-XX:G1NewSizePercent=30',
                '-XX:G1MaxNewSizePercent=40', '-XX:G1HeapRegionSize=8M', '-XX:G1ReservePercent=20',
                '-XX:InitiatingHeapOccupancyPercent=15', '-Dfile.encoding=UTF-8',
                ...(options.jvm_args ? options.jvm_args : [])
            ],
            // Copixts Co.: al pulsar JUGAR entra directo al servidor del evento (Quick Play de 1.20+)
            GAME_ARGS: [
                ...(options.game_args ? options.game_args : []),
                ...(options.autoConnect !== false && options.status?.ip
                    ? ['--quickPlayMultiplayer', options.status.port && options.status.port != 25565 ? `${options.status.ip}:${options.status.port}` : options.status.ip]
                    : [])
            ],

            screen: {
                width: configClient.game_config.screen_size.width,
                height: configClient.game_config.screen_size.height
            },

            memory: {
                min: `${configClient.java_config.java_memory.min * 1024}M`,
                max: `${configClient.java_config.java_memory.max * 1024}M`
            }
        }

        // Copixts Co.: modo PC de 8 GB → la RAM mínima queda en 2 GB (el juego toma memoria a medida
        // que la necesita en vez de reservarla toda de golpe) y se aplican ajustes de video ligeros una vez.
        const ligero = modoLigero(configClient);
        // menos memoria repetida en textos (ayuda con ~500 mods)
        if (ligero) opt.JVM_ARGS.push('-XX:+UseStringDeduplication');
        if (ligero) opt.memory.min = `${Math.min(2048, configClient.java_config.java_memory.max * 1024)}M`;

        return { opt, ligero };
    }

    // Copixts Co.: renueva la sesión de Microsoft justo antes de jugar. Antes solo se renovaba al abrir
    // el launcher; si quedaba abierto mucho rato el token caducaba, Mojang no confirmaba la cuenta y
    // el servidor (TrueUUID) echaba al jugador premium con "This name is already bound to a premium
    // UUID. Offline login is not allowed after authentication failure".
    async cuentaFresca(acc) {
        if (acc?.meta?.type !== 'Xbox') return { acc, ok: true };
        try {
            const ms = new Microsoft(this.config.client_id);
            let r = await ms.refresh(acc);
            if (r?.error) r = await ms.refresh({ ...acc, meta: { ...acc.meta, access_token_expires_in: 0 } }); // fuerza token nuevo
            if (r?.error) {
                console.warn('[Cuenta] no se pudo renovar la sesión:', r);
                return { acc, ok: r.errorType === 'network' };   // sin internet: se intenta igual
            }
            r.ID = acc.ID;
            await this.db.updateData('accounts', r, acc.ID);
            return { acc: r, ok: true };
        } catch (e) {
            console.warn('[Cuenta] error renovando la sesión', e);
            return { acc, ok: true };
        }
    }

    async startGame() {
        let launch = new Launch()
        let configClient = await this.db.readData('configClient')
        let instance = await config.getInstanceList()
        let authenticator = await this.db.readData('accounts', configClient.account_selected)
        let options = instance.find(i => i.name == configClient.instance_select)

        let playInstanceBTN = document.querySelector('.play-instance')
        let infoStartingBOX = document.querySelector('.info-starting-game')
        let infoStarting = document.querySelector(".info-starting-game-text")
        let progressBar = document.querySelector('.progress-bar')

        // Copixts Co.: si la descarga en segundo plano sigue, se espera a que termine
        playInstanceBTN.style.display = "none"
        infoStartingBOX.style.display = "block"
        progressBar.style.display = "";
        await this.esperarPredescarga({ infoStarting, progressBar });

        infoStarting.innerHTML = 'Verificando tu cuenta...';
        const sesion = await this.cuentaFresca(authenticator);
        authenticator = sesion.acc;
        if (!sesion.ok) {
            playInstanceBTN.style.display = "flex"
            infoStartingBOX.style.display = "none"
            new popup().openPopup({
                title: 'Tu sesión de Microsoft caducó',
                content: 'No se pudo confirmar tu cuenta premium con Microsoft y el servidor no te dejaría entrar.<br><br>Ve a <b>Ajustes → Cuentas</b>, quita tu cuenta y vuelve a iniciar sesión con Microsoft. Después pulsa JUGAR.',
                color: 'var(--color)',
                options: true
            });
            return;
        }

        // Copixts Co.: si la skin (no premium) no llegó a subirse, se reintenta ahora; como mucho 5 s de espera
        await Promise.race([subirSkinPendiente(this.db), new Promise(r => setTimeout(r, 5000))]);

        const { opt, ligero } = await this.opcionesJuego(configClient, options, authenticator);

        // Copixts Co.: se guardan las últimas líneas del juego para explicar un cierre inesperado
        const logTail = [];
        const startedAt = Date.now();
        const gameDir = require('path').join(opt.path, 'instances', options.name);

        // Copixts Co.: el modpack traía los shaders encendidos por defecto (muy pesados y causa de
        // crasheos en PCs normales). Se apagan UNA sola vez; quien quiera los vuelve a activar.
        if (!configClient.shaders_off_v1) {
            try {
                const fs = require('fs'), f = require('path').join(gameDir, 'config', 'oculus.properties');
                if (fs.existsSync(f)) fs.writeFileSync(f, fs.readFileSync(f, 'utf8').replace(/^enableShaders=true/m, 'enableShaders=false'));
            } catch (e) { console.warn('No se pudo ajustar oculus.properties', e); }
            configClient.shaders_off_v1 = true;
            await this.db.updateData('configClient', configClient);
        }

        // Copixts Co.: el minimapa de Xaero arriba a la derecha tapaba la vista. Se apaga UNA sola vez
        // (quien lo quiera lo vuelve a activar en sus ajustes con la tecla Y; el mapa grande con M sigue igual).
        if (!configClient.minimapa_off_v1) {
            try {
                const fs = require('fs'), p = require('path'), f = p.join(gameDir, 'config', 'xaerominimap.txt');
                if (fs.existsSync(f)) fs.writeFileSync(f, fs.readFileSync(f, 'utf8').replace(/^minimap:true/m, 'minimap:false'));
                else { fs.mkdirSync(p.dirname(f), { recursive: true }); fs.writeFileSync(f, 'minimap:false\n'); }
                configClient.minimapa_off_v1 = true;
                await this.db.updateData('configClient', configClient);
            } catch (e) { console.warn('No se pudo apagar el minimapa', e); }
        }

        if (ligero && !configClient.ligero_aplicado_v1) {
            const f = aplicarAjustesLigeros(gameDir);
            if (f) { configClient.ligero_aplicado_v1 = true; await this.db.updateData('configClient', configClient); }
        }
        if (ligero && !configClient.rendimiento_v1) {
            if (aplicarRendimiento(gameDir)) { configClient.rendimiento_v1 = true; await this.db.updateData('configClient', configClient); }
        }
        if (!configClient.hojas_v1 && arreglarHojasNegras(gameDir)) { configClient.hojas_v1 = true; await this.db.updateData('configClient', configClient); }

        // Copixts Co.: paquetes de texturas del modpack (zombis de TZP) activados aunque el options.txt
        // se haya creado sin ellos. La primera vez se activan todos los del modpack; luego solo TZP.
        try {
            if (asegurarPaquetes(gameDir, !configClient.paquetes_v1)) console.log('Paquetes de texturas del evento activados');
            if (!configClient.paquetes_v1 && require('fs').existsSync(require('path').join(gameDir, 'options.txt'))) {
                configClient.paquetes_v1 = true;
                await this.db.updateData('configClient', configClient);
            }
        } catch (e) { console.warn('No se pudieron activar los paquetes de texturas', e); }

        // Copixts Co.: el servidor del evento siempre aparece arriba en Multijugador (si la primera
        // conexión falla, el jugador puede volver a entrar desde la lista).
        try {
            if (options.status?.ip) {
                const dir = options.status.port && options.status.port != 25565 ? `${options.status.ip}:${options.status.port}` : options.status.ip;
                asegurarServidorEnLista(gameDir, `Copixts Co. - ${options.status.nameServer || options.name}`, dir);
            }
        } catch (e) { console.warn('No se pudo añadir el servidor a la lista', e); }

        launch.Launch(opt);

        playInstanceBTN.style.display = "none"
        infoStartingBOX.style.display = "block"
        progressBar.style.display = "";
        ipcRenderer.send('main-window-progress-load')

        launch.on('extract', extract => {
            ipcRenderer.send('main-window-progress-load')
            console.log(extract);
        });

        launch.on('progress', (progress, size) => {
            infoStarting.innerHTML = `Descargando ${((progress / size) * 100).toFixed(0)}%`
            ipcRenderer.send('main-window-progress', { progress, size })
            progressBar.value = progress;
            progressBar.max = size;
        });

        launch.on('check', (progress, size) => {
            infoStarting.innerHTML = `Verificando ${((progress / size) * 100).toFixed(0)}%`
            ipcRenderer.send('main-window-progress', { progress, size })
            progressBar.value = progress;
            progressBar.max = size;
        });

        launch.on('estimated', (time) => {
            let hours = Math.floor(time / 3600);
            let minutes = Math.floor((time - hours * 3600) / 60);
            let seconds = Math.floor(time - hours * 3600 - minutes * 60);
            console.log(`${hours}h ${minutes}m ${seconds}s`);
        })

        launch.on('speed', (speed) => {
            console.log(`${(speed / 1067008).toFixed(2)} Mb/s`)
        })

        launch.on('patch', patch => {
            console.log(patch);
            ipcRenderer.send('main-window-progress-load')
            infoStarting.innerHTML = `Aplicando parches...`
        });

        // Copixts Co.: la primera línea del juego oculta el launcher (y suelta el video de fondo para gastar
        // menos memoria mientras juegas). El registro del juego ya NO se copia entero en la consola del
        // launcher (ocupaba memoria y CPU todo el rato): solo se guardan las últimas 400 líneas para el informe.
        let juegoAbierto = false;
        launch.on('data', (e) => {
            if (!juegoAbierto) {
                juegoAbierto = true;
                progressBar.style.display = "none"
                if (configClient.launcher_config.closeLauncher == 'close-launcher') {
                    ipcRenderer.send("main-window-hide")
                    videoFondo.liberar();
                };
                new logger('Minecraft', '#36b030');
                ipcRenderer.send('main-window-progress-load')
                infoStarting.innerHTML = `Abriendo Minecraft...`
            }
            for (const line of String(e).split(/\r?\n/)) { if (line.trim()) logTail.push(line); }
            if (logTail.length > 400) logTail.splice(0, logTail.length - 400);
        })

        launch.on('close', code => {
            if (configClient.launcher_config.closeLauncher == 'close-launcher') {
                ipcRenderer.send("main-window-show")
                videoFondo.restaurar();
            };
            ipcRenderer.send('main-window-progress-reset')
            infoStartingBOX.style.display = "none"
            playInstanceBTN.style.display = "flex"
            infoStarting.innerHTML = `Verificando`
            new logger(pkg.name, '#7289da');
            console.log('Close', code);
            // code: número de salida del juego (0 = cierre normal). Si no es número, se busca un crash reciente.
            if (typeof code === 'number' ? code !== 0 : hayCrashReciente(gameDir, startedAt)) mostrarCierreInesperado(code, logTail, gameDir, startedAt, {
                servidor: this.config.skinServer,
                jugador: authenticator?.name,
                ram: `${opt.memory.min}-${opt.memory.max}${ligero ? ' (modo rendimiento)' : ''}`
            });
        });

        launch.on('error', err => {
            let popupError = new popup()

            popupError.openPopup({
                title: 'No se pudo iniciar el juego',
                content: explicarError(err),
                color: 'red',
                options: true
            })

            if (configClient.launcher_config.closeLauncher == 'close-launcher') {
                ipcRenderer.send("main-window-show")
            };
            ipcRenderer.send('main-window-progress-reset')
            infoStartingBOX.style.display = "none"
            playInstanceBTN.style.display = "flex"
            infoStarting.innerHTML = `Verificando`
            new logger(pkg.name, '#7289da');
            console.log(err);
        });
    }

    getdate(e) {
        let date = new Date(e)
        let year = date.getFullYear()
        let month = date.getMonth() + 1
        let day = date.getDate()
        let allMonth = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
        return { year: year, month: allMonth[month - 1], day: day }
    }
}
export default Home;

// ---------- Copixts Co.: errores entendibles ----------
function textoError(err) {
    if (!err) return 'Error desconocido';
    if (typeof err === 'string') return err;
    const e = err.error ?? err.message ?? err;
    if (typeof e === 'string') return e;
    if (e && e.message) return e.message;
    try { return JSON.stringify(e); } catch { return String(e); }
}
const escHTML = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

function explicarError(err) {
    const t = textoError(err);
    let pista = 'Si sigue pasando, toma una captura de este mensaje y mándasela a Copixts por Discord.';
    if (/ENOTFOUND|ETIMEDOUT|ECONNRESET|ECONNREFUSED|EAI_AGAIN|fetch failed|network|socket hang up/i.test(t))
        pista = 'Parece un problema de conexión: revisa tu internet y vuelve a intentarlo. Si tienes antivirus o VPN, prueba desactivándolo un momento.';
    else if (/EPERM|EACCES|EBUSY|operation not permitted|permission/i.test(t))
        pista = 'Windows o el antivirus no dejaron guardar un archivo. Cierra Minecraft si está abierto, añade el launcher como excepción del antivirus y vuelve a intentarlo.';
    else if (/ENOSPC|no space/i.test(t))
        pista = 'No queda espacio en el disco. Libera al menos 5 GB y vuelve a intentarlo.';
    else if (/java/i.test(t))
        pista = 'Hubo un problema con Java. Cierra el launcher, vuelve a abrirlo y dale a JUGAR otra vez para que lo descargue de nuevo.';
    return `<div style="text-align:left">${escHTML(pista)}<br><br><small style="opacity:.75">Detalle técnico: ${escHTML(t).slice(0, 600)}</small></div>`;
}

function archivosRecientes(dir, startedAt, filtro) {
    const fs = require('fs'), path = require('path');
    try {
        return fs.readdirSync(dir).filter(filtro).map(n => path.join(dir, n))
            .filter(p => fs.statSync(p).mtimeMs >= startedAt - 5000)
            .sort((a, b) => fs.statSync(b).mtimeMs - fs.statSync(a).mtimeMs);
    } catch (e) { return []; }
}
function hayCrashReciente(gameDir, startedAt) {
    const path = require('path');
    return archivosRecientes(path.join(gameDir, 'crash-reports'), startedAt, n => n.endsWith('.txt')).length > 0
        || archivosRecientes(gameDir, startedAt, n => /^hs_err_pid.*\.log$/.test(n)).length > 0;
}

// Diagnóstico a partir de: crash report de Minecraft, hs_err de Java (fallo nativo) y final del log
function diagnosticoCierre({ crash, hserr, tail, code }) {
    const frame = (hserr.match(/^#\s*Problematic frame:\s*\n#\s*(.*)$/m) || [])[1] || '';
    const gpu = /atio6axx|atioglxx|amdxx|nvoglv|nvwgf|ig[0-9]+icd|igxelpicd|igvk|opengl32|ati[a-z0-9]*\.dll/i;
    if (/OutOfMemoryError|Java heap space|GC overhead limit/i.test(crash + tail + hserr))
        return 'Al juego le faltó memoria RAM. Ve a Ajustes y sube la RAM (con este modpack se necesitan 6–8 GB) y cierra otros programas (navegador, Discord, OBS).';
    if (/Native memory allocation|malloc\) failed|Out of Memory Error|insufficient memory/i.test(hserr))
        return 'El PC se quedó sin memoria RAM física. Cierra todos los demás programas y en Ajustes baja un poco la RAM del juego (que quede al menos 3–4 GB libre para Windows).';
    if (/Could not reserve enough space|Invalid maximum heap size|Error occurred during initialization of VM/i.test(tail + hserr))
        return 'Le pusiste más RAM de la que tu PC puede dar. Ve a Ajustes y bájala.';
    if (gpu.test(frame) || gpu.test(crash.slice(0, 4000)) || /Pixel format not accelerated|GLFW error 65542|WGL: The driver does not appear to support OpenGL/i.test(tail + crash))
        return 'El fallo viene del driver de la tarjeta de video. Actualiza los drivers (NVIDIA, AMD o Intel) desde la página del fabricante, reinicia el PC y deja los shaders apagados.';
    if (/Missing or unsupported mandatory dependencies|Mod Loading has failed|ModLoadingException|NoClassDefFoundError|ClassNotFoundException|Mixin apply failed/i.test(crash + tail))
        return 'Algún mod no cargó bien. Cierra el launcher, vuelve a abrirlo y dale a JUGAR para que revise y repare los archivos.';
    // -805306369 (Windows a veces lo da como 3489660927): el juego se congeló y Windows lo cerró,
    // casi siempre por falta de memoria mientras cargaba los mods.
    if (String(code) === '-805306369' || String(code) === '3489660927')
        return 'El juego se congeló y se cerró (normalmente por falta de memoria mientras carga los mods). Cierra el navegador, Discord y otros programas, deja la RAM del juego en 5 GB (Ajustes) y vuelve a intentarlo. La primera carga puede tardar varios minutos: espera aunque parezca congelado.';
    const desc = (crash.match(/^Description:\s*(.*)$/m) || [])[1];
    if (desc) return `Minecraft se cerró por un error ("${desc}"). Copixts recibirá el informe para revisarlo.`;
    if (frame) return `Java se cerró por un fallo nativo (${frame.slice(0, 120)}). Copixts recibirá el informe para revisarlo.`;
    return `Minecraft se cerró por un error (código ${code}). Copixts recibirá el informe para revisarlo.`;
}

function mostrarCierreInesperado(code, logTail, gameDir, startedAt, extra = {}) {
    const fs = require('fs'), path = require('path'), os = require('os');
    const { clipboard, shell } = require('electron');
    const leer = (f, max) => { try { const s = fs.readFileSync(f, 'utf8'); return max ? s.slice(0, max) : s; } catch (e) { return ''; } };
    const crashFile = archivosRecientes(path.join(gameDir, 'crash-reports'), startedAt, n => n.endsWith('.txt'))[0];
    const hsFile = archivosRecientes(gameDir, startedAt, n => /^hs_err_pid.*\.log$/.test(n))[0];
    const crash = crashFile ? leer(crashFile, 30000) : '';
    const hserr = hsFile ? leer(hsFile, 30000) : '';
    let latest = '';
    try { latest = fs.readFileSync(path.join(gameDir, 'logs', 'latest.log'), 'utf8').split(/\r?\n/).slice(-300).join('\n'); } catch (e) { }
    const tail = (latest || logTail.join('\n')).split(/\r?\n/).slice(-120).join('\n');
    const pista = diagnosticoCierre({ crash, hserr, tail, code });
    const informe = [
        `Informe de Copixts Co. Launcher ${pkg.version} - ${new Date().toLocaleString()}`,
        `Código de salida: ${code}`,
        `Jugador: ${extra.jugador || '?'} | RAM del juego: ${extra.ram || '?'}`,
        `Sistema: ${os.type()} ${os.release()} | RAM total: ${Math.round(os.totalmem() / 1024 ** 3)} GB | libre: ${Math.round(os.freemem() / 1024 ** 3)} GB | CPU: ${os.cpus()[0]?.model || '?'}`,
        `Diagnóstico: ${pista}`, '',
        crash ? '===== CRASH REPORT =====\n' + crash : '(sin crash report de Minecraft)', '',
        hserr ? '===== FALLO NATIVO DE JAVA (hs_err) =====\n' + hserr.slice(0, 15000) : '(sin hs_err)', '',
        '===== ÚLTIMAS LÍNEAS DEL JUEGO =====', (latest || logTail.join('\n')).slice(-20000)
    ].join('\n');
    const archivo = path.join(gameDir, 'informe-copixts.txt');
    try { fs.writeFileSync(archivo, informe, 'utf8'); } catch (e) { }

    const p = new popup();
    p.openPopup({
        title: 'Minecraft se cerró inesperadamente',
        color: 'var(--color)',
        options: true,
        content: `<div style="text-align:left">${escHTML(pista)}<br><br>
            <small style="opacity:.75">Código de salida: ${escHTML(code)}. El informe se guardó en:<br>${escHTML(archivo)}</small>
            <div id="estado-envio" style="margin-top:10px;font-weight:700">Enviando el informe a Copixts…</div>
            <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:14px">
              <button id="copiar-informe" class="boton-informe" style="flex:1;cursor:pointer;padding:10px 14px;border-radius:10px;border:2px solid currentColor;background:transparent;color:inherit;font:inherit;font-weight:700">Copiar informe</button>
              <button id="abrir-carpeta" class="boton-informe" style="flex:1;cursor:pointer;padding:10px 14px;border-radius:10px;border:2px solid currentColor;background:transparent;color:inherit;font:inherit;font-weight:700">Abrir carpeta</button>
              <button id="pedir-ayuda" class="boton-informe" style="flex:1;cursor:pointer;padding:10px 14px;border-radius:10px;border:2px solid currentColor;background:transparent;color:inherit;font:inherit;font-weight:700">Pedir ayuda en Discord</button>
            </div></div>`
    });
    document.getElementById('copiar-informe')?.addEventListener('click', e => {
        clipboard.writeText(informe); e.target.textContent = '¡Copiado!';
    });
    document.getElementById('abrir-carpeta')?.addEventListener('click', () => shell.openPath(gameDir));
    document.getElementById('pedir-ayuda')?.addEventListener('click', () => shell.openExternal('https://discord.gg/kaXSKQ5ZnJ'));

    // Copixts Co.: el informe llega solo al panel de administración (pestaña Fallos)
    enviarInforme(extra.servidor, {
        jugador: extra.jugador, version: pkg.version,
        so: `${os.type()} ${os.release()}`, ram: `${Math.round(RAM_TOTAL_GB)} GB · juego ${extra.ram || '?'}`,
        codigo: String(code), diagnostico: pista, informe
    }).then(() => {
        const e = document.getElementById('estado-envio');
        if (e) e.textContent = '✓ El informe le llegó a Copixts. No hace falta que lo copies.';
    }).catch(() => {
        const e = document.getElementById('estado-envio');
        if (e) e.textContent = 'No se pudo enviar el informe solo: pulsa "Copiar informe" y pégaselo a Copixts por Discord.';
    });
}
