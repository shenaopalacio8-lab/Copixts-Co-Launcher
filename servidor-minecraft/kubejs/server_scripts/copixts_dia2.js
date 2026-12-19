// =====================================================================================
//  Copixts Co. - DÍA 2: «LA SEÑAL DE RADIO»
//  Una transmisión de emergencia lleva a los jugadores a una base militar abandonada
//  (estructura copixts:base_militar), rodeada de infectados y defendida por 3 jefes:
//  MUTANTE ALFA (Mutant Zombie), EL BRUTO (Spore Brute) y CABALLERO INFECTADO (Spore Knight).
//  Al matarlos se abre el lanzamiento de suministros del helipuerto. Al final de la sesión:
//  LUNA DE SANGRE OBLIGATORIA para todos (estén donde estén).
//
//  Usa funciones de copixts_evento.js (cmd, leer, guardar, msg, titulo, jugadores, elegible,
//  lunaSangre, centro, posicionDe, quien, responder...): los scripts de KubeJS comparten ámbito.
//  Todo se guarda en el mundo (copixts_d2) y la cuenta va por reloj real: si el servidor se
//  reinicia o se cae, sigue donde iba.
//  Comandos: /evento dia2 ...   (ver ayudaDia2 al final)
// =====================================================================================

var D2_AVISO_MIN = 10            // minutos entre la señal y el mensaje 2 (la señal se debilita)
var D2_GUARNICION_RADIO = 90     // a esta distancia de la base aparece la horda que la rodea
var D2_LLEGADA_RADIO = 45        // a esta distancia del helipuerto: mensaje 3, cae el lanzamiento y salen los jefes
var D2_REFUERZOS_SEG = 45        // mientras vivan los jefes, llegan refuerzos cada 45 s
var D2_LUNA_MIN = 25             // duración por defecto de la luna de sangre final (minutos reales)
var D2_LUNA_AVISO_SEG = 60       // alerta mundial 1 minuto antes de que empiece
var D2_DIST = [700, 1100]        // distancia al centro del mapa si la base se coloca sola
var D2_ORIGEN = { '0': ['none', -36, -36], '90': ['clockwise_90', 36, -36], '180': ['180', 36, 36], '270': ['counterclockwise_90', -36, 36] }

// guardias normales que rodean y llenan la base (todos existen en los mods del servidor)
var D2_GUARDIAS = ['minecraft:zombie', 'minecraft:zombie', 'minecraft:husk', 'spore:inf_human', 'spore:inf_human', 'spore:inf_hazmat',
  'spore:inf_hazmat', 'spore:inf_pillager', 'spore:inf_player', 'spore:inf_villager', 'spore:leaper', 'spore:slasher',
  'undead_revamp2:thebidy', 'undead_revamp2:therabidus', 'undead_revamp2:thehunter', 'undead_revamp2:theswarmer']
// enemigos especiales que vigilan cada zona (puerta de comunicaciones, cuartel, armería, portón)
var D2_ELITES = ['spore:howler', 'spore:stalker', 'undead_revamp2:theheavy', 'cannibal:cannibal_butcher', 'spore:volatile']
var D2_ZONAS = [[0, -13], [-15, 1], [14, -6], [0, 29]]
// los tres jefes: posición respecto al centro del helipuerto (sin girar), vida y daño base (para 1 jugador)
var D2_JEFES = [
  { k: 'mutante', id: 'mutantmonsters:mutant_zombie', nombre: 'Mutante Alfa', color: 'dark_purple', barra: 'purple', vida: 300, dano: 14, armadura: 6, pos: [0, -4], zona: 'el helipuerto' },
  { k: 'bruto', id: 'spore:brute', nombre: 'El Bruto de la Armería', color: 'red', barra: 'red', vida: 220, dano: 11, armadura: 18, pos: [21, 2], zona: 'la armería (este)' },
  { k: 'caballero', id: 'spore:knight', nombre: 'Caballero Infectado', color: 'dark_green', barra: 'green', vida: 160, dano: 9, armadura: 10, pos: [0, 24], zona: 'el portón (sur)' }
]

// ---------------- estado ----------------
function d2(server) {
  try { var s = JSON.parse(leer(server, 'copixts_d2', '{}')); return s || {} } catch (e) { return {} }
}
function d2guardar(server, s) { guardar(server, 'copixts_d2', JSON.stringify(s)) }
function d2fase(server) { return d2(server).fase || 'off' }
function d2rot(dx, dz, rot) {
  rot = String(rot || '0')
  if (rot == '90') return [-dz, dx]
  if (rot == '180') return [-dx, -dz]
  if (rot == '270') return [dz, -dx]
  return [dx, dz]
}
function d2punto(s, dx, dz) { var r = d2rot(dx, dz, s.rot); return [s.x + r[0], s.z + r[1]] }
function d2coords(s) { return 'X ' + s.x + '  Y ' + s.y + '  Z ' + s.z }
function d2ow(c) { return 'execute in minecraft:overworld run ' + c }
// jugadores que cuentan (supervivencia, en el mundo, no staff)
function d2vivos(server) { return jugadores(server).filter(n => elegible(server, n)) }
function d2cerca(server, s, radio) {
  return cmd(server, 'execute in minecraft:overworld positioned ' + s.x + ' ' + s.y + ' ' + s.z + ' if entity @a[gamemode=survival,tag=!copixts_staff,distance=..' + radio + ']')
}
function d2escala(server) { return Math.max(1, d2vivos(server).length) }

// ---------------- mensajes ----------------
function d2radio(server, sel, texto, color) {
  cmd(server, 'tellraw ' + sel + ' ' + JSON.stringify([{ text: '[\uD83D\uDCFB RADIO] ', color: 'dark_green', bold: true },
    { text: texto, color: color || 'green', italic: true, bold: false }]))
}
function d2estatica(server, sel) {
  cmd(server, 'execute as ' + sel + ' at @s run playsound minecraft:block.redstone_torch.burnout master @s ~ ~ ~ 0.5 0.6')
  cmd(server, 'execute as ' + sel + ' at @s run playsound minecraft:block.note_block.bit master @s ~ ~ ~ 0.7 1.4')
}
function d2alarmaRadio(server) {
  cmd(server, 'execute as @a at @s run playsound orva_alarms:easalarm master @s ~ ~ ~ 0.7 1')     // alerta de emergencia (Orva Alarms)
  cmd(server, 'execute as @a at @s run playsound minecraft:block.note_block.bit master @s ~ ~ ~ 1 0.8')
  cmd(server, 'execute as @a at @s run playsound minecraft:block.beacon.activate master @s ~ ~ ~ 0.6 0.6')
}
// varias líneas con pausas, como una transmisión que entra y se corta
function d2transmision(server, lineas, cada, color) {
  for (var i = 0; i < lineas.length; i++) d2lineaEn(server, i * (cada || 50), lineas[i], color)
}
function d2lineaEn(server, ticks, texto, color) {
  server.scheduleInTicks(Math.max(1, ticks), () => { d2estatica(server, '@a'); d2radio(server, '@a', texto, color) })
}

