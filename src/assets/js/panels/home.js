/**
 * @author Luuxis
 * Luuxis License v1.0 (voir fichier LICENSE pour les détails en FR/EN)
 */
import { config, database, logger, changePanel, appdata, setStatus, pkg, popup } from '../utils.js'

const { Launch } = require('minecraft-java-core')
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
                                <div class="title">${News.title}</div>
                            </div>
                            <div class="date">
                                <div class="day">${date.day}</div>
                                <div class="month">${date.month}</div>
                            </div>
                        </div>
                        <div class="news-content">
                            <div class="bbWrapper">
                                <p>${News.content.replace(/\n/g, '</br>')}</p>
                                <p class="news-author">Autor - <span>${News.author}</span></p>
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
                                    instancesListPopup.innerHTML += `<div id="${instance.name}" class="instance-elements active-instance">${instance.name}</div>`
                                } else {
                                    instancesListPopup.innerHTML += `<div id="${instance.name}" class="instance-elements">${instance.name}</div>`
                                }
                            }
                        })
                    } else {
                        if (instance.name == instanceSelect) {
                            instancesListPopup.innerHTML += `<div id="${instance.name}" class="instance-elements active-instance">${instance.name}</div>`
                        } else {
                            instancesListPopup.innerHTML += `<div id="${instance.name}" class="instance-elements">${instance.name}</div>`
                        }
                    }
                }

                instancePopup.style.display = 'flex'
            }

            if (!e.target.classList.contains('instance-select')) this.startGame()
        })

        instanceCloseBTN.addEventListener('click', () => instancePopup.style.display = 'none')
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

        let opt = {
            url: options.url,
            authenticator: authenticator,
            timeout: 10000,
            path: `${await appdata()}/${process.platform == 'darwin' ? this.config.dataDirectory : `.${this.config.dataDirectory}`}`,
            instance: options.name,
            version: options.loader.minecraft_version,
            detached: configClient.launcher_config.closeLauncher == "close-all" ? false : true,
            downloadFileMultiple: configClient.launcher_config.download_multi,
            intelEnabledMac: configClient.launcher_config.intelEnabledMac,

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

        launch.on('data', (e) => {
            progressBar.style.display = "none"
            if (configClient.launcher_config.closeLauncher == 'close-launcher') {
                ipcRenderer.send("main-window-hide")
            };
            new logger('Minecraft', '#36b030');
            ipcRenderer.send('main-window-progress-load')
            infoStarting.innerHTML = `Abriendo Minecraft...`
            for (const line of String(e).split(/\r?\n/)) { if (line.trim()) logTail.push(line); }
            if (logTail.length > 400) logTail.splice(0, logTail.length - 400);
            console.log(e);
        })

        launch.on('close', code => {
            if (configClient.launcher_config.closeLauncher == 'close-launcher') {
                ipcRenderer.send("main-window-show")
            };
            ipcRenderer.send('main-window-progress-reset')
            infoStartingBOX.style.display = "none"
            playInstanceBTN.style.display = "flex"
            infoStarting.innerHTML = `Verificando`
            new logger(pkg.name, '#7289da');
            console.log('Close', code);
            if (code !== 0 && code !== null && code !== undefined) mostrarCierreInesperado(code, logTail, gameDir, startedAt);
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
const escHTML = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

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

function diagnosticoCierre(texto) {
    if (/OutOfMemoryError|Java heap space|GC overhead limit/i.test(texto))
        return 'Al juego le faltó memoria RAM. Ve a Ajustes y sube la RAM (con este modpack se necesitan 6–8 GB) y cierra otros programas (navegador, Discord, OBS).';
    if (/Could not reserve enough space|Invalid maximum heap size|Error occurred during initialization of VM/i.test(texto))
        return 'Le pusiste más RAM de la que tu PC puede dar. Ve a Ajustes y bájala (deja al menos 4 GB libres para Windows).';
    if (/EXCEPTION_ACCESS_VIOLATION|nvoglv|atio6axx|atioglxx|ig[0-9]*icd|igxelpicd|Pixel format not accelerated|GLFW error|OpenGL/i.test(texto))
        return 'El fallo viene de la tarjeta de video. Actualiza los drivers de video (NVIDIA, AMD o Intel) y reinicia el PC. Si tienes shaders activados, desactívalos.';
    if (/Missing or unsupported mandatory dependencies|Mod Loading has failed|ModLoadingException/i.test(texto))
        return 'Algún mod no cargó bien. Cierra el launcher, vuelve a abrirlo y dale a JUGAR para que revise y repare los archivos.';
    if (/watermedia|vlc/i.test(texto))
        return 'Falló el reproductor de video del juego (watermedia/VLC). Avísale a Copixts.';
    return 'Minecraft se cerró por un error. Pulsa "Copiar informe" y pégaselo a Copixts por Discord para que lo revise.';
}

function mostrarCierreInesperado(code, logTail, gameDir, startedAt) {
    const fs = require('fs'), path = require('path');
    const { clipboard, shell } = require('electron');
    let crash = '';
    try {
        const dir = path.join(gameDir, 'crash-reports');
        const f = fs.readdirSync(dir).map(n => path.join(dir, n)).filter(p => fs.statSync(p).mtimeMs >= startedAt - 5000)
            .sort((a, b) => fs.statSync(b).mtimeMs - fs.statSync(a).mtimeMs)[0];
        if (f) crash = fs.readFileSync(f, 'utf8');
    } catch (e) { /* no hay crash-report */ }
    let latest = '';
    try { latest = fs.readFileSync(path.join(gameDir, 'logs', 'latest.log'), 'utf8').split(/\r?\n/).slice(-300).join('\n'); } catch (e) { }
    const todo = [crash, latest, logTail.join('\n')].join('\n');
    const pista = diagnosticoCierre(todo);
    const os = require('os');
    const informe = [
        `Informe de Copixts Co. Launcher ${pkg.version} - ${new Date().toLocaleString()}`,
        `Código de salida: ${code}`,
        `Sistema: ${os.type()} ${os.release()} | RAM total: ${Math.round(os.totalmem() / 1024 ** 3)} GB | CPU: ${os.cpus()[0]?.model || '?'}`,
        `Diagnóstico: ${pista}`, '',
        crash ? '===== CRASH REPORT =====\n' + crash.slice(0, 20000) : '(sin crash report)', '',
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
            <small style="opacity:.75">Código de salida ${escHTML(code)}. El informe se guardó en:<br>${escHTML(archivo)}</small>
            <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:14px">
              <button id="copiar-informe" class="boton-informe" style="flex:1;cursor:pointer;padding:10px 14px;border-radius:10px;border:2px solid currentColor;background:transparent;color:inherit;font:inherit;font-weight:700">Copiar informe</button>
              <button id="abrir-carpeta" class="boton-informe" style="flex:1;cursor:pointer;padding:10px 14px;border-radius:10px;border:2px solid currentColor;background:transparent;color:inherit;font:inherit;font-weight:700">Abrir carpeta</button>
            </div></div>`
    });
    document.getElementById('copiar-informe')?.addEventListener('click', e => {
        clipboard.writeText(informe); e.target.textContent = '¡Copiado!';
    });
    document.getElementById('abrir-carpeta')?.addEventListener('click', () => shell.openPath(gameDir));
}
