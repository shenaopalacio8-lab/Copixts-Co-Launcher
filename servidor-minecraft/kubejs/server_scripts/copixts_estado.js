// =====================================================================================
//  Copixts Co. - ESTADO DE CADA COMANDO   (30/12/2026)
//  Cada comando del evento se comprueba SOLO unos segundos después de usarlo y contesta:
//     [BIEN]  verde: se hizo de verdad        [MAL]  rojo: no quedó como debía, y qué hacer
//     [ERROR] rojo: el comando falló          [EN MARCHA]  celeste: todavía está trabajando
//  Y a mano, sin hacer nada (solo mira):
//    /evento <comando> estado      p. ej. /evento pvp estado, /evento avion estado, /evento dia2 cajas estado, /senal luna estado
//    /evento estado <comando>      lo mismo escrito al revés (para "anuncio" es la única forma: lo demás sería el texto)
//    /evento estado todo           repasa todos y enseña los que estén MAL o con ERROR
//  Mira el servidor de verdad (jugadores, entidades, reglas, bloques), no lo que quedó apuntado.
// =====================================================================================
var EST_ULT = {}                                       // comando -> {ms, quien, error}: el último fallo de cada uno desde que se encendió
var EST_COLOR = { bien: 'green', mal: 'red', error: 'red', marcha: 'aqua', info: 'gray' }
var EST_ETIQ = { bien: '\u2714 BIEN', mal: '\u2716 MAL', error: '\u2716 ERROR', marcha: '\u231B EN MARCHA', info: '\u2022 INFO' }

function estPinta(server, a, comando, r) {              // a = jugador o selector (null = solo consola)
  if (a) cmd(server, 'tellraw ' + a + ' ' + JSON.stringify([{ text: '[' + EST_ETIQ[r[0]] + '] ', color: EST_COLOR[r[0]], bold: true }, { text: comando + ': ', color: 'white', bold: false }, { text: String(r[1]), color: EST_COLOR[r[0]], bold: false }]))
  console.info('[Copixts] [' + EST_ETIQ[r[0]].slice(2) + '] ' + comando + ': ' + r[1])
}
function estRuta(ctx) {                                // "/evento pvp on" -> ['evento','pvp','on']
  var t = ''; try { t = String(ctx.getInput()) } catch (e) { return [] }
  var m = /(?:^|\/| run )\s*(evento|senal|tabla|ayuda)(?:\s+([\s\S]*))?$/.exec(t)
  return m ? [m[1]].concat(m[2] ? m[2].trim().split(/\s+/) : []) : []
}
// 31/12/2026 - COMANDOS PELIGROSOS: los que no tienen vuelta atrás piden repetirse. true = ya lo repitió, adelante
//   if (!estSeguro(ctx, 'fin', 'ESTO ACABA EL EVENTO PARA TODOS.')) return
var EST_CALLA = false, EST_SEGURO = {}
function estSeguro(ctx, clave, aviso) {
  var k = (quien(ctx) || 'consola') + '|' + clave + '|' + estRuta(ctx).join(' '), a = EST_SEGURO[k]      // vale solo para ese comando exacto
  if (a && Date.now() - a < 30000) { delete EST_SEGURO[k]; return true }
  EST_SEGURO[k] = Date.now(); EST_CALLA = true
  responder(ctx, '\u26A0 ' + aviso + ' Si estás seguro, escribe EL MISMO comando otra vez en menos de 30 segundos. Si no, no hagas nada.')
  return false
}
// true = hay un rato sin zombis en marcha y este comando los metería: no se hace (lo explica calmaAvisa, del script que lo pidió)
function estCalma(ctx, server) {
  if (!enCalma(server)) return false
  EST_CALLA = true
  if (typeof calmaAvisa == 'function') calmaAvisa(ctx, server); else responder(ctx, 'Ahora no se puede: es un rato sin zombis.')
  return true
}
// envoltorio de TODOS los comandos: si falla lo dice en rojo, y si no, al rato comprueba cómo quedó
function estOk(ctx, f) {
  var s = ctx.source.server, r = estRuta(ctx), n = quien(ctx)
  var clave = r[0] == 'tabla' || r[0] == 'ayuda' ? '' : r[0] == 'senal' ? 'senal ' + (r[1] || '') : /^dia\d$/.test(r[1]) && r[2] ? r[1] + ' ' + r[2] : r[1] == 'dia2' ? 'dia2 ' : r[1] || ''
  var a = r[0] == 'senal' || !/^dia\d$/.test(r[1]) ? r.slice(2) : r.slice(3), nombre = '/' + r.slice(0, 5).join(' ')
  EST_CALLA = false
  try { f(s) } catch (e) {
    EST_ULT[clave] = { ms: Date.now(), quien: n || 'consola', error: String(e) }
    estPinta(s, n, nombre, ['error', String(e)]); console.error('[Copixts] ' + nombre + ' falló: ' + e)
    return 1
  }
  delete EST_ULT[clave]
  if (EST_CALLA) { EST_CALLA = false; return 1 }       // no llegó a hacerse (falta confirmar o ahora no se puede): ya lo ha explicado él
  var v = EST[clave]
  if (!v || !v.t || r[r.length - 1] == 'estado' || (v.si && !v.si(a))) return 1
  s.scheduleInTicks(v.t, () => estPinta(s, n, nombre, estMira(s, clave, a, n, true)))
  return 1
}
function estMira(server, clave, a, n, auto) {           // auto = se acaba de usar el comando (a = lo que se escribió detrás)
  var u = EST_ULT[clave], r
  try { r = EST[clave].f(server, a, n, auto) } catch (e) { return ['error', 'no pude comprobarlo: ' + e] }
  if (u && !auto) return ['error', 'la última vez (hace ' + Math.max(1, Math.round((Date.now() - u.ms) / 60000)) + ' min, ' + u.quien + ') falló: ' + u.error + ' | Ahora: ' + r[1]]
  return r
}