// ---------------- colocar la base ----------------
function d2colocar(server, x, y, z, rot) {
  var o = D2_ORIGEN[String(rot)]
  if (!o) return false
  cmd(server, 'forceload add ' + (x - 40) + ' ' + (z - 40) + ' ' + (x + 39) + ' ' + (z + 39))
  var ok = cmd(server, d2ow('place template copixts:base_militar ' + (x + o[1]) + ' ' + (y - 4) + ' ' + (z + o[2]) + ' ' + o[0]))
  if (ok <= 0) { cmd(server, 'forceload remove ' + (x - 40) + ' ' + (z - 40) + ' ' + (x + 39) + ' ' + (z + 39)); return false }
  // árboles altos que sobresalen por encima de la zona que vacía la estructura
  var filtros = ['#minecraft:leaves', '#minecraft:logs']
  for (var f = 0; f < filtros.length; f++)
    for (var a = -38; a < 38; a += 38)
      for (var b = -38; b < 38; b += 38)
        cmd(server, d2ow('fill ' + (x + a) + ' ' + (y + 15) + ' ' + (z + b) + ' ' + (x + a + 37) + ' ' + (y + 30) + ' ' + (z + b + 37) + ' minecraft:air replace ' + filtros[f]))
  var s = d2(server)
  s.x = x; s.y = y; s.z = z; s.rot = String(rot); s.base = true
  if (!s.fase) s.fase = 'off'
  d2guardar(server, s)
  server.scheduleInTicks(200, () => { if (!d2(server).cargada) cmd(server, 'forceload remove ' + (x - 40) + ' ' + (z - 40) + ' ' + (x + 39) + ' ' + (z + 39)) })
  console.info('[Copixts] Día 2: base militar colocada en ' + x + ' ' + y + ' ' + z + ' (rotación ' + rot + ')')
  return true
}
// altura del suelo en x z (con un marcador: no hace falta Java); el chunk tiene que estar cargado
function d2alturaEn(server, x, z) {
  cmd(server, d2ow('kill @e[type=minecraft:marker,tag=copixts_d2m]'))
  cmd(server, 'execute in minecraft:overworld positioned ' + x + ' 300 ' + z + ' positioned over motion_blocking_no_leaves run summon minecraft:marker ~ ~ ~ {Tags:["copixts_d2m"]}')
  cmd(server, 'scoreboard objectives add copixts_pos dummy')
  var ok = cmd(server, 'execute in minecraft:overworld store result score #d2y copixts_pos run data get entity @e[type=minecraft:marker,tag=copixts_d2m,limit=1] Pos[1]')
  cmd(server, d2ow('kill @e[type=minecraft:marker,tag=copixts_d2m]'))
  if (ok <= 0) return null
  var sb = server.getScoreboard(), obj = sb.getObjective('copixts_pos')
  return Number(sb.getOrCreatePlayerScore('#d2y', obj).getScore())
}
// busca sola un sitio en tierra firme y bastante plano, lejos del centro, y pone la base
function d2buscarSitio(server, intento, alTerminar) {
  if (intento > 12) { console.warn('[Copixts] Día 2: no encontré sitio para la base tras 12 intentos'); if (alTerminar) alTerminar(false); return }
  var c = centro(server)
  var lim = Math.floor(num(server, 'copixts_borde', BORDE_TAMANO) / 2) - 120
  var ang = Math.random() * 6.283185307179586
  var dist = D2_DIST[0] + Math.random() * (D2_DIST[1] - D2_DIST[0])
  var x = Math.round(Math.max(-lim, Math.min(lim, c[0] + Math.cos(ang) * dist)))
  var z = Math.round(Math.max(-lim, Math.min(lim, c[1] + Math.sin(ang) * dist)))
  cmd(server, 'forceload add ' + (x - 36) + ' ' + (z - 36) + ' ' + (x + 35) + ' ' + (z + 35))
  server.scheduleInTicks(100, () => d2probarSitio(server, x, z, intento, alTerminar))
}
function d2probarSitio(server, x, z, intento, alTerminar) {
  var quitar = () => cmd(server, 'forceload remove ' + (x - 36) + ' ' + (z - 36) + ' ' + (x + 35) + ' ' + (z + 35))
  var agua = cmd(server, 'execute in minecraft:overworld if biome ' + x + ' 63 ' + z + ' #minecraft:is_ocean') > 0 ||
    cmd(server, 'execute in minecraft:overworld if biome ' + x + ' 63 ' + z + ' #minecraft:is_river') > 0
  var y = agua ? null : d2alturaEn(server, x, z)
  var malo = agua || y == null || cmd(server, 'execute in minecraft:overworld if block ' + x + ' ' + (y - 1) + ' ' + z + ' minecraft:water') > 0
  if (!malo) {
    var alturas = [y], esq = [[-30, -30], [30, -30], [-30, 30], [30, 30]]
    for (var i = 0; i < esq.length; i++) { var h = d2alturaEn(server, x + esq[i][0], z + esq[i][1]); if (h != null) alturas.push(h) }
    var dif = Math.max.apply(null, alturas) - Math.min.apply(null, alturas)
    if (dif > 12 && intento < 8) malo = true
  }
  if (malo) { quitar(); d2buscarSitio(server, intento + 1, alTerminar); return }
  quitar()
  var ok = d2colocar(server, x, y, z, ['0', '90', '180', '270'][Math.floor(Math.random() * 4)])
  if (alTerminar) alTerminar(ok)
}

