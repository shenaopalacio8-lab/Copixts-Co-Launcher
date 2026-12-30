/**
 * @author Luuxis
 * Luuxis License v1.0 (voir fichier LICENSE pour les détails en FR/EN)
 */

const { app, BrowserWindow, ipcMain, nativeTheme, net, session, shell } = require('electron');

// Copixts Co.: menos memoria (sin funciones de Chromium que el launcher no usa)
app.commandLine.appendSwitch('disable-features', 'HardwareMediaKeyHandling,MediaSessionService,SpareRendererForSitePerProcess');

// Copixts Co. — SEGURIDAD: las ventanas del launcher tienen acceso a Node (diseño de Selvania), así que
// NUNCA deben cargar páginas de internet dentro. Cualquier enlace se abre en el navegador del sistema
// (solo https) y se bloquea navegar fuera de los archivos del propio launcher.
// EXCEPCIÓN: la ventana de inicio de sesión de Microsoft (ventanaMicrosoft, más abajo) SÍ tiene que navegar por
// internet. Va sin Node y en su propia sesión temporal, y así se reconoce. De la 1.1.9 a la 1.1.11 se le aplicaba este bloqueo:
// al enviar el correo/contraseña se abría en el navegador, sin sus cookies, y salía "The contextID supplied in
// the request did not have a matching cookie", así que ningún premium podía entrar.
app.on('web-contents-created', (_, contents) => {
    const esLogin = contents.session !== session.defaultSession;
    contents.setWindowOpenHandler(({ url }) => {
        try { if (new URL(url).protocol === 'https:') shell.openExternal(url); } catch (e) { }
        return { action: 'deny' };
    });
    contents.on('will-navigate', (e, url) => {
        if (esLogin && url.startsWith('https://')) return;
        if (esLogin || !url.startsWith('file://')) {
            e.preventDefault();
            try { if (new URL(url).protocol === 'https:') shell.openExternal(url); } catch (err) { }
        }
    });
    contents.on('will-attach-webview', e => e.preventDefault());
    contents.session.setPermissionRequestHandler((wc, permiso, responder) => responder(false));
});

// Copixts Co.: el inicio de sesión con Microsoft (minecraft-java-core) usa fetch en este proceso. El fetch de
// Node no usa los certificados ni el proxy de Windows: con antivirus que revisan HTTPS (Avast, Kaspersky,
// ESET, Bitdefender...), VPN o proxies falla con "TypeError: fetch failed" y el premium no puede entrar.
// El fetch de Chromium (net.fetch) usa la red de Windows igual que el navegador, así que se usa ese.
const fetchNode = globalThis.fetch;
globalThis.fetch = (url, opciones) => app.isReady() ? net.fetch(url, opciones) : fetchNode(url, opciones);
const { Microsoft } = require('minecraft-java-core');
const { autoUpdater } = require('electron-updater')

const path = require('path');
const fs = require('fs');
const Store = require('electron-store');

const UpdateWindow = require("./assets/js/windows/updateWindow.js");
const MainWindow = require("./assets/js/windows/mainWindow.js");

let dev = process.env.NODE_ENV === 'dev';

if (dev) {
    let appPath = path.resolve('./data/Launcher').replace(/\\/g, '/');
    let appdata = path.resolve('./data').replace(/\\/g, '/');
    if (!fs.existsSync(appPath)) fs.mkdirSync(appPath, { recursive: true });
    if (!fs.existsSync(appdata)) fs.mkdirSync(appdata, { recursive: true });
    app.setPath('userData', appPath);
    app.setPath('appData', appdata)
}

Store.initRenderer();

if (!app.requestSingleInstanceLock()) app.quit();
else app.whenReady().then(() => {
    if (dev) return MainWindow.createWindow()
    UpdateWindow.createWindow()
});

// Copixts Co.: si ya está abierto y le dan otra vez al icono, se enseña la ventana que hay (antes no pasaba nada y parecía roto)
app.on('second-instance', () => {
    const v = MainWindow.getWindow() || UpdateWindow.getWindow();
    if (!v || v.isDestroyed()) return;
    if (v.isMinimized()) v.restore();
    v.show(); v.focus();
});

