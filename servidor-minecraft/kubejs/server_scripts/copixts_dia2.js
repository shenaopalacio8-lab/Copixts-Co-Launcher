// =====================================================================================
//  Copixts Co. - DÍA 2: «LA SEÑAL DE RADIO»
//  Una transmisión de emergencia lleva a los jugadores a una BASE MILITAR ABANDONADA de 200 x 200
//  (16 piezas copixts:base_media/t<i>_<j>; también hay una de 400 x 400) llena de infectados y defendida por 3 jefes:
//  MUTANTE ALFA (Mutant Zombie) en la plaza central, EL BRUTO (Spore Brute) en la armería y
//  CABALLERO INFECTADO (Spore Knight) en la zona de cuarentena. Al matarlos se abre el lanzamiento
//  de suministros del helipuerto central. Al final de la sesión: LUNA DE SANGRE OBLIGATORIA.
//  También existe la base pequeña de 72 x 72 (copixts:base_militar): /evento dia2 base_chica
//
//  La horda va POR ZONAS: cada zona (portones, comunicaciones, hangar, cuarteles, armería...) se
//  llena de zombis cuando un jugador se acerca a ella. Así nunca hay cientos de zombis a la vez.
//  Usa funciones de copixts_evento.js (cmd, leer, guardar, msg, titulo, jugadores, elegible,
//  lunaSangre, centro, posicionDe, quien, responder...): los scripts de KubeJS comparten ámbito.
//  Todo se guarda en el mundo (copixts_d2) y va por reloj real: si el servidor se cae, sigue.
//  Comandos: /evento dia2 ...   (ver ayudaDia2 al final)
// =====================================================================================

var D2_AVISO_MIN = 10            // minutos entre la señal y el mensaje 2 (la señal se debilita)
var D2_REFUERZOS_SEG = 45        // mientras vivan los jefes, llegan refuerzos cada 45 s cerca de los jugadores de la base
var D2_LUNA_MIN = 25             // duración por defecto de la luna de sangre final (minutos reales)
var D2_LUNA_AVISO_SEG = 60       // alerta mundial 1 minuto antes de que empiece
var D2_TOPE_ZOMBIS = 90          // nunca más de esto zombis de la base vivos a la vez (se cuenta lo cargado)
// 31/12/2026: con Lootr cada jugador tiene SU contenido en CADA caja (nadie se lleva lo de otro). 1 juego = 3 cajas (armas, equipo, médico)
var D2_JUEGOS_MIN = 9            // siempre al menos 9 juegos = 27 cajas (con 50 jugadores también son 27)
var D2_JUEGOS_MAX = 34           // tope: 102 cajas
function d2juegos(jugando) { return Math.max(D2_JUEGOS_MIN, Math.min(D2_JUEGOS_MAX, Math.ceil(jugando / 6))) }
var D2_TROZO_TICKS = 70          // las bases por piezas se colocan una pieza cada 3,5 s (200x200: 16 piezas ~1 min; 400x400: 25 ~1 min 30 s)

// las dos bases. zonas: centro respecto al helipuerto (sin girar), n = zombis base, r = radio donde salen
var D2_TIPOS = {
  media: {
    nombre: 'base militar 200 x 200', lado: 200, piezas: 'copixts:base_media/t', n: 4, T: 50, dist: [700, 1100], llegada: 105, activar: 50, ganadores: 120,
    zonas: { puerta_norte: { c: [0, -88], n: 5, r: 8 }, puerta_sur: { c: [0, 88], n: 5, r: 8 }, puerta_oeste: { c: [-88, 0], n: 5, r: 8 }, puerta_este: { c: [88, 0], n: 5, r: 8 }, plaza: { c: [0, 0], n: 7, r: 16 }, comunicaciones: { c: [-69, -75], n: 7, r: 18 }, mando: { c: [-29, -72], n: 6, r: 15 }, generadores: { c: [-65, -37], n: 5, r: 14 }, hangar: { c: [40, -73], n: 7, r: 18 }, combustible: { c: [43, -26], n: 6, r: 18 }, cuarteles: { c: [-58, 25], n: 8, r: 22 }, comedor: { c: [-66, 59], n: 6, r: 16 }, patio: { c: [-23, 68], n: 6, r: 18 }, armeria: { c: [29, 24], n: 7, r: 16 }, vehiculos: { c: [30, 51], n: 6, r: 16 }, contenedores: { c: [30, 77], n: 6, r: 16 }, cuarentena: { c: [75, 52], n: 8, r: 20 } },
    jefes: { mutante: { pos: [0, -12], zona: 'la plaza central (helipuerto)' }, bruto: { pos: [29, 24], zona: 'la armería (sureste del centro)' },
      caballero: { pos: [77, 59], zona: 'el laboratorio de la zona de cuarentena (esquina sureste)' } }
  },
  grande: {
    nombre: 'complejo militar 400 x 400', lado: 400, piezas: 'copixts:base_grande/t', n: 5, T: 80, dist: [800, 1200], llegada: 205, activar: 75, ganadores: 230,
    zonas: {
      puerta_norte: { c: [0, -186], n: 6, r: 10 }, puerta_sur: { c: [0, 186], n: 6, r: 10 }, puerta_oeste: { c: [-186, 0], n: 6, r: 10 },
      puerta_este: { c: [186, 0], n: 6, r: 10 }, plaza: { c: [0, 0], n: 8, r: 22 }, comunicaciones: { c: [-123, -144], n: 8, r: 22 },
      mando: { c: [-58, -138], n: 7, r: 20 }, generadores: { c: [-125, -89], n: 5, r: 18 }, hangar: { c: [62, -97], n: 8, r: 22 },
      torre_control: { c: [119, -111], n: 5, r: 16 }, combustible: { c: [141, -48], n: 6, r: 20 }, cuarteles: { c: [-130, 60], n: 9, r: 30 },
      comedor: { c: [-65, 37], n: 6, r: 20 }, patio: { c: [-60, 92], n: 6, r: 25 }, entrenamiento: { c: [-130, 145], n: 6, r: 25 },
      armeria: { c: [52, 40], n: 8, r: 22 }, taller: { c: [120, 37], n: 6, r: 22 }, vehiculos: { c: [122, 82], n: 7, r: 24 },
      contenedores: { c: [60, 147], n: 8, r: 25 }, cuarentena: { c: [142, 142], n: 9, r: 28 }
    },
    jefes: { mutante: { pos: [0, -14], zona: 'la plaza central (helipuerto)' }, bruto: { pos: [52, 40], zona: 'la armería (sureste)' },
      caballero: { pos: [142, 142], zona: 'la zona de cuarentena (esquina sureste)' } }
  },
  chica: {
    nombre: 'base militar 72 x 72', lado: 72, dist: [700, 1100], llegada: 60, activar: 70, ganadores: 90,
    origen: { '0': ['none', -36, -36], '90': ['clockwise_90', 36, -36], '180': ['180', 36, 36], '270': ['counterclockwise_90', -36, 36] },
    zonas: {
      porton: { c: [0, 28], n: 6, r: 6 }, comunicaciones: { c: [0, -16], n: 6, r: 10 }, cuartel: { c: [-22, 1], n: 6, r: 8 },
      armeria: { c: [21, 1], n: 6, r: 8 }, patio: { c: [0, 0], n: 8, r: 28 }, fuera_norte: { c: [0, -46], n: 4, r: 8 },
      fuera_sur: { c: [0, 46], n: 4, r: 8 }, fuera_oeste: { c: [-46, 0], n: 4, r: 8 }, fuera_este: { c: [46, 0], n: 4, r: 8 }
    },
    jefes: { mutante: { pos: [0, -4], zona: 'el helipuerto' }, bruto: { pos: [21, 2], zona: 'la armería (este)' },
      caballero: { pos: [0, 24], zona: 'el portón (sur)' } }
  }
}
var D2_ROT = { '0': 'none', '90': 'clockwise_90', '180': '180', '270': 'counterclockwise_90' }

// guardias normales (todos existen en los mods del servidor)
var D2_GUARDIAS = ['minecraft:zombie', 'minecraft:zombie', 'minecraft:husk', 'spore:inf_human', 'spore:inf_human', 'spore:inf_hazmat',
  'spore:inf_hazmat', 'spore:inf_pillager', 'spore:inf_player', 'spore:inf_villager', 'spore:leaper', 'spore:slasher',
  'undead_revamp2:thebidy', 'undead_revamp2:therabidus', 'undead_revamp2:thehunter', 'undead_revamp2:theswarmer']
// enemigos especiales: 1 (o más con muchos jugadores) en cada zona
var D2_ELITES = ['spore:howler', 'spore:stalker', 'undead_revamp2:theheavy', 'cannibal:cannibal_butcher', 'spore:volatile']
// los tres jefes: vida y daño base (para 1 jugador)
var D2_JEFES = [
  { k: 'mutante', id: 'mutantmonsters:mutant_zombie', nombre: 'Mutante Alfa', color: 'dark_purple', barra: 'purple', vida: 300, dano: 14, armadura: 6 },
  { k: 'bruto', id: 'spore:brute', nombre: 'El Bruto de la Armería', color: 'red', barra: 'red', vida: 220, dano: 11, armadura: 18 },
  { k: 'caballero', id: 'spore:knight', nombre: 'Caballero Infectado', color: 'dark_green', barra: 'green', vida: 160, dano: 9, armadura: 10 }
]

