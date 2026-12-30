// =====================================================================================
//  Copixts Co. - PROTECCIÓN CONTRA MUERTES POR LAG O DESCONEXIÓN   (29/12/2026)
//  Nadie pierde una vida porque se le cortó el internet, se le congeló el juego o se trabó el servidor:
//    - CONEXIÓN CORTADA: el juego de cada jugador manda un "latido" por segundo (kubejs/client_scripts/copixts_latido.js,
//      Archivos Launcher\extras, llega con el launcher). Si pasan 3 s sin latidos, nada le hace daño hasta que vuelva + 5 s para reaccionar.
//    - ENTRAR O VOLVER A ENTRAR: protegido mientras carga el mundo + 8 s.
//    - AL EMPEZAR EL EVENTO: 45 s sin daño para todos (30 s con /evento continuar).
//    - CONGELÓN DEL SERVIDOR (más de 1,5 s parado): todos protegidos 5 s.
//    - Si el golpe mortal llegó con el servidor muy lento (TPS < 8) o con ping de 900 ms o más: no muere, se levanta con
//      media vida, sin perder objetos ni vidas. Esto último, máximo 3 veces por jugador y día del evento.
//  NO protege de /kill ni del vacío. Staff:
//    /evento proteccion                    estado y últimas veces que actuó
//    /evento proteccion on | off
//    /evento proteccion probar <jugador>   le simula un corte de conexión de 15 segundos
// =====================================================================================
var PROT_SIN_LATIDO_MS = 3000        // sin latidos este tiempo = conexión cortada
var PROT_VUELVE_MS = 5000            // al volver la señal
var PROT_ENTRA_MS = 8000             // al entrar, desde que su juego ya cargó
var PROT_ENTRA_MAX_MS = 45000        // tope mientras carga (o si su juego no manda latidos)
var PROT_CONGELON_MS = 1500          // el servidor estuvo parado más de esto
var PROT_CONGELON_GRACIA_MS = 5000
var PROT_PING = 900
var PROT_TPS = 8
var PROT_SALVADAS = 3                // por jugador y día del evento
var PROT_REGISTRO = 30
var protJ = {}                       // nombre -> { latido, hasta, motivo, cortado, entrando, prueba, golpe }
var protTick = 0, protCongelon = 0, protHR = null

function protActiva(server) { return leer(server, 'copixts_proteccion', 'si') == 'si' }
function protDe(n) { if (!protJ[n]) protJ[n] = { latido: 0, hasta: 0, motivo: '', cortado: false, entrando: false, prueba: 0, golpe: null }; return protJ[n] }
// ¿está protegido ahora? devuelve el motivo o null
function protMotivo(n, ahora) {
  var s = protDe(n)
  if (s.prueba > ahora) return 'prueba'
  if (ahora < protCongelon) return 'el servidor se congeló'
  if (s.latido > 0 && ahora - s.latido > PROT_SIN_LATIDO_MS) return 'conexión cortada'
  if (ahora < s.hasta) return s.motivo
  return null
}
// al salir al mundo (inicio del evento o /evento continuar): nada hace daño a nadie durante estos segundos
function protGracia(server, seg) {
  if (!protActiva(server)) return
  var t = Date.now() + seg * 1000
  jugadores(server).forEach(n => { var s = protDe(n); s.inicio = t; s.hasta = t; s.motivo = 'acaba de salir al mundo' })
  msg(server, '@a', 'Tienes ' + seg + ' segundos sin recibir daño. Aprovéchalos para ubicarte.', 'aqua')
}
// ¿va tan lento todo que un golpe ahora no es justo?
function protLag(server, p) {
  if (tpsDe(server) < PROT_TPS) return 'servidor muy lento'
  if (pingDe(p) >= PROT_PING) return 'ping de ' + pingDe(p) + ' ms'
  return null
}
function protSinRemedio(fuente) {                       // /kill y el vacío siempre matan
  var t = ''
  try { t = String(fuente.getMsgId()) } catch (e) { try { t = String(fuente.type().msgId()) } catch (x) { } }
  return t == 'genericKill' || t == 'outOfWorld' || t == 'outsideBorder'
}
function protStaff(server, texto) { msg(server, '@a[tag=copixts_staff]', '[Protección] ' + texto, 'aqua'); console.info('[Copixts] Protección: ' + texto) }
function protAnotar(server, n, motivo) {
  var l = []; try { l = JSON.parse(leer(server, 'copixts_prot_log', '') || '[]') || [] } catch (e) { }
  l.push([n, motivo, diaActual(server), Date.now()]); while (l.length > PROT_REGISTRO) l.shift()
  guardar(server, 'copixts_prot_log', JSON.stringify(l))
}
function protUsos(server) { try { return JSON.parse(leer(server, 'copixts_prot_usos', '') || '{}') || {} } catch (e) { return {} } }