// ---------------- 1) la señal ----------------
function d2senal(server) {
  var s = d2(server)
  if (!s.base) {
    msg(server, '@a[tag=copixts_staff]', 'Día 2: no había base colocada; buscando un sitio y colocándola sola (unos segundos)...', 'gold')
    d2buscarSitio(server, 1, ok => {
      if (ok) d2senal(server)
      else msg(server, '@a[tag=copixts_staff]', 'Día 2: no pude colocar la base sola. Ponla tú con /evento dia2 base y luego /evento dia2 senal', 'red')
    })
    return
  }
  s.fase = 'senal'; s.tSenal = Date.now(); s.m1 = false; s.m2 = false; s.guarnicion = false; s.llegada = false
  s.jefes = []; s.muertos = []; s.asegurado = false; s.ganadores = []
  d2guardar(server, s)
  d2alarmaRadio(server)
  titulo(server, '@a', '\uD83D\uDCFB TRANSMISIÓN DE EMERGENCIA', 'Escucha la radio...', 'dark_green')
  d2transmision(server, [
    'ATENCIÓN, SOBREVIVIENTES.',
    'Hemos interceptado una señal de rescate.',
    'Se ha detectado una transmisión procedente de las coordenadas  X ' + s.x + ' , Z ' + s.z + '.',
    'Hay una instalación con suministros de emergencia. Repetimos: hay suministros disponibles.',
    'Si alguien recibe este mensaje, diríjase a las coordenadas indicadas.',
    'No sabemos cuánto tiempo permanecerán seguros. ...kssshh...'
  ], 70)
  server.scheduleInTicks(440, () => {
    cmd(server, 'tellraw @a ' + JSON.stringify([{ text: '\uD83D\uDCCD Coordenadas de la señal: ', color: 'gold', bold: true },
      { text: d2coords(s), color: 'yellow', bold: true }, { text: '  (base militar abandonada)', color: 'gray' }]))
    titulo(server, '@a', 'X ' + s.x + '   Z ' + s.z, 'Coordenadas de la señal de rescate', 'gold')
  })
  console.info('[Copixts] Día 2: SEÑAL DE RADIO enviada. Base en ' + d2coords(s))
}

// ---------------- 2) se acercan: la horda que rodea la base ----------------
function d2summon(server, id, x, z, nbtExtra) {
  var nbt = '{PersistenceRequired:1b,Tags:["copixts_base"' + (nbtExtra || '') + ']}'
  var c = 'execute in minecraft:overworld positioned ' + x + ' 300 ' + z + ' positioned over motion_blocking_no_leaves run summon '
  var ok = cmd(server, c + id + ' ~ ~ ~ ' + nbt)
  if (ok <= 0 && id != 'minecraft:zombie') ok = cmd(server, c + 'minecraft:zombie ~ ~ ~ ' + nbt)
  return ok > 0 ? 1 : 0
}
function d2azar(l) { return l[Math.floor(Math.random() * l.length)] }
function d2anillo(s, rMin, rMax) {
  var a = Math.random() * 6.283185307179586, r = rMin + Math.random() * (rMax - rMin)
  return [Math.round(s.x + Math.cos(a) * r), Math.round(s.z + Math.sin(a) * r)]
}
function d2tanda(server, s, cuantos, rMin, rMax, lista) {
  var n = 0
  for (var i = 0; i < cuantos; i++) { var p = d2anillo(s, rMin, rMax); n += d2summon(server, d2azar(lista), p[0], p[1]) }
  return n
}
function d2tandaEn(server, ticks, cuantos, rMin, rMax, lista) {
  server.scheduleInTicks(ticks, () => { var s = d2(server); if (s.fase == 'senal' || s.fase == 'llegada') d2tanda(server, s, cuantos, rMin, rMax, lista) })
}
function d2guarnicion(server, s) {
  var n = d2escala(server)
  s.guarnicion = true; s.cargada = true; d2guardar(server, s)
  // la zona de la base queda cargada mientras dura el combate (si no, los zombis no aparecen lejos del jugador)
  cmd(server, 'forceload add ' + (s.x - 56) + ' ' + (s.z - 56) + ' ' + (s.x + 55) + ' ' + (s.z + 55))
  var fuera = Math.min(24, 8 + 3 * n), dentro = Math.min(30, 10 + 4 * n), t = 20
  for (var i = 0; i < fuera; i += 6) { d2tandaEn(server, t, Math.min(6, fuera - i), 38, 52, D2_GUARDIAS); t += 12 }
  for (var j = 0; j < dentro; j += 6) { d2tandaEn(server, t, Math.min(6, dentro - j), 6, 33, D2_GUARDIAS); t += 12 }
  server.scheduleInTicks(t + 10, () => {
    var s2 = d2(server), extra = Math.floor(n / 3)
    for (var z = 0; z < D2_ZONAS.length; z++) {
      for (var k = 0; k <= extra; k++) {
        var p = d2punto(s2, D2_ZONAS[z][0] + k, D2_ZONAS[z][1])
        d2summon(server, d2azar(D2_ELITES), p[0], p[1])
      }
    }
  })
  cmd(server, 'execute in minecraft:overworld positioned ' + s.x + ' ' + s.y + ' ' + s.z + ' as @a[distance=..140] at @s run playsound minecraft:entity.zombie_villager.converted hostile @s ~ ~ ~ 1 0.5')
  console.info('[Copixts] Día 2: guarnición de la base (' + (fuera + dentro) + ' zombis + especiales, ' + n + ' jugador(es))')
}

