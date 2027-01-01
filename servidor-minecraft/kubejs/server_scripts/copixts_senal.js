// =====================================================================================
//  Copixts Co. - /senal : PANEL DE CONTROL DEL DÍA 2 «LA SEÑAL DE RADIO»
//  Comando corto para manejar el evento sin tocar archivos. Usa la lógica de copixts_dia2.js
//  (base, zonas, jefes, suministros, luna final) y de copixts_evento.js (cmd, msg, titulo...):
//  los scripts de KubeJS comparten ámbito.
//
//    /senal                    estado público (cualquiera)
//    /senal iniciar [minutos]  empieza YA o programa la señal con cuenta regresiva y avisos   (OP)
//    /senal cancelar           cancela la cuenta regresiva                                    (OP)
//    /senal finalizar          termina el evento de forma ordenada y limpia                   (OP)
//    /senal reiniciar          lo deja como nuevo para repetirlo (conserva la base)           (OP)
//    /senal saltar <fase>      fuerza una fase: transmision, combate, suministros, luna, final (OP)
//    /senal recuperar          arregla una fase atascada sin reiniciar el servidor            (OP)
//    /senal estadisticas       resumen de la partida                                          (OP)
//    /senal luna [minutos]     luna de sangre final dentro de 1 minuto                        (OP)
//    /senal recargar           vuelve a leer kubejs/config/copixts-senal.json                 (OP)
//
//  Ajustes sin tocar código: kubejs/config/copixts-senal.json (se crea solo con los valores por defecto).
//  Todo va por reloj real y se guarda en el mundo (copixts_d2): si el servidor se reinicia, sigue.
// =====================================================================================

var SENAL_CFG_RUTA = 'kubejs/config/copixts-senal.json'
var SENAL_DEF = {
  avisos_segundos: [900, 600, 300, 180, 60, 30, 10],   // cuándo avisar antes de la señal (segundos)
  sonidos: true,                 // sonidos de aviso
  titulos: true,                 // títulos grandes en pantalla en los avisos
  barra_cuenta: true,            // barra arriba con la cuenta regresiva
  barra_evento: true,            // barra arriba con la fase del evento mientras dura
  luna_tras_minutos: 90,         // la luna de sangre final llega estos minutos después de la señal (0 = no programarla)
  luna_duracion_minutos: 25,     // cuánto dura la luna de sangre final
  tope_zombis_base: 90,          // máximo de zombis de la base vivos a la vez
  refuerzos_cada_segundos: 45,   // refuerzos mientras queden jefes vivos
  aviso_senal_debil_minutos: 10, // minutos hasta el mensaje 2 (la señal se debilita)
  jefes_vida_x: 1.0,             // multiplicador de vida de los 3 jefes (1.0 = normal)
  jefes_vida_max_x: 8,           // la vida de los jefes sube +30 % por jugador hasta este tope (x8)
  luna_tope_zombis_por_jugador: 22, // en luna de sangre, no se manda horda a quien ya tenga tantos zombis cerca
  luna_horda_cada_segundos: 120, // en luna de sangre, una horda a cada jugador cada tantos segundos
  limite_por_2x2_chunks: 8,      // máximo de zombis por cada celda de 2x2 chunks (32x32 bloques) - copixts_limite.js
  limite_cerca: 45,              // máximo de zombis alrededor (radio_cerca) fuera de la luna
  limite_luna_cerca: 26,         // máximo de zombis alrededor durante la luna de sangre
  radio_cerca: 64,               // radio en bloques para los dos límites de arriba
  mensaje_programado: 'ATENCIÓN, SOBREVIVIENTES: Se ha detectado una transmisión de emergencia. Una operación especial comenzará en {tiempo}. Preparen sus armas y suministros.',
  mensaje_inicio: 'TRANSMISIÓN DE EMERGENCIA: La señal ha sido localizada. Las coordenadas de la operación están disponibles. ¡Comienza la misión!'
}
var SENAL_CFG = {}
var SENAL_LIMPIAR = false        // tras finalizar: los zombis de la base que se carguen después se borran solos
var SENAL_BARRA_TXT = ''