// ---------- ayudas ----------
function estB(ok, si, no) { return ok ? ['bien', si] : ['mal', no] }
function estCon(s, n) { return !!n && cmd(s, 'execute if entity @a[name=' + n + ']') > 0 }
function estNormales(s) { return jugadores(s).filter(n => !esStaff(s, n) && !eliminado(s, n)) }       // a los que mueve el evento
function estPlural(k, uno, varios) { return k + ' ' + (k == 1 ? uno : varios) }
function estLejos(s, a, b) {                           // distancia entre dos jugadores (-1 = otra dimensión o no está)
  var l = s.getPlayerList(), p = l.getPlayerByName(a), q = l.getPlayerByName(b)
  if (!p || !q || String(p.level.dimension) != String(q.level.dimension)) return -1
  return Math.round(Math.sqrt(Math.pow(p.getX() - q.getX(), 2) + Math.pow(p.getY() - q.getY(), 2) + Math.pow(p.getZ() - q.getZ(), 2)))
}
function estZombisDe(s, n, radio) { return cuentaCerca(s, n, '@e[type=#copixts:zombis,distance=..' + radio + ']') }
function estZombisViejos(s) {                          // 31/12/2026: zombis que ya estaban antes de usar limpiar_zombis (-1 = no se pudo saber)
  try {
    var it = s.overworld().getAllEntities().iterator(), k = 0
    while (it.hasNext()) { var e = it.next(); if (e.isLiving() && limEsZombi(String(e.getEncodeId())) && !e.getTags().contains('copixts_jefe') && !(Number(e.age) < 41)) k++ }
    return k
  } catch (x) { console.warn('[Copixts] Estado (zombis): ' + x); return -1 }
}
function estMin(ms) { return Math.max(0, Math.round(ms / 60000)) }