// ---------------- 3) llegada: cae el lanzamiento y salen los jefes ----------------
function d2llegada(server, s) {
  s.llegada = true; s.fase = 'llegada'; s.tLlegada = Date.now(); s.proxRefuerzo = Date.now() + D2_REFUERZOS_SEG * 1000
  d2guardar(server, s)
  d2estatica(server, '@a')
  d2radio(server, '@a', 'Han llegado a la zona de operaciones. La instalación sigue activa, pero algo ha salido mal. Mantengan la formación.')
  var cerca = 'execute in minecraft:overworld positioned ' + s.x + ' ' + s.y + ' ' + s.z + ' as @a[distance=..160] at @s run '
  cmd(server, cerca + 'playsound minecraft:item.elytra.flying master @s ~ ~30 ~ 3 0.6')
  titulo(server, '@a', 'ZONA DE OPERACIONES', 'Se oye un avión de carga sobre la base...', 'gold')
  server.scheduleInTicks(110, () => d2caeLanzamiento(server))
  server.scheduleInTicks(170, () => d2jefes(server))
}
function d2caeLanzamiento(server) {
  var s = d2(server), x = s.x, y = s.y, z = s.z
  cmd(server, d2ow('particle minecraft:explosion_emitter ' + x + ' ' + (y + 1) + ' ' + z + ' 1 1 1 0 2 force'))
  cmd(server, d2ow('particle minecraft:campfire_signal_smoke ' + x + ' ' + (y + 2) + ' ' + z + ' 1 3 1 0.02 60 force'))
  cmd(server, 'execute in minecraft:overworld positioned ' + x + ' ' + y + ' ' + z + ' as @a[distance=..160] at @s run playsound minecraft:entity.generic.explode master @s ~ ~ ~ 3 0.6')
  // contenedor sellado dentro de una jaula: se abre cuando caigan los 3 jefes
  cmd(server, d2ow('fill ' + (x - 2) + ' ' + y + ' ' + (z - 2) + ' ' + (x + 2) + ' ' + (y + 3) + ' ' + (z + 2) + ' minecraft:iron_bars hollow'))
  cmd(server, d2ow('fill ' + (x - 1) + ' ' + y + ' ' + (z - 1) + ' ' + (x + 1) + ' ' + (y + 1) + ' ' + (z + 1) + ' minecraft:green_concrete'))
  cmd(server, d2ow('setblock ' + x + ' ' + (y + 2) + ' ' + z + ' minecraft:redstone_lamp'))
  d2radio(server, '@a', 'Lanzamiento de suministros en el helipuerto. El contenedor está sellado: está protegido por algo... grande.', 'yellow')
}
function d2nbtJefe(j, vida) {
  var nombre = JSON.stringify({ text: j.nombre, color: j.color, bold: true })
  return '{PersistenceRequired:1b,Tags:["copixts_base","copixts_jefe","copixts_jefe_' + j.k + '"],CustomName:\'' + nombre + '\',CustomNameVisible:1b,' +
    'Health:' + vida + 'f,Attributes:[{Name:"minecraft:generic.max_health",Base:' + vida + 'd},{Name:"minecraft:generic.attack_damage",Base:' + j.dano + 'd},' +
    '{Name:"minecraft:generic.armor",Base:' + j.armadura + 'd},{Name:"minecraft:generic.follow_range",Base:56d},{Name:"minecraft:generic.knockback_resistance",Base:0.8d}]}'
}
function d2vidaJefe(server, j) {
  var mult = Math.min(3, 1 + 0.3 * (d2escala(server) - 1))
  return Math.round(j.vida * mult)
}
function d2jefes(server) {
  var s = d2(server)
  s.jefes = []; s.muertos = []; s.tJefes = Date.now()
  for (var i = 0; i < D2_JEFES.length; i++) {
    var j = D2_JEFES[i], vida = d2vidaJefe(server, j), p = d2punto(s, j.pos[0], j.pos[1])
    var ok = cmd(server, d2ow('summon ' + j.id + ' ' + p[0] + ' ' + s.y + ' ' + p[1] + ' ' + d2nbtJefe(j, vida)))
    if (ok <= 0 && j.id != 'minecraft:zombie') {
      console.warn('[Copixts] Día 2: no pude invocar ' + j.id + '; pongo un zombi gigante en su lugar')
      cmd(server, d2ow('summon minecraft:zombie ' + p[0] + ' ' + s.y + ' ' + p[1] + ' ' + d2nbtJefe(j, vida)))
    }
    s.jefes.push(j.k)
    d2reforzarJefe(server, j, vida)
    var barra = 'copixts:d2_' + j.k
    cmd(server, 'bossbar remove ' + barra)
    cmd(server, 'bossbar add ' + barra + ' ' + JSON.stringify({ text: j.nombre, color: j.color, bold: true }))
    cmd(server, 'bossbar set ' + barra + ' color ' + j.barra)
    cmd(server, 'bossbar set ' + barra + ' style notched_10')
    cmd(server, 'bossbar set ' + barra + ' max ' + vida)
    cmd(server, 'bossbar set ' + barra + ' value ' + vida)
  }
  d2guardar(server, s)
  server.scheduleInTicks(10, () => d2reforzarTodos(server))       // por si el mod reescribe la vida al aparecer
  var cerca = 'execute in minecraft:overworld positioned ' + s.x + ' ' + s.y + ' ' + s.z + ' as @a[distance=..160] at @s run '
  cmd(server, cerca + 'playsound minecraft:entity.ravager.roar hostile @s ~ ~ ~ 2 0.5')
  cmd(server, cerca + 'playsound minecraft:entity.wither.ambient hostile @s ~ ~ ~ 1 0.5')
  cmd(server, cerca + 'title @s times 10 80 20')
  cmd(server, cerca + 'title @s subtitle ' + JSON.stringify({ text: 'Mutante Alfa · El Bruto · Caballero Infectado', color: 'gray' }))
  cmd(server, cerca + 'title @s title ' + JSON.stringify({ text: '\u2620 3 JEFES \u2620', color: 'dark_red', bold: true }))
  for (var k = 0; k < D2_JEFES.length; k++) msg(server, '@a', '\u2620 ' + D2_JEFES[k].nombre + ' vigila ' + D2_JEFES[k].zona + '.', D2_JEFES[k].color)
  console.info('[Copixts] Día 2: jefes invocados (escala ' + d2escala(server) + ' jugador(es))')
}
function d2reforzarJefe(server, j, vida) {
  var sel = '@e[tag=copixts_jefe_' + j.k + ',limit=1]'
  cmd(server, d2ow('attribute ' + sel + ' minecraft:generic.max_health base set ' + vida))
  cmd(server, d2ow('data merge entity ' + sel + ' {Health:' + vida + 'f}'))
  cmd(server, d2ow('effect give ' + sel + ' minecraft:glowing 100000 0 true'))           // se ven a través de las paredes (y en el directo)
  cmd(server, d2ow('effect give ' + sel + ' minecraft:fire_resistance 100000 0 true'))
}
function d2reforzarTodos(server) {
  for (var i = 0; i < D2_JEFES.length; i++) d2reforzarJefe(server, D2_JEFES[i], d2vidaJefe(server, D2_JEFES[i]))
}
function d2barras(server, s) {
  for (var i = 0; i < D2_JEFES.length; i++) {
    var j = D2_JEFES[i], barra = 'copixts:d2_' + j.k
    if ((s.muertos || []).indexOf(j.k) >= 0) continue
    cmd(server, 'execute in minecraft:overworld positioned ' + s.x + ' ' + s.y + ' ' + s.z + ' run bossbar set ' + barra + ' players @a[distance=..96]')
    cmd(server, 'execute in minecraft:overworld store result bossbar ' + barra + ' value run data get entity @e[tag=copixts_jefe_' + j.k + ',limit=1] Health')
  }
}
function d2jefeCaido(server, k) {
  var s = d2(server)
  if (!s.jefes || s.jefes.indexOf(k) < 0 || (s.muertos || []).indexOf(k) >= 0) return
  s.muertos = (s.muertos || []).concat([k])
  d2guardar(server, s)
  var j = D2_JEFES.filter(x => x.k == k)[0]
  cmd(server, 'bossbar remove copixts:d2_' + k)
  var quedan = D2_JEFES.length - s.muertos.length
  msg(server, '@a', '\u2620 Cayó ' + j.nombre + '. ' + (quedan > 0 ? 'Quedan ' + quedan + ' jefe(s).' : '¡Los tres jefes han caído!'), 'gold')
  cmd(server, 'execute in minecraft:overworld positioned ' + s.x + ' ' + s.y + ' ' + s.z + ' as @a[distance=..160] at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.8 1')
  console.info('[Copixts] Día 2: cayó ' + j.nombre + ' (quedan ' + quedan + ')')
  if (quedan <= 0) server.scheduleInTicks(60, () => d2asegurar(server))
}