ipcMain.on('main-window-open', () => MainWindow.createWindow())
ipcMain.on('main-window-dev-tools', () => MainWindow.getWindow().webContents.openDevTools({ mode: 'detach' }))
ipcMain.on('main-window-dev-tools-close', () => MainWindow.getWindow().webContents.closeDevTools())
ipcMain.on('main-window-close', () => MainWindow.destroyWindow())
ipcMain.on('main-window-reload', () => MainWindow.getWindow().reload())
ipcMain.on('main-window-progress', (event, options) => MainWindow.getWindow().setProgressBar(options.progress / options.size))
ipcMain.on('main-window-progress-reset', () => MainWindow.getWindow().setProgressBar(-1))
ipcMain.on('main-window-progress-load', () => MainWindow.getWindow().setProgressBar(2))
ipcMain.on('main-window-minimize', () => MainWindow.getWindow().minimize())

ipcMain.on('update-window-close', () => UpdateWindow.destroyWindow())
ipcMain.on('update-window-dev-tools', () => UpdateWindow.getWindow().webContents.openDevTools({ mode: 'detach' }))
ipcMain.on('update-window-progress', (event, options) => UpdateWindow.getWindow().setProgressBar(options.progress / options.size))
ipcMain.on('update-window-progress-reset', () => UpdateWindow.getWindow().setProgressBar(-1))
ipcMain.on('update-window-progress-load', () => UpdateWindow.getWindow().setProgressBar(2))

ipcMain.handle('path-user-data', () => app.getPath('userData'))
ipcMain.handle('appData', e => app.getPath('appData'))
// Copixts Co.: ¿el PC solo tiene gráfica integrada Intel? (para el Modo rendimiento automático). Ante la duda, no.
ipcMain.handle('grafica-integrada', async () => {
    try {
        const gpus = ((await app.getGPUInfo('basic')).gpuDevice || []).filter(g => [0x8086, 0x10de, 0x1002].includes(g.vendorId));
        const arc = d => (d >= 0x5690 && d <= 0x56bf) || (d >= 0xe200 && d <= 0xe2ff);      // Intel Arc sí es dedicada
        return gpus.length > 0 && gpus.every(g => g.vendorId === 0x8086 && !arc(g.deviceId));
    } catch (e) { return false; }
})

ipcMain.on('main-window-maximize', () => {
    if (MainWindow.getWindow().isMaximized()) {
        MainWindow.getWindow().unmaximize();
    } else {
        MainWindow.getWindow().maximize();
    }
})

ipcMain.on('main-window-hide', () => MainWindow.getWindow().hide())
ipcMain.on('main-window-show', () => MainWindow.getWindow().show())

// Copixts Co.: ventana propia para iniciar sesión con Microsoft. No se usa la de minecraft-java-core porque la 4.2.5
// (la que fija package-lock.json) la abre en la sesión del launcher y el bloqueo de navegación de arriba la cortaba.
// Devuelve el código de Microsoft, o null si el jugador la cierra.
function ventanaMicrosoft(url, destino) {
    return new Promise((resolve, reject) => {
        const sesion = session.fromPartition(`login-microsoft-${Date.now()}`); // en memoria: empieza sin cookies
        const win = new BrowserWindow({
            width: 1000, height: 650, center: true, title: 'Iniciar sesión con Microsoft',
            icon: path.join(__dirname, 'assets/images/icon', `icon.${process.platform === 'win32' ? 'ico' : 'png'}`),
            webPreferences: { session: sesion, nodeIntegration: false, contextIsolation: true, sandbox: true, spellcheck: false }
        });
        win.setMenu(null);
        let listo = false;
        const terminar = (fn, valor) => {
            if (listo) return;
            listo = true;
            fn(valor);
            if (!win.isDestroyed()) win.close();
        };
        const revisar = u => {
            if (!u || !u.startsWith(destino)) return;
            const q = new URL(u).searchParams;
            const error = q.get('error');
            if (q.get('code')) terminar(resolve, q.get('code'));
            else if (!error || error === 'access_denied') terminar(resolve, null);
            else terminar(reject, new Error(q.get('error_description') || error));
        };
        win.webContents.on('will-redirect', (_, u) => revisar(u));
        win.webContents.on('did-navigate', (_, u) => revisar(u));
        win.webContents.on('did-fail-load', (_, codigo, texto, u, principal) => {
            if (principal && codigo !== -3) terminar(reject, new Error(texto || `error ${codigo}`)); // -3 = navegación cancelada, normal
        });
        win.on('closed', () => {
            terminar(resolve, null);
            sesion.clearStorageData().catch(() => { });
        });
        win.loadURL(url).catch(() => { });
    });
}