function estEvento(s, a, n, auto) {
  var e = estado(s)
  if (introEnMarcha(s) && e == 'espera') return ['marcha', 'se está viendo el video de intro: quedan ' + Math.round(introMs(s) / 1000) + ' s' + (leer(s, 'copixts_intro_auto', '') == 'si' ? ' y empieza la cuenta sola.' : '. Este era SOLO el video: al terminar, /evento iniciar.')]
  if (e == 'cuenta') return ['bien', 'cuenta regresiva en marcha para ' + estPlural(jugadores(s).length, 'jugador.', 'jugadores.')]
  if (e == 'fin') return auto ? ['mal', 'el evento está TERMINADO.' + (num(s, 'copixts_inicio_ms', 0) > 0 ? ' Si fue sin querer: /evento continuar (sigue donde iba, con sus vidas).' : '') + ' De cero: /evento reiniciar_todo confirmar'] : ['info', 'el evento está terminado.']
  if (e == 'iniciado') {
    var l = estNormales(s), sala = l.filter(x => enLobby(s, x))
    return estB(!sala.length, 'evento en marcha, día ' + diaActual(s) + ', ' + estPlural(l.length, 'jugador', 'jugadores') + ' en el mundo.', 'el evento está en marcha (día ' + diaActual(s) + ') pero siguen en la sala: ' + sala.join(', ') + '. Mándalos con /evento mandar_mundo <jugador>')
  }
  if (enPausa(s)) return auto ? ['mal', 'el evento sigue EN PAUSA en el día ' + diaActual(s) + ': /evento continuar'] : ['info', 'evento en pausa en el día ' + diaActual(s) + '. Seguir: /evento continuar']
  return auto ? ['mal', 'no empezó: sigue en espera. Mira el mensaje de arriba o /evento revisar'] : ['info', 'sin empezar, en espera.']
}
function estIntro(s, a, n, auto) {
  var k = jugadores(s).length
  if (introEnMarcha(s)) return k ? ['bien', 'video enviado a ' + estPlural(k, 'jugador', 'jugadores') + ': quedan ' + Math.round(introMs(s) / 1000) + ' s. A quien no lo vea le falta el archivo: que cierre y abra el launcher.'] : ['mal', 'se envió, pero no hay nadie conectado.']
  return auto && estado(s) == 'espera' ? ['mal', 'el video no está en marcha.'] : ['info', 'no hay ningún video en marcha. Video guardado: ' + leer(s, 'copixts_intro_url', URL_INTRO)]
}
function estLuna(s, a, n, auto) {
  var act = lunaActiva(s), au = leer(s, 'copixts_luna_auto', 'si') == 'si'
  var t = (act ? 'AHORA hay luna de sangre' : leer(s, 'copixts_luna_pedida', '') == 'si' ? 'sale esta noche' : 'no hay luna de sangre') + ' | automáticas: ' + (au ? 'sí, cada ' + num(s, 'copixts_luna_cada', LUNA_CADA) + ' noches' : 'no') + '.'
  if (!auto) return act && horaMC(s) < 12000 ? ['mal', t + ' Pero es de día: /evento luna fin'] : ['info', t]
  if (a[0] == 'ahora') return estB(act && horaMC(s) >= 12000, t, 'no salió: ' + t)
  if (a[0] == 'fin') return estB(!act, t, 'sigue activa. ' + t)
  if (a[0] == 'auto') return estB(au == (a[1] == 'on'), t, 'no cambió. ' + t)
  if (a[0] == 'cada') return estB(num(s, 'copixts_luna_cada', LUNA_CADA) == Math.max(1, Number(a[1])), t, 'no cambió. ' + t)
  return estB(act || leer(s, 'copixts_luna_pedida', '') == 'si', t, t)
}
function estPvp(s, a, n, auto) {
  var on = !!s.isPvpAllowed()
  if (auto) return estB(on == (a[0] == 'on'), 'PvP ' + (on ? 'ENCENDIDO: se pueden pegar.' : 'apagado: no se pueden hacer daño.'), 'el servidor dice que el PvP está ' + (on ? 'encendido' : 'apagado') + ': repite el comando.')
  return on ? ['info', 'PvP ENCENDIDO. Para el evento va apagado: /evento pvp off'] : ['bien', 'PvP apagado: no se pueden hacer daño.']
}
function estCongelado(s, a, n, auto) {
  var on = leer(s, 'copixts_congelado', 'no') == 'si', k = cmd(s, 'execute if entity @a[tag=copixts_congelado]')
  if (!on) return estB(k <= 0, 'nadie está congelado.', estPlural(k, 'jugador sigue congelado', 'jugadores siguen congelados') + ': /evento descongelar')
  var l = jugadores(s).filter(x => !esStaff(s, x) && cmd(s, 'execute if entity @a[name=' + x + ',tag=copixts_congelado]') <= 0)
  return estB(!l.length, k ? estPlural(k, 'jugador congelado.', 'jugadores congelados.') + ' Soltar: /evento descongelar' : 'congelado, pero no hay a quién (el staff y los que están en creativo no se congelan).', 'se mueven todavía: ' + l.join(', ') + '. Repite /evento congelar')
}
function estOleadas(s, a, n, auto) {
  if (enCalma(s) && !auto) return ['bien', 'ahora van sin oleadas a propósito (vuelven solas).']
  var on = leer(s, 'copixts_oleadas', 'si') == 'si', cada = num(s, 'copixts_oleada_min', MINUTOS_OLEADA), prox = num(s, 'copixts_oleada_ms', 0)
  var t = on ? 'oleadas activas cada ' + cada + ' min' + (estado(s) == 'iniciado' && prox ? ', la próxima en ' + estMin(prox - Date.now()) + ' min.' : ' (empiezan con el evento).') : 'oleadas en pausa.'
  if (!auto) return on ? ['bien', t] : ['mal', t + ' Volver a ponerlas: /evento oleadas reanudar']
  return estB(a[0] == 'pausar' ? !on : a[0] == 'cada' ? cada == Math.max(5, Number(a[1])) : on, t, 'no cambió: ' + t)
}
function estHorda(s, a, n, auto) {                     // oleada y oleada_a: ¿hay zombis cerca de los que tocaba?
  var l = a[0] ? [a[0]] : jugadores(s).filter(x => elegible(s, x))
  if (a[0] && !estCon(s, a[0])) return ['mal', a[0] + ' no está conectado.']
  if (!l.length) return [auto ? 'mal' : 'info', 'no hay a quién mandarle hordas (tienen que estar en el mundo, en supervivencia y sin ser staff).']
  var t = l.map(x => x + ' ' + estZombisDe(s, x, 64)), k = l.filter(x => estZombisDe(s, x, 64) > 0).length
  return !auto ? ['info', 'zombis a menos de 64 bloques: ' + t.join(', ')] : estB(k > 0, 'han llegado zombis: ' + t.join(', '), 'no apareció ningún zombi cerca de ' + l.join(', ') + ' en 20 segundos. Prueba al aire libre y mira /evento lag')
}
function estCerca(s, a, n, auto) {                     // traer
  if (!n) return ['info', 'úsalo como jugador.']
  var l = a[0] ? [a[0]] : jugadores(s).filter(x => x != n && cmd(s, 'execute if entity @a[name=' + x + ',tag=copixts_staff]') <= 0)
  if (!l.length) return ['info', 'no hay a quién traer (el staff no se mueve).']
  var no = l.filter(x => { var d = estLejos(s, x, n); return d < 0 || d > 12 })
  return !auto ? ['info', 'a tu lado: ' + (l.length - no.length) + ' de ' + l.length + '.'] : estB(!no.length, estPlural(l.length, 'jugador contigo.', 'jugadores contigo.'), 'no llegaron: ' + no.join(', '))
}
function estGenerando() { try { return !!Java.loadClass('org.popcraft.chunky.ChunkyProvider').get().getApi().isRunning('minecraft:overworld') } catch (e) { return false } }
function estPregen(s, a, n, auto) {
  var va = estGenerando(), fin = leer(s, 'copixts_pregen_fin', '') == 'si'
  if (auto && a[0] == 'pausa') return estB(!va, 'en pausa.', 'Chunky sigue generando.')
  if (va) return ['marcha', 'Chunky está generando el mapa. El porcentaje sale en la consola.']
  return fin ? ['bien', 'mapa completo.'] : ['mal', 'el mapa no está completo y no se está generando: /evento pregenerar seguir']
}
function estBorde(s, a, n, auto) {
  var b = cmd(s, 'execute in minecraft:overworld run worldborder get'), q = num(s, 'copixts_borde', 0)
  return estB(b == q && b > 0, 'borde de ' + b + ' bloques de lado (de -' + b / 2 + ' a ' + b / 2 + ').', 'el borde real es de ' + b + ' y debería ser ' + (q || tamBorde()) + ': /evento borde')
}
function estLogo(s, a, n, auto) {
  if (cmd(s, 'execute in ' + LOBBY + ' if loaded 0 69 -9') <= 0) return [auto ? 'mal' : 'info', 'la sala no está cargada (no hay nadie dentro), así que no se puede ver el logo. Entra a la sala y repite.']
  var k = cmd(s, 'execute in ' + LOBBY + ' if entity @e[type=minecraft:glow_item_frame,tag=copixts_logo]')
  return estB(k == 84, 'logo completo: 84 de 84 marcos.', 'hay ' + k + ' de 84 marcos: entra a la sala y usa /evento logo')
}
function estSala(s, a, n, auto) {
  if (leer(s, 'copixts_lobby', '') != LOBBY_VERSION) return auto ? ['marcha', 'se está colocando (hasta 30 s). Míralo con /evento reconstruir_lobby estado'] : ['mal', 'la sala no está colocada: /evento reconstruir_lobby y, si sigue así, reinicia con 2-INICIAR-SERVIDOR.bat']
  if (cmd(s, 'execute in ' + LOBBY + ' if loaded 0 61 0') <= 0) return ['bien', 'sala colocada (ahora no hay nadie dentro).']
  return estB(cmd(s, 'execute in ' + LOBBY + ' unless block 0 61 0 minecraft:air') > 0, 'sala colocada.', 'la sala está apuntada, pero en el centro no hay suelo: /evento reconstruir_lobby')
}
function estAvion(s, a, n, auto) {
  var v = leer(s, 'copixts_avion', '')
  if (!v) return ['mal', 'no hay avión: ponte en el sitio y /evento avion']
  if (auto && n) { var p = posicionDe(s, n), q = v.split(' ').map(Number); if (Math.abs(p[0] - q[0]) > 30 || Math.abs(p[2] - q[2]) > 30) return ['mal', 'no se puso aquí: el avión sigue en ' + v] }
  return ['bien', 'avión en ' + v + ' (los jugadores salen alrededor).']
}
function estAMiLado(s, n, xyz, que) {
  if (!n) return ['info', 'úsalo como jugador.']
  if (!enMundo(s, n)) return ['mal', 'no estás en el mundo del evento.']
  var p = posicionDe(s, n), d = Math.round(Math.sqrt(Math.pow(p[0] - xyz[0], 2) + Math.pow(p[2] - xyz[2], 2)))
  return estB(d < 40, 'estás en ' + que + '.', 'estás a ' + d + ' bloques de ' + que + '.')
}
function estSuelo(s, a, n, auto) {
  var k = cmd(s, 'execute in minecraft:overworld if entity @e[type=minecraft:item,tag=!copixts_muerte]'), t = estPlural(k, 'objeto tirado', 'objetos tirados') + ' | limpieza automática: ' + leer(s, 'copixts_limpieza', 'si') + '.'
  if (auto && a[0] == 'auto') return estB((leer(s, 'copixts_limpieza', 'si') == 'si') == (a[1] == 'on'), t, 'no cambió. ' + t)
  if (auto && a[0] == 'aviso') return ['marcha', 'avisado: se borran a los 30 segundos. ' + t]
  return estB(k < (auto ? 60 : ITEMS_LIMPIEZA), t, t + ' Son muchos: /evento limpiar_suelo')
}
function estLag(s) {
  var c = carga(s), t = 'TPS ' + c.tps.toFixed(1) + ' de 20, ' + c.zombis + ' zombis cargados.'
  return estB(c.tps >= 17, t, t + ' HAY LAG: /evento limpiar_suelo, /evento limpiar_zombis todos o /evento oleadas pausar')
}
function estVida(s, a, n, auto) {
  var l = a[0] ? [a[0]] : jugadores(s), no = l.filter(x => { var p = s.getPlayerList().getPlayerByName(x); return !p || Number(p.getHealth()) < Number(p.getMaxHealth()) - 4 })
  if (!l.length) return ['info', 'nadie conectado.']
  return !auto ? ['info', no.length ? 'heridos: ' + no.join(', ') : 'todos con la vida llena.'] : estB(!no.length, estPlural(l.length, 'jugador con la vida llena.', 'jugadores con la vida llena.'), 'siguen heridos o no están: ' + no.join(', '))
}
function estDia(s, a, n, auto) {
  var d = diaActual(s), e = num(s, 'copixts_dia_entregado', 0), t = 'evento en el día ' + d + ', suministros entregados hasta el día ' + e + '.'
  if (!auto || estado(s) != 'iniciado') return [auto && a[0] ? 'mal' : 'info', estado(s) != 'iniciado' ? 'el evento no está en marcha. ' + t : t]
  return ['bien', t]
}
function estD2(s) { var x = d2(s); return 'fase ' + senalFase(x) + (x.base ? ', base en ' + d2coords(x) : ', SIN base') + '.' }
function estBase(s, a, n, auto) {
  var x = d2(s); if (!x.base) return [auto ? 'mal' : 'info', 'no hay base colocada: párate en el sitio y /evento dia2 base']
  var t = d2tipo(x), tot = t.piezas ? t.n * t.n : 0, van = x.colocando || 0
  if (tot && van < tot) return auto ? ['marcha', 'colocando la base: ' + van + ' de ' + tot + ' piezas. Avisa al terminar.'] : ['mal', 'la base va por ' + van + ' de ' + tot + ' piezas. Si ya no avanza: /evento dia2 borrar y ponla otra vez.']
  return ['bien', t.nombre + ' completa en ' + d2coords(x) + '.']
}
var EST_CAJAS = ['lootr:lootr_chest', 'lootr:lootr_barrel', 'minecraft:chest', 'minecraft:barrel']     // 31/12/2026: Lootr cambia los cofres normales por los suyos al momento
function estCajas(s, a, n, auto) {
  var x = d2(s); if (!x.base) return ['mal', 'no hay base.']
  if (cmd(s, d2ow('execute if loaded ' + x.x + ' ' + x.y + ' ' + x.z)) <= 0) return ['info', 'el helipuerto no está cargado: ve con /evento dia2 ir y repite.']
  var k = 0, debe = (x.juegos || 0) * 3
  d2sitiosCajas().slice(0, debe).forEach(p => { if (EST_CAJAS.some(b => cmd(s, d2ow('execute if block ' + (x.x + p[0]) + ' ' + x.y + ' ' + (x.z + p[1]) + ' ' + b)) > 0)) k++ })
  if (!k) return [auto ? 'mal' : 'info', 'no hay cajas en el helipuerto' + (auto ? ': repite /evento dia2 cajas' : ' (salen al caer los 3 jefes).')]
  return estB(k >= debe, k + ' de ' + debe + ' cajas en el helipuerto. Cada jugador tiene su propio contenido en cada una.', 'solo hay ' + k + ' de ' + debe + ' cajas: repite /evento dia2 cajas')
}
function estJefes(s, a, n, auto) {
  var x = d2(s), v = cmd(s, d2ow('execute if entity @e[tag=copixts_jefe]')), t = 'han salido ' + (x.jefes || []).length + ' de ' + D2_JEFES.length + ', caídos ' + (x.muertos || []).length + ', cargados ahora ' + v + '. ' + estD2(s)
  return auto ? estB((x.jefes || []).length > 0 || x.fase == 'llegada', t, 'no salió ningún jefe. ' + t) : ['info', t]
}
function estLunaFinal(s, a, n, auto) {
  var x = d2(s)
  if (x.lunaFinal) return estB(lunaActiva(s), 'luna final EN MARCHA: quedan ' + estMin((x.tLunaFin || 0) - Date.now()) + ' min.', 'está apuntada pero no activa: /senal recuperar')
  if (x.tLuna && !x.lunaEmpezada) return ['bien', 'la luna final sale en ' + senalMMSS(x.tLuna - Date.now()) + '.']
  return [auto ? 'mal' : 'info', 'la luna final no está programada.']
}
function estSenal(s, a, n, auto) {
  var x = d2(s)
  if (x.fase == 'programado' && x.tSenalProg) return ['bien', 'programada: sale en ' + senalMMSS(x.tSenalProg - Date.now()) + '.']
  if (senalEnCurso(x) || x.lunaFinal) return ['bien', 'en marcha: ' + estD2(s)]
  return [auto ? 'mal' : 'info', (auto ? 'no arrancó: ' : 'no está en marcha: ') + estD2(s)]
}
function estParada(s, a, n, auto) {
  var x = d2(s), b = senalVivosBase(s)
  if (senalEnCurso(x) || x.lunaFinal || (x.fase == 'programado' && x.tSenalProg)) return [auto ? 'mal' : 'info', 'sigue en marcha: ' + estD2(s)]
  return estB(b <= 0, 'día 2 parado y limpio: ' + estD2(s), 'parado, pero quedan ' + b + ' zombis de la base: /evento dia2 limpiar')
}