function senalCfg(k, def) { var v = SENAL_CFG[k]; return v == null ? (def == null ? SENAL_DEF[k] : def) : v }
function senalLista(v) {
  var out = []
  if (v == null) return out
  if (Array.isArray(v)) { for (var i = 0; i < v.length; i++) out.push(Number(v[i])); return out }
  if (v.size) { for (var j = 0; j < v.size(); j++) out.push(Number(v.get(j))); return out }
  return out
}
function senalLeerCfg() {
  var j = null, cfg = {}
  try { j = JsonIO.read(SENAL_CFG_RUTA) } catch (e) { j = null }
  if (!j) {
    try { JsonIO.write(SENAL_CFG_RUTA, SENAL_DEF); console.info('[Copixts] /senal: creado ' + SENAL_CFG_RUTA + ' con los valores por defecto') } catch (e2) { console.warn('[Copixts] /senal: no pude crear la configuración: ' + e2) }
  }
  for (var k in SENAL_DEF) {
    var d = SENAL_DEF[k], v = null
    if (j) { v = j[k]; if (v == null && j.get) v = j.get(k) }
    if (v == null) { cfg[k] = d; continue }
    if (Array.isArray(d)) { var l = senalLista(v).filter(x => !isNaN(x) && x > 0); cfg[k] = l.length ? l : d }
    else if (typeof d == 'boolean') cfg[k] = String(v) == 'true'
    else if (typeof d == 'number') { var n = Number(v); cfg[k] = isNaN(n) ? d : n }
    else cfg[k] = String(v)
  }
  cfg.avisos_segundos.sort((a, b) => b - a)
  SENAL_CFG = cfg
  // se aplican a las variables de copixts_dia2.js y copixts_evento.js
  D2_TOPE_ZOMBIS = Math.max(10, Math.round(cfg.tope_zombis_base))
  D2_REFUERZOS_SEG = Math.max(15, Math.round(cfg.refuerzos_cada_segundos))
  D2_AVISO_MIN = Math.max(1, Math.round(cfg.aviso_senal_debil_minutos))
  D2_LUNA_MIN = Math.max(1, Math.round(cfg.luna_duracion_minutos))
  LUNA_TOPE_JUGADOR = Math.max(4, Math.round(cfg.luna_tope_zombis_por_jugador))
  LUNA_HORDA_SEG = Math.max(60, Math.round(cfg.luna_horda_cada_segundos))
  LUNA_HORDA_TICKS = Math.min(1100, LUNA_HORDA_SEG * 20 - 100)       // cada horda acaba antes de que llegue la siguiente
  return cfg
}

// ---------------- utilidades ----------------
function senalMMSS(ms) {
  var s = Math.max(0, Math.round(ms / 1000)), m = Math.floor(s / 60), r = s % 60
  return m >= 60 ? Math.floor(m / 60) + ' h ' + (m % 60) + ' min' : (m < 10 ? '0' : '') + m + ':' + (r < 10 ? '0' : '') + r
}
function senalTexto(seg) {
  if (seg >= 60) { var m = Math.round(seg / 60); return m == 1 ? '1 minuto' : m + ' minutos' }
  return seg + ' segundos'
}
function senalSonido(server, sonido, vol, tono) {
  if (!senalCfg('sonidos')) return
  cmd(server, 'execute as @a at @s run playsound ' + sonido + ' master @s ~ ~ ~ ' + (vol || 1) + ' ' + (tono || 1))
}
function senalTitulo(server, t, sub, color) { if (senalCfg('titulos')) titulo(server, '@a', t, sub, color) }
// a mitad de la misión, con gente jugando de verdad: los comandos que la borran piden confirmación (en PRUEBAS no)
function senalAMedias(server) { var s = d2(server); return !MODO_PRUEBAS && estado(server) == 'iniciado' && senalEnCurso(s) && !s.asegurado }
function senalEnCurso(s) { var f = s.fase || 'off'; return f == 'senal' || f == 'llegada' || f == 'asegurado' }
// fase "humana" (la que piden las órdenes) a partir del estado guardado
function senalFase(s) {
  var f = s.fase || 'off'
  if (s.lunaFinal) return 'LUNA DE SANGRE'
  if (f == 'terminado') return 'FINALIZADO'
  if (f == 'programado' && s.tSenalProg) return 'PREPARACIÓN'
  if (f == 'asegurado') return 'SUMINISTROS'
  if (f == 'llegada' || (s.jefes || []).length) return 'COMBATE'
  if (f == 'senal') return Date.now() - (s.tSenal || 0) < 32000 ? 'TRANSMISIÓN' : 'LOCALIZACIÓN'
  return 'SIN EVENTO'
}
function senalVivosBase(server) { return cmd(server, d2ow('execute if entity @e[tag=copixts_base]')) }
function senalJefesVivos(s) { return (s.jefes || []).filter(k => (s.muertos || []).indexOf(k) < 0).length }

