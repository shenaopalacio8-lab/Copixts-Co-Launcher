// =====================================================================================
//  Copixts Co. - ENSAYO DE CARGA: ¿aguanta esta PC a 50 jugadores?   (27/12/2026)
//    /evento ensayo_carga [jugadores]   simula esa cantidad (50 por defecto), de 10 en 10
//    /evento ensayo_carga parar         lo corta y lo limpia todo
//  Cada "jugador" simulado mantiene cargada y activa su zona de mundo (11 x 11 chunks, como uno real
//  con simulation-distance 5) con 8 zombis. Están todos SEPARADOS, que es lo peor para la memoria.
//  ANTES: el mapa tiene que estar pregenerado (/evento pregenerar empezar). Si falta terreno, el ensayo lo
//  tiene que CREAR y el servidor se congela (27/12/2026: 28 segundos): eso no mide a los jugadores.
//  28/12/2026: sin nadie conectado, The Hordes paraba el mundo (config/hordes-common.toml, pauseEventServer) y el ensayo
//  se quedaba esperando para siempre sin decir nada. Ahora está en false y, si algo lo vuelve a parar, el ensayo lo avisa.
//  Mide memoria y TPS. NO mide internet, disparos, vehículos ni voz: un resultado justo aquí = mal en
//  el evento de verdad. Hacerlo sin gente. Al acabar suelta el terreno y quita los zombis solo.
// =====================================================================================
var CARGA = null
var CARGA_PASO = 10, CARGA_SEG = 60, CARGA_RADIO = 80, CARGA_SEPARACION = 192, CARGA_ZOMBIS = 8, CARGA_TPS_MIN = 12, CARGA_ENTRE = 60   // CARGA_ENTRE: 3 s entre zona y zona

