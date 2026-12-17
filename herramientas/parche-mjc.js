/**
 * Copixts Co.: parche para minecraft-java-core (se aplica solo con "npm install").
 * Al pulsar JUGAR, la librería calculaba el SHA-1 de TODOS los archivos (~1 GB, miles de
 * archivos) en cada inicio. Con este parche se guarda una caché (tamaño + fecha + hash) y solo
 * se vuelve a calcular el hash de los archivos que cambiaron. El juego abre mucho más rápido.
 */
const fs = require('fs');
const path = require('path');

const MARCA = '/* copixts-cache-hash */';
const archivos = ['build/Minecraft/Minecraft-Bundle.js', 'build/esm/Minecraft/Minecraft-Bundle.js'];
const base = path.join(__dirname, '..', 'node_modules', 'minecraft-java-core');

for (const rel of archivos) {
    const f = path.join(base, rel);
    if (!fs.existsSync(f)) continue;
    let t = fs.readFileSync(f, 'utf8');
    if (t.includes(MARCA)) { console.log('[parche-mjc] ya aplicado:', rel); continue; }
    const esm = rel.includes('esm');
    const fsv = esm ? 'fs' : 'fs_1.default';
    const pv = esm ? 'path' : 'path_1.default';
    const hashFn = esm ? 'getFileHash' : '(0, Index_js_1.getFileHash)';

    const ini = 'const toDownload = [];';
    const viejo = new RegExp(`const localHash = await ${hashFn.replace(/[()$.]/g, m => '\\' + m)}\\(file\\.path\\);\\s*if \\(localHash !== file\\.sha1\\) \\{\\s*toDownload\\.push\\(file\\);\\s*\\}`);
    const fin = /return toDownload;\s*\}\s*\/\*\*\s*\* Calculates the total download size/;
    if (!t.includes(ini) || !viejo.test(t) || !fin.test(t)) {
        console.warn('[parche-mjc] AVISO: la versión de minecraft-java-core cambió; no se aplicó el parche en', rel);
        continue;
    }
    t = t.replace(ini, `${ini} ${MARCA}
        const __cacheFile = ${pv}.join(this.options.path, '.copixts-hash-cache.json');
        let __cache = {};
        try { __cache = JSON.parse(${fsv}.readFileSync(__cacheFile, 'utf8')); } catch (e) { __cache = {}; }`);
    t = t.replace(viejo, `const __st = ${fsv}.statSync(file.path);
                    const __c = __cache[file.path];
                    let localHash;
                    if (file.size && __st.size !== Number(file.size)) localHash = null;
                    else if (__c && __c.s === __st.size && __c.m === __st.mtimeMs) localHash = __c.h;
                    else { localHash = await ${hashFn}(file.path); __cache[file.path] = { s: __st.size, m: __st.mtimeMs, h: localHash }; }
                    if (localHash !== file.sha1) {
                        delete __cache[file.path];
                        toDownload.push(file);
                    }`);
    t = t.replace(fin, m => m.replace('return toDownload;', `try { ${fsv}.writeFileSync(__cacheFile, JSON.stringify(__cache)); } catch (e) { }
        return toDownload;`));
    fs.writeFileSync(f, t);
    console.log('[parche-mjc] aplicado:', rel);
}

// Parche 2: la librería avisaba "Minecraft closed" en vez del código de salida del juego.
// El launcher necesita el código para saber si el juego se cerró normal (0) o por un fallo.
for (const rel of ['build/Launch.js', 'build/esm/Launch.js']) {
    const f = path.join(base, rel);
    if (!fs.existsSync(f)) continue;
    let t = fs.readFileSync(f, 'utf8');
    if (t.includes("this.emit('close', code)")) { console.log('[parche-mjc] ya aplicado:', rel); continue; }
    const viejo = "minecraftDebug.on('close', (code) => this.emit('close', 'Minecraft closed'));";
    if (!t.includes(viejo)) { console.warn('[parche-mjc] AVISO: no se encontró el aviso de cierre en', rel); continue; }
    t = t.replace(viejo, "minecraftDebug.on('close', (code) => this.emit('close', code));");
    fs.writeFileSync(f, t);
    console.log('[parche-mjc] aplicado (código de salida):', rel);
}