// ---------------- cuenta regresiva ----------------
function senalPreparar(server, minutos) {
  var s = d2baseDe(d2(server)), ahora = Date.now(), total = minutos * 60000
  s.fase = 'programado'; s.tSenalProg = ahora + total; s.tProgTotal = total
  s.avisados = senalCfg('avisos_segundos').filter(a => a * 1000 >= total - 2000)     // los que no caben (o coinciden con el anuncio) no se mandan
  var luna = senalCfg('luna_tras_minutos')
  if (luna > 0) { s.tLuna = s.tSenalProg + luna * 60000; s.lunaMin = senalCfg('luna_duracion_minutos'); s.lunaAvisada = false; s.lunaEmpezada = false }
  d2guardar(server, s)
  SENAL_LIMPIAR = false
  var tiempo = senalTexto(minutos * 60)
  cmd(server, 'tellraw @a ' + JSON.stringify([{ text: '\uD83D\uDCFB ', color: 'dark_green' }, { text: senalCfg('mensaje_programado').replace('{tiempo}', tiempo), color: 'green', bold: true }]))
  senalTitulo(server, '\uD83D\uDCFB TRANSMISIÓN DETECTADA', 'La operación comienza en ' + tiempo, 'dark_green')
  senalSonido(server, 'minecraft:block.note_block.bell', 1, 0.6)
  d2estatica(server, '@a')
  console.info('[Copixts] /senal: señal programada en ' + minutos + ' min')
}
function senalAvisar(server, s, rest) {
  var lista = senalCfg('avisos_segundos'), hechos = s.avisados
  if (!hechos) { hechos = lista.filter(a => a * 1000 > rest + 2000); s.avisados = hechos; d2guardar(server, s) }   // programado con /evento dia2 programar
  var tocan = lista.filter(a => hechos.indexOf(a) < 0 && rest <= a * 1000)
  if (!tocan.length) return
  var a = Math.min.apply(null, tocan)                  // si se juntan varios (lag o reinicio) solo el más cercano
  s.avisados = hechos.concat(tocan); d2guardar(server, s)
  var urgente = a <= 60
  cmd(server, 'tellraw @a ' + JSON.stringify([{ text: '\uD83D\uDCFB ', color: 'dark_green' }, { text: 'La operación especial comienza en ', color: urgente ? 'gold' : 'green' },
    { text: senalTexto(a), color: urgente ? 'red' : 'yellow', bold: true }, { text: '. ' + (a <= 30 ? '¡Prepárense!' : 'Preparen sus armas y suministros.'), color: 'gray' }]))
  if (a <= 10) senalTitulo(server, String(a), 'La señal está a punto de llegar', 'red')
  else if (a <= 180 || a == lista[0]) senalTitulo(server, senalTexto(a), 'para la transmisión de emergencia', urgente ? 'gold' : 'green')
  senalSonido(server, a <= 30 ? 'minecraft:block.note_block.pling' : 'minecraft:block.note_block.bell', 1, a <= 30 ? 1.4 : 0.8)
}
// llamado por el reloj del día 2 al llegar la hora (o al instante con /senal iniciar)
function senalArrancar(server) {
  var s = d2(server)
  if (s.fase != 'programado' && s.fase != 'off' && s.fase != 'terminado') return
  if (!s.base) {
    msg(server, '@a[tag=copixts_staff]', '/senal: no hay base colocada; no puedo empezar. Ponla con /evento dia2 base y luego /senal iniciar.', 'red')
    s.fase = 'off'; s.tSenalProg = 0; d2guardar(server, s); return
  }
  cmd(server, 'bossbar remove copixts:senal_cuenta')
  cmd(server, 'tellraw @a ' + JSON.stringify([{ text: '\uD83D\uDCFB ', color: 'dark_green' }, { text: senalCfg('mensaje_inicio'), color: 'green', bold: true }]))
  senalSonido(server, 'minecraft:block.beacon.activate', 1, 0.7)
  d2senal(server)
}

// ---------------- final, resumen ----------------
function senalCajas(server, s) {
  if (!s.asegurado) return null
  var sitios = d2sitiosCajas()
  var total = (s.juegos || 1) * 3, cerradas = 0
  if (cmd(server, 'execute in minecraft:overworld if loaded ' + s.x + ' ' + s.y + ' ' + s.z) <= 0) return { total: total, abiertas: null }
  for (var i = 0; i < total; i++) {
    var p = 'block ' + (s.x + sitios[i][0]) + ' ' + s.y + ' ' + (s.z + sitios[i][1])
    // 31/12/2026: Lootr cambia estas cajas por las suyas (cada jugador tiene su contenido) y nunca quita LootTable: abierta = alguien en LootrOpeners
    if (cmd(server, 'execute in minecraft:overworld if data ' + p + ' LootTable') > 0 && cmd(server, 'execute in minecraft:overworld if data ' + p + ' LootrOpeners[0]') <= 0) cerradas++
  }
  return { total: total, abiertas: total - cerradas }
}
function senalLineas(server, s, publico) {
  var st = s.st || {}, l = []
  var dur = st.inicio ? Math.round(((st.fin || Date.now()) - st.inicio) / 60000) : 0
  var part = st.part || [], vivos = part.filter(n => !eliminado(server, n))
  var top = Object.keys(st.top || {}).sort((a, b) => st.top[b] - st.top[a]).slice(0, 3).map(n => n + ' (' + st.top[n] + ')')
  var jefes = D2_JEFES.map(j => j.nombre + ': ' + ((s.muertos || []).indexOf(j.k) >= 0 ? 'caído' + ((st.jefes || {})[j.k] ? ' (' + st.jefes[j.k] + ')' : '') : s.asegurado ? 'retirado' : (s.jefes || []).indexOf(j.k) >= 0 ? 'vivo' : 'sin despertar'))
  var c = senalCajas(server, s)
  l.push('Duración: ' + dur + ' min | Estado: ' + (st.estado || senalFase(s)))
  l.push('Participantes: ' + part.length + (part.length ? ' (' + part.join(', ') + ')' : '') + ' | Sobreviven: ' + vivos.length)
  l.push('Infectados abatidos: ' + (st.bajas || 0) + (top.length ? ' | Mejores: ' + top.join(', ') : ''))
  l.push('Jefes: ' + jefes.join(' · '))
  l.push('Suministros: ' + (s.asegurado ? (c && c.abiertas != null ? c.abiertas + '/' + c.total + ' cajas abiertas' : (c ? c.total : '?') + ' cajas (helipuerto sin cargar)') + ' - para ' + ((s.ganadores || []).join(', ') || 'nadie') : 'no asegurados'))
  return l
}
// cierre ordenado: 'completado' (al acabar la luna final) o 'finalizado' (/senal finalizar)
function senalCerrar(server, como) {
  var s = d2(server)
  if (s.fase == 'terminado') return
  if (s.st && s.st.fin) { s.fase = 'terminado'; d2guardar(server, s); return }   // (luna suelta después de un evento ya cerrado)
  s.st = s.st || {}
  ;(s.ganadores || []).forEach(n => { if ((s.st.part || []).indexOf(n) < 0) s.st.part = (s.st.part || []).concat([n]) })
  s.st.fin = Date.now(); s.st.estado = como == 'completado' ? 'COMPLETADO' + (s.asegurado ? '' : ' (sin suministros)') : 'FINALIZADO POR EL STAFF'
  s.fase = 'terminado'; s.tSenalProg = 0; s.limpiar = true
  if (!s.lunaEmpezada) { s.tLuna = 0 }
  d2guardar(server, s)
  SENAL_LIMPIAR = true
  var n = senalVivosBase(server)
  d2quitarTodo(server)
  cmd(server, 'bossbar remove copixts:senal'); cmd(server, 'bossbar remove copixts:senal_cuenta'); SENAL_BARRA_TXT = ''
  var l = senalLineas(server, s, true)
  cmd(server, 'tellraw @a ' + JSON.stringify({ text: '\uD83D\uDCFB ===== RESUMEN: LA SEÑAL DE RADIO =====', color: 'dark_green', bold: true }))
  l.forEach(x => cmd(server, 'tellraw @a ' + JSON.stringify({ text: ' ' + x, color: 'gray' })))
  console.info('[Copixts] /senal: evento ' + s.st.estado + ' (' + n + ' entidades de la base retiradas). ' + l.join(' | '))
}