function cargaDecir(server, texto, color) {
  msg(server, '@a[tag=copixts_staff]', texto, color || 'yellow')
  if (CARGA && CARGA.quien) msg(server, '@a[name=' + CARGA.quien + ',tag=!copixts_staff]', texto, color || 'yellow')
  console.info('[Copixts] Ensayo de carga: ' + texto)
}
function cargaZona(p) { return (p[0] - CARGA_RADIO) + ' ' + (p[1] - CARGA_RADIO) + ' ' + (p[0] + CARGA_RADIO) + ' ' + (p[1] + CARGA_RADIO) }
// puntos en cuadrícula, del centro hacia fuera, sin salirse del borde (zona ya generada)
function cargaPuntos(server, n) {
  var lim = Math.floor(num(server, 'copixts_borde', BORDE_TAMANO) / 2) - CARGA_RADIO - 16, l = []
  for (var x = -Math.floor(lim / CARGA_SEPARACION) * CARGA_SEPARACION; x <= lim; x += CARGA_SEPARACION)
    for (var z = -Math.floor(lim / CARGA_SEPARACION) * CARGA_SEPARACION; z <= lim; z += CARGA_SEPARACION) l.push([x, z])
  l.sort((a, b) => (a[0] * a[0] + a[1] * a[1]) - (b[0] * b[0] + b[1] * b[1]))
  return l.slice(0, n)
}
function cargaPuestos(server) { try { return JSON.parse(leer(server, 'copixts_carga', '') || '[]') || [] } catch (e) { return [] } }
function cargaPonerEn(server, ticks, p, id) {
  server.scheduleInTicks(ticks, () => {
    if (!CARGA || CARGA.id != id) return
    var l = cargaPuestos(server); l.push(p); guardar(server, 'copixts_carga', JSON.stringify(l))
    cmd(server, 'forceload add ' + cargaZona(p))
  })
  server.scheduleInTicks(ticks + 300, () => {                     // 15 s para que cargue y luego sus zombis
    if (!CARGA || CARGA.id != id) return
    for (var i = 0; i < CARGA_ZOMBIS; i++) {
      var a = Math.random() * 6.283185307179586, d = 12 + Math.random() * 40
      cmd(server, 'execute in minecraft:overworld positioned ' + Math.round(p[0] + Math.cos(a) * d) + ' 300 ' + Math.round(p[1] + Math.sin(a) * d) +
        ' positioned over motion_blocking_no_leaves run summon ' + D2_GUARDIAS[Math.floor(Math.random() * D2_GUARDIAS.length)] + ' ~ ~ ~ {PersistenceRequired:1b,Tags:["copixts_carga"]}')
    }
  })
}
function cargaPaso(server, id) {
  if (!CARGA || CARGA.id != id) return
  var desde = CARGA.hechos, hasta = Math.min(CARGA.total, desde + CARGA_PASO)
  for (var i = desde; i < hasta; i++) cargaPonerEn(server, (i - desde) * CARGA_ENTRE + 1, CARGA.puntos[i], id)
  CARGA.hechos = hasta; CARGA.muestras = []
  cargaDecir(server, 'Cargando el terreno de ' + hasta + ' jugadores (de ' + CARGA.total + ') y midiendo. El resultado sale en unos 2 minutos.', 'gray')
  var carga_ = (hasta - desde) * CARGA_ENTRE + 320                         // cargar todo antes de medir
  server.scheduleInTicks(carga_, () => { if (CARGA && CARGA.id == id) CARGA.midiendo = true })
  server.scheduleInTicks(carga_ + CARGA_SEG * 20, () => cargaResultado(server, id))
}
function cargaResultado(server, id) {
  if (!CARGA || CARGA.id != id) return
  CARGA.midiendo = false
  var m = CARGA.muestras, s = 0, min = 20
  for (var i = 0; i < m.length; i++) { s += m[i]; if (m[i] < min) min = m[i] }
  var med = m.length ? s / m.length : 0
  CARGA.res.push([CARGA.hechos, med, min])
  cargaDecir(server, CARGA.hechos + ' jugadores simulados: TPS ' + med.toFixed(1) + ' (el peor momento ' + min.toFixed(1) + ')' + (med >= 19 ? ' - bien' : med >= 15 ? ' - justo' : ' - NO aguanta'), med >= 19 ? 'green' : med >= 15 ? 'gold' : 'red')
  if (med < CARGA_TPS_MIN) { cargaFin(server, 'Se corta aquí para no colgar la PC.'); return }
  if (CARGA.hechos >= CARGA.total) { cargaFin(server, ''); return }
  cargaPaso(server, id)
}
function cargaFin(server, nota) {
  var res = CARGA ? CARGA.res : [], bien = 0, justo = 0
  for (var i = 0; i < res.length; i++) { if (res[i][1] >= 19) bien = res[i][0]; if (res[i][1] >= 15) justo = res[i][0] }
  if (res.length) cargaDecir(server, 'RESULTADO: va fluido hasta ' + (bien || 'menos de ' + CARGA_PASO) + ' y aguanta justo hasta ' + (justo || 'menos de ' + CARGA_PASO) + ' jugadores simulados. ' + nota +
    ' Es un cálculo optimista: con jugadores reales (disparos, coches, internet) será menos.', 'aqua')
  if (CARGA && CARGA.src) { try { server.getCommands().performPrefixedCommand(CARGA.src, 'spark health --memory') } catch (e) { } }
  server.scheduleInTicks(60, () => cargaLimpiar(server))
}
function cargaLimpiar(server) {
  limQuitar(server, 'execute in minecraft:overworld', '@e[tag=copixts_carga]')
  var l = cargaPuestos(server)
  server.scheduleInTicks(200, () => {                             // da tiempo a que los zombis se vayan antes de descargar
    for (var i = 0; i < l.length; i++) cargaSoltarEn(server, i * 4 + 1, l[i])
    guardar(server, 'copixts_carga', '')
    CARGA = null
  })
}
function cargaSoltarEn(server, ticks, p) { server.scheduleInTicks(ticks, () => cmd(server, 'forceload remove ' + cargaZona(p))) }

