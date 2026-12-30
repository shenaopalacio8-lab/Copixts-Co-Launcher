// Copixts Co. - EL VIDEO DE LA INTRO NO CIERRA EL JUEGO (30/12/2026)
// Si algo quita la pantalla del video antes de que termine (te llevan a otro mundo, un comando...), WaterVision deja el
// reproductor suelto: Java lo borra de la memoria mientras sigue sonando y Minecraft se cierra de golpe.
// Aquí se guarda esa pantalla (así no se borra) y medio segundo después se apaga el video y vuelven los sonidos del juego.
// El medio segundo es para no tocar el reproductor mientras WaterVision lo cierra por su cuenta al terminar el video.
var videoAbierto = null, videoGuardados = [], videoApagar = []
ClientEvents.tick(event => {
  var p = Client.currentScreen || Client.screen || null
  if (p == null && videoAbierto == null && videoApagar.length == 0) return
  var id = p == null ? '' : String(p)
  if (videoAbierto != null && id != videoAbierto.id) {            // la quitaron, terminó o abrieron otra encima
    videoApagar.push({ p: videoAbierto.p, faltan: 10 })
    videoAbierto = null
  }
  if (videoAbierto == null && id.indexOf('VisionScreen') >= 0) {
    videoAbierto = { p: p, id: id }
    videoGuardados.push(p)
  }
  if (videoApagar.length > 0 && --videoApagar[0].faltan <= 0) {
    var v = videoApagar.shift().p
    try { v.onClose() } catch (e) { try { v.m_7379_() } catch (x) { console.warn('[Copixts] video: no pude apagarlo: ' + e) } }
    try { if (videoAbierto == null) Client.soundManager.resume() } catch (e) { }
  }
})