// ---------------- estado ----------------
function d2(server) {
  try { var s = JSON.parse(leer(server, 'copixts_d2', '{}')); return s || {} } catch (e) { return {} }
}
function d2guardar(server, s) { guardar(server, 'copixts_d2', JSON.stringify(s)) }
function d2fase(server) { return d2(server).fase || 'off' }
// estado nuevo que CONSERVA la base colocada y su respaldo del terreno (antes reiniciar/probar perdían el respaldo
// y /evento dia2 borrar dejaba el sitio plano en vez de devolverlo como estaba)
function d2baseDe(s, extra) {
  var n = { fase: 'off' }
  if (s.base) { n.base = true; n.tipo = s.tipo || 'chica'; n.x = s.x; n.y = s.y; n.z = s.z; n.rot = s.rot; n.colocando = s.colocando; n.resp = s.resp || [] }
  n.run = s.run || 0
  if (extra) for (var k in extra) n[k] = extra[k]
  return n
}
function d2tipo(s) { return D2_TIPOS[s.tipo || 'chica'] || D2_TIPOS.chica }   // (bases guardadas antes de tener tipo = la pequeña)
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
// Quién activa la base: cualquiera en SUPERVIVENCIA en el mundo, también el staff (así se puede probar).
// Para mirar sin activar nada: ponerse en espectador o creativo (/evento dia2 ir ya te pone en espectador).
var D2_MEMO = { t: -1, vivos: null }
function d2vivos(server) {          // se pide varias veces por revisión: se calcula una sola vez por tick
  var tk = Number(server.getTickCount())
  if (D2_MEMO.t == tk && D2_MEMO.vivos) return D2_MEMO.vivos
  D2_MEMO.t = tk
  D2_MEMO.vivos = jugadores(server).filter(n => cmd(server, 'execute as ' + n + ' at @s if dimension minecraft:overworld if entity @s[gamemode=survival]') > 0)
  return D2_MEMO.vivos
}
function d2cercaDe(server, x, y, z, radio) {
  return cmd(server, 'execute in minecraft:overworld positioned ' + x + ' ' + y + ' ' + z + ' if entity @a[gamemode=survival,distance=..' + radio + ']')
}
function d2cerca(server, s, radio) { return d2cercaDe(server, s.x, s.y, s.z, radio) }
function d2escala(server) { return Math.max(1, d2vivos(server).length) }
// cada partida lleva su número: los zombis y jefes de una partida anterior que estaban en terreno sin cargar
// se borran solos al cargarse (el 20/12 un Caballero viejo "resucitó" en la partida siguiente)
var D2_RUN = ''
function d2run(s) { return 'copixts_r' + (s.run || 0) }
function d2tags(server) { return 'Tags:["copixts_base","' + d2run(d2(server)) + '"' }
function d2barrasFuera(server) {
  D2_JEFES.forEach(j => cmd(server, 'bossbar remove copixts:d2_' + j.k))
  cmd(server, 'bossbar remove copixts:senal'); cmd(server, 'bossbar remove copixts:senal_cuenta'); SENAL_BARRA_TXT = ''
}
// quita TODO lo de la base (zombis y jefes) sin botín. A los jefes se les borra la marca y se les deja 1 de vida:
// con miles de vida tardaban minutos en morir en el vacío y contaban como "jefe caído" de la partida nueva
function d2quitarTodo(server) {
  D2_JEFES.forEach(j => {
    var sel = '@e[tag=copixts_jefe_' + j.k + ']'
    cmd(server, d2ow('execute as ' + sel + ' run data merge entity @s {Health:1f}'))
    cmd(server, d2ow('tag ' + sel + ' remove copixts_jefe_' + j.k))
  })
  var n = limQuitar(server, 'execute in minecraft:overworld', '@e[tag=copixts_base]')
  D2_JEFES.forEach(j => cmd(server, 'bossbar remove copixts:d2_' + j.k))
  return n
}
// jaula y cajas del helipuerto fuera (17 x 17: con muchos jugadores las cajas ocupan más que la jaula)
function d2vaciarHelipuerto(server, s) {
  if (!s.base) return
  var z = (s.x - 9) + ' ' + (s.z - 9) + ' ' + (s.x + 9) + ' ' + (s.z + 9), r = s.juegos ? 8 : 2
  cmd(server, 'forceload add ' + z)
  server.scheduleInTicks(30, () => {
    cmd(server, d2ow('fill ' + (s.x - r) + ' ' + s.y + ' ' + (s.z - r) + ' ' + (s.x + r) + ' ' + (s.y + 3) + ' ' + (s.z + r) + ' minecraft:air'))
    cmd(server, 'forceload remove ' + z)
  })
}
function d2azar(l) { return l[Math.floor(Math.random() * l.length)] }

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
// VOZ de la radio: sonidos copixts:radio.<nombre> (los reparte el launcher en kubejs/assets/copixts/sounds/radio).
// Voz cansada y con miedo, con interferencias. Quien no los tenga solo ve el texto.
function d2voz(server, nombre, retraso) {
  var c = () => cmd(server, 'execute as @a at @s run playsound copixts:radio.' + nombre + ' master @s ~ ~ ~ 1 1')
  if (retraso) server.scheduleInTicks(retraso, c); else c()
}
// varias líneas con pausas, como una transmisión que entra y se corta
// (el texto va como subtítulos de la voz: sin pitidos propios, la voz ya trae la estática)
function d2transmision(server, lineas, cada, color, inicio, run) {
  for (var i = 0; i < lineas.length; i++) d2lineaEn(server, (inicio || 0) + i * (cada || 50), lineas[i], color, run)
}
function d2lineaEn(server, ticks, texto, color, run) {      // run: si la partida ya acabó, la línea no sale
  server.scheduleInTicks(Math.max(1, ticks), () => { var s = d2(server); if (run && (s.run != run || s.fase == 'terminado' || s.fase == 'off')) return; d2radio(server, '@a', texto, color) })
}