// ---------- señales de cada jugador ----------
NetworkEvents.dataReceived('copixts_latido', event => {
  var n = String(event.player.getGameProfile().getName()), s = protDe(n), ahora = Date.now()
  if (s.prueba > ahora) return
  s.latido = ahora
  if (s.entrando) { s.entrando = false; s.hasta = Math.max(s.inicio || 0, ahora + PROT_ENTRA_MS); s.motivo = 'acaba de entrar' }
})
PlayerEvents.loggedIn(event => {
  var n = String(event.player.getGameProfile().getName()), s = protDe(n)
  s.latido = 0; s.cortado = false; s.entrando = true; s.golpe = null; s.hasta = Date.now() + PROT_ENTRA_MAX_MS; s.motivo = 'cargando el mundo'
})
PlayerEvents.loggedOut(event => {
  var server = event.server, n = String(event.player.getGameProfile().getName()), s = protDe(n)
  if (s.cortado && protActiva(server) && estado(server) == 'iniciado') protStaff(server, n + ' se desconectó por un corte de conexión. No perdió vida; al volver tendrá unos segundos protegido.')
  s.latido = 0; s.cortado = false
})

ServerEvents.tick(event => {
  var server = event.server, ahora = Date.now()
  if (protTick && ahora - protTick > PROT_CONGELON_MS) protCongelon = ahora + PROT_CONGELON_GRACIA_MS
  protTick = ahora
  if (Number(server.getTickCount()) % 10 != 0) return
  if (!protActiva(server) || estado(server) != 'iniciado') return
  var l = server.getPlayerList().getPlayers()
  for (var i = 0; i < l.size(); i++) protVigilar(server, String(l.get(i).getGameProfile().getName()), ahora)
})
function protVigilar(server, n, ahora) {
  var s = protDe(n), corte = s.prueba > ahora || s.latido > 0 && ahora - s.latido > PROT_SIN_LATIDO_MS && ahora >= protCongelon
  if (corte && !s.cortado) { s.cortado = true; s.parados = 0; console.info('[Copixts] Protección: ' + n + ' sin señal, queda protegido.') }
  else if (!corte && s.cortado) {
    s.cortado = false; s.prueba = 0; s.hasta = Math.max(s.inicio || 0, ahora + PROT_VUELVE_MS); s.motivo = 'recuperó la conexión'
    if (s.parados > 0) {
      protAnotar(server, n, 'corte de conexión (' + s.parados + ' golpes parados)')
      msg(server, n, 'Se te cortó la conexión y estuviste protegido (' + s.parados + ' golpes no te hicieron daño). Tienes 5 segundos para reaccionar.', 'aqua')
      protStaff(server, n + ' tuvo un corte de conexión: ' + s.parados + ' golpes parados.')
    }
  }
}

