# Copixts Co. Launcher

Launcher de Minecraft para los eventos de **Copixts Co.** El primero es **Biohazard** (Forge 1.20.1).

- Entrar con cuenta **Microsoft (premium)** o **sin premium** (solo nombre)
- Instala Java y Forge solo, y descarga y actualiza los mods del evento
- Borra los mods que no son del evento, así todos juegan con el mismo modpack
- Fondo en **video renderizado** estilo Minecraft con shaders, con el jugador con skin
- **Skins:** las de los premium se ven; los no premium suben la suya (servidor de skins incluido)
- Noticias, estado del servidor, modo mantenimiento y **varios eventos** (instancias) en el mismo launcher
- Windows, Mac y Linux. Se actualiza solo desde GitHub

> Basado en **[Selvania Launcher](https://github.com/luuxis/Selvania-Launcher)** de **Luuxis** (licencia en `LICENSE.md`).
> La licencia exige que el código de esta versión sea **público**, que se mencione a Luuxis y que **no se venda**.

La guía completa está en **[GUIA.md](GUIA.md)**.

## Carpetas

| Carpeta | Para qué sirve |
|---|---|
| `src/` | El launcher (Electron). Textos en español y colores de Copixts Co. |
| `servidor-web/launcher/` | Lo que subes a tu hosting: `config.json`, `instancias.json`, `noticias.json` y los archivos del modpack |
| `herramientas/generar-archivos.js` | Crea la lista de archivos del modpack que lee el launcher |
| `servidor-skins/` | Servidor de skins para los no premium (Cloudflare Worker) |
| `video-fondo/` | Renderizador del video de fondo |
| `marca/` | Logo, icono, fondos, paquete de recursos y los scripts que los generan |
| `.github/workflows/build.yml` | Compila el launcher para Windows, Mac y Linux en GitHub |

## Comandos

```console
npm install     # instalar (una vez)
npm start       # abrir el launcher
npm run dev     # abrir y recargar al guardar cambios
npm run build:win  # crear el .exe para Windows en dist/
npm run icon    # regenerar icon.ico / icon.icns desde src/assets/images/icon/icon.png
```

> Descarga el instalador desde la sección **Releases** de este repositorio.