// ---------------- 4) suministros asegurados ----------------
function d2asegurar(server) {
  var s = d2(server)
  if (s.asegurado) return
  s.asegurado = true; s.fase = 'asegurado'; s.tAsegurado = Date.now()
  var x = s.x, y = s.y, z = s.z
  // quienes estaban en la base: se llevan el mérito (etiqueta copixts_dia2 para el día 3)
  var ganadores = jugadores(server).filter(n => elegible(server, n) &&
    cmd(server, 'execute in minecraft:overworld positioned ' + x + ' ' + y + ' ' + z + ' if entity @a[name=' + n + ',distance=..90]') > 0)
  s.ganadores = ganadores
  d2guardar(server, s)
  ganadores.forEach(n => cmd(server, 'tag ' + n + ' add copixts_dia2'))
  D2_JEFES.forEach(j => cmd(server, 'bossbar remove copixts:d2_' + j.k))
  // se abre la jaula y aparecen las cajas: 1 juego (armas + equipo + médico) por cada 3 jugadores que lo lograron (máx. 4)
  cmd(server, d2ow('fill ' + (x - 2) + ' ' + y + ' ' + (z - 2) + ' ' + (x + 2) + ' ' + (y + 3) + ' ' + (z + 2) + ' minecraft:air'))
  var juegos = Math.max(1, Math.min(4, Math.ceil(ganadores.length / 3)))
  var sitios = [[-1, 0], [0, 0], [1, 0], [-1, 1], [0, 1], [1, 1], [-1, -1], [0, -1], [1, -1], [-2, 0], [2, 0], [0, 2]]
  var tablas = ['lanzamiento_armas', 'lanzamiento_equipo', 'lanzamiento_medico']
  for (var i = 0; i < juegos * 3; i++) {
    var p = sitios[i], t = tablas[i % 3]
    cmd(server, d2ow('setblock ' + (x + p[0]) + ' ' + y + ' ' + (z + p[1]) + ' minecraft:' + (t == 'lanzamiento_medico' ? 'barrel[facing=up]' : 'chest[facing=south]') +
      '{LootTable:"copixts:dia2/' + t + '"}'))
  }
  for (var f = 0; f < 5; f++) d2fuegoEn(server, f * 12, x + (f % 3) - 1, y + 1, z + ((f + 1) % 3) - 1)
  d2estatica(server, '@a')
  d2radio(server, '@a', 'Se ha confirmado actividad en la instalación. Los suministros han sido localizados. Buena suerte, supervivientes.')
  titulo(server, '@a', 'SUMINISTROS ASEGURADOS', ganadores.length ? 'Lo lograron: ' + ganadores.join(', ') : 'El contenedor está abierto', 'gold')
  msg(server, '@a', 'El contenedor del helipuerto está abierto: ' + juegos + ' juego(s) de cajas (armas, equipo y médico). Repártanlo bien.', 'yellow')
  // la zona deja de estar cargada a la fuerza dentro de 3 minutos (los zombis que queden se guardan)
  server.scheduleInTicks(3600, () => d2descargar(server))
  console.info('[Copixts] Día 2: suministros asegurados por ' + (ganadores.join(', ') || 'nadie (forzado)') + ', ' + juegos + ' juego(s) de cajas')
}
function d2fuegoEn(server, ticks, x, y, z) {
  server.scheduleInTicks(Math.max(1, ticks), () => cmd(server, d2ow('summon minecraft:firework_rocket ' + x + ' ' + y + ' ' + z +
    ' {LifeTime:30,FireworksItem:{id:"minecraft:firework_rocket",Count:1b,tag:{Fireworks:{Flight:2b,Explosions:[{Type:1b,Flicker:1b,Trail:1b,Colors:[I;16766720,16711680],FadeColors:[I;16777215]}]}}}}')))
}
function d2descargar(server) {
  var s = d2(server)
  if (!s.cargada) return
  s.cargada = false; d2guardar(server, s)
  cmd(server, 'forceload remove ' + (s.x - 56) + ' ' + (s.z - 56) + ' ' + (s.x + 55) + ' ' + (s.z + 55))
}

// ---------------- 5) luna de sangre final (obligatoria) ----------------
function d2alertaLuna(server) {
  var s = d2(server)
  s.lunaAvisada = true; d2guardar(server, s)
  cmd(server, 'execute as @a at @s run playsound orva_alarms:nuclearsiren master @s ~ ~ ~ 0.8 1')
  cmd(server, 'execute as @a at @s run playsound minecraft:entity.elder_guardian.curse master @s ~ ~ ~ 0.7 0.5')
  titulo(server, '@a', '\u26A0 ALERTA MUNDIAL \u26A0', 'Se aproxima una LUNA DE SANGRE. Refúgiense.', 'dark_red')
  d2transmision(server, [
    'ALERTA MUNDIAL: Los sistemas de vigilancia han detectado una alteración atmosférica.',
    'Los infectados están mostrando un comportamiento extremadamente agresivo.',
    'Refúgiense inmediatamente. Se aproxima una LUNA DE SANGRE.'
  ], 60, 'red')
  console.info('[Copixts] Día 2: alerta de luna de sangre final')
}
function d2empezarLuna(server, minutos) {
  var s = d2(server)
  minutos = minutos || s.lunaMin || D2_LUNA_MIN
  s.fase = 'luna'; s.lunaEmpezada = true; s.tLunaFin = Date.now() + minutos * 60000; s.lunaMin = minutos
  d2guardar(server, s)
  // de noche y sin que avance el tiempo mientras dure (nadie puede dormir ni esperar a que amanezca)
  cmd(server, 'time set 13000')
  cmd(server, 'gamerule doDaylightCycle false')
  lunaSangre(server)                                  // de copixts_evento.js: cielo rojo, hordas a todos cada poco, zombis furiosos
  guardar(server, 'copixts_luna_horda_ms', Date.now() + 15000)
  msg(server, '@a', 'La luna de sangre durará unos ' + minutos + ' minutos. Las hordas te encuentran estés donde estés.', 'red')
  console.info('[Copixts] Día 2: LUNA DE SANGRE FINAL (' + minutos + ' min)')
}
function d2acabarLuna(server) {
  var s = d2(server)
  s.fase = 'fin'; s.tFin = Date.now(); d2guardar(server, s)
  cmd(server, 'gamerule doDaylightCycle true')
  cmd(server, 'weather clear')
  cmd(server, 'enhancedcelestials setLunarEvent enhancedcelestials:default')
  cmd(server, 'time set 23200')                         // el reloj de la luna ve que amanece y la termina
  finLuna(server, true)
  server.scheduleInTicks(100, () => {
    var g = s.ganadores || []
    d2estatica(server, '@a')
    d2radio(server, '@a', 'Amanece. Si están escuchando esto... sobrevivieron al segundo día. Mañana será peor. Fin de la transmisión.')
    titulo(server, '@a', 'FIN DEL DÍA 2', g.length ? 'Los suministros fueron para: ' + g.join(', ') : 'Nadie aseguró los suministros', 'gold')
  })
  d2descargar(server)
  console.info('[Copixts] Día 2 terminado. Ganadores de los suministros: ' + ((s.ganadores || []).join(', ') || 'ninguno'))
}

