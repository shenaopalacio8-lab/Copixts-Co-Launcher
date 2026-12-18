# Scripts de la carpeta del servidor (C:\Servidor Copixts Co)

Copia de los scripts que viven en la raíz del servidor de Minecraft:

- `instalar.ps1` / `1-INSTALAR.bat`: Java + Forge según `VERSION-SERVIDOR.txt` (o 1.20.1 + `VERSION-FORGE.txt`).
- `iniciar.ps1` / `2-INICIAR-SERVIDOR.bat`: respaldo al iniciar, mods de servidor, reinicio automático.
- `nuevo-evento.ps1` / `NUEVO-EVENTO.bat`: evento nuevo con cualquier Minecraft/Forge, mundo nuevo y volver a un evento guardado (todo se guarda en `Respaldos-eventos`).
- `aplicar-modo-ligero.ps1` / `APLICAR-MODO-LIGERO.bat` / `DESHACER-MODO-LIGERO.bat`: quita los grupos de mods de `servidor-archivos/ligero-biohazard.json` del servidor y de la lista del launcher.
