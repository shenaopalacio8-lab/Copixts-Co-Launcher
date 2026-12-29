// =====================================================================================
//  Copixts Co. - TABLA FINAL DEL EVENTO   (29/12/2026)
//  Cuenta por jugador, solo con el evento en marcha: zombis eliminados, otros mobs, muertes, días sobrevividos y horas jugadas.
//    /evento fin              termina el evento y enseña la tabla a todos
//    /evento tabla            la enseña en el chat a quien la pide (también la guarda en kubejs/config/copixts-tabla.json)
//    /evento tabla mostrar    panel grande en la pantalla de todos (45 segundos) y a cada uno su resultado
//    /evento tabla quitar     quita el panel antes de tiempo
//    /tabla                   para jugadores: sus propios números
//  Día sobrevivido = jugó al menos 10 minutos ese día y no quedó eliminado ese día. El día en curso cuenta al terminar.
//  Se borra con /evento iniciar (evento nuevo) y con /evento reiniciar_todo; antes se copia a copixts-tabla-anterior.json
// =====================================================================================
var TABLA_FILAS = 10
var TABLA_SEG = 45
var TABLA_DIA_MIN_MS = 10 * 60000
var TABLA_ZOMBIS_DE = /^(spore|undead_revamp2|cannibal|keerdm_zombie_essentials):/     // además de la etiqueta copixts:zombis
var tablaD = null, tablaSucia = false, tablaMs = 0, tablaTipos = null, tablaId = 0, tablaError = false

function tablaLeer(server) {
  if (tablaD == null) { try { tablaD = JSON.parse(leer(server, 'copixts_tabla', '') || '{}') || {} } catch (e) { tablaD = {} } }
  return tablaD
}
function tablaGuardar(server) { if (tablaD != null) guardar(server, 'copixts_tabla', JSON.stringify(tablaD)); tablaSucia = false }
function tablaDe(server, n) {
  var t = tablaLeer(server)
  if (!t[n]) t[n] = { z: 0, o: 0, x: 0, ms: 0, d: {}, f: 0 }
  tablaSucia = true
  return t[n]
}
// qué mobs son zombis: los de la etiqueta copixts:zombis (datapack), los de los mods de infectados y lo que se llame zombi
function tablaEsZombi(server, id) {
  if (tablaTipos == null) {
    tablaTipos = {}
    try {
      var Reg = Java.loadClass('net.minecraft.core.registries.Registries').ENTITY_TYPE, RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
      var it = server.registryAccess().registryOrThrow(Reg).getTagOrEmpty(Java.loadClass('net.minecraft.tags.TagKey').create(Reg, new RL('copixts:zombis'))).iterator()
      while (it.hasNext()) tablaTipos[String(it.next().unwrapKey().get().location())] = true
    } catch (e) { console.warn('[Copixts] tabla: no pude leer la lista de zombis: ' + e) }
  }
  if (tablaTipos[id] == null) tablaTipos[id] = TABLA_ZOMBIS_DE.test(id) || /zombi|infected/.test(id)
  return tablaTipos[id]
}
function tablaAsesino(event) {
  var p = null
  try { p = event.source.getPlayer() } catch (e) { }
  if (!p) { try { var k = event.entity.getKillCredit(); if (k && esJugadorReal(k)) p = k } catch (e) { } }      // fuego, veneno, caída después de pegarle
  return p
}
EntityEvents.death(event => {
  var server = event.server
  if (!server || estado(server) != 'iniciado' || esJugadorReal(event.entity)) return
  var p = tablaAsesino(event)
  if (!p) return
  try {
    var t = tablaDe(server, String(p.getGameProfile().getName()))
    var id = String(event.entity.type)
    if (tablaEsZombi(server, id)) t.z++; else if (!/armor_stand/.test(id)) t.o++
  } catch (e) { console.warn('[Copixts] tabla: ' + e) }
})
// la llama registrarMuerte (copixts_evento.js): solo muertes que cuentan
function tablaMuerte(server, n) {
  var t = tablaDe(server, n); t.x++
  if (eliminado(server, n)) t.f = diaActual(server)
  tablaGuardar(server)
}
ServerEvents.tick(event => {
  var server = event.server, tk = Number(server.getTickCount())
  if (tk % 20 != 0) return
  var ahora = Date.now(), pasa = tablaMs ? Math.min(5000, ahora - tablaMs) : 0
  tablaMs = ahora
  if (estado(server) == 'iniciado') {
    var l = server.getPlayerList().getPlayers(), d = diaActual(server)
    for (var i = 0; i < l.size(); i++) { try { tablaTiempo(server, l.get(i), d, pasa) } catch (e) { if (!tablaError) { tablaError = true; console.warn('[Copixts] tabla (horas): ' + e) } } }
  }
  if (tk % 300 == 0 && tablaSucia) tablaGuardar(server)
})
function tablaTiempo(server, p, d, pasa) {
  if (p.isCreative() || p.isSpectator()) return
  if (String(p.level.dimension) == LOBBY || p.isDeadOrDying()) return
  var t = tablaDe(server, String(p.getGameProfile().getName()))
  t.ms += pasa; t.d[d] = (t.d[d] || 0) + pasa
}
PlayerEvents.loggedOut(event => { if (tablaSucia) tablaGuardar(event.server) })
ServerEvents.unloaded(event => { if (tablaSucia) tablaGuardar(event.server) })