// ---------------- colocar la base ----------------
function d2guardarBase(server, tipo, x, y, z, rot) {
  var s = d2(server)
  s.tipo = tipo; s.x = x; s.y = y; s.z = z; s.rot = String(rot); s.base = true
  if (!s.fase) s.fase = 'off'
  d2guardar(server, s)
}
// árboles altos que sobresalen (por encima de lo que limpia cada pieza)
function d2talarArriba(server, x1, z1, x2, z2, y1, y2) {
  var filtros = ['#minecraft:leaves', '#minecraft:logs']
  for (var f = 0; f < filtros.length; f++)
    for (var a = x1; a <= x2; a += 40)
      for (var b = z1; b <= z2; b += 40)
        cmd(server, d2ow('fill ' + a + ' ' + y1 + ' ' + b + ' ' + Math.min(x2, a + 39) + ' ' + y2 + ' ' + Math.min(z2, b + 39) + ' minecraft:air replace ' + filtros[f]))
}
// BASE PEQUEÑA (72 x 72): una sola estructura
function d2colocarChica(server, x, y, z, rot) {
  var o = D2_TIPOS.chica.origen[String(rot)]
  if (!o) return false
  cmd(server, 'forceload add ' + (x - 40) + ' ' + (z - 40) + ' ' + (x + 39) + ' ' + (z + 39))
  var s0 = d2(server); s0.resp = []; d2guardar(server, s0)
  if (d2cargado(server, x - 40, z - 40, x + 39, z + 39, y)) d2respaldar(server, 'chica', x - 40, z - 40, x + 39, z + 39, y + 4)
  var ok = cmd(server, d2ow('place template copixts:base_militar ' + (x + o[1]) + ' ' + (y - 4) + ' ' + (z + o[2]) + ' ' + o[0]))
  if (ok > 0) { d2talarArriba(server, x - 38, z - 38, x + 37, z + 37, y + 15, y + 30); d2guardarBase(server, 'chica', x, y, z, rot) }
  server.scheduleInTicks(200, () => cmd(server, 'forceload remove ' + (x - 40) + ' ' + (z - 40) + ' ' + (x + 39) + ' ' + (z + 39)))
  if (ok > 0) console.info('[Copixts] Día 2: base pequeña colocada en ' + x + ' ' + y + ' ' + z + ' (rotación ' + rot + ')')
  return ok > 0
}
// BASES POR PIEZAS (200 x 200 en 16 piezas de 50, 400 x 400 en 25 de 80): una pieza cada 3,5 s. En cada una
// primero se prepara el terreno (rellena huecos y agua debajo, quita colinas y árboles encima) y luego se pone.
function d2colocarPiezas(server, tipo, x, y, z, rot, alTerminar) {
  var t = D2_TIPOS[tipo]
  if (!D2_ROT[String(rot)] || !t || !t.piezas) { if (alTerminar) alTerminar(false); return }
  d2guardarBase(server, tipo, x, y, z, rot)
  var s = d2(server); s.colocando = 0; s.resp = []; d2guardar(server, s)
  var total = t.n * t.n
  msg(server, '@a[tag=copixts_staff]', 'Colocando la ' + t.nombre + ' en ' + x + ' ' + y + ' ' + z + ': ' + total + ' piezas, ~' + Math.ceil(total * D2_TROZO_TICKS / 20 / 10) * 10 + ' s. Puede haber algo de lag mientras tanto.', 'gold')
  var k = 0
  for (var i = 0; i < t.n; i++) for (var j = 0; j < t.n; j++) { d2trozoEn(server, k * D2_TROZO_TICKS + 1, tipo, i, j, x, y, z, String(rot), k == total - 1 ? alTerminar : null); k++ }
}
function d2trozoEn(server, ticks, tipo, i, j, x, y, z, rot, alTerminar) {
  server.scheduleInTicks(ticks, () => d2trozo(server, tipo, i, j, x, y, z, rot, alTerminar))
}
function d2trozo(server, tipo, i, j, x, y, z, rot, alTerminar) {
  var t = D2_TIPOS[tipo], m = t.lado / 2, T = t.T, total = t.n * t.n
  // esquinas de la pieza en el mundo (girada alrededor del helipuerto central)
  var a = d2rot(i * T - m, j * T - m, rot), b = d2rot(i * T + T - 1 - m, j * T + T - 1 - m, rot)
  var x1 = x + Math.min(a[0], b[0]), x2 = x + Math.max(a[0], b[0]), z1 = z + Math.min(a[1], b[1]), z2 = z + Math.max(a[1], b[1])
  cmd(server, 'forceload add ' + x1 + ' ' + z1 + ' ' + x2 + ' ' + z2)
  d2cuandoCargado(server, x1, z1, x2, z2, y, 0, cargado => {
    if (!cargado) console.warn('[Copixts] Día 2: la pieza ' + i + '_' + j + ' tardó mucho en cargar; se intenta igual')
    d2respaldar(server, 'p' + i + '_' + j, x1, z1, x2, z2, y)
    for (var qx = x1; qx <= x2; qx += 40) {
      for (var qz = z1; qz <= z2; qz += 40) {
        var ex = Math.min(x2, qx + 39), ez = Math.min(z2, qz + 39)
        cmd(server, d2ow('fill ' + qx + ' ' + y + ' ' + qz + ' ' + ex + ' ' + (y + 19) + ' ' + ez + ' minecraft:air'))          // colinas y árboles
        cmd(server, d2ow('fill ' + qx + ' ' + (y + 20) + ' ' + qz + ' ' + ex + ' ' + (y + 39) + ' ' + ez + ' minecraft:air'))
        cmd(server, d2ow('fill ' + qx + ' ' + (y - 12) + ' ' + qz + ' ' + ex + ' ' + (y - 2) + ' ' + ez + ' minecraft:dirt replace minecraft:air'))   // huecos
        cmd(server, d2ow('fill ' + qx + ' ' + (y - 12) + ' ' + qz + ' ' + ex + ' ' + (y - 2) + ' ' + ez + ' minecraft:dirt replace minecraft:water'))
      }
    }
    d2talarArriba(server, x1, z1, x2, z2, y + 40, y + 60)
    var o = d2rot(i * T - m, j * T - m, rot)
    var orden = 'place template ' + t.piezas + i + '_' + j + ' ' + (x + o[0]) + ' ' + (y - 2) + ' ' + (z + o[1]) + ' ' + D2_ROT[rot]
    var ok = cmd(server, d2ow(orden))
    if (ok <= 0) d2reintentarPieza(server, orden, i + '_' + j, 1)
    var s = d2(server); s.colocando = (s.colocando || 0) + 1; d2guardar(server, s)
    if (s.colocando % 4 == 0) msg(server, '@a[tag=copixts_staff]', 'Base: ' + s.colocando + '/' + total + ' piezas.', 'gray')
    server.scheduleInTicks(ok > 0 ? 20 : 400, () => cmd(server, 'forceload remove ' + x1 + ' ' + z1 + ' ' + x2 + ' ' + z2))
    if (alTerminar) d2esperarPiezas(server, total, 0, () => { console.info('[Copixts] Día 2: ' + t.nombre + ' colocada en ' + x + ' ' + y + ' ' + z); alTerminar(true) })
  })
}
// "Base lista" solo cuando están TODAS (una pieza anterior puede tardar más que la última en cargar)
function d2esperarPiezas(server, total, intento, hacer) {
  server.scheduleInTicks(25, () => {
    if ((d2(server).colocando || 0) >= total || intento > 40) hacer()
    else d2esperarPiezas(server, total, intento + 1, hacer)
  })
}
// espera (hasta ~30 s) a que las 4 esquinas de una zona estén cargadas: en terreno nuevo el mundo tarda en generarse
function d2cargado(server, x1, z1, x2, z2, y) {
  var c = [[x1, z1], [x2, z1], [x1, z2], [x2, z2]]
  for (var n = 0; n < 4; n++) if (cmd(server, 'execute in minecraft:overworld if loaded ' + c[n][0] + ' ' + y + ' ' + c[n][1]) <= 0) return false
  return true
}
function d2cuandoCargado(server, x1, z1, x2, z2, y, intento, hacer) {
  server.scheduleInTicks(intento == 0 ? 30 : 40, () => {
    if (d2cargado(server, x1, z1, x2, z2, y)) hacer(true)
    else if (intento >= 15) hacer(false)
    else d2cuandoCargado(server, x1, z1, x2, z2, y, intento + 1, hacer)
  })
}
function d2reintentarPieza(server, orden, nombre, intento) {
  server.scheduleInTicks(60, () => {
    if (cmd(server, d2ow(orden)) > 0) { console.info('[Copixts] Día 2: pieza ' + nombre + ' puesta al reintento ' + intento); return }
    if (intento < 5) d2reintentarPieza(server, orden, nombre, intento + 1)
    else { console.warn('[Copixts] Día 2: no se pudo poner la pieza ' + nombre); msg(server, '@a[tag=copixts_staff]', 'Base: la pieza ' + nombre + ' no se pudo poner (terreno sin cargar). Prueba /evento dia2 borrar y vuelve a ponerla.', 'red') }
  })
}
// RESPALDO DEL TERRENO: antes de tocar cada trozo se guarda tal cual estaba (en world\generated\copixts\structures\respaldo\)
// para que /evento dia2 borrar lo deje como antes. Si falla, borrar deja el sitio plano.
var D2_RESP_ABAJO = 13, D2_RESP_ALTO = 75
function d2respaldar(server, nombre, x1, z1, x2, z2, y) {
  try {
    var BlockPos = Java.loadClass('net.minecraft.core.BlockPos')
    var mgr = server.getStructureManager(), id = 'copixts:respaldo/' + nombre
    var tpl = mgr.getOrCreate(id)
    tpl.fillFromWorld(server.overworld(), new BlockPos(x1, y - D2_RESP_ABAJO, z1), new BlockPos(x2 - x1 + 1, D2_RESP_ALTO, z2 - z1 + 1), false, null)
    if (!mgr.save(id)) throw 'no se pudo guardar'
    var s = d2(server); s.resp = (s.resp || []).filter(r => r[0] != nombre).concat([[nombre, x1, y - D2_RESP_ABAJO, z1, x2, z2]]); d2guardar(server, s)
    return true
  } catch (err) {
    console.warn('[Copixts] Día 2: sin respaldo del terreno de ' + nombre + ': ' + err)
    return false
  }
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
// busca sola un sitio en tierra firme lejos del centro y pone la base (grande por defecto)
function d2buscarSitio(server, intento, alTerminar, tipo) {
  tipo = tipo || 'media'
  var t = D2_TIPOS[tipo]
  if (intento > 12) { console.warn('[Copixts] Día 2: no encontré sitio para la base tras 12 intentos'); if (alTerminar) alTerminar(false); return }
  var c = centro(server)
  var lim = Math.floor(num(server, 'copixts_borde', BORDE_TAMANO) / 2) - Math.ceil(t.lado / 2) - 40
  var ang = Math.random() * 6.283185307179586
  var dist = t.dist[0] + Math.random() * (t.dist[1] - t.dist[0])
  var x = Math.round(Math.max(-lim, Math.min(lim, c[0] + Math.cos(ang) * dist)))
  var z = Math.round(Math.max(-lim, Math.min(lim, c[1] + Math.sin(ang) * dist)))
  var m = Math.round(t.lado * 0.38), puntos = [[0, 0], [-m, -m], [m, -m], [-m, m], [m, m]]
  puntos.forEach(p => cmd(server, 'forceload add ' + (x + p[0]) + ' ' + (z + p[1])))
  server.scheduleInTicks(100, () => d2probarSitio(server, x, z, puntos, intento, alTerminar, tipo))
}
function d2probarSitio(server, x, z, puntos, intento, alTerminar, tipo) {
  var quitar = () => puntos.forEach(p => cmd(server, 'forceload remove ' + (x + p[0]) + ' ' + (z + p[1])))
  var malo = false, alturas = []
  for (var i = 0; i < puntos.length && !malo; i++) {
    var px = x + puntos[i][0], pz = z + puntos[i][1]
    if (cmd(server, 'execute in minecraft:overworld if biome ' + px + ' 63 ' + pz + ' #minecraft:is_ocean') > 0 ||
      cmd(server, 'execute in minecraft:overworld if biome ' + px + ' 63 ' + pz + ' #minecraft:is_river') > 0) { malo = true; break }
    var h = d2alturaEn(server, px, pz)
    if (h == null || cmd(server, 'execute in minecraft:overworld if block ' + px + ' ' + (h - 1) + ' ' + pz + ' minecraft:water') > 0) { malo = true; break }
    alturas.push(h)
  }
  if (!malo && Math.max.apply(null, alturas) - Math.min.apply(null, alturas) > (tipo == 'chica' ? 12 : 28) && intento < 8) malo = true
  quitar()
  if (malo) { d2buscarSitio(server, intento + 1, alTerminar, tipo); return }
  var y = alturas[0], rot = ['0', '90', '180', '270'][Math.floor(Math.random() * 4)]
  if (tipo != 'chica') d2colocarPiezas(server, tipo, x, y, z, rot, alTerminar)
  else { var ok = d2colocarChica(server, x, y, z, rot); if (alTerminar) alTerminar(ok) }
}

// ---------------- 1) la señal ----------------
function d2senal(server) {
  var s = d2(server)
  if (!s.base) {
    msg(server, '@a[tag=copixts_staff]', 'Día 2: no había base colocada; buscando un sitio y colocando sola la base de 200 x 200 (~1 minuto)...', 'gold')
    d2buscarSitio(server, 1, ok => {
      if (ok) d2senal(server)
      else msg(server, '@a[tag=copixts_staff]', 'Día 2: no pude colocar la base sola. Ponla tú con /evento dia2 base y luego /evento dia2 senal', 'red')
    })
    return
  }
  if (d2tipo(s).piezas && (s.colocando || 0) < d2tipo(s).n * d2tipo(s).n) {
    msg(server, '@a[tag=copixts_staff]', 'La base aún se está colocando (' + (s.colocando || 0) + '/' + d2tipo(s).n * d2tipo(s).n + ' piezas): la señal no salió. Espera a "Base lista" y vuelve a mandarla.', 'red')
    s.fase = 'off'; s.tSenalProg = 0; d2guardar(server, s); return
  }
  s.run = (s.run || 0) + 1; D2_RUN = d2run(s)
  s.fase = 'senal'; s.tSenal = Date.now(); s.m1 = false; s.m2 = false; s.llegada = false; s.zonas = []; s.drop = false
  s.jefes = []; s.muertos = []; s.tJefe = {}; s.faltan = {}; s.asegurado = false; s.ganadores = []
  s.limpiar = false; s.furia = {}; s.vidaJefe = {}; s.lunaHecha = false
  s.st = { inicio: Date.now(), bajas: 0, top: {}, jefes: {}, part: [] }
  d2guardar(server, s)
  d2alarmaRadio(server)
  d2voz(server, 'senal', 60)
  titulo(server, '@a', '\uD83D\uDCFB TRANSMISIÓN DE EMERGENCIA', 'Escucha la radio...', 'dark_green')
  d2transmision(server, [
    'ATENCIÓN, SOBREVIVIENTES.',
    'Hemos interceptado una señal de rescate.',
    'Se ha detectado una transmisión procedente de las coordenadas  X ' + s.x + ' , Z ' + s.z + '.',
    'Hay una instalación con suministros de emergencia. Repetimos: hay suministros disponibles.',
    'Si alguien recibe este mensaje, diríjase a las coordenadas indicadas.',
    'No sabemos cuánto tiempo permanecerán seguros. ...kssshh...'
  ], 100, 'green', 70, s.run)
  server.scheduleInTicks(640, () => {
    if (d2(server).run != s.run || d2fase(server) == 'terminado' || d2fase(server) == 'off') return
    cmd(server, 'tellraw @a ' + JSON.stringify([{ text: '\uD83D\uDCCD Coordenadas de la señal: ', color: 'gold', bold: true },
      { text: d2coords(s), color: 'yellow', bold: true }, { text: '  (base militar abandonada)', color: 'gray' }]))
    titulo(server, '@a', 'X ' + s.x + '   Z ' + s.z, 'Coordenadas de la señal de rescate', 'gold')
  })
  console.info('[Copixts] Día 2: SEÑAL DE RADIO enviada. Base en ' + d2coords(s))
}



// ---------------- 2) la horda por zonas ----------------
function d2summon(server, id, x, z) {
  var nbt = '{PersistenceRequired:1b,' + d2tags(server) + ']}'
  var c = 'execute in minecraft:overworld positioned ' + x + ' 300 ' + z + ' positioned over motion_blocking_no_leaves run summon '
  var ok = cmd(server, c + id + ' ~ ~ ~ ' + nbt)
  if (ok <= 0 && id != 'minecraft:zombie') ok = cmd(server, c + 'minecraft:zombie ~ ~ ~ ' + nbt)
  return ok > 0 ? 1 : 0
}
function d2vivosBase(server) { return cmd(server, d2ow('execute if entity @e[tag=copixts_base]')) }
// llena una zona: n zombis repartidos en su radio + especiales; en tandas de 6 para no dar tirones
function d2llenarZona(server, s, nombre) {
  var z = d2tipo(s).zonas[nombre], n = d2escala(server)
  var cuantos = Math.min(z.n + n, D2_TOPE_ZOMBIS - d2vivosBase(server))
  var elites = Math.min(4, 1 + Math.floor(n / 3))          // con 50-100 jugadores no más de 4 especiales por zona (son los más pesados)
  var p = d2punto(s, z.c[0], z.c[1])
  for (var i = 0; i < cuantos; i += 6) d2tandaZonaEn(server, 1 + (i / 6) * 10, p[0], p[1], z.r, Math.min(6, cuantos - i), D2_GUARDIAS)
  d2tandaZonaEn(server, 5, p[0], p[1], Math.max(4, Math.round(z.r / 2)), elites, D2_ELITES)
  console.info('[Copixts] Día 2: zona ' + nombre + ' (' + cuantos + ' zombis + ' + elites + ' especiales)')
}
function d2tandaZonaEn(server, ticks, x, z, r, cuantos, lista) {
  server.scheduleInTicks(ticks, () => {
    for (var i = 0; i < cuantos; i++) {
      var a = Math.random() * 6.283185307179586, d = Math.random() * r
      d2summon(server, d2azar(lista), Math.round(x + Math.cos(a) * d), Math.round(z + Math.sin(a) * d))
    }
  })
}
// cada 2 s: las zonas con un jugador cerca que aún no tienen horda (máx. 2 por vez)
function d2revisarZonas(server, s) {
  var t = d2tipo(s), hechas = s.zonas || [], nuevas = 0
  if (d2vivosBase(server) >= D2_TOPE_ZOMBIS) return
  var nombres = Object.keys(t.zonas)
  for (var i = 0; i < nombres.length && nuevas < 2; i++) {
    var k = nombres[i]
    if (hechas.indexOf(k) >= 0) continue
    var p = d2punto(s, t.zonas[k].c[0], t.zonas[k].c[1])
    if (d2cercaDe(server, p[0], s.y, p[1], t.activar) <= 0) continue
    hechas.push(k); nuevas++
    s.zonas = hechas; d2guardar(server, s)
    d2llenarZona(server, s, k)
    if (hechas.length == 1) cmd(server, 'execute in minecraft:overworld positioned ' + p[0] + ' ' + s.y + ' ' + p[1] + ' as @a[distance=..120] at @s run playsound minecraft:entity.zombie_villager.converted hostile @s ~ ~ ~ 1 0.5')
  }
}

// ---------------- 3) llegada, lanzamiento y jefes ----------------
function d2llegada(server, s) {
  s.llegada = true; s.fase = 'llegada'; s.tLlegada = Date.now(); s.proxRefuerzo = Date.now() + D2_REFUERZOS_SEG * 1000
  d2guardar(server, s)
  d2voz(server, 'llegada')
  d2radio(server, '@a', 'Han llegado a la zona de operaciones. La instalación sigue activa, pero algo ha salido mal. Mantengan la formación.')
  titulo(server, '@a', 'ZONA DE OPERACIONES', 'Los suministros están en el helipuerto central', 'gold')
  var t = d2tipo(s)
  D2_JEFES.forEach(j => { var p = d2punto(s, t.jefes[j.k].pos[0], t.jefes[j.k].pos[1]); msg(server, '@a', '\u2620 Se detecta algo enorme en ' + t.jefes[j.k].zona + ' (X ' + p[0] + ', Z ' + p[1] + ').', j.color) })
}
function d2caeLanzamiento(server) {
  var s = d2(server), x = s.x, y = s.y, z = s.z
  s.drop = true; d2guardar(server, s)
  cmd(server, 'execute in minecraft:overworld positioned ' + x + ' ' + y + ' ' + z + ' as @a[distance=..200] at @s run playsound minecraft:item.elytra.flying master @s ~ ~30 ~ 3 0.6')
  server.scheduleInTicks(110, () => {
    var ya = d2(server); if (ya.run != s.run || ya.asegurado || ya.fase == 'terminado' || ya.fase == 'off') return     // la jaula no cae sobre las cajas ya abiertas
    cmd(server, d2ow('particle minecraft:explosion_emitter ' + x + ' ' + (y + 1) + ' ' + z + ' 1 1 1 0 2 force'))
    cmd(server, d2ow('particle minecraft:campfire_signal_smoke ' + x + ' ' + (y + 2) + ' ' + z + ' 1 3 1 0.02 60 force'))
    cmd(server, 'execute in minecraft:overworld positioned ' + x + ' ' + y + ' ' + z + ' as @a[distance=..200] at @s run playsound minecraft:entity.generic.explode master @s ~ ~ ~ 3 0.6')
    // contenedor sellado dentro de una jaula: se abre cuando caigan los 3 jefes
    cmd(server, d2ow('fill ' + (x - 2) + ' ' + y + ' ' + (z - 2) + ' ' + (x + 2) + ' ' + (y + 3) + ' ' + (z + 2) + ' minecraft:iron_bars hollow'))
    cmd(server, d2ow('fill ' + (x - 1) + ' ' + y + ' ' + (z - 1) + ' ' + (x + 1) + ' ' + (y + 1) + ' ' + (z + 1) + ' minecraft:green_concrete'))
    cmd(server, d2ow('setblock ' + x + ' ' + (y + 2) + ' ' + z + ' minecraft:redstone_lamp'))
    d2voz(server, 'lanzamiento')
    d2radio(server, '@a', 'Lanzamiento de suministros en el helipuerto. El contenedor está sellado: no se abrirá hasta que caigan los tres jefes.', 'yellow')
  })
}
function d2nbtJefe(server, j, vida) {
  var nombre = JSON.stringify({ text: j.nombre, color: j.color, bold: true })
  // Lives:0 = el Mutant Zombie no resucita (normalmente revive hasta 3 veces si no se le quema)
  return '{PersistenceRequired:1b,' + (j.k == 'mutante' ? 'Lives:0,' : '') + d2tags(server) + ',"copixts_jefe","copixts_jefe_' + j.k + '"],CustomName:\'' + nombre + '\',CustomNameVisible:1b,' +
    'Health:' + vida + 'f,Attributes:[{Name:"minecraft:generic.max_health",Base:' + vida + 'd},{Name:"minecraft:generic.attack_damage",Base:' + j.dano + 'd},' +
    '{Name:"minecraft:generic.armor",Base:' + j.armadura + 'd},{Name:"minecraft:generic.follow_range",Base:56d},{Name:"minecraft:generic.knockback_resistance",Base:0.8d}]}'
}
// +30 % de vida por cada jugador más, hasta x8 (antes x3: con 50-100 jugadores los jefes caían en segundos)
function d2vidaJefe(server, j) { return Math.round(j.vida * senalCfg('jefes_vida_x', 1) * Math.min(senalCfg('jefes_vida_max_x', 8), 1 + 0.3 * (d2escala(server) - 1))) }
// cada jefe aparece cuando un jugador se acerca a su zona
function d2sacarJefe(server, k) {
  var s = d2(server), j = D2_JEFES.filter(x => x.k == k)[0], t = d2tipo(s)
  if (!j || (s.jefes || []).indexOf(k) >= 0) return
  var vida = d2vidaJefe(server, j), p = d2punto(s, t.jefes[k].pos[0], t.jefes[k].pos[1])
  var ok = cmd(server, d2ow('summon ' + j.id + ' ' + p[0] + ' ' + s.y + ' ' + p[1] + ' ' + d2nbtJefe(server, j, vida)))
  if (ok <= 0) { console.warn('[Copixts] Día 2: no pude invocar ' + j.id + '; pongo un zombi en su lugar'); cmd(server, d2ow('summon minecraft:zombie ' + p[0] + ' ' + s.y + ' ' + p[1] + ' ' + d2nbtJefe(server, j, vida))) }
  s.jefes = (s.jefes || []).concat([k]); s.tJefe = s.tJefe || {}; s.tJefe[k] = Date.now(); s.vidaJefe = s.vidaJefe || {}; s.vidaJefe[k] = vida
  d2guardar(server, s)
  d2reforzarJefe(server, j, vida)
  server.scheduleInTicks(10, () => d2reforzarJefe(server, j, vida))      // por si el mod reescribe la vida al aparecer
  var barra = 'copixts:d2_' + j.k
  cmd(server, 'bossbar remove ' + barra)
  cmd(server, 'bossbar add ' + barra + ' ' + JSON.stringify({ text: j.nombre, color: j.color, bold: true }))
  cmd(server, 'bossbar set ' + barra + ' color ' + j.barra)
  cmd(server, 'bossbar set ' + barra + ' style notched_10')
  cmd(server, 'bossbar set ' + barra + ' max ' + vida)
  cmd(server, 'bossbar set ' + barra + ' value ' + vida)
  var cerca = 'execute in minecraft:overworld positioned ' + p[0] + ' ' + s.y + ' ' + p[1] + ' as @a[distance=..90] at @s run '
  cmd(server, cerca + 'playsound minecraft:entity.ravager.roar hostile @s ~ ~ ~ 2 0.5')
  cmd(server, cerca + 'title @s times 10 70 20')
  cmd(server, cerca + 'title @s subtitle ' + JSON.stringify({ text: 'Jefe de ' + t.jefes[k].zona, color: 'gray' }))
  cmd(server, cerca + 'title @s title ' + JSON.stringify({ text: '\u2620 ' + j.nombre.toUpperCase(), color: j.color, bold: true }))
  msg(server, '@a', '\u2620 ' + j.nombre + ' ha despertado en ' + t.jefes[k].zona + ' (X ' + p[0] + ', Z ' + p[1] + ').', j.color)
  console.info('[Copixts] Día 2: jefe ' + j.nombre + ' (' + vida + ' de vida)')
}
function d2reforzarJefe(server, j, vida) {
  var sel = '@e[tag=copixts_jefe_' + j.k + ',limit=1]'
  cmd(server, d2ow('attribute ' + sel + ' minecraft:generic.max_health base set ' + vida))
  cmd(server, d2ow('data merge entity ' + sel + ' {Health:' + vida + 'f}'))
  cmd(server, d2ow('effect give ' + sel + ' minecraft:glowing 100000 0 true'))           // se ven a través de las paredes (y en el directo)
  cmd(server, d2ow('effect give ' + sel + ' minecraft:fire_resistance 100000 0 true'))
  if (j.k == 'mutante') cmd(server, d2ow('data merge entity ' + sel + ' {Lives:0}'))
}
function d2revisarJefesNuevos(server, s) {
  var t = d2tipo(s)
  for (var i = 0; i < D2_JEFES.length; i++) {
    var k = D2_JEFES[i].k
    if ((s.jefes || []).indexOf(k) >= 0) continue
    var p = d2punto(s, t.jefes[k].pos[0], t.jefes[k].pos[1])
    var radio = k == 'mutante' ? 55 : t.activar + 20
    if (d2cercaDe(server, p[0], s.y, p[1], radio) > 0) {
      if (k == 'mutante' && !s.drop) d2caeLanzamiento(server)
      d2sacarJefe(server, k)
      return
    }
  }
  // los demás jefes ya cayeron y este no ha despertado (nadie llegó a su zona): despierta solo y se avisa dónde está
  var muertos = (s.muertos || []).length, vivos = (s.jefes || []).length - muertos
  if (s.llegada && vivos == 0 && muertos > 0 && !s.despertando) {
    for (var j = 0; j < D2_JEFES.length; j++) {
      if ((s.jefes || []).indexOf(D2_JEFES[j].k) < 0) { s.despertando = true; d2guardar(server, s); d2sacarJefeSeguro(server, D2_JEFES[j].k); return }
    }
  }
}
// saca un jefe aunque su zona no esté cargada (la carga un momento)
function d2sacarJefeSeguro(server, k) {
  var s = d2(server), t = d2tipo(s), p = d2punto(s, t.jefes[k].pos[0], t.jefes[k].pos[1])
  cmd(server, 'forceload add ' + p[0] + ' ' + p[1])
  server.scheduleInTicks(40, () => {
    var ya = d2(server); if (ya.run != s.run || (ya.fase != 'senal' && ya.fase != 'llegada') || ya.asegurado) return   // se finalizó mientras tanto
    if (k == 'mutante' && !d2(server).drop) d2caeLanzamiento(server)
    d2sacarJefe(server, k)
    var s2 = d2(server); s2.despertando = false; d2guardar(server, s2)
    msg(server, '@a', '\u2620 Falta un jefe: ve a X ' + p[0] + ', Z ' + p[1] + ' (' + t.jefes[k].zona + '). Brilla a través de las paredes.', 'red')
  })
  server.scheduleInTicks(200, () => cmd(server, 'forceload remove ' + p[0] + ' ' + p[1]))
}
function d2barras(server, s) {
  for (var i = 0; i < D2_JEFES.length; i++) {
    var j = D2_JEFES[i], barra = 'copixts:d2_' + j.k
    if ((s.jefes || []).indexOf(j.k) < 0 || (s.muertos || []).indexOf(j.k) >= 0) continue
    cmd(server, 'execute in minecraft:overworld as @e[tag=copixts_jefe_' + j.k + ',limit=1] at @s run bossbar set ' + barra + ' players @a[distance=..80]')
    cmd(server, 'execute in minecraft:overworld store result bossbar ' + barra + ' value run data get entity @e[tag=copixts_jefe_' + j.k + ',limit=1] Health')
    d2revisarFuria(server, s, j)
  }
}
// FURIA: al bajar de la mitad de vida el jefe se enfurece (más rápido y fuerte) y llama a 4 infectados. Una vez.
function d2revisarFuria(server, s, j) {
  if ((s.furia || {})[j.k]) return
  cmd(server, 'scoreboard objectives add copixts_pos dummy')
  if (cmd(server, 'execute in minecraft:overworld store result score #hp_' + j.k + ' copixts_pos run data get entity @e[tag=copixts_jefe_' + j.k + ',limit=1] Health') <= 0) return
  var sb = server.getScoreboard(), hp = Number(sb.getOrCreatePlayerScore('#hp_' + j.k, sb.getObjective('copixts_pos')).getScore())
  var max = (s.vidaJefe || {})[j.k] || j.vida
  if (hp <= 0 || hp > max * 0.5) return
  s.furia = s.furia || {}; s.furia[j.k] = true; d2guardar(server, s)
  var sel = '@e[tag=copixts_jefe_' + j.k + ',limit=1]'
  cmd(server, d2ow('effect give ' + sel + ' minecraft:speed 100000 1 true'))
  cmd(server, d2ow('effect give ' + sel + ' minecraft:strength 100000 1 true'))
  var a = 'execute in minecraft:overworld as ' + sel + ' at @s run '
  for (var i = 0; i < 4; i++) {
    var dx = [4, -4, 0, 0][i], dz = [0, 0, 4, -4][i]
    cmd(server, a + 'summon ' + d2azar(D2_GUARDIAS) + ' ~' + dx + ' ~ ~' + dz + ' {PersistenceRequired:1b,' + d2tags(server) + ']}')
  }
  cmd(server, a + 'playsound minecraft:entity.ravager.roar hostile @a[distance=..60] ~ ~ ~ 2 0.7')
  cmd(server, a + 'title @a[distance=..60] actionbar ' + JSON.stringify({ text: '\u2620 ' + j.nombre + ' SE ENFURECE \u2620', color: 'dark_red', bold: true }))
  console.info('[Copixts] Día 2: ' + j.nombre + ' enfurecido (' + hp + '/' + max + ')')
}
// por si un jefe desaparece sin evento de muerte (vacío, /kill raro...): 3 revisiones seguidas sin verlo con alguien cerca
function d2revisarJefes(server, s) {
  var t = d2tipo(s), cambio = false
  s.faltan = s.faltan || {}
  for (var i = 0; i < D2_JEFES.length; i++) {
    var k = D2_JEFES[i].k
    if ((s.jefes || []).indexOf(k) < 0 || (s.muertos || []).indexOf(k) >= 0) continue
    if (Date.now() - ((s.tJefe || {})[k] || 0) < 20000) continue
    var p = d2punto(s, t.jefes[k].pos[0], t.jefes[k].pos[1])
    if (d2cercaDe(server, p[0], s.y, p[1], 40) <= 0) continue
    if (cmd(server, d2ow('execute if entity @e[tag=copixts_jefe_' + k + ']')) > 0) { if (s.faltan[k]) { s.faltan[k] = 0; cambio = true } continue }
    s.faltan[k] = (s.faltan[k] || 0) + 1; cambio = true
  }
  if (cambio) d2guardar(server, s)
  for (var j = 0; j < D2_JEFES.length; j++) if ((s.faltan[D2_JEFES[j].k] || 0) >= 3) d2jefeCaido(server, D2_JEFES[j].k)
}
// refuerzos alrededor de un jugador que esté dentro de la base (ahí los chunks sí están cargados)
function d2refuerzos(server, s) {
  s.proxRefuerzo = Date.now() + D2_REFUERZOS_SEG * 1000; d2guardar(server, s)
  var t = d2tipo(s), n = d2escala(server)
  var dentro = d2vivos(server).filter(j => cmd(server, 'execute in minecraft:overworld positioned ' + s.x + ' ' + s.y + ' ' + s.z + ' if entity @a[name=' + j + ',distance=..' + t.llegada + ']') > 0)
  if (!dentro.length) return
  var vivos = d2vivosBase(server), tope = Math.min(D2_TOPE_ZOMBIS, 35 + 8 * n)
  if (vivos >= tope || !servidorAguanta(server, 'refuerzos base')) return
  var quien_ = d2azar(dentro), cuantos = Math.min(tope - vivos, Math.min(10, 3 + n))
  for (var i = 0; i < cuantos; i++) {
    var a = (6.283185307179586 * i) / cuantos, r = 18 + Math.random() * 10
    cmd(server, 'execute as ' + quien_ + ' at @s positioned ~' + Math.round(Math.cos(a) * r) + ' ~ ~' + Math.round(Math.sin(a) * r) +
      ' positioned over motion_blocking_no_leaves run summon ' + d2azar(D2_GUARDIAS) + ' ~ ~ ~ {PersistenceRequired:1b,' + d2tags(server) + ']}')
  }
  cmd(server, 'execute as ' + quien_ + ' at @s run playsound minecraft:entity.zombie.ambient hostile @a[distance=..40] ~ ~ ~ 1 0.5')
}

function d2jefeCaido(server, k) {
  var s = d2(server)
  if (!s.jefes || s.jefes.indexOf(k) < 0 || (s.muertos || []).indexOf(k) >= 0) return
  if (s.fase != 'senal' && s.fase != 'llegada') return          // al limpiar/finalizar no cuenta como jefe caído
  s.muertos = (s.muertos || []).concat([k]); s.tUltimoJefe = Date.now()
  d2guardar(server, s)
  var j = D2_JEFES.filter(x => x.k == k)[0]
  cmd(server, 'bossbar remove copixts:d2_' + k)
  var quedan = D2_JEFES.length - s.muertos.length
  msg(server, '@a', '\u2620 Cayó ' + j.nombre + '. ' + (quedan > 0 ? 'Quedan ' + quedan + ' jefe(s).' : '¡Los tres jefes han caído!'), 'gold')
  cmd(server, 'execute in minecraft:overworld positioned ' + s.x + ' ' + s.y + ' ' + s.z + ' as @a[distance=..260] at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.8 1')
  console.info('[Copixts] Día 2: cayó ' + j.nombre + ' (quedan ' + quedan + ')')
  if (j.k == 'mutante') { server.scheduleInTicks(160, () => d2verificarMuerte(server, 'mutante')); server.scheduleInTicks(420, () => d2verificarMuerte(server, 'mutante')) }
  if (quedan <= 0) server.scheduleInTicks(440, () => d2comprobarYAsegurar(server))   // ~22 s: da tiempo a ver si el Mutante resucita
}
// el Mutant Zombie puede "morir" y levantarse otra vez: si sigue ahí con vida, no cuenta como muerto
function d2jefeSigueVivo(server, k) {
  cmd(server, 'scoreboard objectives add copixts_pos dummy')
  if (cmd(server, 'execute in minecraft:overworld store result score #vivo_' + k + ' copixts_pos run data get entity @e[tag=copixts_jefe_' + k + ',limit=1] Health') <= 0) return false
  var sb = server.getScoreboard()
  return Number(sb.getOrCreatePlayerScore('#vivo_' + k, sb.getObjective('copixts_pos')).getScore()) > 0
}
function d2verificarMuerte(server, k) {
  var s = d2(server)
  if (s.asegurado || (s.muertos || []).indexOf(k) < 0 || !d2jefeSigueVivo(server, k)) return false
  s.muertos = s.muertos.filter(x => x != k); d2guardar(server, s)
  var j = D2_JEFES.filter(x => x.k == k)[0], vida = (s.vidaJefe || {})[k] || j.vida
  cmd(server, d2ow('data merge entity @e[tag=copixts_jefe_' + k + ',limit=1] {Lives:0}'))
  var barra = 'copixts:d2_' + k
  cmd(server, 'bossbar add ' + barra + ' ' + JSON.stringify({ text: j.nombre, color: j.color, bold: true }))
  cmd(server, 'bossbar set ' + barra + ' color ' + j.barra); cmd(server, 'bossbar set ' + barra + ' max ' + vida)
  msg(server, '@a', '\u2620 ¡' + j.nombre + ' se ha vuelto a levantar! Esta vez no podrá resucitar: remátenlo.', 'dark_red')
  console.info('[Copixts] Día 2: ' + j.nombre + ' resucitó; se le quitan las resurrecciones')
  return true
}
function d2comprobarYAsegurar(server) {
  var revivio = false
  D2_JEFES.forEach(j => { if (d2verificarMuerte(server, j.k)) revivio = true })
  if (revivio || (d2(server).muertos || []).length < D2_JEFES.length) return    // alguno se levantó: aún no hay recompensa
  d2asegurar(server)
}

// ---------------- 4) suministros asegurados ----------------
function d2asegurar(server) {
  var s = d2(server)
  if (s.asegurado) return
  s.asegurado = true; s.fase = 'asegurado'; s.tAsegurado = Date.now()
  var x = s.x, y = s.y, z = s.z
  // quienes estaban en la base: se llevan el mérito (etiqueta copixts_dia2 para el día 3)
  var ganadores = d2vivos(server).filter(n =>
    cmd(server, 'execute in minecraft:overworld positioned ' + x + ' ' + y + ' ' + z + ' if entity @a[name=' + n + ',distance=..' + d2tipo(s).ganadores + ']') > 0)
  s.ganadores = ganadores
  d2guardar(server, s)
  ganadores.forEach(n => cmd(server, 'tag ' + n + ' add copixts_dia2'))
  D2_JEFES.forEach(j => cmd(server, 'bossbar remove copixts:d2_' + j.k))
  // se abre la jaula y aparecen las cajas: 1 juego (armas + equipo + médico) por cada 6 jugadores que estén JUGANDO, mínimo 9 juegos (27 cajas)
  // el evento (en supervivencia, no solo los de la base), para 50-100 personas: hasta D2_JUEGOS_MAX juegos, en filas
  // sobre el helipuerto (17 x 17). El helipuerto se carga a la fuerza antes (si no, las cajas no se ponían).
  var jugando = Math.max(ganadores.length, d2vivos(server).length)
  var juegos = d2juegos(jugando)
  s.juegos = juegos; s.jugandoAlAsegurar = jugando; d2guardar(server, s)
  cmd(server, 'forceload add ' + (x - 9) + ' ' + (z - 9) + ' ' + (x + 9) + ' ' + (z + 9))
  server.scheduleInTicks(40, () => d2ponerCajas(server, 1))
  for (var f = 0; f < 5; f++) d2fuegoEn(server, f * 12, x + (f % 3) - 1, y + 1, z + ((f + 1) % 3) - 1)
  d2voz(server, 'asegurado', 40)
  d2radio(server, '@a', 'Se ha confirmado actividad en la instalación. Los suministros han sido localizados. Buena suerte, supervivientes.')
  titulo(server, '@a', 'SUMINISTROS ASEGURADOS', ganadores.length ? 'Lo lograron: ' + ganadores.join(', ') : 'El contenedor está abierto', 'gold')
  msg(server, '@a', 'El contenedor del helipuerto está abierto: ' + juegos * 3 + ' cajas (armas, equipo y médico) en el helipuerto central. Hay para TODOS: en cada caja cada jugador tiene su propia recompensa, nadie le quita la suya a otro.', 'yellow')
  console.info('[Copixts] Día 2: suministros asegurados por ' + (ganadores.join(', ') || 'nadie (forzado)') + ', ' + juegos + ' juego(s) de cajas')
}
function d2ponerCajas(server, intento) {
  var s = d2(server), x = s.x, y = s.y, z = s.z, juegos = s.juegos || 1
  cmd(server, d2ow('fill ' + (x - 8) + ' ' + y + ' ' + (z - 8) + ' ' + (x + 8) + ' ' + (y + 3) + ' ' + (z + 8) + ' minecraft:air'))
  var sitios = d2sitiosCajas()
  var tablas = ['lanzamiento_armas', 'lanzamiento_equipo', 'lanzamiento_medico'], puestas = 0
  for (var i = 0; i < juegos * 3; i++) {
    var p = sitios[i], t = tablas[i % 3]
    puestas += cmd(server, d2ow('setblock ' + (x + p[0]) + ' ' + y + ' ' + (z + p[1]) + ' minecraft:' + (t == 'lanzamiento_medico' ? 'barrel[facing=up]' : 'chest[facing=south]') +
      '{LootTable:"copixts:dia2/' + t + '"}')) > 0 ? 1 : 0
  }
  if (puestas < juegos * 3 && intento < 6) {                     // aún sin cargar: reintentar
    console.warn('[Copixts] Día 2: cajas puestas ' + puestas + '/' + juegos * 3 + ', reintento ' + intento)
    server.scheduleInTicks(60, () => d2ponerCajas(server, intento + 1)); return
  }
  console.info('[Copixts] Día 2: ' + puestas + ' cajas de suministros puestas en el helipuerto (' + x + ' ' + y + ' ' + z + ')')
  if (puestas < juegos * 3) msg(server, '@a[tag=copixts_staff]', 'OJO: solo se pusieron ' + puestas + ' cajas en el helipuerto. Usa /evento dia2 cajas para volver a ponerlas.', 'red')
  server.scheduleInTicks(200, () => cmd(server, 'forceload remove ' + (x - 9) + ' ' + (z - 9) + ' ' + (x + 9) + ' ' + (z + 9)))
}
// sitios de las cajas sobre el helipuerto (17 x 17): filas separadas por un pasillo, de dentro hacia fuera.
// 9 filas x 17 = 153 sitios (D2_JUEGOS_MAX 34 juegos = 102 cajas para 100 jugadores)
function d2sitiosCajas() {
  var l = []
  for (var dz = -8; dz <= 8; dz += 2) for (var dx = -8; dx <= 8; dx++) l.push([dx, dz])
  l.sort((a, b) => (Math.abs(a[0]) + Math.abs(a[1]) * 1.5) - (Math.abs(b[0]) + Math.abs(b[1]) * 1.5))
  return l
}
function d2fuegoEn(server, ticks, x, y, z) {
  server.scheduleInTicks(Math.max(1, ticks), () => cmd(server, d2ow('summon minecraft:firework_rocket ' + x + ' ' + y + ' ' + z +
    ' {LifeTime:30,FireworksItem:{id:"minecraft:firework_rocket",Count:1b,tag:{Fireworks:{Flight:2b,Explosions:[{Type:1b,Flicker:1b,Trail:1b,Colors:[I;16766720,16711680],FadeColors:[I;16777215]}]}}}}')))
}

// ---------------- 5) luna de sangre final (obligatoria) ----------------
function d2alertaLuna(server) {
  var s = d2(server)
  s.lunaAvisada = true; d2guardar(server, s)
  cmd(server, 'execute as @a at @s run playsound orva_alarms:nuclearsiren master @s ~ ~ ~ 0.8 1')
  cmd(server, 'execute as @a at @s run playsound minecraft:entity.elder_guardian.curse master @s ~ ~ ~ 0.7 0.5')
  titulo(server, '@a', '\u26A0 ALERTA MUNDIAL \u26A0', 'Se aproxima una LUNA DE SANGRE. Refúgiense.', 'dark_red')
  d2voz(server, 'luna', 50)
  d2transmision(server, [
    'ALERTA MUNDIAL: Los sistemas de vigilancia han detectado una alteración atmosférica.',
    'Los infectados están mostrando un comportamiento extremadamente agresivo.',
    'Refúgiense inmediatamente. Se aproxima una LUNA DE SANGRE.'
  ], 130, 'red', 60)
  console.info('[Copixts] Día 2: alerta de luna de sangre final')
}
function d2empezarLuna(server, minutos) {
  var s = d2(server)
  minutos = minutos || s.lunaMin || D2_LUNA_MIN
  s.lunaFinal = true; s.lunaEmpezada = true; s.tLunaFin = Date.now() + minutos * 60000; s.lunaMin = minutos   // la base sigue funcionando durante la luna
  d2guardar(server, s)
  // de noche y sin que avance el tiempo mientras dure (nadie puede dormir ni esperar a que amanezca)
  cmd(server, 'time set 13000')
  tiempoCorre(server, false)
  lunaSangre(server)                                  // de copixts_evento.js: cielo rojo, hordas a todos cada poco, zombis furiosos
  guardar(server, 'copixts_luna_horda_ms', Date.now() + 15000)
  msg(server, '@a', 'La luna de sangre durará unos ' + minutos + ' minutos. Las hordas te encuentran estés donde estés (cada 2 minutos).', 'red')
  console.info('[Copixts] Día 2: LUNA DE SANGRE FINAL (' + minutos + ' min)')
}
function d2acabarLuna(server) {
  var s = d2(server)
  s.lunaFinal = false; s.lunaHecha = true; s.tFin = Date.now(); d2guardar(server, s)
  tiempoCorre(server, true)
  cmd(server, 'weather clear')
  cmd(server, 'enhancedcelestials setLunarEvent enhancedcelestials:default')
  cmd(server, 'time set 23200')                         // el reloj de la luna ve que amanece y la termina
  finLuna(server, true)
  server.scheduleInTicks(100, () => {
    var g = s.ganadores || []
    d2voz(server, 'fin')
    d2radio(server, '@a', 'Amanece. Si están escuchando esto... sobrevivieron al segundo día. Mañana será peor. Fin de la transmisión.')
    titulo(server, '@a', 'FIN DEL DÍA 2', g.length ? 'Los suministros fueron para: ' + g.join(', ') : 'Nadie aseguró los suministros', 'gold')
    if (typeof d2despues == 'function') d2despues(server)      // por si otro script quiere añadir algo al cierre
  })
  console.info('[Copixts] Día 2 terminado. Ganadores de los suministros: ' + ((s.ganadores || []).join(', ') || 'ninguno'))
  server.scheduleInTicks(160, () => senalCerrar(server, 'completado'))
}


// ---------------- reloj (cada 2 s) ----------------
function d2reloj(server) {
  var s = d2(server), ahora = Date.now()
  if (s.fase == 'luna' || s.fase == 'fin') {          // estados guardados por la versión anterior
    if (s.fase == 'luna') s.lunaFinal = true
    s.fase = s.asegurado ? 'asegurado' : s.llegada ? 'llegada' : s.tSenal ? 'senal' : 'off'; d2guardar(server, s)
  }
  var f = s.fase || 'off'
  if ((f == 'off' || f == 'terminado') && !s.lunaFinal && !(s.tLuna && !s.lunaEmpezada)) return
  if (f == 'programado') { if (s.tSenalProg && ahora >= s.tSenalProg) senalArrancar(server) }
  else if (f == 'senal' || f == 'llegada') {
    if (!s.m1 && ahora - s.tSenal > 120000) {
      s.m1 = true; d2guardar(server, s)
      d2voz(server, 'confirmacion'); d2radio(server, '@a', 'Se ha confirmado una transmisión de emergencia. Coordenadas recibidas: ' + d2coords(s) + '. Hay suministros militares en la zona.')
    }
    if (!s.m2 && !s.llegada && ahora - s.tSenal > num(server, 'copixts_d2_aviso_min', D2_AVISO_MIN) * 60000) {
      s.m2 = true; d2guardar(server, s)
      d2voz(server, 'aviso'); d2radio(server, '@a', 'ATENCIÓN: La señal está perdiendo intensidad. Se detecta una concentración anormal de infectados alrededor de la instalación.', 'gold')
    }
    d2revisarZonas(server, s); s = d2(server)
    if (!s.llegada && d2cerca(server, s, d2tipo(s).llegada) > 0) { d2llegada(server, s); s = d2(server) }
    if (!s.asegurado) { d2revisarJefesNuevos(server, s); s = d2(server) }
    // recuperación: los 3 jefes cayeron pero la recompensa no salió (p. ej. el servidor se reinició justo entonces)
    if (!s.asegurado && (s.muertos || []).length >= D2_JEFES.length && ahora - (s.tUltimoJefe || 0) > 60000) { d2comprobarYAsegurar(server); s = d2(server) }
    if ((s.jefes || []).length && !s.asegurado) {
      d2barras(server, s)
      d2revisarJefes(server, s); s = d2(server)
      if (ahora >= (s.proxRefuerzo || 0) && (s.muertos || []).length < D2_JEFES.length) d2refuerzos(server, s)
    }
    if (Number(server.getTickCount()) % 400 < 40 && !s.llegada) d2recordatorio(server, s)
  }
  // luna final (en cualquier fase: es obligatoria aunque nadie fuera a la base)
  s = d2(server)
  if (s.tLuna && !s.lunaAvisada && ahora >= s.tLuna - D2_LUNA_AVISO_SEG * 1000) d2alertaLuna(server)
  s = d2(server)
  if (s.tLuna && !s.lunaEmpezada && ahora >= s.tLuna) d2empezarLuna(server, s.lunaMin)
  s = d2(server)
  if (s.lunaFinal) {
    if (ahora >= s.tLunaFin) { d2acabarLuna(server); return }
    if (!lunaActiva(server)) { d2acabarLuna(server); return }            // la terminó el staff con /evento luna fin
    var h = horaMC(server)
    if (h > 17000 || h < 12900) cmd(server, 'time set 13000')
  }
}
function d2recordatorio(server, s) {
  d2vivos(server).forEach(n => {
    var p = posicionDe(server, n)
    var d = Math.round(Math.sqrt(Math.pow(p[0] - s.x, 2) + Math.pow(p[2] - s.z, 2)))
    cmd(server, 'title ' + n + ' actionbar ' + JSON.stringify({ text: '\uD83D\uDCFB Señal: X ' + s.x + '  Z ' + s.z + '  ·  a ' + d + ' bloques', color: 'green' }))
  })
}

// ---------------- programar el día ----------------
function d2programar(server, minSenal, minLuna, durLuna) {
  var s = d2(server), ahora = Date.now()
  if (s.fase == 'off' || s.fase == 'fin' || s.fase == 'terminado' || !s.fase) s.fase = 'programado'
  s.tSenalProg = ahora + Math.max(0, minSenal) * 60000; s.tProgTotal = Math.max(0, minSenal) * 60000; s.avisados = null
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
    'Día 2 - fase: ' + (s.fase || 'off') + ' | base: ' + (s.base ? d2tipo(s).nombre + ' en ' + d2coords(s) + ' (rot ' + s.rot + ')' + (d2tipo(s).piezas && (s.colocando || 0) < d2tipo(s).n * d2tipo(s).n ? ' - piezas ' + (s.colocando || 0) + '/' + d2tipo(s).n * d2tipo(s).n : '') : 'NO colocada'),
    'Señal: ' + (s.fase == 'programado' ? 'en ' + d2hora(s.tSenalProg) : s.tSenal ? 'enviada' : 'no') + ' | zonas con horda: ' + (s.zonas || []).length + '/' + Object.keys(d2tipo(s).zonas).length + ' | jefes despiertos: ' + (s.jefes || []).length +
    ' | llegada: ' + (s.llegada ? 'sí' : 'no') + ' | jefes caídos: ' + (s.muertos || []).length + '/' + D2_JEFES.length + ' | asegurado: ' + (s.asegurado ? 'sí (' + (s.ganadores || []).join(', ') + ')' : 'no'),
    'Luna final: ' + (s.tLuna ? (s.lunaEmpezada ? (s.lunaFinal ? 'AHORA (acaba en ' + d2hora(s.tLunaFin) + ')' : 'terminada') : 'en ' + d2hora(s.tLuna) + ', dura ' + (s.lunaMin || D2_LUNA_MIN) + ' min') : 'no programada')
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
  var ok2 = estOk
  var INT = (n) => Commands.argument(n, Arguments.INTEGER.create(event))
  var PORTON = { '0': 'sur', '90': 'oeste', '180': 'norte', '270': 'este' }
  var base = (ctx, rot, tipo) => ok2(ctx, s => {
    var n = quien(ctx)
    if (!n) { responder(ctx, 'Usa este comando como jugador, parado donde quieras el centro de la base (el helipuerto).'); return }
    if (!enMundo(s, n)) { responder(ctx, 'Ponte en el mundo del evento (no en la sala de espera).'); return }
    var p = posicionDe(s, n), ya = d2(s)
    if (ya.base && (ya.resp || []).length) { responder(ctx, 'Ya hay una base en ' + d2coords(ya) + '. Primero /evento dia2 borrar (deja el terreno como estaba) y luego ponla donde quieras.'); return }
    if (tipo == 'chica') {
      if (d2colocarChica(s, p[0], p[1], p[2], rot)) responder(ctx, 'Base pequeña (72 x 72) colocada en ' + p.join(' ') + ' (rotación ' + rot + '). Portón al ' + PORTON[String(rot)] + '.')
      else responder(ctx, 'No se pudo colocar (¿está base_militar.nbt en el datapack copixts-evento? Reinicia con 2-INICIAR-SERVIDOR).')
      return
    }
    var t = D2_TIPOS[tipo]
    responder(ctx, 'Colocando la ' + t.nombre + ' con el centro (helipuerto) donde estás. Ocupa ' + (t.lado / 2) + ' bloques hacia cada lado: que no haya nada tuyo cerca (el avión, la sala...).')
    d2colocarPiezas(s, tipo, p[0], p[1], p[2], rot, bien => responder(ctx, bien ? 'Base lista en ' + p.join(' ') + '. La señal llevará a todos aquí.' : 'Algo falló al colocarla: mira el registro del servidor.'))
  })
  var rotaciones = (lit, tipo) => lit.executes(ctx => base(ctx, '0', tipo))
    .then(Commands.literal('0').executes(ctx => base(ctx, '0', tipo))).then(Commands.literal('90').executes(ctx => base(ctx, '90', tipo)))
    .then(Commands.literal('180').executes(ctx => base(ctx, '180', tipo))).then(Commands.literal('270').executes(ctx => base(ctx, '270', tipo)))
  var lunaYa = (ctx, s, minutos) => {
    if (estCalma(ctx, s)) return
    var st = d2(s); st.tLuna = Date.now() + D2_LUNA_AVISO_SEG * 1000; st.lunaAvisada = false; st.lunaEmpezada = false
    st.lunaMin = minutos || st.lunaMin || D2_LUNA_MIN
    d2guardar(s, st); responder(ctx, 'Alerta mundial ya; la luna de sangre final empieza en 1 minuto y dura ' + st.lunaMin + ' min.')
  }
  event.register(Commands.literal('evento')
    .requires(s => s.hasPermission(2))
    .then(Commands.literal('dia2')
      .executes(ctx => ok2(ctx, s => ayudaDia2(ctx)))
      .then(Commands.literal('ayuda').executes(ctx => ok2(ctx, s => ayudaDia2(ctx))))
      .then(Commands.literal('estado').executes(ctx => ok2(ctx, s => d2resumen(s).forEach(l => responder(ctx, l)))))
      .then(rotaciones(Commands.literal('base'), 'media'))
      .then(rotaciones(Commands.literal('base_grande'), 'grande'))
      .then(rotaciones(Commands.literal('base_chica'), 'chica'))
      .then(Commands.literal('base_auto').executes(ctx => ok2(ctx, s => {
        if (d2(s).base) { EST_CALLA = true; responder(ctx, 'Ya hay una base en ' + d2coords(d2(s)) + '. Si pongo otra, la de ahora se quedaría abandonada en el mapa y no se podría borrar. Primero /evento dia2 borrar.'); return }
        responder(ctx, 'Buscando un sitio en tierra firme a ' + D2_TIPOS.media.dist[0] + '-' + D2_TIPOS.media.dist[1] + ' bloques del centro para la base de 200 x 200...')
        d2buscarSitio(s, 1, bien => responder(ctx, bien ? 'Base colocada en ' + d2coords(d2(s)) + '. Ve a verla con /evento dia2 ir' : 'No encontré sitio. Colócala tú con /evento dia2 base'), 'media')
      })))
      .then(Commands.literal('ir').executes(ctx => ok2(ctx, s => {
        var st = d2(s), n = quien(ctx)
        if (!st.base) { responder(ctx, 'Todavía no hay base colocada.'); return }
        if (!esStaff(s, n)) cmd(s, 'tag ' + n + ' add copixts_staff')
        cmd(s, 'gamemode spectator ' + n)
        cmd(s, 'execute in minecraft:overworld run tp ' + n + ' ' + st.x + ' ' + (st.y + 1) + ' ' + st.z)
        responder(ctx, 'Estás en el helipuerto de la base en ESPECTADOR (así no despiertas zonas ni jefes). En supervivencia sí se activa todo.')
      })))
      .then(Commands.literal('probar').executes(ctx => ok2(ctx, s => d2probar(ctx, s, 15, 5)))
        .then(INT('min_luna').executes(ctx => ok2(ctx, s => d2probar(ctx, s, Arguments.INTEGER.getResult(ctx, 'min_luna'), 5)))
          .then(INT('duracion_luna').executes(ctx => ok2(ctx, s => d2probar(ctx, s, Arguments.INTEGER.getResult(ctx, 'min_luna'), Arguments.INTEGER.getResult(ctx, 'duracion_luna')))))))
      .then(Commands.literal('senal').executes(ctx => ok2(ctx, s => {
        if (estCalma(ctx, s)) return
        if (senalEnCurso(d2(s)) || d2(s).lunaFinal) { responder(ctx, 'El día 2 ya está en curso (fase ' + senalFase(d2(s)) + '). Para repetirlo: /senal reiniciar y luego /senal iniciar.'); return }
        if (!d2(s).base) { responder(ctx, 'No hay base colocada. Ponla primero donde estés con /evento dia2 base (buscar un sitio lejano genera mundo nuevo y da mucho lag) y luego /evento dia2 senal.'); return }
        d2senal(s); responder(ctx, d2(s).fase == 'senal' ? 'Señal de radio enviada.' : 'La señal NO salió: la base todavía no está completa. Míralo con /evento dia2 base estado')
      })))
      .then(Commands.literal('programar').then(INT('min_senal').then(INT('min_luna')
        .executes(ctx => ok2(ctx, s => {
          if (estCalma(ctx, s)) return
          d2programar(s, Arguments.INTEGER.getResult(ctx, 'min_senal'), Arguments.INTEGER.getResult(ctx, 'min_luna'), D2_LUNA_MIN)
          d2resumen(s).forEach(l => responder(ctx, l))
        }))
        .then(INT('duracion_luna').executes(ctx => ok2(ctx, s => {
          if (estCalma(ctx, s)) return
          d2programar(s, Arguments.INTEGER.getResult(ctx, 'min_senal'), Arguments.INTEGER.getResult(ctx, 'min_luna'), Arguments.INTEGER.getResult(ctx, 'duracion_luna'))
          d2resumen(s).forEach(l => responder(ctx, l))
        }))))))
      .then(Commands.literal('sesion').then(INT('horas').executes(ctx => ok2(ctx, s => {
        if (estCalma(ctx, s)) return
        var h = Math.max(2, Arguments.INTEGER.getResult(ctx, 'horas')), tot = h * 60
        d2programar(s, Math.round(tot / 2), tot - 45, D2_LUNA_MIN)
        responder(ctx, 'Sesión de ' + h + ' h: señal a la mitad (' + Math.round(tot / 2) + ' min), luna de sangre final a los ' + (tot - 45) + ' min (dura ' + D2_LUNA_MIN + ' min). Cierra después con /evento cerrar 10.')
        d2resumen(s).forEach(l => responder(ctx, l))
      }))))
      .then(Commands.literal('jefes').executes(ctx => ok2(ctx, s => {
        var st = d2(s); if (!st.base) { responder(ctx, 'No hay base.'); return }
        if (estCalma(ctx, s)) return
        if (st.fase != 'llegada' && st.fase != 'senal') { st.fase = 'llegada'; st.tSenal = st.tSenal || Date.now(); st.m1 = true; st.m2 = true }
        st.llegada = true; st.proxRefuerzo = Date.now() + D2_REFUERZOS_SEG * 1000; d2guardar(s, st)
        responder(ctx, 'Jefes listos: cada uno aparece cuando alguien en supervivencia se acerca a su zona. El lanzamiento cae al acercarse al helipuerto.')
      })))
      .then(Commands.literal('jefes_ya').executes(ctx => ok2(ctx, s => {
        var st = d2(s); if (!st.base) { responder(ctx, 'No hay base.'); return }
        if (estCalma(ctx, s)) return
        if (st.fase != 'llegada') { st.fase = 'llegada'; st.llegada = true; st.tSenal = st.tSenal || Date.now(); st.m1 = true; st.m2 = true; st.proxRefuerzo = Date.now() + D2_REFUERZOS_SEG * 1000; d2guardar(s, st) }
        if (!d2(s).drop) d2caeLanzamiento(s)
        var hechos = d2(s).jefes || [], i = 0
        if (hechos.length >= D2_JEFES.length) { responder(ctx, 'Los 3 jefes ya habían aparecido en esta partida (caídos: ' + (d2(s).muertos || []).length + '/' + D2_JEFES.length + '). Para sacarlos otra vez: /senal reiniciar y /senal iniciar.'); return }
        D2_JEFES.forEach(j => { if (hechos.indexOf(j.k) < 0) { var kk = j.k; s.scheduleInTicks(1 + 60 * (i++), () => d2sacarJefeSeguro(s, kk)) } })
        responder(ctx, 'Lanzamiento y los jefes que faltaban aparecen ahora (uno cada 3 s), aunque nadie esté cerca. En el chat sale dónde está cada uno.')
      })))
      .then(Commands.literal('cajas').executes(ctx => ok2(ctx, s => {
        if (estCalma(ctx, s)) return
        var st = d2(s); if (!st.base) { responder(ctx, 'No hay base.'); return }
        if (!st.juegos) { st.juegos = d2juegos(d2vivos(s).length); d2guardar(s, st) }
        cmd(s, 'forceload add ' + (st.x - 9) + ' ' + (st.z - 9) + ' ' + (st.x + 9) + ' ' + (st.z + 9))
        s.scheduleInTicks(40, () => d2ponerCajas(s, 1))
        responder(ctx, 'Volviendo a poner las cajas de suministros en el helipuerto (' + st.juegos + ' juego(s)).')
      })))
      .then(Commands.literal('asegurar').executes(ctx => ok2(ctx, s => { if (estCalma(ctx, s)) return; d2asegurar(s); responder(ctx, 'Suministros abiertos a la fuerza.') })))
      .then(Commands.literal('luna_final').executes(ctx => ok2(ctx, s => lunaYa(ctx, s, 0)))
        .then(INT('minutos').executes(ctx => ok2(ctx, s => lunaYa(ctx, s, Math.max(1, Arguments.INTEGER.getResult(ctx, 'minutos')))))))
      .then(Commands.literal('luna_fin').executes(ctx => ok2(ctx, s => { if (d2(s).lunaFinal) d2acabarLuna(s); else responder(ctx, 'La luna final no está activa.') })))
      .then(Commands.literal('borrar').executes(ctx => ok2(ctx, s => {
        if (d2(s).base && enCalma(s)) { estCalma(ctx, s); return }                      // ahora mismo se está usando
        if (d2(s).base && (estado(s) == 'iniciado' || enPausa(s)) && !estSeguro(ctx, 'base', 'ESTO QUITA LA BASE MILITAR ENTERA con el evento empezado, y hace falta hasta el final.')) return
        d2borrar(s, l => responder(ctx, l))
      })))
      .then(Commands.literal('limpiar').executes(ctx => ok2(ctx, s => {
        if (senalEnCurso(d2(s)) && !d2(s).asegurado && senalJefesVivos(d2(s)) > 0) { responder(ctx, 'Hay jefes vivos y la misión está en curso: limpiar los quitaría y se quedaría atascada. Usa /evento limpiar_zombis todos (respeta a los jefes) o /senal finalizar.'); return }
        var n = d2quitarTodo(s)
        responder(ctx, 'Borrados ' + n + ' zombis/jefes de la base (los que están en zonas cargadas; los demás se borran si repites el comando cerca de ellos).')
      })))
      .then(Commands.literal('cancelar').executes(ctx => ok2(ctx, s => {
        var st = d2(s), lunaIba = !!st.lunaFinal
        st.fase = 'off'; st.tSenalProg = 0; st.tLuna = 0; st.lunaAvisada = false; st.lunaEmpezada = false; st.lunaFinal = false
        d2guardar(s, st)
        D2_JEFES.forEach(j => cmd(s, 'bossbar remove copixts:d2_' + j.k))
        if (lunaIba) { tiempoCorre(s, true); finLuna(s, true) }
        responder(ctx, 'Día 2 cancelado (la base y sus zombis siguen ahí; /evento dia2 limpiar para quitar los zombis).')
      })))
      .then(Commands.literal('reiniciar').executes(ctx => ok2(ctx, s => {
        if (estCalma(ctx, s)) return
        if (senalAMedias(s) && !estSeguro(ctx, 'dia2', 'EL DÍA 2 ESTÁ EN MARCHA (fase ' + senalFase(d2(s)) + '). Esto borra lo que llevan: jefes, zonas y cajas.')) return
        senalReiniciar(s)
        responder(ctx, 'Día 2 reiniciado (se conserva la base; fuera zombis, jefes, jaula y cajas). Para probar otra vez: /senal iniciar')
      })))
    ))
})

