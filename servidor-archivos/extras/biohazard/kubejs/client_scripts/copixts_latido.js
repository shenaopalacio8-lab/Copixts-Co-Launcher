// Copixts Co. - LATIDO (29/12/2026): una vez por segundo le dice al servidor "sigo aquí".
// Si se corta la conexión o se congela el juego, el servidor lo nota en 3 segundos y protege al jugador
// (kubejs/server_scripts/copixts_proteccion.js). No manda ningún dato: solo la señal.
var latidoTicks = 0
ClientEvents.tick(event => {
  latidoTicks++
  if (latidoTicks % 20 == 0 && event.player) event.player.sendData('copixts_latido', {})
})