// ---------------- reloj (cada 2 s) ----------------
function d2reloj(server) {
  var s = d2(server), f = s.fase || 'off', ahora = Date.now()
  if (f == 'off' || f == 'fin') return
  // programado: espera la hora de la señal
  if (f == 'programado') { if (s.tSenalProg && ahora >= s.tSenalProg) d2senal(server) }
  else if (f == 'senal' || f == 'llegada') {
    if (!s.m1 && ahora - s.tSenal > 120000) {
      s.m1 = true; d2guardar(server, s)
      d2estatica(server, '@a'); d2radio(server, '@a', 'Se ha confirmado una transmisión de emergencia. Coordenadas recibidas: ' + d2coords(s) + '. Hay suministros militares en la zona.')
    }
    if (!s.m2 && !s.llegada && ahora - s.tSenal > num(server, 'copixts_d2_aviso_min', D2_AVISO_MIN) * 60000) {
      s.m2 = true; d2guardar(server, s)
      d2estatica(server, '@a'); d2radio(server, '@a', 'ATENCIÓN: La señal está perdiendo intensidad. Se detecta una concentración anormal de infectados alrededor de la instalación.', 'gold')
    }
    if (!s.guarnicion && d2cerca(server, s, D2_GUARNICION_RADIO) > 0) d2guarnicion(server, s)
    if (!s.llegada && s.guarnicion && d2cerca(server, s, D2_LLEGADA_RADIO) > 0) d2llegada(server, s)
    if (s.llegada && !s.asegurado && (s.jefes || []).length) {
      d2barras(server, s)
      d2revisarJefes(server, s)
      if (ahora >= (s.proxRefuerzo || 0)) d2refuerzos(server, s)
    }
    if (Number(server.getTickCount()) % 400 < 40 && !s.llegada) d2recordatorio(server, s)
  }
  // luna final (puede llegar en cualquier fase: es obligatoria aunque nadie fuera a la base)
  s = d2(server)
  if (s.tLuna && !s.lunaAvisada && ahora >= s.tLuna - D2_LUNA_AVISO_SEG * 1000) d2alertaLuna(server)
  s = d2(server)
  if (s.tLuna && !s.lunaEmpezada && ahora >= s.tLuna) d2empezarLuna(server, s.lunaMin)
  s = d2(server)
  if (s.fase == 'luna') {
    if (ahora >= s.tLunaFin) { d2acabarLuna(server); return }
    if (!lunaActiva(server)) lunaSangre(server)                          // por si se reinició el servidor
    if (num(server, 'copixts_luna_horda_ms', 0) > ahora + 60000) guardar(server, 'copixts_luna_horda_ms', ahora + 60000)   // hordas cada minuto
    if (horaMC(server) > 17000 || horaMC(server) < 12900) cmd(server, 'time set 13000')
  }
}
function d2recordatorio(server, s) {
  // a cada jugador: a cuántos bloques está la señal (en la barra de acción)
  d2vivos(server).forEach(n => {
    var p = posicionDe(server, n)
    var d = Math.round(Math.sqrt(Math.pow(p[0] - s.x, 2) + Math.pow(p[2] - s.z, 2)))
    cmd(server, 'title ' + n + ' actionbar ' + JSON.stringify({ text: '\uD83D\uDCFB Señal: X ' + s.x + '  Z ' + s.z + '  ·  a ' + d + ' bloques', color: 'green' }))
  })
}
// por si un jefe desaparece sin evento de muerte (se cayó al vacío, /kill raro...): 3 revisiones seguidas sin verlo
function d2revisarJefes(server, s) {
  if (d2cerca(server, s, 48) <= 0) return                                 // sin nadie cerca los chunks pueden no estar cargados
  if (Date.now() - (s.tJefes || 0) < 20000) return
  s.faltan = s.faltan || {}
  var cambio = false
  for (var i = 0; i < D2_JEFES.length; i++) {
    var k = D2_JEFES[i].k
    if ((s.muertos || []).indexOf(k) >= 0) continue
    if (cmd(server, d2ow('execute if entity @e[tag=copixts_jefe_' + k + ']')) > 0) { if (s.faltan[k]) { s.faltan[k] = 0; cambio = true } continue }
    s.faltan[k] = (s.faltan[k] || 0) + 1; cambio = true
  }
  if (cambio) d2guardar(server, s)
  for (var j = 0; j < D2_JEFES.length; j++) if ((s.faltan[D2_JEFES[j].k] || 0) >= 3) d2jefeCaido(server, D2_JEFES[j].k)
}
function d2refuerzos(server, s) {
  s.proxRefuerzo = Date.now() + D2_REFUERZOS_SEG * 1000; d2guardar(server, s)
  if (d2cerca(server, s, 80) <= 0) return
  var n = d2escala(server)
  var vivos = cmd(server, d2ow('execute if entity @e[tag=copixts_base]'))
  var tope = Math.min(60, 25 + 6 * n)
  if (vivos >= tope || !servidorAguanta(server, 'refuerzos base')) return
  var cuantos = Math.min(tope - vivos, Math.min(10, 3 + n))
  var hechos = d2tanda(server, s, cuantos, 30, 46, D2_GUARDIAS)
  if (hechos) cmd(server, 'execute in minecraft:overworld positioned ' + s.x + ' ' + s.y + ' ' + s.z + ' as @a[distance=..100] at @s run playsound minecraft:entity.zombie.ambient hostile @s ~ ~ ~ 1 0.5')
}