// BORRAR LA BASE: quita zombis/jefes, devuelve el terreno guardado (o lo deja plano si no hay respaldo) y olvida la base
function d2borrar(server, aviso) {
  var s = d2(server)
  if (!s.base) { aviso('No hay base colocada.'); return }
  var t = d2tipo(s), x = s.x, y = s.y, z = s.z, m = Math.ceil(t.lado / 2) + 2
  d2quitarTodo(server)
  if (s.lunaFinal) { tiempoCorre(server, true); finLuna(server, true) }
  cmd(server, 'tag @a remove copixts_dia2')
  d2barrasFuera(server)
  var resp = s.resp || []
  d2guardar(server, { fase: 'off', run: s.run || 0 })
  var trozos = []
  if (resp.length) resp.forEach(r => trozos.push({ resp: r }))
  else for (var qx = x - m; qx <= x + m; qx += 40) for (var qz = z - m; qz <= z + m; qz += 40) trozos.push({ x1: qx, z1: qz, x2: Math.min(x + m, qx + 39), z2: Math.min(z + m, qz + 39) })
  aviso(resp.length ? 'Borrando la base y devolviendo el terreno como estaba (' + trozos.length + ' trozos, ~' + Math.ceil(trozos.length * 3.5) + ' s).'
    : 'Esta base no tiene respaldo del terreno (se puso antes de este cambio): se borra y el sitio queda PLANO con pasto (' + trozos.length + ' trozos).')
  for (var n = 0; n < trozos.length; n++) d2borrarTrozoEn(server, n * D2_TROZO_TICKS + 1, trozos[n], y, n == trozos.length - 1)
}
function d2borrarTrozoEn(server, ticks, tr, y, ultimo) {
  server.scheduleInTicks(ticks, () => {
    var x1, z1, x2, z2
    if (tr.resp) { x1 = tr.resp[1]; z1 = tr.resp[3]; x2 = tr.resp[4]; z2 = tr.resp[5] } else { x1 = tr.x1; z1 = tr.z1; x2 = tr.x2; z2 = tr.z2 }
    cmd(server, 'forceload add ' + x1 + ' ' + z1 + ' ' + x2 + ' ' + z2)
    d2cuandoCargado(server, x1, z1, x2, z2, y, 0, () => {
      cmd(server, d2ow('kill @e[type=!minecraft:player,x=' + x1 + ',y=' + (y - 15) + ',z=' + z1 + ',dx=' + (x2 - x1) + ',dy=90,dz=' + (z2 - z1) + ']'))
      if (tr.resp) {
        if (cmd(server, d2ow('place template copixts:respaldo/' + tr.resp[0] + ' ' + tr.resp[1] + ' ' + tr.resp[2] + ' ' + tr.resp[3])) <= 0)
          console.warn('[Copixts] Día 2: no se pudo devolver el terreno ' + tr.resp[0])
      } else {
        for (var yy = y - 1; yy <= y + 39; yy += 20) cmd(server, d2ow('fill ' + x1 + ' ' + yy + ' ' + z1 + ' ' + x2 + ' ' + Math.min(y + 39, yy + 19) + ' ' + z2 + ' minecraft:air'))
        cmd(server, d2ow('fill ' + x1 + ' ' + (y - 2) + ' ' + z1 + ' ' + x2 + ' ' + (y - 2) + ' ' + z2 + ' minecraft:grass_block'))
        cmd(server, d2ow('fill ' + x1 + ' ' + (y - 5) + ' ' + z1 + ' ' + x2 + ' ' + (y - 3) + ' ' + z2 + ' minecraft:dirt'))
      }
      cmd(server, d2ow('kill @e[type=minecraft:item,x=' + x1 + ',y=' + (y - 15) + ',z=' + z1 + ',dx=' + (x2 - x1) + ',dy=90,dz=' + (z2 - z1) + ']'))
      server.scheduleInTicks(20, () => cmd(server, 'forceload remove ' + x1 + ' ' + z1 + ' ' + x2 + ' ' + z2))
      if (ultimo) { console.info('[Copixts] Día 2: base borrada'); msg(server, '@a[tag=copixts_staff]', 'Base borrada. Para ponerla otra vez: /evento dia2 base (donde estés parado).', 'green') }
    })
  })
}