// evento nuevo: se guarda una copia y se empieza de cero (la llaman iniciar y reiniciarTodo)
function tablaNueva(server) {
  var f = tablaFilas(server)
  if (f.length) tablaArchivo(server, 'copixts-tabla-anterior')
  tablaD = {}; tablaGuardar(server); guardar(server, 'copixts_tabla_fin', '')
}
function tablaFilas(server) {
  var t = tablaLeer(server), fin = leer(server, 'copixts_tabla_fin', '') == 'si', hoy = diaActual(server)
  return Object.keys(t).map(n => {
    var x = t[n], fuera = eliminado(server, n), dias = 0
    for (var k in x.d) if (x.d[k] >= TABLA_DIA_MIN_MS && (fin || Number(k) < hoy) && !(fuera && x.f && Number(k) >= x.f)) dias++
    return { n: n, z: x.z, o: x.o, x: x.x, dias: dias, ms: x.ms, vivo: !fuera }
  }).sort((a, b) => (b.vivo ? 1 : 0) - (a.vivo ? 1 : 0) || b.dias - a.dias || b.z - a.z || a.x - b.x || b.ms - a.ms)
}
function tablaHoras(ms) { var m = Math.floor(ms / 60000), h = Math.floor(m / 60); return h + ' h ' + (m % 60 < 10 ? '0' : '') + m % 60 + ' min' }
function tablaArchivo(server, nombre) {
  try {
    JsonIO.write('kubejs/config/' + nombre + '.json', { terminado: leer(server, 'copixts_tabla_fin', '') == 'si', jugadores: tablaFilas(server).map((f, i) => ({ puesto: i + 1, jugador: f.n, zombis: f.z, otros_mobs: f.o, muertes: f.x, dias: f.dias, horas: tablaHoras(f.ms), vivo: f.vivo })) })
  } catch (e) { console.warn('[Copixts] tabla: no pude guardar el archivo: ' + e) }
}
function tablaLinea(f, i) {
  return (i + 1) + '. ' + f.n + (f.vivo ? '' : ' (eliminado)') + ': ' + f.z + ' zombis, ' + f.o + ' otros mobs, ' + f.x + (f.x == 1 ? ' muerte, ' : ' muertes, ') + f.dias + (f.dias == 1 ? ' día, ' : ' días, ') + tablaHoras(f.ms)
}