// ---------------- programar el día ----------------
function d2programar(server, minSenal, minLuna, durLuna) {
  var s = d2(server), ahora = Date.now()
  if (s.fase == 'off' || s.fase == 'fin' || !s.fase) s.fase = 'programado'
  s.tSenalProg = ahora + Math.max(0, minSenal) * 60000
  s.tLuna = ahora + Math.max(minSenal + 1, minLuna) * 60000
  s.lunaMin = durLuna || D2_LUNA_MIN
  s.lunaAvisada = false; s.lunaEmpezada = false
  d2guardar(server, s)
  console.info('[Copixts] Día 2 programado: señal en ' + minSenal + ' min, luna final en ' + minLuna + ' min (' + s.lunaMin + ' min)')
}
function d2hora(ms) {
  if (!ms) return '-'
  var m = Math.round((ms - Date.now()) / 60000)
  return m <= 0 ? 'ya' : (m >= 60 ? Math.floor(m / 60) + ' h ' + (m % 60) + ' min' : m + ' min')
}
function d2resumen(server) {
  var s = d2(server)
  return [
    'Día 2 - fase: ' + (s.fase || 'off') + ' | base: ' + (s.base ? d2coords(s) + ' (rot ' + s.rot + ')' : 'NO colocada'),
    'Señal: ' + (s.fase == 'programado' ? 'en ' + d2hora(s.tSenalProg) : s.tSenal ? 'enviada' : 'no') + ' | guarnición: ' + (s.guarnicion ? 'sí' : 'no') +
    ' | llegada: ' + (s.llegada ? 'sí' : 'no') + ' | jefes caídos: ' + (s.muertos || []).length + '/' + D2_JEFES.length + ' | asegurado: ' + (s.asegurado ? 'sí (' + (s.ganadores || []).join(', ') + ')' : 'no'),
    'Luna final: ' + (s.tLuna ? (s.lunaEmpezada ? (s.fase == 'luna' ? 'AHORA (acaba en ' + d2hora(s.tLunaFin) + ')' : 'terminada') : 'en ' + d2hora(s.tLuna) + ', dura ' + (s.lunaMin || D2_LUNA_MIN) + ' min') : 'no programada')
  ]
}

// ---------------- eventos ----------------
ServerEvents.tick(event => {
  var server = event.server
  if (Number(server.getTickCount()) % 40 != 0) return
  try { d2reloj(server) } catch (e) { console.error('[Copixts] Día 2 reloj: ' + e) }
})
EntityEvents.death(event => {
  try {
    var e = event.entity, tags = e.getTags()
    for (var i = 0; i < D2_JEFES.length; i++) if (tags.contains('copixts_jefe_' + D2_JEFES[i].k)) d2jefeCaido(event.server, D2_JEFES[i].k)
  } catch (err) { }
})