// PRUEBA AL INSTANTE: deja el día 2 como nuevo, te pone de jugador fuera del portón sur y manda la señal ya.
// Si no hay base, primero coloca la de 200 x 200 donde estás. La luna final llega a los min_luna minutos.
function d2probar(ctx, server, minLuna, durLuna) {
  var n = quien(ctx)
  if (!n) { responder(ctx, 'Usa /evento dia2 probar como jugador (en el juego).'); return }
  if (estCalma(ctx, server)) return
  if (senalAMedias(server) && !estSeguro(ctx, 'dia2', 'EL DÍA 2 ESTÁ EN MARCHA (fase ' + senalFase(d2(server)) + '). La prueba lo empieza de cero y borra lo que llevan.')) return
  if (!enMundo(server, n)) { responder(ctx, 'Ponte en el mundo (no en la sala de espera).'); return }
  var s = d2(server)
  if (!s.base) {
    var p = posicionDe(server, n)
    responder(ctx, 'No había base: coloco la de 200 x 200 con el helipuerto donde estás (~1 minuto) y luego empieza la prueba sola.')
    d2colocarPiezas(server, 'media', p[0], p[1], p[2], '0', bien => { if (bien) d2empezarPrueba(server, n, minLuna, durLuna); else responder(ctx, 'No se pudo colocar la base.') })
    return
  }
  d2empezarPrueba(server, n, minLuna, durLuna)
}
function d2empezarPrueba(server, n, minLuna, durLuna) {
  var s = d2(server), t = d2tipo(s)
  // todo como antes de empezar (la base se conserva): sin zombis de la base, sin jaula ni cajas, sin barras
  d2quitarTodo(server)
  d2vaciarHelipuerto(server, s)
  if (lunaActiva(server) || s.lunaFinal) { tiempoCorre(server, true); finLuna(server, true) }
  // el evento tiene que estar EN MARCHA: si sigue en "espera" (sala), el reloj del evento manda a la sala a
  // todo el que no sea staff. Se pone en marcha como día 2 SIN mover a nadie (no es /evento iniciar: sin
  // cuenta atrás, sin teletransportes, sin repartir los suministros de los días 1 y 2).
  if (estado(server) != 'iniciado') {
    guardar(server, 'copixts_estado', 'iniciado')
    guardar(server, 'copixts_inicio_ms', Date.now() - DIA_MS - 60000)
    if (num(server, 'copixts_dia_entregado', 0) < 2) guardar(server, 'copixts_dia_entregado', 2)
    guardar(server, 'copixts_oleada_ms', Date.now() + num(server, 'copixts_oleada_min', MINUTOS_OLEADA) * 60000)
    msg(server, n, 'El evento estaba en espera: lo puse EN MARCHA como día 2 sin mover a nadie (para volver a la sala de espera: /evento lobby).', 'gray')
  }
  var nuevo = d2baseDe(s)
  d2guardar(server, nuevo)
  cmd(server, 'tag @a remove copixts_dia2')
  // tú de jugador, fuera del portón sur, para entrar como lo harán los demás
  cmd(server, 'tag ' + n + ' remove copixts_staff')
  cmd(server, 'gamemode survival ' + n)
  var p = d2punto(nuevo, 0, Math.round(t.lado / 2) + 25)
  cmd(server, 'forceload add ' + p[0] + ' ' + p[1])
  server.scheduleInTicks(40, () => {
    cmd(server, 'execute in minecraft:overworld positioned ' + p[0] + ' 300 ' + p[1] + ' positioned over motion_blocking_no_leaves run tp ' + n + ' ~ ~ ~')
    cmd(server, 'forceload remove ' + p[0] + ' ' + p[1])
    d2senal(server)
    var st = d2(server)
    st.tLuna = Date.now() + Math.max(2, minLuna) * 60000; st.lunaMin = Math.max(1, durLuna); st.lunaAvisada = false; st.lunaEmpezada = false
    d2guardar(server, st)
    msg(server, n, 'PRUEBA DEL DÍA 2 EN MARCHA: estás fuera del portón sur, en supervivencia y sin staff. Entra en la base: las zonas se llenan al acercarte, ' +
      'los jefes despiertan en su zona y el lanzamiento cae al llegar al helipuerto. Luna final en ' + Math.max(2, minLuna) + ' min (dura ' + Math.max(1, durLuna) + '). ' +
      'Para terminar: /evento dia2 cancelar y /evento staff ' + n + '.', 'aqua')
    console.info('[Copixts] Día 2: PRUEBA iniciada por ' + n)
  })
}

