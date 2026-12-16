# Guía: Copixts Co. Launcher + evento Biohazard

En la parte 0 se prueba el launcher en tu PC. En las partes 1 a 6 se prepara el evento. La parte 7 explica cómo usarlo para eventos futuros.

---

## 0. Abrir el launcher (Windows)

**Para jugar o probar:** haz doble clic en `CopixtsCo-Launcher-Portable.exe`. No hay que instalar nada.
Si Windows muestra "Windows protegió tu PC", pulsa **Más información → Ejecutar de todas formas**. Aparece porque el programa no está firmado con un certificado de pago.

Mientras no tengas hosting, el launcher usa la configuración que lleva incluida (`src/assets/config-local/`): muestra las noticias, deja iniciar sesión y abre Forge 1.20.1 todavía **sin los mods** de Biohazard. Cuando configures el hosting (parte 1), leerá todo de allí.

**Para editar el launcher** (VS Code + [Node.js LTS](https://nodejs.org/)):
```console
npm install       # una vez
npm start         # abrir en modo edición
npm run build:win # crear el .exe en la carpeta dist/
```
En Windows, `npm run build:win` crea dos archivos: el **Instalador** (con acceso directo en el escritorio y actualizaciones automáticas) y el **Portable**.

---

## 1. Dónde se alojan los archivos

El launcher solo lee **archivos estáticos** por HTTPS. No necesita PHP ni base de datos. Hay que subir la carpeta `servidor-web/launcher/` completa a un sitio público.

**Opción A: el host del servidor de Minecraft.** Funciona solo si tu proveedor ofrece hosting web o descarga de archivos por una URL `https://...`. Muchos hosts de Minecraft solo abren el puerto del juego y no sirven archivos por web. Pregúntale a tu proveedor antes de contratar.

**Opción B: Cloudflare Pages (gratis, ya tienes cuenta).**
```console
npx wrangler pages deploy servidor-web --project-name copixts-launcher
```
Tu URL quedará así: `https://copixts-launcher.pages.dev/launcher`.
Límites: **25 MB por archivo** y 20.000 archivos. La herramienta del paso 3 te avisa si algún mod pasa de 25 MB. En ese caso, súbelo a Cloudflare R2 y pon esa URL a mano en la lista.

Cuando tengas la URL, ponla en:
- `package.json` → `"url"`
- `servidor-web/launcher/instancias.json` → `"url"` de Biohazard (termina en `/archivos-biohazard.json`)

---

## 2. Configurar el launcher (`servidor-web/launcher/`)

**config.json**
| Campo | Qué hace |
|---|---|
| `maintenance` | `true` bloquea el launcher con `maintenance_message`. Sirve para que nadie entre antes del evento |
| `online` | `"both"` = premium y no premium · `true` = solo premium · `false` = solo no premium |
| `dataDirectory` | Carpeta del juego en el PC del jugador (`%appdata%\.CopixtsCo`) |

**instancias.json**: un bloque por evento.
| Campo | Qué hace |
|---|---|
| `loader.loader_version` | La versión de Forge **igual a la del servidor**, con formato `1.20.1-47.4.28` |
| `status.ip` / `port` | IP del servidor. El launcher muestra si está en línea y cuántos jugadores hay |
| `ignored` | Archivos que el launcher no toca (ajustes y capturas del jugador) |
| `whitelistActive` / `whitelist` | Para eventos privados: solo esos nombres ven la instancia |
| `game_args` | Opcional, para probar: `["--quickPlayMultiplayer", "IP:PUERTO"]` hace que el juego entre directo al servidor al abrirse |

**Copia incluida:** si cambias estos archivos, cópialos también a `src/assets/config-local/` antes de compilar. El launcher los usa cuando no hay internet.

**noticias.json**: lista de noticias (`title`, `content`, `author`, `publish_date`). Edítalo y vuelve a subirlo, y el launcher la muestra sin actualizarse.

---

## 3. Preparar el modpack de Biohazard

1. Copia en `servidor-web/launcher/files/biohazard/` lo que va dentro de `.minecraft`:
   - `mods/`: los mismos mods del servidor y los que son solo de cliente
   - `config/`: configuraciones (incluida la de FancyMenu y Drippy, ver parte 5)
   - `resourcepacks/`: ya está `CopixtsCo-Pack.zip`
   - `options.txt`: ya incluido (español, fondo de carga negro, paquete activado). Solo se copia la primera vez y no pisa los ajustes de cada jugador
2. Genera la lista:
   ```console
   node herramientas/generar-archivos.js biohazard https://TU-URL/launcher
   ```
3. Sube de nuevo `servidor-web/` (paso 1).

Cada vez que cambies un mod, repite los pasos 2 y 3. Los jugadores reciben el cambio al pulsar JUGAR.

> **Licencias de los mods:** al alojar los `.jar` tú mismo los estás redistribuyendo. La mayoría lo permite en modpacks, pero algunos autores no. Revisa la página de cada mod. Si el modpack que usas es *Biohazard: Project Genesis* de CurseForge, revisa también los permisos del pack.

---

## 4. Premium y no premium en el servidor

Para que entren jugadores sin premium, el servidor tiene que estar en `online-mode=false`. Así, **cualquiera puede entrar con el nombre de otro**, y hace falta un mod de login en el servidor. Para Forge 1.20.1 hay dos opciones:

- **DirectAuth**: `/register` y `/login` con contraseña. Los premium pueden activar el inicio de sesión automático.
- **Offline Pass**: deja `online-mode=true` para los premium y deja pasar a los no premium.

Pruébalo con dos o tres amigos antes del evento. Con `online-mode=false`, las skins de los premium no se ven a menos que añadas un mod de skins (por ejemplo, SkinRestorer).

---

## 5. Fondo en video, skins y pantalla de carga

**Fondo:** el launcher reproduce `src/assets/video/fondo.mp4`, un video renderizado en alta calidad (paisaje de Minecraft con shaders y el jugador con skin) que se repite en bucle. Se pausa cuando la ventana no está en primer plano. Cada jugador puede apagarlo en **Ajustes → Launcher**. Para volver a renderizarlo con otra skin, mira `video-fondo/LEEME.md`.

### Skins
- **Premium:** el launcher muestra la skin de su cuenta de Microsoft, que se lee de los servidores de Mojang.
- **No premium:** en **Ajustes → Skins** eligen un PNG de 64x64, lo ven en vista previa y lo guardan.
- **Para que todos se vean dentro del juego** aunque el servidor esté en `online-mode=false`:
  1. Publica el servidor de skins (`servidor-skins/LEEME.md`, gratis en Cloudflare).
  2. Pon su URL en `config.json` → `"skinServer"` y en `files/biohazard/CustomSkinLoader/CustomSkinLoader.json`.
  3. Añade el mod **CustomSkinLoader** (Forge 1.20.1) a `files/biohazard/mods/`. Primero busca la skin en el servidor de Copixts Co. y, si no la encuentra, en Mojang, así que los premium también se ven.

### Pantalla de carga "Copixts Co." dentro del juego

**Ya incluido:** `CopixtsCo-Pack.zip` reemplaza el logo de Mojang por el de Copixts Co. y `options.txt` pone el fondo en negro. El resultado se ve en `marca/vista_previa_carga_minecraft.png`.

**Para dejarlo como Eufonia** (fondo animado, menú principal propio):
1. Añade a `mods/` **FancyMenu** y **Drippy Loading Screen** (versión Forge 1.20.1), que son solo de cliente.
2. Abre el juego con el launcher y diseña la pantalla de carga y el menú en el editor de Drippy/FancyMenu. Usa los logos y fondos de `marca/`.
3. Copia la carpeta `config/fancymenu/` de tu instancia (`%appdata%\.CopixtsCo\instances\Biohazard\config\fancymenu`) a `files/biohazard/config/` y genera la lista otra vez (paso 3).

**Opcional:** *Simple Custom Early Loading* cambia la primera ventana de carga de Forge. Su autor avisa que en Forge funciona con un truco y puede crashear. Úsalo solo si lo pruebas bien, y fíjate en la versión de Forge que pide.

---

## 5b. Servidor del launcher y panel de noticias

En la carpeta `servidor-launcher/`, haz doble clic en **`CONFIGURAR.bat`** (los pasos están en su `LEEME.md`). Las noticias se cambian desde `https://TU-SERVIDOR.workers.dev/admin`.

## 6. Compilar para Windows, Mac y Linux (y actualizaciones automáticas)

1. En GitHub haz un **fork** de [luuxis/Selvania-Launcher](https://github.com/luuxis/Selvania-Launcher) y llámalo `Copixts-Co-Launcher`. Debe ser público: lo pide la licencia de Luuxis y su guía oficial pide hacer el fork. Clónalo con GitHub Desktop, copia encima todos los archivos de esta carpeta y súbelos (*commit* + *push*).
2. En `package.json` cambia `repository.url` a tu repositorio y pon la URL real en `"url"`.
3. Cada vez que subas cambios a la rama `master`, GitHub Actions compila y publica una *Release* con el `.exe` (Windows), el `.dmg` (Mac) y el `.AppImage` (Linux).
4. Comparte con los jugadores el **Instalador** (`CopixtsCo-Launcher-Instalador.exe`) de la Release. El instalador pregunta si quieren un acceso directo en el escritorio. La versión Portable **no** se actualiza sola.
5. Para publicar una actualización, sube el número de `"version"` en `package.json` (por ejemplo, de `1.0.0` a `1.0.1`) y sube los cambios. GitHub compila la nueva versión y, al abrir el launcher, cada jugador la descarga e instala sola en Windows. En Mac y Linux aparece un botón para descargarla.

En **Mac**, el launcher no está firmado: la primera vez hay que hacer clic derecho → **Abrir**. En **Windows**, SmartScreen puede avisar: **Más información → Ejecutar de todas formas**.

---

## 7. Futuros eventos

- Añade otro bloque en `instancias.json` (por ejemplo, `"Evento2"`) con su versión, loader y URL de archivos, y crea su carpeta en `files/`. El launcher mostrará una flecha junto a JUGAR para elegir el evento.
- Cambia los fondos en `src/assets/images/background/dark/`. Las capturas reales del evento quedan mucho mejor que los fondos de ejemplo.
- Activa `maintenance` en `config.json` entre eventos.

## Licencia

El código base es de **Luuxis** (Selvania Launcher) bajo la *Luuxis License v1.0* (`LICENSE.md`): el código debe ser público, hay que dar crédito a Luuxis y no se puede vender. El arte de `marca/` es de Copixts Co.