// ---------- qué se comprueba en cada comando ----------  t = ticks que espera después de usarlo (0 = solo a mano: ya enseña la información él mismo)
var EST = {
  iniciar: { t: 60, f: estEvento }, continuar: { t: 60, f: estEvento },
  empezar_dia: { t: 60, f: (s, a, n, auto) => auto && estado(s) == 'iniciado' && diaActual(s) != Math.max(1, Math.min(3, Number(a[0]))) ? ['mal', 'el evento sigue en el día ' + diaActual(s) + '.'] : estEvento(s, a, n, auto) },
  reiniciar_todo: { t: 60, si: a => a[0] == 'confirmar', f: (s, a, n, auto) => { var k = Object.keys(muertesMapa(s)).length, limpio = estado(s) == 'espera' && !num(s, 'copixts_inicio_ms', 0) && !k; return limpio ? ['bien', 'evento como nuevo: sin muertes ni progreso.'] : [auto ? 'mal' : 'info', 'hay progreso guardado: ' + estado(s) + ', día ' + diaActual(s) + ', ' + estPlural(k, 'jugador', 'jugadores') + ' con muertes.'] } },
  revisar: { t: 0, f: s => ['info', 'usa /evento revisar: es la revisión completa antes de abrir.'] },
  intro: { t: 40, f: estIntro }, iniciar_con_intro: { t: 40, f: (s, a, n, auto) => introEnMarcha(s) ? estIntro(s, a, n, auto) : estEvento(s, a, n, auto) },
  intro_url: { t: 10, f: (s, a, n, auto) => { var u = leer(s, 'copixts_intro_url', URL_INTRO); return auto && u != a.join(' ') ? ['mal', 'no se guardó: sigue ' + u] : [/^(https?|water):\/\/\S+$/.test(u) ? 'bien' : 'mal', 'video: ' + u + (/^(https?|water):\/\/\S+$/.test(u) ? '' : '  (no parece un enlace: tiene que empezar por https:// o water://)')] } },
  lobby: { t: 60, f: (s, a, n, auto) => { var l = estNormales(s), no = l.filter(x => !enLobby(s, x)); return !auto ? ['info', (l.length - no.length) + ' de ' + l.length + ' jugadores en la sala.'] : estB(!no.length && estado(s) == 'espera', estPlural(l.length, 'jugador', 'jugadores') + ' en la sala y evento en espera.', no.length ? 'no llegaron a la sala: ' + no.join(', ') : 'el evento sigue como "' + estado(s) + '".') } },
  logo: { t: 40, f: estLogo }, reconstruir_lobby: { t: 260, f: estSala },
  ir: { t: 60, f: (s, a, n, auto) => !n ? ['info', 'úsalo como jugador.'] : estB(enMundo(s, n) || !auto, enMundo(s, n) ? 'estás en el mundo del evento' + (cmd(s, 'execute if entity @a[name=' + n + ',tag=copixts_staff]') > 0 ? ' como staff.' : ' como jugador.') : 'estás fuera del mundo del evento.', 'no llegaste al mundo del evento.') },
  volver: { t: 40, f: (s, a, n, auto) => !n ? ['info', 'úsalo como jugador.'] : cmd(s, 'execute if entity @a[name=' + n + ',tag=copixts_staff]') > 0 ? [auto ? 'mal' : 'info', 'eres staff del evento.'] : esCreativo(s, n) ? ['mal', 'ya no eres staff, pero sigues en creativo/espectador y el evento no te toca: /gamemode survival'] : ['bien', 'no eres staff: juegas como los demás.'] },
  staff: { t: 10, f: (s, a, n, auto) => { var l = jugadores(s).filter(x => cmd(s, 'execute if entity @a[name=' + x + ',tag=copixts_staff]') > 0); return a[0] && auto ? estB(estCon(s, a[0]), a[0] + (l.indexOf(a[0]) >= 0 ? ' ES staff.' : ' NO es staff.'), a[0] + ' no está conectado.') : ['info', 'staff conectado: ' + (l.join(', ') || 'ninguno')] } },
  centro: { t: 10, f: (s, a, n, auto) => { var c = centro(s); if (auto && n) { var p = posicionDe(s, n); if (Math.abs(p[0] - c[0]) > 12 || Math.abs(p[2] - c[1]) > 12) return ['mal', 'el punto de salida sigue en ' + c[0] + ' ' + c[1] + '.'] } return ['bien', 'los jugadores salen alrededor de X ' + c[0] + ' Z ' + c[1] + '.'] } },
  oleada: { t: 400, f: estHorda }, oleada_a: { t: 400, f: estHorda }, oleadas: { t: 10, f: estOleadas },
  fin: { t: 40, f: (s, a, n, auto) => estado(s) == 'fin' ? estB(!lunaActiva(s), 'evento terminado, sin hordas ni lunas.', 'terminado, pero sigue la luna de sangre: /evento luna fin') : [auto ? 'mal' : 'info', 'el evento no está terminado (' + estado(s) + ').'] },
  avion: { t: 60, f: estAvion }, avion_ir: { t: 40, f: (s, a, n, auto) => { var v = leer(s, 'copixts_avion', ''); return !v ? ['mal', 'no hay avión: /evento avion'] : auto ? estAMiLado(s, n, v.split(' ').map(Number), 'el avión') : ['bien', 'avión en ' + v + '.'] } },
  luna: { t: 60, f: estLuna },
  hud: { t: 20, f: (s, a, n, auto) => { var on = leer(s, 'copixts_hud', 'si') == 'si', t = 'ping y TPS en pantalla: ' + (on ? 'sí' : 'no') + (hudError ? ' (hubo un fallo al pintarlo: mira la consola)' : '') + '.'; return auto && (a[0] == 'on' || a[0] == 'off') && on != (a[0] == 'on') ? ['mal', 'no cambió. ' + t] : [hudError ? 'mal' : 'bien', t] } },
  traer: { t: 30, f: estCerca },
  ir_a: { t: 30, f: (s, a, n, auto) => { if (!a[0] || !n) return ['info', 'úsalo así: /evento ir_a <jugador>']; var d = estLejos(s, n, a[0]); return d < 0 ? ['mal', a[0] + ' no está conectado o está en otra dimensión.'] : !auto ? ['info', 'estás a ' + d + ' bloques de ' + a[0] + '.'] : estB(d < 30, 'estás con ' + a[0] + '.', 'estás a ' + d + ' bloques de ' + a[0] + '.') } },
  curar: { t: 40, f: estVida },
  anuncio: { t: 10, f: (s, a, n, auto) => { var k = jugadores(s).length; return !auto ? ['info', 'lo verían ' + estPlural(k, 'jugador conectado.', 'jugadores conectados.')] : estB(k > 0, 'enviado a ' + estPlural(k, 'jugador.', 'jugadores.'), 'no hay nadie conectado para verlo.') } },
  hora: { t: 20, f: (s, a, n, auto) => { var h = horaMC(s), q = { dia: 1000, mediodia: 6000, noche: 13000, medianoche: 18000 }[a[0]], t = 'son las ' + ((Math.floor(h / 1000) + 6) % 24) + ':' + ('0' + Math.floor((h % 1000) * 0.06)).slice(-2) + ' en el juego (' + (h < 12500 || h > 23500 ? 'de día' : 'de noche') + ').'; return auto && q !== undefined ? estB(Math.abs(h - q) < 600, t, 'no cambió: ' + t) : ['info', t] } },
  clima: { t: 40, f: (s, a, n, auto) => { var w = s.overworld(), c = w.isThundering() ? 'tormenta' : w.isRaining() ? 'lluvia' : 'despejado', d = w.getLevelData(), q = d.isThundering() && d.isRaining() ? 'tormenta' : d.isRaining() ? 'lluvia' : 'despejado'; return auto && a[0] ? estB(q == a[0], 'cielo: ' + q + (c == q ? '.' : ' (cambia poco a poco, unos segundos).'), 'el cielo sigue en ' + q + '.') : ['info', 'cielo: ' + c + '.'] } },
  pvp: { t: 10, f: estPvp }, congelar: { t: 20, f: estCongelado }, descongelar: { t: 20, f: estCongelado },
  limpiar_zombis: { t: 40, f: (s, a, n, auto) => { var todos = a[0] == 'todos' || !n || !auto, k = todos ? cmd(s, 'execute in minecraft:overworld if entity @e[type=#copixts:zombis,tag=!copixts_jefe]') : cuentaCerca(s, n, '@e[type=#copixts:zombis,tag=!copixts_jefe,distance=..' + (Number(a[0]) || 64) + ']'), t = estPlural(k, 'zombi', 'zombis') + (todos ? ' en todo el mapa cargado' : ' cerca de ti') + '.'; if (auto && todos && k > 15) { var q = estZombisViejos(s); if (q >= 0 && q <= 15) return ['bien', 'los que había ya no están. Los ' + k + ' que hay ahora los acaba de sacar el juego (de noche y en las cuevas salen al momento).'] } return !auto ? estB(k < MAX_ZOMBIS, t, t + ' Son demasiados: /evento limpiar_zombis todos') : estB(k <= 15, (k ? 'solo queda' + (k == 1 ? ' ' : 'n ') + t : 'no queda ninguno' + (todos ? '.' : ' cerca de ti.')), 'todavía quedan ' + t + ' Repite el comando.') } },
  ping: { t: 0, f: s => { var l = s.getPlayerList().getPlayers(), m = [], x = 0; for (var i = 0; i < l.size(); i++) { var p = pingDe(l.get(i)); x = Math.max(x, p); if (p >= 200) m.push(String(l.get(i).getGameProfile().getName()) + ' ' + p + ' ms') } return !l.size() ? ['info', 'nadie conectado.'] : estB(!m.length, estPlural(l.size(), 'jugador', 'jugadores') + ', el más alto ' + x + ' ms.', 'ping alto (es su conexión): ' + m.join(', ')) } },
  lag: { t: 0, f: estLag }, limpiar_suelo: { t: 30, f: estSuelo },
  jugadores: { t: 0, f: s => ['info', estPlural(jugadores(s).length, 'jugador conectado.', 'jugadores conectados.')] },
  zombis: { t: 40, f: (s, a, n, auto) => { if (!n) return ['info', 'úsalo como jugador.']; var k = estZombisDe(s, n, 40); return auto ? estB(k > 0, estPlural(k, 'zombi', 'zombis') + ' a menos de 40 bloques' + (k < Number(a[0]) ? ' (pediste ' + a[0] + ': a los demás los quitó el límite contra el lag o se alejaron).' : '.'), 'no hay ninguno cerca: puede que no hubiera sitio, o el modo pacífico. Prueba al aire libre.') : ['info', estPlural(k, 'zombi', 'zombis') + ' a menos de 40 bloques de ti.'] } },
  suministros: { t: 10, f: (s, a, n, auto) => a[0] ? estB(estCon(s, a[0]), a[0] + ' está conectado y los recibió (si tenía el inventario lleno, están en el suelo).', a[0] + ' no está conectado: no recibió nada.') : estDia(s, a, n, false) },
  mandar_lobby: { t: 40, f: (s, a, n, auto) => a[0] ? estB(estCon(s, a[0]) && enLobby(s, a[0]), a[0] + ' está en la sala.', estCon(s, a[0]) && estado(s) == 'iniciado' ? a[0] + ' ya volvió a su sitio: con el evento en marcha la sala no retiene a nadie. Para parar a todos: /evento lobby' : a[0] + (estCon(s, a[0]) ? ' no llegó a la sala.' : ' no está conectado.')) : ['info', 'en la sala: ' + (jugadores(s).filter(x => enLobby(s, x)).join(', ') || 'nadie')] },
  mandar_mundo: { t: 60, f: (s, a, n, auto) => a[0] ? estB(estCon(s, a[0]) && enMundo(s, a[0]), a[0] + ' está en el mundo del evento.', a[0] + (estCon(s, a[0]) ? (estado(s) == 'iniciado' ? ' no llegó al mundo.' : ' volvió a la sala: el evento no está en marcha y la sala recoge a todos (menos al staff).') : ' no está conectado.')) : ['info', 'en el mundo: ' + (jugadores(s).filter(x => enMundo(s, x)).join(', ') || 'nadie')] },
  cerrar: { t: 10, f: (s, a, n, auto) => cierreEn > Date.now() ? ['marcha', 'el servidor se guarda y se apaga en ' + senalMMSS(cierreEn - Date.now()) + '. Cancelar: /evento cerrar_cancelar'] : [auto ? 'mal' : 'info', 'no hay ningún cierre programado.'] },
  cerrar_cancelar: { t: 10, f: (s, a, n, auto) => cierreEn > Date.now() ? ['mal', 'el cierre sigue programado: ' + senalMMSS(cierreEn - Date.now())] : ['bien', 'no hay ningún cierre programado: el servidor sigue abierto.'] },
  borde: { t: 10, f: estBorde }, perfil: { t: 0, f: estLag }, pregenerar: { t: 60, si: a => a.length > 0, f: estPregen },
  vidas: { t: 10, si: a => a.length > 1, f: (s, a, n, auto) => { if (auto && a[0] == 'max') return estB(vidasMax(s) == Math.max(1, Number(a[1])), 'ahora son ' + vidasMax(s) + ' vidas por jugador.', 'no cambió: siguen siendo ' + vidasMax(s) + '.'); if (auto) return estB(vidasDe(s, a[0]) == Math.min(vidasMax(s), Math.max(0, Number(a[1]))), a[0] + ' tiene ' + estPlural(vidasDe(s, a[0]), 'vida.', 'vidas.') + (estCon(s, a[0]) ? '' : ' (no está conectado: revisa que el nombre esté bien escrito)'), a[0] + ' tiene ' + vidasDe(s, a[0]) + ' (el máximo es ' + vidasMax(s) + ': cámbialo con /evento vidas max <n>).'); var f = Object.keys(muertesMapa(s)).filter(x => eliminado(s, x)); return ['info', vidasMax(s) + ' vidas por jugador. Eliminados: ' + (f.join(', ') || 'ninguno')] } },
  revivir: { t: 60, f: (s, a, n, auto) => { if (!a[0]) return ['info', 'eliminados: ' + (Object.keys(muertesMapa(s)).filter(x => eliminado(s, x)).join(', ') || 'ninguno')]; if (!estCon(s, a[0])) return ['bien', a[0] + ' tiene ' + vidasDe(s, a[0]) + ' vida(s) para cuando entre (ahora no está conectado: revisa el nombre).']; return estB(!eliminado(s, a[0]) && cmd(s, 'execute if entity @a[name=' + a[0] + ',gamemode=spectator]') <= 0 && enMundo(s, a[0]), a[0] + ' está vivo en el mundo con ' + vidasDe(s, a[0]) + ' vida(s).', a[0] + ' no volvió bien (¿sigue en espectador?): /gamemode survival ' + a[0]) } },
  modo: { t: 0, f: s => MODO_PRUEBAS ? ['info', 'MUNDO DE PRUEBAS. Para el evento: stop y 2-INICIAR-SERVIDOR.bat'] : ['bien', 'mundo del evento.'] },
  pruebas: { t: 0, f: s => ['info', 'es la guía para probarlo todo: /evento pruebas'] },
  simular_dia: { t: 20, f: (s, a, n, auto) => auto && estado(s) == 'iniciado' ? estB(diaActual(s) == Math.max(1, Math.min(3, Number(a[0]))), 'el evento va por el día ' + diaActual(s) + '.', 'el evento sigue en el día ' + diaActual(s) + '.') : estDia(s, a, n, auto) },
  dia: { t: 40, f: (s, a, n, auto) => { var e = num(s, 'copixts_dia_entregado', 0); return auto ? estB(e >= Math.max(1, Math.min(3, Number(a[0]))), 'suministros entregados hasta el día ' + e + '.', 'solo están entregados hasta el día ' + e + '.') : estDia(s, a, n, false) } },
  tickets: { t: 0, f: s => { var k = ayudaLista(s).length; return k ? ['info', estPlural(k, 'ticket pendiente', 'tickets pendientes') + ': /evento tickets'] : ['bien', 'no hay tickets pendientes.'] } },
  ensayo_carga: { t: 100, f: (s, a, n, auto) => CARGA ? ['marcha', 'ensayo en marcha: ' + CARGA.hechos + ' de ' + CARGA.total + ' jugadores simulados.'] : cargaPuestos(s).length ? ['marcha', 'limpiando el ensayo anterior.'] : auto && a[0] != 'parar' ? ['mal', 'el ensayo no arrancó: mira el mensaje de arriba.'] : [auto ? 'bien' : 'info', 'no hay ningún ensayo en marcha.'] },
  ciudades: { t: 40, si: a => a[0] == 'zombis', f: (s, a, n, auto) => { if (auto && n) { var k = estZombisDe(s, n, 48); return estB(k > 0, estPlural(k, 'zombi', 'zombis') + ' a menos de 48 bloques.', 'no apareció ninguno: ponte dentro de la ciudad, en supervivencia.') } return vehTerrenoEvento(s) ? ['bien', '5 ciudades y ' + (ciuLista(s).length - 5) + ' sitios más con zombis.'] : ['mal', 'este mundo no tiene el terreno del evento.'] } },
  proteccion: { t: 10, si: a => a.length > 0, f: (s, a, n, auto) => { var on = protActiva(s); if (auto && (a[0] == 'on' || a[0] == 'off')) return estB(on == (a[0] == 'on'), 'protección ' + (on ? 'ACTIVA.' : 'apagada.'), 'no cambió: está ' + (on ? 'activa.' : 'apagada.')); if (auto) return estB(estCon(s, a[1]) && protDe(a[1]).prueba > Date.now(), a[1] + ' está protegido ahora mismo (15 s).', a[1] + ' no quedó protegido.'); var sin = jugadores(s).filter(x => !(protDe(x).latido > 0)); return !on ? ['mal', 'APAGADA: /evento proteccion on'] : sin.length ? ['mal', 'activa, pero sin el archivo nuevo del launcher: ' + sin.join(', ') + '. Que cierren y abran el launcher.'] : ['bien', 'activa.'] } },
  tabla: { t: 20, si: a => a.length > 0, f: (s, a, n, auto) => { var k = tablaFilas(s).length; return auto && a[0] == 'mostrar' ? estB(k > 0 && jugadores(s).length > 0, 'enviada a ' + estPlural(jugadores(s).length, 'jugador', 'jugadores') + ' (' + k + ' en la tabla).', k ? 'no hay nadie conectado para verla.' : 'está vacía: cuenta desde /evento iniciar.') : ['info', estPlural(k, 'jugador', 'jugadores') + ' en la tabla.'] } },
  vehiculos: { t: 0, f: s => vehEstadoTexto(s) },
  // día 2
  'dia2 base': { t: 100, f: estBase }, 'dia2 base_grande': { t: 100, f: estBase }, 'dia2 base_chica': { t: 60, f: estBase }, 'dia2 base_auto': { t: 200, f: (s, a, n, auto) => auto && !d2(s).base ? ['marcha', 'buscando sitio. Avisa al terminar.'] : estBase(s, a, n, auto) },
  'dia2 ir': { t: 40, f: (s, a, n, auto) => { var x = d2(s); return !x.base ? ['mal', 'no hay base.'] : auto ? estAMiLado(s, n, [x.x, x.y, x.z], 'la base') : ['bien', 'base en ' + d2coords(x) + '.'] } },
  'dia2 probar': { t: 100, f: estSenal }, 'dia2 senal': { t: 60, f: estSenal }, 'dia2 programar': { t: 20, f: estSenal }, 'dia2 sesion': { t: 20, f: estSenal },
  'dia2 jefes': { t: 40, f: estJefes }, 'dia2 jefes_ya': { t: 260, f: estJefes }, 'dia2 cajas': { t: 140, f: estCajas }, 'dia2 asegurar': { t: 140, f: estCajas },
  'dia2 luna_final': { t: 20, f: estLunaFinal }, 'dia2 luna_fin': { t: 40, f: (s, a, n, auto) => d2(s).lunaFinal || lunaActiva(s) ? [auto ? 'mal' : 'info', 'hay luna de sangre activa.'] : ['bien', 'no hay luna de sangre.'] },
  'dia2 borrar': { t: 100, f: (s, a, n, auto) => d2(s).base ? [auto ? 'mal' : 'info', 'hay una base en ' + d2coords(d2(s)) + '.'] : ['bien', 'no hay base apuntada' + (auto ? '. El terreno se devuelve por trozos: tarda hasta un par de minutos.' : '.')] },
  'dia2 limpiar': { t: 40, f: (s, a, n, auto) => { var b = senalVivosBase(s); return b > 0 ? [auto ? 'mal' : 'info', estPlural(b, 'zombi', 'zombis') + ' de la base en la zona cargada.'] : ['bien', 'no queda ningún zombi de la base en la zona cargada.'] } },
  'dia2 cancelar': { t: 40, f: (s, a, n, auto) => senalEnCurso(d2(s)) || d2(s).lunaFinal ? [auto ? 'mal' : 'info', 'sigue en marcha: ' + estD2(s)] : ['bien', 'día 2 parado: ' + estD2(s)] }, 'dia2 reiniciar': { t: 60, f: estParada },
  // /senal
  'senal iniciar': { t: 60, f: estSenal }, 'senal cancelar': { t: 20, f: (s, a, n, auto) => d2(s).fase == 'programado' ? [auto ? 'mal' : 'info', 'hay una señal programada: sale en ' + senalMMSS(d2(s).tSenalProg - Date.now())] : ['bien', 'no hay ninguna cuenta regresiva.'] },
  'senal finalizar': { t: 60, f: estParada }, 'senal reiniciar': { t: 60, f: estParada },
  'senal saltar': { t: 140, f: (s, a, n, auto) => a[0] == 'suministros' && auto ? estCajas(s, a, n, auto) : a[0] == 'luna' ? estLunaFinal(s, a, n, auto) : a[0] == 'final' ? estParada(s, a, n, auto) : a[0] == 'combate' ? estJefes(s, a, n, auto) : estSenal(s, a, n, auto) },
  'senal luna': { t: 20, f: estLunaFinal }, 'senal recuperar': { t: 0, f: s => ['info', estD2(s)] }, 'senal estadisticas': { t: 0, f: s => d2(s).st ? ['bien', 'hay estadísticas de esta partida.'] : ['info', 'todavía no hay: empiezan con la señal.'] },
  'senal recargar': { t: 0, f: s => { try { senalLeerCfg(); return ['bien', 'la configuración se lee bien.'] } catch (e) { return ['mal', 'copixts-senal.json tiene un error: ' + e] } } }
}
var EST_TEXTO_LIBRE = { anuncio: 1 }                   // aquí "estado" puede ser parte del texto
function estNombre(k) { return k.indexOf('senal ') == 0 ? '/' + k : '/evento ' + k }
function estTodo(ctx, server) {
  var n = quien(ctx), mal = 0, bien = 0, marcha = 0
  for (var k in EST) {
    if (/^dia[3-9] /.test(k) && !/ (empezar|eco)$/.test(k) || k == 'volver' || k == 'ir' || k.indexOf('dia2 ') == 0 && k != 'dia2 base' && k != 'dia2 luna_final' || k == 'iniciar_con_intro' || k == 'continuar' || k == 'empezar_dia') continue   // repiten lo de otros
    var r = estMira(server, k, [], n, false)
    if (r[0] == 'mal' || r[0] == 'error') { mal++; estPinta(server, n, estNombre(k), r) } else if (r[0] == 'marcha') { marcha++; estPinta(server, n, estNombre(k), r) } else bien++
  }
  estPinta(server, n, '/evento estado todo', mal ? ['mal', mal + ' cosa(s) mal (arriba), ' + bien + ' bien.'] : ['bien', bien + ' comandos comprobados y ninguno mal' + (marcha ? ' (' + marcha + ' en marcha)' : '') + '. Los vehículos, uno por uno: /evento vehiculos estado'])
}

