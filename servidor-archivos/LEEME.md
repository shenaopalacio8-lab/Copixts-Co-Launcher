# Archivos de los eventos (mods, config...)

Se publican con `PUBLICAR-ARCHIVOS.bat` (Windows, en la PC que tiene la instancia de CurseForge del modpack).

- **Mods y resource packs**: no se suben; el launcher los baja directo de CurseForge/Modrinth
  (`lista-cdn-<evento>.json`, sacada del `minecraftinstance.json` de la instancia).
- **Config, kubejs, tacz, etc.**: se copian de la instancia y se suben a Cloudflare Pages
  (proyecto `copixts-archivos`, archivos nombrados por su SHA-1 en `/f/`).
- **extras/<evento>/**: archivos propios de Copixts Co. que reemplazan a los del pack
  (pantalla de carga con logo y créditos, idioma español por defecto, CustomSkinLoader).
- Al final actualiza `servidor-launcher/predeterminado/instancias.json` con la URL de
  `archivos.json` y vuelve a publicar el worker.
- La comprobación de descargas repite lo que falla, recuerda lo comprobado en 24 h (`comprobado-<evento>.json`) y deja
  los motivos en `ultima-comprobacion.txt`. Solo comprobar: `PUBLICAR-ARCHIVOS.bat -SoloComprobar` (`-Todo` = los mira todos).