// "time query gametime" = reloj interno del mundo: si no avanza, el mundo está parado y no se cumple nada programado
function cargaReloj(server) { return cmd(server, 'time query gametime') }
var cargaVigila = null, cargaAvisado = false
ServerEvents.tick(event => {
  var tk = Number(event.server.getTickCount())
  if (CARGA && !CARGA.vivo && CARGA.id > 0) {
    if (CARGA.t0 == null) { CARGA.t0 = tk; CARGA.g0 = cargaReloj(event.server) }
    else if (tk - CARGA.t0 >= 60) {
      if (cargaReloj(event.server) == CARGA.g0) {
        cargaDecir(event.server, 'NO SE PUEDE MEDIR: el mundo está PARADO porque no hay nadie conectado. Revisa config/hordes-common.toml (pauseEventServer = false) y reinicia el servidor. Ensayo cancelado.', 'red')
        CARGA.id = -1; CARGA = null; return
      }
      CARGA.vivo = true
    }
  }
  if (tk % 1200 == 0 && !cargaAvisado) {                           // vigilante: avisa una vez en la consola si el mundo se para
    var g = cargaReloj(event.server)
    if (cargaVigila != null && g == cargaVigila) { cargaAvisado = true; console.warn('[Copixts] OJO: el mundo está PARADO (sin jugadores). La pregeneración no se guarda y nada programado se cumple. Revisa config/hordes-common.toml: pauseEventServer = false') }
    cargaVigila = g
  }
  if (!CARGA || !CARGA.midiendo) return
  if (Number(event.server.getTickCount()) % 20 == 0) CARGA.muestras.push(tpsDe(event.server))
})
// si el servidor se apagó a mitad del ensayo: se suelta el terreno al volver a arrancar
ServerEvents.loaded(event => { if (cargaPuestos(event.server).length) { console.info('[Copixts] Ensayo de carga a medias: limpiando.'); cargaLimpiar(event.server) } })
// una sola vez: el ensayo cortado del 27/12 dejó 5 zonas (605 chunks) cargadas para siempre en el mundo; se sueltan
ServerEvents.loaded(event => {
  var s = event.server
  if (leer(s, 'copixts_carga_restos', '') == 'si') return
  s.scheduleInTicks(1, () => {
    var l = cargaPuntos(s, 100)
    for (var i = 0; i < l.length; i++) cmd(s, 'forceload remove ' + cargaZona(l[i]))
    guardar(s, 'copixts_carga_restos', 'si')
    console.info('[Copixts] Terreno que quedó cargado de ensayos viejos: soltado.')
  })
})
EntityEvents.spawned(event => { if (CARGA) return; try { if (event.entity.getTags().contains('copixts_carga')) event.cancel() } catch (e) { } })

ServerEvents.commandRegistry(event => {
  var Commands = event.commands, Arguments = event.arguments
  var ok3 = (ctx, f) => { try { f(ctx.source.server) } catch (e) { responder(ctx, 'Error: ' + e) } return 1 }
  var empezar = (ctx, server, n) => {
    if (CARGA || cargaPuestos(server).length) { responder(ctx, 'Ya hay un ensayo en marcha (o limpiándose). Para cortarlo: /evento ensayo_carga parar'); return }
    if (jugadores(server).length > 3) { responder(ctx, 'Hay gente jugando: este ensayo puede dar mucho lag. Hazlo sin jugadores (máximo 3 conectados).'); return }
    if (estado(server) == 'iniciado') { responder(ctx, 'El evento está en marcha. Haz el ensayo con el evento en espera (/evento lobby).'); return }
    var pts = cargaPuntos(server, Math.max(CARGA_PASO, Math.min(100, n)))
    CARGA = { id: Date.now(), quien: quien(ctx), src: ctx.source, total: pts.length, puntos: pts, hechos: 0, res: [], muestras: [], midiendo: false }
    var min = Math.ceil(Math.ceil(pts.length / CARGA_PASO) * (CARGA_PASO * CARGA_ENTRE / 20 + 16 + CARGA_SEG) / 60)
    cargaDecir(server, 'Ensayo de ' + pts.length + ' jugadores simulados, de ' + CARGA_PASO + ' en ' + CARGA_PASO + ': unos ' + min + ' minutos. El mapa debe estar pregenerado (/evento pregenerar). Mira también la memoria en el Administrador de tareas. Para cortarlo: /evento ensayo_carga parar', 'aqua')
    cargaPaso(server, CARGA.id)
  }
  event.register(Commands.literal('evento')
    .requires(s => s.hasPermission(2))
    .then(Commands.literal('ensayo_carga').executes(ctx => ok3(ctx, s => empezar(ctx, s, 50)))
      .then(Commands.literal('parar').executes(ctx => ok3(ctx, s => {
        if (!CARGA && !cargaPuestos(s).length) { responder(ctx, 'No hay ningún ensayo en marcha.'); return }
        console.info('[Copixts] Ensayo de carga: cortado a mano con /evento ensayo_carga parar')
        if (CARGA) { CARGA.id = -1; CARGA.midiendo = false }
        cargaLimpiar(s); responder(ctx, 'Ensayo cortado: en unos segundos queda todo limpio.')
      })))
      .then(Commands.argument('jugadores', Arguments.INTEGER.create(event)).executes(ctx => ok3(ctx, s => empezar(ctx, s, Arguments.INTEGER.getResult(ctx, 'jugadores')))))))
})