ServerEvents.commandRegistry(event => {
  var Commands = event.commands
  var ver = k => ctx => estOk(ctx, s => estPinta(s, quien(ctx), estNombre(k), estMira(s, k, [], quien(ctx), false)))
  var ev = Commands.literal('evento').requires(s => s.hasPermission(2)), es = Commands.literal('estado'), d = Commands.literal('dia2'), ed = Commands.literal('dia2'), se = Commands.literal('senal'), esn = Commands.literal('senal')
  es.then(Commands.literal('todo').executes(ctx => estOk(ctx, s => estTodo(ctx, s))))
  var otros = {}
  Object.keys(EST).forEach(k => {
    var p = k.split(' ')
    if (p[0] == 'senal') { se.then(Commands.literal(p[1]).requires(s => s.hasPermission(2)).then(Commands.literal('estado').executes(ver(k)))); esn.then(Commands.literal(p[1]).executes(ver(k))); return }
    if (p[0] != 'dia2' && p[1]) { (otros[p[0]] = otros[p[0]] || [Commands.literal(p[0]), Commands.literal(p[0])])[0].then(Commands.literal(p[1]).then(Commands.literal('estado').executes(ver(k)))); otros[p[0]][1].then(Commands.literal(p[1]).executes(ver(k))); return }
    if (p[0] == 'dia2') { d.then(Commands.literal(p[1]).then(Commands.literal('estado').executes(ver(k)))); ed.then(Commands.literal(p[1]).executes(ver(k))); return }
    if (k != 'vehiculos') {                            // /evento vehiculos estado los mira uno por uno (copixts_vehiculos.js)
      if (!EST_TEXTO_LIBRE[k]) ev.then(Commands.literal(k).then(Commands.literal('estado').executes(ver(k))))
    }
    es.then(Commands.literal(k).executes(ver(k)))
  })
  for (var q in otros) { ev.then(otros[q][0]); es.then(otros[q][1]) }
  event.register(ev.then(d).then(es.then(ed.executes(ver('dia2 base'))).then(esn.executes(ver('senal iniciar')))))
  event.register(se)
})