ServerEvents.commandRegistry(event => {
  var Commands = event.commands, Arguments = event.arguments
  var ok2 = (ctx, f) => { try { f(ctx.source.server) } catch (e) { responder(ctx, 'Error: ' + e) } return 1 }
  var INT = (n) => Commands.argument(n, Arguments.INTEGER.create(event))
  var base = (ctx, rot) => ok2(ctx, s => {
    var n = quien(ctx)
    if (!n) { responder(ctx, 'Usa este comando como jugador, parado donde quieras el centro de la base (el helipuerto).'); return }
    if (!enMundo(s, n)) { responder(ctx, 'Ponte en el mundo del evento (no en la sala de espera).'); return }
    var p = posicionDe(s, n)
    if (d2colocar(s, p[0], p[1], p[2], rot)) responder(ctx, 'Base militar colocada en ' + p.join(' ') + ' (rotación ' + rot + '). La señal llevará a todos aquí. El portón queda al ' + { '0': 'sur', '90': 'oeste', '180': 'norte', '270': 'este' }[String(rot)] + '.')
    else responder(ctx, 'No se pudo colocar (¿está el datapack copixts-evento con base_militar.nbt? Reinicia con 2-INICIAR-SERVIDOR para copiarlo).')
  })
  event.register(Commands.literal('evento')
    .requires(s => s.hasPermission(2))
    .then(Commands.literal('dia2')
      .executes(ctx => ok2(ctx, s => ayudaDia2(ctx)))
      .then(Commands.literal('ayuda').executes(ctx => ok2(ctx, s => ayudaDia2(ctx))))
      .then(Commands.literal('estado').executes(ctx => ok2(ctx, s => d2resumen(s).forEach(l => responder(ctx, l)))))
      .then(Commands.literal('base').executes(ctx => base(ctx, '0'))
        .then(Commands.literal('0').executes(ctx => base(ctx, '0'))).then(Commands.literal('90').executes(ctx => base(ctx, '90')))
        .then(Commands.literal('180').executes(ctx => base(ctx, '180'))).then(Commands.literal('270').executes(ctx => base(ctx, '270'))))
      .then(Commands.literal('base_auto').executes(ctx => ok2(ctx, s => {
        responder(ctx, 'Buscando un sitio en tierra firme a ' + D2_DIST[0] + '-' + D2_DIST[1] + ' bloques del centro...')
        d2buscarSitio(s, 1, bien => responder(ctx, bien ? 'Base colocada en ' + d2coords(d2(s)) + '. Ve a verla con /evento dia2 ir' : 'No encontré sitio. Colócala tú con /evento dia2 base'))
      })))
      .then(Commands.literal('ir').executes(ctx => ok2(ctx, s => {
        var st = d2(s), n = quien(ctx)
        if (!st.base) { responder(ctx, 'Todavía no hay base colocada.'); return }
        if (!esStaff(s, n)) cmd(s, 'tag ' + n + ' add copixts_staff')
        cmd(s, 'execute in minecraft:overworld run tp ' + n + ' ' + st.x + ' ' + (st.y + 1) + ' ' + st.z)
        responder(ctx, 'Estás en la base (como staff: los zombis de la base no cuentan tu presencia). /evento volver para volver.')
      })))
      .then(Commands.literal('senal').executes(ctx => ok2(ctx, s => { d2senal(s); responder(ctx, 'Señal de radio enviada.') })))
      .then(Commands.literal('programar').then(INT('min_senal').then(INT('min_luna')
        .executes(ctx => ok2(ctx, s => {
          d2programar(s, Arguments.INTEGER.getResult(ctx, 'min_senal'), Arguments.INTEGER.getResult(ctx, 'min_luna'), D2_LUNA_MIN)
          d2resumen(s).forEach(l => responder(ctx, l))
        }))
        .then(INT('duracion_luna').executes(ctx => ok2(ctx, s => {
          d2programar(s, Arguments.INTEGER.getResult(ctx, 'min_senal'), Arguments.INTEGER.getResult(ctx, 'min_luna'), Arguments.INTEGER.getResult(ctx, 'duracion_luna'))
          d2resumen(s).forEach(l => responder(ctx, l))
        }))))))
      .then(Commands.literal('sesion').then(INT('horas').executes(ctx => ok2(ctx, s => {
        var h = Math.max(2, Arguments.INTEGER.getResult(ctx, 'horas')), tot = h * 60
        d2programar(s, Math.round(tot / 2), tot - 45, D2_LUNA_MIN)
        responder(ctx, 'Sesión de ' + h + ' h: señal a la mitad (' + Math.round(tot / 2) + ' min), luna de sangre final a los ' + (tot - 45) + ' min (dura ' + D2_LUNA_MIN + ' min). Cierra después con /evento cerrar 10.')
        d2resumen(s).forEach(l => responder(ctx, l))
      }))))
      .then(Commands.literal('jefes').executes(ctx => ok2(ctx, s => {
        var st = d2(s); if (!st.base) { responder(ctx, 'No hay base.'); return }
        if (st.fase != 'llegada') { st.fase = 'llegada'; st.llegada = true; st.guarnicion = true; st.proxRefuerzo = Date.now() + D2_REFUERZOS_SEG * 1000; d2guardar(s, st) }
        d2caeLanzamiento(s); d2jefes(s); responder(ctx, 'Lanzamiento y jefes forzados en la base.')
      })))
      .then(Commands.literal('asegurar').executes(ctx => ok2(ctx, s => { d2asegurar(s); responder(ctx, 'Suministros abiertos a la fuerza.') })))
      .then(Commands.literal('luna_final').executes(ctx => ok2(ctx, s => {
        var st = d2(s); st.tLuna = Date.now() + D2_LUNA_AVISO_SEG * 1000; st.lunaAvisada = false; st.lunaEmpezada = false; st.lunaMin = st.lunaMin || D2_LUNA_MIN
        if (!st.fase || st.fase == 'off' || st.fase == 'fin') st.fase = 'programado'
        d2guardar(s, st); responder(ctx, 'Alerta mundial ya; la luna de sangre final empieza en 1 minuto (' + st.lunaMin + ' min).')
      }))
        .then(INT('minutos').executes(ctx => ok2(ctx, s => {
          var st = d2(s); st.tLuna = Date.now() + D2_LUNA_AVISO_SEG * 1000; st.lunaAvisada = false; st.lunaEmpezada = false; st.lunaMin = Math.max(1, Arguments.INTEGER.getResult(ctx, 'minutos'))
          if (!st.fase || st.fase == 'off' || st.fase == 'fin') st.fase = 'programado'
          d2guardar(s, st); responder(ctx, 'Alerta mundial ya; la luna de sangre final empieza en 1 minuto y dura ' + st.lunaMin + ' min.')
        }))))
      .then(Commands.literal('luna_fin').executes(ctx => ok2(ctx, s => { if (d2fase(s) == 'luna') d2acabarLuna(s); else responder(ctx, 'La luna final no está activa.') })))
      .then(Commands.literal('limpiar').executes(ctx => ok2(ctx, s => {
        var st = d2(s)
        if (st.base) cmd(s, 'forceload add ' + (st.x - 56) + ' ' + (st.z - 56) + ' ' + (st.x + 55) + ' ' + (st.z + 55))
        s.scheduleInTicks(60, () => {
          var n = cmd(s, d2ow('kill @e[tag=copixts_base]'))
          D2_JEFES.forEach(j => cmd(s, 'bossbar remove copixts:d2_' + j.k))
          if (st.base && !st.cargada) cmd(s, 'forceload remove ' + (st.x - 56) + ' ' + (st.z - 56) + ' ' + (st.x + 55) + ' ' + (st.z + 55))
          responder(ctx, 'Borrados ' + n + ' zombis/jefes de la base.')
        })
      })))
      .then(Commands.literal('cancelar').executes(ctx => ok2(ctx, s => {
        var st = d2(s)
        var lunaIba = st.fase == 'luna'
        st.fase = 'off'; st.tSenalProg = 0; st.tLuna = 0; st.lunaAvisada = false; st.lunaEmpezada = false
        d2guardar(s, st)
        D2_JEFES.forEach(j => cmd(s, 'bossbar remove copixts:d2_' + j.k))
        if (lunaIba) { cmd(s, 'gamerule doDaylightCycle true'); finLuna(s, true) }
        d2descargar(s)
        responder(ctx, 'Día 2 cancelado (la base y sus zombis siguen ahí; /evento dia2 limpiar para quitar los zombis).')
      })))
      .then(Commands.literal('reiniciar').executes(ctx => ok2(ctx, s => {
        var st = d2(s), nuevo = { fase: 'off' }
        if (st.base) { nuevo.base = true; nuevo.x = st.x; nuevo.y = st.y; nuevo.z = st.z; nuevo.rot = st.rot }
        d2guardar(s, nuevo); cmd(s, 'tag @a remove copixts_dia2')
        D2_JEFES.forEach(j => cmd(s, 'bossbar remove copixts:d2_' + j.k))
        responder(ctx, 'Día 2 reiniciado (se conserva la base colocada). Para probar otra vez: /evento dia2 senal')
      })))
    ))
})

function ayudaDia2(ctx) {
  [
    '--- DÍA 2: LA SEÑAL DE RADIO ---',
    '/evento dia2 estado  - en qué va (fase, base, jefes, luna final)',
    'PREPARAR: /evento dia2 base [0|90|180|270]  - pone la base militar donde estás (tú = helipuerto) | base_auto  - busca sitio sola',
    '/evento dia2 ir  - te lleva a la base',
    'AUTOMÁTICO: /evento dia2 sesion <horas>  - señal a la mitad y luna final 45 min antes del final',
    '/evento dia2 programar <min_señal> <min_luna> [duración_luna]  - a tu medida (minutos desde ahora)',
    'A MANO: /evento dia2 senal  - transmisión ya | jefes  - fuerza lanzamiento y jefes | asegurar  - abre los suministros',
    '/evento dia2 luna_final [minutos]  - alerta ya y luna en 1 minuto | luna_fin  - la termina',
    '/evento dia2 limpiar  - borra los zombis de la base | cancelar | reiniciar (conserva la base)'
  ].forEach(l => responder(ctx, l))
}