// ---------------- barra superior ----------------
function senalBarra(server, s) {
  var f = senalFase(s), txt = '', valor = 0, max = 1, color = 'green'
  if (f == 'PREPARACIÓN') return
  if (!senalCfg('barra_evento') || f == 'SIN EVENTO' || f == 'FINALIZADO') {
    if (SENAL_BARRA_TXT) { cmd(server, 'bossbar remove copixts:senal'); SENAL_BARRA_TXT = '' }
    return
  }
  if (f == 'LUNA DE SANGRE') { txt = '\u2620 LUNA DE SANGRE · termina en ' + senalMMSS((s.tLunaFin || Date.now()) - Date.now()); color = 'red'; max = (s.lunaMin || 25) * 60; valor = Math.max(0, Math.round(((s.tLunaFin || 0) - Date.now()) / 1000)) }
  else if (f == 'SUMINISTROS') { txt = '\uD83D\uDCE6 SUMINISTROS ASEGURADOS · helipuerto X ' + s.x + ' Z ' + s.z; color = 'yellow'; valor = 1 }
  else if (f == 'COMBATE') { var caidos = (s.muertos || []).length; txt = '\u2694 COMBATE · Jefes caídos ' + caidos + '/' + D2_JEFES.length + ' · X ' + s.x + ' Z ' + s.z; color = 'red'; max = D2_JEFES.length; valor = caidos }
  else { txt = '\uD83D\uDCFB LA SEÑAL DE RADIO · ' + f + (f == 'LOCALIZACIÓN' ? ' · X ' + s.x + ' Z ' + s.z : ''); valor = 1 }
  if (!SENAL_BARRA_TXT) cmd(server, 'bossbar add copixts:senal ' + JSON.stringify({ text: txt }))
  if (txt != SENAL_BARRA_TXT) { cmd(server, 'bossbar set copixts:senal name ' + JSON.stringify({ text: txt, color: color == 'yellow' ? 'gold' : color == 'red' ? 'red' : 'green', bold: true })); cmd(server, 'bossbar set copixts:senal color ' + color) }
  cmd(server, 'bossbar set copixts:senal max ' + Math.max(1, max)); cmd(server, 'bossbar set copixts:senal value ' + Math.max(0, Math.min(max, valor)))
  if (Number(server.getTickCount()) % 200 < 20 || !SENAL_BARRA_TXT) cmd(server, 'bossbar set copixts:senal players @a')
  SENAL_BARRA_TXT = txt
}
function senalBarraCuenta(server, s, rest) {
  if (!senalCfg('barra_cuenta')) return
  var total = Math.max(1, Math.round((s.tProgTotal || rest) / 1000))
  cmd(server, 'bossbar add copixts:senal_cuenta ' + JSON.stringify({ text: 'Operación especial' }))
  cmd(server, 'bossbar set copixts:senal_cuenta name ' + JSON.stringify({ text: '\uD83D\uDCFB Operación especial en ' + senalMMSS(rest), color: rest <= 60000 ? 'red' : 'green', bold: true }))
  cmd(server, 'bossbar set copixts:senal_cuenta color ' + (rest <= 60000 ? 'red' : 'green'))
  cmd(server, 'bossbar set copixts:senal_cuenta max ' + total)
  cmd(server, 'bossbar set copixts:senal_cuenta value ' + Math.max(0, Math.min(total, Math.round(rest / 1000))))
  cmd(server, 'bossbar set copixts:senal_cuenta players @a')
}

// ---------------- participantes (cada 10 s) ----------------
function senalParticipantes(server, s) {
  if (!senalEnCurso(s) || !s.st) return
  var r = d2tipo(s).llegada, nuevos = false
  d2vivos(server).forEach(n => {
    if ((s.st.part || []).indexOf(n) >= 0) return
    if (cmd(server, 'execute in minecraft:overworld positioned ' + s.x + ' ' + s.y + ' ' + s.z + ' if entity @a[name=' + n + ',distance=..' + r + ']') > 0) { s.st.part = (s.st.part || []).concat([n]); nuevos = true }
  })
  if (nuevos) d2guardar(server, s)
}

