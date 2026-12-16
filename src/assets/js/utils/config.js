/**
 * @author Luuxis
 * Luuxis License v1.0 (voir fichier LICENSE pour les détails en FR/EN)
 */

const pkg = require('../package.json');
const nodeFetch = require("node-fetch");
const convert = require('xml-js');
// Copixts Co.: el launcher lee archivos JSON estáticos, así que sirve cualquier
// hosting que entregue archivos por HTTPS (no hace falta PHP ni base de datos).
// La dirección base se define en package.json -> "url".
let url = (pkg.user ? `${pkg.url}/${pkg.user}` : pkg.url).replace(/\/+$/, '');
const noCache = () => `?t=${Date.now()}`;

const fs = require('fs');
// Si todavía no hay hosting (URL de ejemplo) o no hay internet, se usa la
// configuración incluida dentro del launcher (assets/config-local).
const sinHosting = !/^https?:\/\//.test(url) || url.includes('TU-');
function local(nombre) {
    return JSON.parse(fs.readFileSync(`${__dirname}/assets/config-local/${nombre}`, 'utf8'));
}
async function leer(nombre) {
    if (!sinHosting) {
        try {
            const res = await nodeFetch(`${url}/${nombre}${noCache()}`, { timeout: 8000 });
            if (res.status === 200) return await res.json();
        } catch (e) { console.warn(`No se pudo descargar ${nombre}, se usa la copia incluida`, e); }
    }
    return local(nombre);
}

let config = `${url}/config.json`;
let articles = `${url}/noticias.json`;

class Config {
    GetConfig() {
        return leer('config.json').catch(error => ({ error: { code: 'Error', message: 'No se pudo leer la configuración del launcher.' } }));
    }

    async getInstanceList() {
        let urlInstance = `${url}/instancias.json${noCache()}`
        let instances = await leer('instancias.json').catch(err => ({}))
        let instancesList = []
        instances = Object.entries(instances)

        for (let [name, data] of instances) {
            let instance = data
            if (!instance.name) instance.name = name
            // valores por defecto para que instancias.json sea más corto
            instance.whitelistActive = instance.whitelistActive ?? false
            instance.whitelist = instance.whitelist ?? []
            instance.ignored = instance.ignored ?? []
            instance.verify = instance.verify ?? true
            // sin hosting todavía: abre Forge sin mods en lugar de fallar
            if (!instance.url || !/^https?:\/\//.test(instance.url) || instance.url.includes('TU-')) instance.url = null
            instancesList.push(instance)
        }
        return instancesList
    }

    async getNews(config) {
        if (config.rss) {
            return new Promise((resolve, reject) => {
                nodeFetch(config.rss).then(async config => {
                    if (config.status === 200) {
                        let news = [];
                        let response = await config.text()
                        response = (JSON.parse(convert.xml2json(response, { compact: true })))?.rss?.channel?.item;

                        if (!Array.isArray(response)) response = [response];
                        for (let item of response) {
                            news.push({
                                title: item.title._text,
                                content: item['content:encoded']._text,
                                author: item['dc:creator']._text,
                                publish_date: item.pubDate._text
                            })
                        }
                        return resolve(news);
                    }
                    else return reject({ error: { code: config.statusText, message: 'No se pudo conectar con el servidor de Copixts Co.' } });
                }).catch(error => reject({ error }))
            })
        } else {
            return new Promise((resolve, reject) => {
                leer('noticias.json').then(resolve).catch(error => reject({ error }))
            })
        }
    }
}

export default new Config;