ipcMain.handle('Microsoft-window', async (_, client_id) => {
    try {
        const ms = new Microsoft(client_id);
        const codigo = await ventanaMicrosoft('https://login.live.com/oauth20_authorize.srf?' + new URLSearchParams({
            client_id: ms.client_id, response_type: 'code', redirect_uri: ms.redirect_uri,
            scope: 'XboxLive.signin offline_access', cobrandid: '8058f65d-ce06-4c30-9559-473c9275a65d', prompt: 'select_account'
        }).toString().replace(/\+/g, '%20'), ms.redirect_uri);
        if (!codigo) return 'cancel';
        return await ms.exchangeCodeForToken(codigo);
    } catch (e) {
        const causa = e?.cause?.code || e?.cause?.message || e?.message || String(e);
        console.error('[Microsoft] error iniciando sesión:', e, e?.cause);
        throw new Error(`No se pudo conectar con Microsoft / Xbox (${causa}). Revisa tu internet y vuelve a intentar. ` +
            `Si sigue: desactiva un momento la VPN o el "análisis HTTPS" del antivirus.`);
    }
})

ipcMain.handle('is-dark-theme', (_, theme) => {
    if (theme === 'dark') return true
    if (theme === 'light') return false
    return nativeTheme.shouldUseDarkColors;
})

app.on('window-all-closed', () => app.quit());

autoUpdater.autoDownload = false;

ipcMain.handle('update-app', async () => {
    return await new Promise(async (resolve, reject) => {
        autoUpdater.checkForUpdates().then(res => {
            resolve(res);
        }).catch(error => {
            reject({
                error: true,
                message: error
            })
        })
    })
})

autoUpdater.on('update-available', () => {
    const updateWindow = UpdateWindow.getWindow();
    if (updateWindow) updateWindow.webContents.send('updateAvailable');
});

// ¿desde dónde se pidió? Si fue la pantalla de inicio y el launcher ya abrió (descarga lenta), no se reinicia en la cara del
// jugador: se instala sola al cerrar el launcher.
let pedidaDesdeInicio = false;
ipcMain.on('start-update', e => {
    pedidaDesdeInicio = !!UpdateWindow.getWindow() && e.sender === UpdateWindow.getWindow().webContents;
    autoUpdater.downloadUpdate().catch(() => { });      // el error ya llega por el evento 'error'
})

autoUpdater.on('update-not-available', () => {
    const updateWindow = UpdateWindow.getWindow();
    if (updateWindow) updateWindow.webContents.send('update-not-available');
});

autoUpdater.on('update-downloaded', () => {
    if (pedidaDesdeInicio && MainWindow.getWindow()) return;
    autoUpdater.quitAndInstall(true, true); // instala en silencio y vuelve a abrir el launcher
});

autoUpdater.on('download-progress', (progress) => {
    const updateWindow = UpdateWindow.getWindow();
    if (updateWindow) updateWindow.webContents.send('download-progress', progress);
    const mainWindow = MainWindow.getWindow();
    if (mainWindow) mainWindow.webContents.send('main-update-progress', progress);
})

autoUpdater.on('error', (err) => {
    const updateWindow = UpdateWindow.getWindow();
    if (updateWindow) updateWindow.webContents.send('error', err);
    const mainWindow = MainWindow.getWindow();
    if (mainWindow) mainWindow.webContents.send('main-update-error', String(err?.message || err));
});