// ---------------- eventos ----------------
ServerEvents.loaded(event => {
  var server = event.server
  senalLeerCfg()
  var s = d2(server), ahora = Date.now(), cambio = false
  SENAL_LIMPIAR = !!s.limpiar; D2_RUN = s.run ? d2run(s) : ''
  // el servidor estuvo apagado cuando tocaba la señal: se da un margen de 2 minutos con aviso (no arranca de golpe)
  if (s.fase == 'programado' && s.tSenalProg && ahora > s.tSenalProg + 30000) {
    var corrimiento = ahora + 120000 - s.tSenalProg
    s.tSenalProg += corrimiento; if (s.tLuna && !s.lunaEmpezada) s.tLuna += corrimiento
    s.tProgTotal = 120000; s.avisados = senalCfg('avisos_segundos').filter(a => a > 120)
    cambio = true; console.info('[Copixts] /senal: la señal tocaba con el servidor apagado; empieza 2 minutos después de arrancar')
    server.scheduleInTicks(600, () => msg(server, '@a', 'La transmisión de emergencia se retrasó: comienza en menos de 2 minutos.', 'green'))
  }
  // la luna final tocaba con el servidor apagado: 3 minutos de margen (con su alerta)
  if (s.tLuna && !s.lunaEmpezada && ahora > s.tLuna - 60000) { s.tLuna = ahora + 180000; s.lunaAvisada = false; cambio = true }
  if (cambio) d2guardar(server, s)
  console.info('[Copixts] /senal listo. Fase del día 2: ' + senalFase(s))
})

ServerEvents.tick(event => {
  var server = event.server, tk = Number(server.getTickCount())
  if (tk % 20 != 10) return                       // cada segundo, desfasado del reloj del día 2 (que va cada 2 s)
  try {
    var s = d2(server)
    SENAL_LIMPIAR = !!s.limpiar; D2_RUN = s.run ? d2run(s) : ''
    if (s.fase == 'programado' && s.tSenalProg) {
      var rest = s.tSenalProg - Date.now()
      if (rest > 0) { senalAvisar(server, s, rest); senalBarraCuenta(server, d2(server), rest) }
      return
    }
    if (tk % 40 == 10) senalBarra(server, s)
    if (tk % 200 == 10) senalParticipantes(server, s)
  } catch (e) { console.error('[Copixts] /senal reloj: ' + e) }
})

// estadísticas: infectados de la base abatidos por jugadores y quién mató a cada jefe
EntityEvents.death(event => {
  try {
    var e = event.entity, tags = e.getTags()
    if (!tags.contains('copixts_base')) return
    var p = null
    try { p = event.source.getPlayer() } catch (x) { p = null }
    if (!p) return
    var n = String(p.getGameProfile().getName()), server = event.server, s = d2(server)
    if (!s.st || !senalEnCurso(s) && !s.lunaFinal) return
    s.st.bajas = (s.st.bajas || 0) + 1
    s.st.top = s.st.top || {}; s.st.top[n] = (s.st.top[n] || 0) + 1
    for (var i = 0; i < D2_JEFES.length; i++) if (tags.contains('copixts_jefe_' + D2_JEFES[i].k)) { s.st.jefes = s.st.jefes || {}; s.st.jefes[D2_JEFES[i].k] = n }
    d2guardar(server, s)
  } catch (err) { }
})

// tras finalizar: los zombis de la base que estaban en zonas sin cargar se borran al cargarse (no se acumulan)
EntityEvents.spawned(event => {
  var fuera = false
  try {
    var tg = event.entity.getTags()
    if (!tg.contains('copixts_base')) return
    fuera = SENAL_LIMPIAR || (D2_RUN && !tg.contains(D2_RUN))        // de una partida ya terminada
  } catch (e) { }
  if (fuera) event.cancel()                                                    // fuera del try: ver copixts_limite.js
})

