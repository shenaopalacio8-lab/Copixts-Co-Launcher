# Servidor del launcher de Copixts Co.

Funciona gratis en Cloudflare Workers (la misma cuenta del panel de CopixtsBot) y hace tres cosas:
- Entrega al launcher la **configuración**, los **eventos** y las **noticias**.
- **Panel de administración** en `/admin`: escribes noticias y activas el modo mantenimiento desde el navegador o el celular.
- Guarda las **skins** de los jugadores no premium.

## Ponerlo en marcha (una vez)
1. Instala [Node.js LTS](https://nodejs.org) si no lo tienes.
2. Doble clic en **`CONFIGURAR.bat`**. Se abre el navegador para que inicies sesión en Cloudflare: pulsa **Allow**. Después inventa una clave para el panel.
3. Al final verás tu dirección (`https://copixts-launcher.ALGO.workers.dev`). Pásasela a Claude para conectar el launcher.

## Cambiar las noticias
Entra a `https://copixts-launcher.ALGO.workers.dev/admin` con tu clave, edita y pulsa **Publicar noticias**. Los jugadores las ven al abrir el launcher.

## Borrar la skin de un jugador (staff)
```console
curl -X DELETE -H "Authorization: Bearer TU_CLAVE" https://copixts-launcher.ALGO.workers.dev/skins/Nombre
```