function ayudaDia2(ctx) {
  [
    '--- DÍA 2: LA SEÑAL DE RADIO ---',
    '/evento dia2 estado  - en qué va (fase, base, zonas, jefes, luna final)',
    'PROBAR YA: /evento dia2 probar [min_luna] [duración]  - reinicia el día 2, te pone de jugador en el portón y manda la señal',
    'PREPARAR: /evento dia2 base [0|90|180|270]  - base de 200 x 200 con el centro donde estás | base_grande (400 x 400) | base_chica (72 x 72)',
    '/evento dia2 base_auto  - busca sitio y coloca la base sola | /evento dia2 ir  - te lleva al helipuerto',
    'AUTOMÁTICO: /evento dia2 sesion <horas>  - señal a la mitad y luna final 45 min antes del final',
    '/evento dia2 programar <min_señal> <min_luna> [duración_luna]  - a tu medida (minutos desde ahora)',
    'A MANO: /evento dia2 senal  - transmisión ya | jefes  - los jefes salen al acercarse | jefes_ya  - salen ya | asegurar  - abre los suministros',
    '/evento dia2 luna_final [minutos]  - alerta ya y luna en 1 minuto | luna_fin  - la termina',
    '/evento dia2 borrar  - QUITA la base entera y deja el terreno como estaba antes (para probar en otro sitio)',
    '/evento dia2 limpiar  - borra los zombis de la base | cancelar | reiniciar (conserva la base)'
  ].forEach(l => responder(ctx, l))
}