// ---------------- comandos ----------------
ServerEvents.commandRegistry(event => {
  var Commands = event.commands, Arguments = event.arguments
  var OP = src => src.hasPermission(2)
  var ok = estOk
  var esOpCtx = ctx => { try { return ctx.source.hasPermission(2) } catch (e) { return false } }

  var estadoCmd = ctx => ok(ctx, server => {
    var s = d2(server), f = senalFase(s), l = []
    l.push('\uD83D\uDCFB LA SEÑAL DE RADIO - fase: ' + f)
    if (f == 'PREPARACIÓN') l.push('Comienza en ' + senalMMSS(s.tSenalProg - Date.now()))
    if (f == 'LOCALIZACIÓN' || f == 'COMBATE' || f == 'SUMINISTROS') l.push('Coordenadas: X ' + s.x + '  Z ' + s.z)
    if (f == 'COMBATE') l.push('Jefes caídos: ' + (s.muertos || []).length + '/' + D2_JEFES.length + ' (despiertos ahora: ' + senalJefesVivos(s) + ')')
    if (s.tLuna && !s.lunaEmpezada) l.push('Luna de sangre final: en ' + senalMMSS(s.tLuna - Date.now()))
    if (s.lunaFinal) l.push('Luna de sangre: termina en ' + senalMMSS((s.tLunaFin || 0) - Date.now()))
    if (esOpCtx(ctx)) {
      l.push('[staff] Participantes: ' + ((s.st || {}).part || []).length + ' | Zombis de la base cargados: ' + senalVivosBase(server) + ' | Jefes vivos: ' + senalJefesVivos(s) +
        ' | Infectados abatidos: ' + ((s.st || {}).bajas || 0))
      d2resumen(server).forEach(x => l.push('[staff] ' + x))
    }
    l.forEach(x => responder(ctx, x))
  })

  var iniciar = (ctx, minutos) => ok(ctx, server => {
    if (estCalma(ctx, server)) return
    var s = d2(server)
    if (!s.base) { responder(ctx, 'No hay base colocada. Párate donde quieras el helipuerto y usa /evento dia2 base; cuando diga "Base lista", /senal iniciar.'); return }
    if (s.fase == 'programado' && s.tSenalProg) { responder(ctx, 'Ya está programada: empieza en ' + senalMMSS(s.tSenalProg - Date.now()) + '. Para cambiarla: /senal cancelar y vuelve a iniciar.'); return }
    if (senalEnCurso(s) || s.lunaFinal) { responder(ctx, 'El evento ya está en curso (fase ' + senalFase(s) + '). Usa /senal finalizar o /senal reiniciar antes de empezar otro.'); return }
    if (estado(server) != 'iniciado') responder(ctx, 'OJO: el evento principal está en "' + estado(server) + '" (sala de espera). Los que no son staff seguirán en la sala hasta /evento iniciar.')
    var tb = d2tipo(s)
    if (tb.piezas && (s.colocando || 0) < tb.n * tb.n) { responder(ctx, 'La base aún se está colocando (' + (s.colocando || 0) + '/' + tb.n * tb.n + ' piezas). Espera a "Base lista". Si se quedó a medias (se apagó el servidor): /evento dia2 borrar y ponla otra vez.'); return }
    d2quitarTodo(server)                                        // restos de una partida anterior (sin botín)
    if (s.drop || s.juegos) d2vaciarHelipuerto(server, s)       // jaula y cajas que quedaran de la vez anterior
    if (minutos <= 0) {
      var n = d2baseDe(s); n.fase = 'off'
      var luna = senalCfg('luna_tras_minutos')
      if (luna > 0) { n.tLuna = Date.now() + luna * 60000; n.lunaMin = senalCfg('luna_duracion_minutos') }
      d2guardar(server, n); SENAL_LIMPIAR = false
      senalArrancar(server)
      responder(ctx, 'Señal enviada YA.' + (luna > 0 ? ' Luna de sangre final en ' + luna + ' min (dura ' + senalCfg('luna_duracion_minutos') + ').' : ''))
    } else {
      senalPreparar(server, minutos)
      responder(ctx, 'Señal programada en ' + minutos + ' min. Avisos automáticos a todos. /senal cancelar para anularla.')
    }
  })

  event.register(Commands.literal('senal')
    .executes(ctx => estadoCmd(ctx))
    .then(Commands.literal('estado').executes(ctx => estadoCmd(ctx)))
    .then(Commands.literal('ayuda').executes(ctx => ok(ctx, server => senalAyuda(ctx))))
    .then(Commands.literal('iniciar').requires(OP)
      .executes(ctx => iniciar(ctx, 0))
      .then(Commands.argument('minutos', Arguments.INTEGER.create(event)).executes(ctx => iniciar(ctx, Math.max(0, Math.min(1440, Arguments.INTEGER.getResult(ctx, 'minutos')))))))
    .then(Commands.literal('cancelar').requires(OP).executes(ctx => ok(ctx, server => {
      var s = d2(server)
      if (s.fase != 'programado' || !s.tSenalProg) { responder(ctx, 'No hay ninguna cuenta regresiva. (Para terminar un evento en curso: /senal finalizar)'); return }
      s.fase = 'off'; s.tSenalProg = 0; s.avisados = null; s.tLuna = 0; d2guardar(server, s)
      cmd(server, 'bossbar remove copixts:senal_cuenta')
      cmd(server, 'tellraw @a ' + JSON.stringify([{ text: '\uD83D\uDCFB ', color: 'dark_green' }, { text: 'La transmisión se ha perdido. La operación especial queda suspendida por ahora.', color: 'gray' }]))
      responder(ctx, 'Cuenta regresiva cancelada (la luna final programada también).')
    })))
    .then(Commands.literal('finalizar').requires(OP).executes(ctx => ok(ctx, server => {
      var s = d2(server)
      if (s.fase == 'programado' && s.tSenalProg) { responder(ctx, 'Solo estaba programada: usa /senal cancelar.'); return }
      if (s.fase == 'terminado' && !s.lunaFinal) { responder(ctx, 'Ya estaba finalizado. /senal estadisticas para ver el resumen.'); return }
      if (!senalEnCurso(s) && !s.lunaFinal) { responder(ctx, 'No hay ningún evento en curso (fase ' + senalFase(s) + ').'); return }
      if (senalAMedias(server) && !estSeguro(ctx, 'finalizar', 'EL DÍA 2 ESTÁ EN MARCHA (fase ' + senalFase(s) + ') y todavía no han conseguido los suministros. Esto lo da por acabado.')) return
      if (s.lunaFinal) { tiempoCorre(server, true); finLuna(server, true); s = d2(server); s.lunaFinal = false; s.lunaHecha = true; d2guardar(server, s) }
      tiempoCorre(server, true)
      d2radio(server, '@a', 'Aquí el mando. La operación ha terminado. Repliéguense y busquen refugio. Fin de la transmisión.')
      senalTitulo(server, 'FIN DE LA OPERACIÓN', 'La señal de radio se ha apagado', 'gold')
      senalCerrar(server, 'finalizado')
      responder(ctx, 'Evento finalizado y limpiado (zombis y barras de la base retirados; la base sigue puesta).')
    })))
    .then(Commands.literal('reiniciar').requires(OP).executes(ctx => ok(ctx, server => {
      if (estCalma(ctx, server)) return
      if (senalAMedias(server) && !estSeguro(ctx, 'dia2', 'EL DÍA 2 ESTÁ EN MARCHA (fase ' + senalFase(d2(server)) + '). Esto borra lo que llevan: jefes, zonas y cajas.')) return
      senalReiniciar(server)
      responder(ctx, 'Día 2 reiniciado: sin zombis, jefes, jaula ni cajas; la base y su respaldo del terreno se conservan. Para empezar: /senal iniciar [minutos]')
    })))
    .then(Commands.literal('saltar').requires(OP)
      .then(Commands.literal('transmision').executes(ctx => ok(ctx, server => {
        var s = d2(server)
        if (senalEnCurso(s)) { responder(ctx, 'La transmisión ya salió (fase ' + senalFase(s) + ').'); return }
        if (s.fase == 'programado' && s.tSenalProg) { senalArrancar(server); responder(ctx, 'Cuenta regresiva saltada: señal enviada.'); return }
        responder(ctx, 'No hay evento programado: usa /senal iniciar.')
      })))
      .then(Commands.literal('combate').executes(ctx => ok(ctx, server => {
        var s = d2(server)
        if (!senalEnCurso(s) || s.asegurado) { responder(ctx, 'Solo después de la señal y antes de los suministros (fase ahora: ' + senalFase(s) + ').'); return }
        if (!s.llegada) d2llegada(server, s)
        if (!d2(server).drop) d2caeLanzamiento(server)
        var hechos = d2(server).jefes || [], i = 0
        D2_JEFES.forEach(j => { if (hechos.indexOf(j.k) < 0) { var kk = j.k; server.scheduleInTicks(1 + 60 * (i++), () => d2sacarJefeSeguro(server, kk)) } })
        responder(ctx, 'Fase de COMBATE: llegada marcada, lanzamiento y jefes que faltaban aparecen ahora (uno cada 3 s).')
      })))
      .then(Commands.literal('suministros').executes(ctx => ok(ctx, server => {
        var s = d2(server)
        if (!senalEnCurso(s)) { responder(ctx, 'Primero tiene que salir la señal (fase ahora: ' + senalFase(s) + ').'); return }
        if (s.asegurado) { responder(ctx, 'Los suministros ya están asegurados. Si faltan cajas: /evento dia2 cajas'); return }
        if (estCalma(ctx, server)) return
        cmd(server, d2ow('kill @e[tag=copixts_jefe]'))
        d2asegurar(server)
        responder(ctx, 'Suministros asegurados a la fuerza (jefes retirados, cajas en el helipuerto).')
      })))
      .then(Commands.literal('luna').executes(ctx => ok(ctx, server => senalLunaYa(ctx, server, 0))))
      .then(Commands.literal('final').executes(ctx => ok(ctx, server => {
        var s = d2(server)
        if (!senalEnCurso(s) && !s.lunaFinal) { responder(ctx, 'No hay ningún evento en curso (fase ' + senalFase(s) + ').'); return }
        if (s.lunaFinal) { tiempoCorre(server, true); finLuna(server, true); s = d2(server); s.lunaFinal = false; s.lunaHecha = true; d2guardar(server, s) }
        senalCerrar(server, 'finalizado'); responder(ctx, 'Evento finalizado.')
      }))))
    .then(Commands.literal('luna').requires(OP)
      .executes(ctx => ok(ctx, server => senalLunaYa(ctx, server, 0)))
      .then(Commands.argument('minutos', Arguments.INTEGER.create(event)).executes(ctx => ok(ctx, server => senalLunaYa(ctx, server, Math.max(1, Math.min(120, Arguments.INTEGER.getResult(ctx, 'minutos'))))))))
    .then(Commands.literal('recuperar').requires(OP).executes(ctx => ok(ctx, server => senalRecuperar(ctx, server))))
    .then(Commands.literal('estadisticas').requires(OP).executes(ctx => ok(ctx, server => {
      var s = d2(server)
      if (!s.st) { responder(ctx, 'Todavía no hay estadísticas (se empiezan a contar con la señal).'); return }
      senalLineas(server, s, false).forEach(x => responder(ctx, x))
    })))
    .then(Commands.literal('recargar').requires(OP).executes(ctx => ok(ctx, server => {
      var c = senalLeerCfg()
      responder(ctx, 'Configuración recargada de ' + SENAL_CFG_RUTA + ': avisos ' + c.avisos_segundos.join(',') + ' s · luna ' + c.luna_tras_minutos + ' min tras la señal, dura ' + c.luna_duracion_minutos +
        ' · tope zombis base ' + c.tope_zombis_base + ' · vida jefes x' + c.jefes_vida_x)
    })))
  )
})

