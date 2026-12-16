/**
 * Copixts Co. — genera la lista de archivos de una instancia para el launcher.
 *
 * Uso:
 *   node herramientas/generar-archivos.js <instancia> <url-base>
 * Ejemplo:
 *   node herramientas/generar-archivos.js biohazard https://copixts-launcher.pages.dev/launcher
 *
 * Lee   servidor-web/launcher/files/<instancia>/
 * Crea  servidor-web/launcher/archivos-<instancia>.json
 * Después sube TODA la carpeta servidor-web/launcher a tu hosting.
 */
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const [instancia, urlBase] = process.argv.slice(2);
if (!instancia || !urlBase) {
    console.log('Uso: node herramientas/generar-archivos.js <instancia> <url-base>');
    process.exit(1);
}

const raiz = path.resolve(__dirname, '..', 'servidor-web', 'launcher');
const carpeta = path.join(raiz, 'files', instancia);
if (!fs.existsSync(carpeta)) {
    console.error(`No existe la carpeta ${carpeta}`);
    process.exit(1);
}

const IGNORAR = new Set(['LEEME.txt', '.gitkeep', '.DS_Store', 'Thumbs.db', 'desktop.ini']);

function listar(dir) {
    let salida = [];
    for (const nombre of fs.readdirSync(dir)) {
        if (IGNORAR.has(nombre)) continue;
        const ruta = path.join(dir, nombre);
        const info = fs.statSync(ruta);
        if (info.isDirectory()) salida = salida.concat(listar(ruta));
        else salida.push(ruta);
    }
    return salida;
}

const base = urlBase.replace(/\/+$/, '');
const archivos = listar(carpeta).map(ruta => {
    const relativo = path.relative(carpeta, ruta).split(path.sep).join('/');
    const datos = fs.readFileSync(ruta);
    return {
        path: relativo,
        size: datos.length,
        hash: crypto.createHash('sha1').update(datos).digest('hex'),
        url: `${base}/files/${instancia}/${relativo.split('/').map(encodeURIComponent).join('/')}`
    };
});

const destino = path.join(raiz, `archivos-${instancia}.json`);
fs.writeFileSync(destino, JSON.stringify(archivos, null, 2));
const mb = (archivos.reduce((t, a) => t + a.size, 0) / 1048576).toFixed(1);
console.log(`Listo: ${archivos.length} archivos (${mb} MB) -> ${path.relative(process.cwd(), destino)}`);

const grandes = archivos.filter(a => a.size > 25 * 1048576);
if (grandes.length) {
    console.log('\nAviso: estos archivos pesan más de 25 MB (Cloudflare Pages no los acepta):');
    grandes.forEach(a => console.log(`  - ${a.path} (${(a.size / 1048576).toFixed(1)} MB)`));
}