// ---------- golpes ----------
EntityEvents.hurt('minecraft:player', event => {
  var server = event.server, p = event.entity
  if (!server || !esJugadorReal(p) || !protActiva(server) || estado(server) != 'iniciado') return
  if (protSinRemedio(event.source)) return
  var n = String(p.getGameProfile().getName()), s = protDe(n), ahora = Date.now()
  if (protMotivo(n, ahora)) { s.parados = (s.parados || 0) + 1; event.cancel(); return }
  var lento = protLag(server, p)
  s.golpe = lento ? { ms: ahora, m: lento } : null
  if (lento) server.scheduleInTicks(2, () => protNoqueado(server, n, lento))     // Hardcore Revival: el golpe mortal deja noqueado, no mata
})
function protEstaNoqueado(p) {
  try {
    if (protHR == null) protHR = Java.loadClass('net.blay09.mods.hardcorerevival.HardcoreRevival')
    return protHR.getRevivalData(p).isKnockedOut()
  } catch (e) { if (protHR != false) { protHR = false; console.warn('[Copixts] Protección: no puedo saber si está noqueado: ' + e) } return false }
}
function protNoqueado(server, n, motivo) {
  var p = server.getPlayerList().getPlayerByName(n)
  if (!p || protHR === false || !protEstaNoqueado(p)) return
  if (protPuede(server, n, motivo)) { cmd(server, 'revive ' + n + ' true'); protLevantar(server, p, n, motivo) }
}
function protPuede(server, n, motivo) {
  var u = protUsos(server), k = n + '|' + diaActual(server)
  if ((u[k] || 0) >= PROT_SALVADAS) { protStaff(server, n + ' cayó con ' + motivo + ', pero hoy ya se le salvó ' + PROT_SALVADAS + ' veces. Si crees que fue injusto: /evento revivir ' + n); return false }
  u[k] = (u[k] || 0) + 1; guardar(server, 'copixts_prot_usos', JSON.stringify(u))
  return true
}
function protLevantar(server, p, n, motivo) {
  var s = protDe(n)
  p.setHealth(Math.max(1, Number(p.getMaxHealth()) / 2))
  s.golpe = null; s.hasta = Date.now() + PROT_ENTRA_MS; s.motivo = 'lo salvó la protección'
  protAnotar(server, n, motivo)
  titulo(server, n, 'SALVADO', 'Fue por lag: no perdiste ninguna vida', 'aqua')
  protStaff(server, n + ' iba a morir con ' + motivo + ': se salvó con media vida.')
}
// la llama la muerte del jugador (copixts_evento.js). true = no muere
function protMuerte(server, p, n, fuente) {
  try {
    if (!protActiva(server) || estado(server) != 'iniciado' || protSinRemedio(fuente)) return false
    var s = protDe(n), ahora = Date.now(), m = protMotivo(n, ahora) || (s.golpe && ahora - s.golpe.ms < 10000 ? s.golpe.m : null) || protLag(server, p)
    if (!m || !protPuede(server, n, m)) return false
    if (protHR !== false && protEstaNoqueado(p)) cmd(server, 'revive ' + n + ' true')
    protLevantar(server, p, n, m)
    return true
  } catch (e) { console.error('[Copixts] Protección: ' + e); return false }
}

ServerEvents.commandRegistry(event => {
  var Commands = event.commands, Arguments = event.arguments
  var ok5 = (ctx, f) => { try { f(ctx.source.server) } catch (e) { responder(ctx, 'Error: ' + e) } return 1 }
  event.register(Commands.literal('evento').requires(s => s.hasPermission(2))
    .then(Commands.literal('proteccion').executes(ctx => ok5(ctx, s => {
      var l = []; try { l = JSON.parse(leer(s, 'copixts_prot_log', '') || '[]') || [] } catch (e) { }
      var con = jugadores(s), sin = con.filter(n => !(protDe(n).latido > 0))
      responder(ctx, 'Protección contra lag y desconexión: ' + (protActiva(s) ? 'ACTIVA' : 'APAGADA') + (estado(s) == 'iniciado' ? '' : ' (solo actúa con el evento en marcha)'))
      if (sin.length) responder(ctx, 'Sin latido (no tienen los archivos nuevos del launcher; para ellos solo cuenta el ping y los TPS): ' + sin.join(', '))
      responder(ctx, l.length ? 'Últimas veces:' : 'Todavía no ha actuado.')
      l.slice(-8).forEach(x => responder(ctx, 'Día ' + x[2] + ' - ' + x[0] + ': ' + x[1]))
    }))
      .then(Commands.literal('on').executes(ctx => ok5(ctx, s => { guardar(s, 'copixts_proteccion', 'si'); responder(ctx, 'Protección contra lag y desconexión activada.') })))
      .then(Commands.literal('off').executes(ctx => ok5(ctx, s => { guardar(s, 'copixts_proteccion', 'no'); responder(ctx, 'Protección contra lag y desconexión apagada.') })))
      .then(Commands.literal('probar').then(Commands.argument('jugador', Arguments.WORD.create(event)).executes(ctx => ok5(ctx, s => {
        var n = String(Arguments.WORD.getResult(ctx, 'jugador'))
        if (jugadores(s).indexOf(n) < 0) { responder(ctx, n + ' no está conectado (escribe el nombre exacto).'); return }
        protDe(n).prueba = Date.now() + 15000
        responder(ctx, n + ' queda como si se le hubiera cortado la conexión durante 15 segundos: nada le hace daño.' + (estado(s) == 'iniciado' ? '' : ' OJO: solo actúa con el evento iniciado.'))
      }))))))
})