// ---------- panel en pantalla ----------
var TABLA_COLS = [['JUGADOR', -126], ['ZOMBIS', -48], ['OTROS MOBS', 4], ['MUERTES', 58], ['DÍAS', 97], ['HORAS', 147]]
function tablaTexto(o, id, texto, x, y, escala) { o['cxt_' + id] = { type: 'text', text: texto, x: x, y: y, z: 20, alignX: 'center', alignY: 'center', scale: escala || 1, shadow: true, draw: 'ingame' } }
function tablaPanel(server, filas) {
  var S = '\u00a7', o = {}, n = Math.min(TABLA_FILAS, filas.length), alto = 66 + n * 13, y0 = -alto / 2
  o.cxt_fondo = { type: 'rectangle', x: 0, y: 0, z: 10, w: 386, h: alto, alignX: 'center', alignY: 'center', color: '#D907070A', draw: 'ingame' }
  o.cxt_linea = { type: 'rectangle', x: 0, y: y0 + 43, z: 15, w: 366, h: 1, alignX: 'center', alignY: 'center', color: '#66FFFFFF', draw: 'ingame' }
  tablaTexto(o, 'titulo', S + 'l' + (leer(server, 'copixts_tabla_fin', '') == 'si' ? 'BIOHAZARD ' + S + '7' + S + 'l- RESULTADO FINAL' : 'BIOHAZARD ' + S + '7' + S + 'l- ASÍ VAN'), 0, y0 + 15, 1.3)
  for (var c = 0; c < TABLA_COLS.length; c++) tablaTexto(o, 'c' + c, S + '7' + TABLA_COLS[c][0], TABLA_COLS[c][1], y0 + 34, 0.8)
  for (var i = 0; i < n; i++) tablaPanelFila(o, filas[i], i, y0 + 54 + i * 13)
  return o
}
function tablaPanelFila(o, f, i, y) {
  var S = '\u00a7', col = S + (i == 0 ? '6' : i == 1 ? 'f' : i == 2 ? 'e' : f.vivo ? '7' : '8')
  var v = [(i + 1) + '. ' + f.n + (f.vivo ? '' : ' \u2620'), f.z, f.o, f.x, f.dias, tablaHoras(f.ms).replace(' min', 'm').replace(' h ', 'h ')]
  for (var c = 0; c < v.length; c++) tablaTexto(o, 'f' + i + '_' + c, col + v[c], TABLA_COLS[c][1], y, 0.9)
}
function tablaQuitar(server) {
  var o = {}
  ;['fondo', 'linea', 'titulo'].forEach(k => { o['cxt_' + k] = { remove: true } })
  for (var c = 0; c < TABLA_COLS.length; c++) { o['cxt_c' + c] = { remove: true }; for (var i = 0; i < TABLA_FILAS; i++) o['cxt_f' + i + '_' + c] = { remove: true } }
  var l = server.getPlayerList().getPlayers(); for (var j = 0; j < l.size(); j++) { try { l.get(j).paint(o) } catch (e) { } }
}
function tablaMostrar(server) {
  var filas = tablaFilas(server), l = server.getPlayerList().getPlayers(), id = ++tablaId
  tablaGuardar(server); tablaArchivo(server, 'copixts-tabla')
  if (!filas.length) return 0
  tablaQuitar(server)
  var o = tablaPanel(server, filas)
  for (var i = 0; i < l.size(); i++) { try { l.get(i).paint(o) } catch (e) { console.warn('[Copixts] tabla (panel): ' + e) } }
  msg(server, '@a', '--- ' + (leer(server, 'copixts_tabla_fin', '') == 'si' ? 'RESULTADO FINAL' : 'ASÍ VA EL EVENTO') + ' ---', 'gold')
  filas.slice(0, TABLA_FILAS).forEach((f, k) => msg(server, '@a', tablaLinea(f, k), k == 0 ? 'gold' : k < 3 ? 'yellow' : 'gray'))
  jugadores(server).forEach(n => { filas.forEach((f, k) => { if (f.n == n && k >= TABLA_FILAS) msg(server, n, 'Tú: ' + tablaLinea(f, k), 'aqua') }) })
  server.scheduleInTicks(TABLA_SEG * 20, () => { if (id == tablaId) tablaQuitar(server) })
  return filas.length
}
// /evento fin: el título de cierre sale primero y la tabla 5 s después
function tablaFinal(server) {
  guardar(server, 'copixts_tabla_fin', 'si')
  server.scheduleInTicks(100, () => tablaMostrar(server))
}

ServerEvents.commandRegistry(event => {
  var Commands = event.commands
  var ok6 = (ctx, f) => { try { f(ctx.source.server) } catch (e) { responder(ctx, 'Error: ' + e) } return 1 }
  event.register(Commands.literal('evento').requires(s => s.hasPermission(2))
    .then(Commands.literal('tabla').executes(ctx => ok6(ctx, s => {
      var f = tablaFilas(s); tablaGuardar(s); tablaArchivo(s, 'copixts-tabla')
      responder(ctx, f.length ? 'Tabla del evento (' + f.length + ' jugadores). Para enseñarla a todos: /evento tabla mostrar' : 'La tabla está vacía: cuenta desde /evento iniciar.')
      f.slice(0, 50).forEach((x, i) => responder(ctx, tablaLinea(x, i)))
    }))
      .then(Commands.literal('mostrar').executes(ctx => ok6(ctx, s => { var c = tablaMostrar(s); responder(ctx, c ? 'Tabla en la pantalla de todos durante ' + TABLA_SEG + ' segundos.' : 'La tabla está vacía: cuenta desde /evento iniciar.') })))
      .then(Commands.literal('quitar').executes(ctx => ok6(ctx, s => { tablaId++; tablaQuitar(s); responder(ctx, 'Tabla quitada de la pantalla.') })))))
  event.register(Commands.literal('tabla').executes(ctx => ok6(ctx, s => {
    var n = quien(ctx), f = tablaFilas(s), k = -1
    for (var i = 0; i < f.length; i++) if (f[i].n == n) k = i
    responder(ctx, k < 0 ? 'Todavía no tienes nada en la tabla: empieza a contar cuando arranca el evento.' : 'Tus números: ' + tablaLinea(f[k], k))
  })))
})