// el día 2 como nuevo (lo usan /senal reiniciar y /evento dia2 reiniciar). La base y su respaldo se conservan
function senalReiniciar(server) {
  var s = d2(server)
  if (s.lunaFinal || lunaActiva(server)) finLuna(server, true)
  tiempoCorre(server, true)
  d2quitarTodo(server); d2barrasFuera(server)
  cmd(server, 'tag @a remove copixts_dia2')
  d2guardar(server, d2baseDe(s)); SENAL_LIMPIAR = false
  d2vaciarHelipuerto(server, s)                                  // jaula y cajas del helipuerto fuera (no se duplican)
}
function senalLunaYa(ctx, server, minutos) {
  if (estCalma(ctx, server)) return
  var s = d2(server)
  if (s.lunaFinal) { responder(ctx, 'La luna de sangre final ya está en marcha (termina en ' + senalMMSS((s.tLunaFin || 0) - Date.now()) + ').'); return }
  if (lunaActiva(server)) { responder(ctx, 'Ya hay una luna de sangre normal activa. Termínala con /evento luna fin y vuelve a intentarlo.'); return }
  s.tLuna = Date.now() + D2_LUNA_AVISO_SEG * 1000; s.lunaAvisada = false; s.lunaEmpezada = false
  s.lunaMin = minutos || s.lunaMin || D2_LUNA_MIN
  if (s.fase == 'terminado') s.fase = 'off'
  d2guardar(server, s)
  responder(ctx, 'Alerta mundial ya; la luna de sangre final empieza en 1 minuto y dura ' + s.lunaMin + ' min.')
}
// arregla lo que se pueda sin reiniciar el servidor y dice qué hizo
function senalRecuperar(ctx, server) {
  var s = d2(server), hecho = []
  if (s.fase == 'programado' && s.tSenalProg && Date.now() > s.tSenalProg + 5000) { senalArrancar(server); hecho.push('la señal estaba atrasada: enviada') }
  s = d2(server)
  if (senalEnCurso(s) && !s.asegurado && (s.muertos || []).length >= D2_JEFES.length) { d2asegurar(server); hecho.push('los 3 jefes habían caído: suministros asegurados') }
  s = d2(server)
  if (s.asegurado && s.juegos && cmd(server, 'execute in minecraft:overworld if loaded ' + s.x + ' ' + s.y + ' ' + s.z) > 0 &&
      cmd(server, 'execute in minecraft:overworld if block ' + s.x + ' ' + s.y + ' ' + s.z + ' minecraft:chest') <= 0 && cmd(server, 'execute in minecraft:overworld if block ' + s.x + ' ' + s.y + ' ' + s.z + ' minecraft:barrel') <= 0) {
    cmd(server, 'forceload add ' + (s.x - 9) + ' ' + (s.z - 9) + ' ' + (s.x + 9) + ' ' + (s.z + 9)); server.scheduleInTicks(40, () => d2ponerCajas(server, 1)); hecho.push('faltaban las cajas: puestas otra vez')
  }
  s = d2(server)
  if (senalEnCurso(s) && !s.asegurado) {
    var falta = (s.jefes || []).filter(k => (s.muertos || []).indexOf(k) < 0 && cmd(server, d2ow('execute if entity @e[tag=copixts_jefe_' + k + ']')) <= 0)
    if (falta.length) hecho.push('jefes sin ver ahora: ' + falta.join(', ') + ' (si su zona está cargada y no aparecen en 6 s se dan por caídos; o usa /senal saltar suministros)')
  }
  if (s.lunaFinal && !lunaActiva(server)) { d2acabarLuna(server); hecho.push('la luna final estaba marcada pero no activa: cerrada') }
  if (!s.lunaFinal && lunaActiva(server) && senalEnCurso(s) === false && s.fase == 'terminado') hecho.push('hay una luna normal activa (no del día 2): /evento luna fin si sobra')
  SENAL_BARRA_TXT = ''
  responder(ctx, hecho.length ? 'Recuperación: ' + hecho.join(' · ') : 'Todo en orden: no encontré nada atascado (fase ' + senalFase(d2(server)) + ').')
}
function senalAyuda(ctx) {
  [
    '--- /senal: EL DÍA 2 «LA SEÑAL DE RADIO» ---',
    '/senal  o  /senal estado  - fase, cuenta regresiva, coordenadas (cualquiera)',
    '/senal iniciar  - señal YA   |   /senal iniciar 15  - en 15 minutos con avisos automáticos',
    '/senal cancelar  - anula la cuenta regresiva   |   /senal finalizar  - termina y limpia, con resumen',
    '/senal reiniciar  - todo como nuevo (conserva la base)   |   /senal estadisticas  - resumen',
    '/senal saltar transmision|combate|suministros|luna|final  - forzar fase',
    '/senal luna [min]  - luna final en 1 minuto   |   /senal recuperar  - arregla una fase atascada',
    '/senal recargar  - relee kubejs/config/copixts-senal.json (tiempos, avisos, límites)',
    'Antes: coloca la base con /evento dia2 base (donde estés). Quitarla: /evento dia2 borrar'
  ].forEach(l => responder(ctx, l))
}
