// Copixts Co. - control del evento (KubeJS 6, Forge 1.20.1)
// OJO (Rhino de KubeJS): NO usar const/let dentro de bucles ni de try: Rhino deja el primer valor para
// siempre o da "redeclaration of var". Por eso todo es var y los cierres en bucles van en funciones aparte.
// Tampoco existe Math.PI (sale undefined). Probado con el rhino-forge-2001.2.3 del servidor.
//  - Sala de espera: dimensión copixts:lobby (ciudad en ruinas de 100x100). Nadie puede salir de ahí hasta /evento iniciar
//  - /evento iniciar: cuenta regresiva y todos al mundo del evento (repartidos alrededor del punto de aparición)
//  - Oleadas de zombis cada 1h30 (The Hordes) a cada jugador, solo si alrededor hay sitio donde puedan aparecer
//  - Suministros automáticos: día 1 al empezar, día 2 a las 24 h, día 3 a las 48 h (para llegar bien armados al final)
// Casi todo se hace con comandos normales de Minecraft para que sea fácil de revisar y cambiar.
// Comandos: /evento ayuda   (necesitan ser OP)

var LOBBY = 'copixts:lobby'
var LOBBY_SPAWN = '0.5 62 0.5'           // centro de la plaza (marca roja)
var LOBBY_ESQUINA = '-50 60 -50'         // la estructura ocupa de -50 a 49 en X y Z
var LOBBY_VERSION = '2'                  // súbelo si cambias lobby.nbt y quieres que se vuelva a colocar
var MINUTOS_OLEADA = 90                  // cada cuánto llega una oleada
var DURACION_OLEADA = [2100, 3100, 4100] // ticks de horda según el día (1 tanda de zombis cada ~1000 ticks)
var AVISO_MS = 60 * 1000                 // aviso 1 minuto antes
var DIA_MS = 24 * 60 * 60 * 1000
// El video va dentro de los archivos del evento (Archivos Launcher\video\intro.mp4): cada jugador ya lo tiene
// en su PC (carpeta de la instancia\video) y se reproduce desde ahí, de cualquier tamaño y sin cortes.
var URL_INTRO = 'water://local/video/intro.mp4'

var pendientes = {}   // jugadores sin sitio válido para la horda: nombre -> {ms, intentos}

// ---------------- utilidades ----------------
function D(server) { return server.persistentData }
function leer(server, k, def) { var d = D(server); return d.contains(k) ? String(d.getString(k)) : def }
function guardar(server, k, v) { D(server).putString(k, String(v)) }
function num(server, k, def) { var v = Number(leer(server, k, '')); return isNaN(v) || leer(server, k, '') == '' ? def : v }
function estado(server) { return leer(server, 'copixts_estado', 'espera') }

function cmd(server, c) {
  try { return Number(server.runCommandSilent(c)) || 0 } catch (e) { console.error('[Copixts] Falló el comando: ' + c + ' -> ' + e); return 0 }
}
function jugadores(server) {
  var out = []
  var l = server.getPlayerList().getPlayers()
  for (var i = 0; i < l.size(); i++) out.push(String(l.get(i).getGameProfile().getName()))
  return out
}
function msg(server, sel, texto, color) {
  cmd(server, 'tellraw ' + sel + ' ' + JSON.stringify([{ text: '[Copixts Co.] ', color: 'gold', bold: true }, { text: texto, color: color || 'white', bold: false }]))
}
function titulo(server, sel, t, sub, color) {
  cmd(server, 'title ' + sel + ' times 10 70 20')
  cmd(server, 'title ' + sel + ' subtitle ' + JSON.stringify({ text: sub || '', color: 'gray' }))
  cmd(server, 'title ' + sel + ' title ' + JSON.stringify({ text: t, color: color || 'red', bold: true }))
}
// Nombre del jugador que escribió el comando (null si fue la consola).
// Se prueban varias formas porque getPlayer() no siempre está disponible desde KubeJS.
function quien(ctx) {
  var src = ctx.source
  var intentos = [
    () => { var p = src.getPlayer(); return p ? p.getGameProfile().getName() : null },
    () => { var e = src.getEntity(); return e && e.getGameProfile ? e.getGameProfile().getName() : null },
    () => { var e = src.entity; return e && e.getGameProfile ? e.getGameProfile().getName() : null },
    () => { var t = String(src.getTextName()); return t && t != 'Server' && t != '@' ? t : null },
    () => { var t = String(src.textName); return t && t != 'Server' && t != '@' ? t : null }
  ]
  for (var i = 0; i < intentos.length; i++) {
    try {
      var n = intentos[i]()
      if (n && cmd(src.server, 'execute if entity @a[name=' + String(n) + ']') > 0) return String(n)
    } catch (e) { if (!quien.avisado) { quien.avisado = true; console.warn('[Copixts] quien() intento ' + i + ': ' + e) } }
  }
  return null
}
// Ejecuta un comando COMO el jugador que escribió /evento (@s = él). Si no se puede, usa su nombre.
function comoJugador(ctx, c) {
  var server = ctx.source.server
  try { return Number(server.getCommands().performPrefixedCommand(ctx.source.withSuppressedOutput(), c)) || 0 } catch (e) {
    var n = quien(ctx)
    if (!n) { console.warn('[Copixts] comoJugador falló: ' + e); return 0 }
    return cmd(server, c.split('@s').join(n))
  }
}
function responder(ctx, texto) {
  var server = ctx.source.server
  var n = quien(ctx)
  if (n) msg(server, n, texto, 'yellow')
  console.info('[Copixts] ' + (n ? n + ': ' : '') + texto)
}
// staff = tag copixts_staff o estar en creativo/espectador (los OP que construyen o vigilan no se tocan)
function esStaff(server, n) { return cmd(server, 'execute if entity @a[name=' + n + ',tag=copixts_staff]') > 0 || esCreativo(server, n) }
function esCreativo(server, n) { return cmd(server, 'execute if entity @a[name=' + n + ',gamemode=!survival,gamemode=!adventure]') > 0 }
function enLobby(server, n) { return cmd(server, 'execute as ' + n + ' at @s if dimension ' + LOBBY) > 0 }
function enMundo(server, n) { return cmd(server, 'execute as ' + n + ' at @s if dimension minecraft:overworld') > 0 }

function centro(server) {
  var cx = leer(server, 'copixts_centro_x', ''), cz = leer(server, 'copixts_centro_z', '')
  if (cx != '' && cz != '') return [Number(cx), Number(cz)]
  // punto de aparición del mundo: lo escribe 2-INICIAR-SERVIDOR (lee world/level.dat) en kubejs/config/copixts-centro.json
  var j = null
  try { j = JsonIO.read('kubejs/config/copixts-centro.json') } catch (e) { console.warn('[Copixts] centro (json): ' + e) }
  if (j) {
    var jx = j.x, jz = j.z
    try { if (jx == null && j.get) { jx = j.get('x'); jz = j.get('z') } } catch (e) { }
    if (jx != null && jz != null && !isNaN(Number(jx))) return [Math.floor(Number(jx)), Math.floor(Number(jz))]
  }
  var intentos = [() => server.overworld.getSharedSpawnPos(), () => server.getOverworld().getSharedSpawnPos(), () => server.overworld().getSharedSpawnPos()]
  for (var i = 0; i < intentos.length; i++) {
    try { var p = intentos[i](); return [Number(p.getX()), Number(p.getZ())] } catch (e) { }
  }
  console.warn('[Copixts] No pude leer el punto de aparición; uso 0 0. Ponlo con /evento centro')
  return [0, 0]
}

// ---------------- sala de espera ----------------
function aLobby(server, n) {
  cmd(server, 'execute in ' + LOBBY + ' run tp ' + n + ' ' + LOBBY_SPAWN + ' 180 0')
  cmd(server, 'gamemode adventure ' + n)
  cmd(server, 'effect give ' + n + ' minecraft:resistance 15 4 true')
  cmd(server, 'effect give ' + n + ' minecraft:saturation 15 0 true')
  msg(server, n, 'Estás en la sala de espera. El evento empieza pronto, ¡no te desconectes!', 'gray')
}

function construirLobby(server, intento) {
  if (intento == 1) {
    console.info('[Copixts] Colocando la sala de espera en ' + LOBBY + '...')
    if (cmd(server, 'execute in ' + LOBBY + ' run forceload add -64 -64 63 63') <= 0) {
      console.error('[Copixts] No existe la dimensión ' + LOBBY + '. ¿Está el datapack copixts-evento en world/datapacks? (lo copia 2-INICIAR-SERVIDOR)')
    }
  }
  server.scheduleInTicks(100, () => {
    var ok = cmd(server, 'execute in ' + LOBBY + ' run place template copixts:lobby ' + LOBBY_ESQUINA)
    if (ok > 0) {
      colgarLogo(server)
      guardar(server, 'copixts_lobby', LOBBY_VERSION)
      cmd(server, 'execute in ' + LOBBY + ' run forceload remove all')
      console.info('[Copixts] Sala de espera lista.')
    } else if (intento < 6) {
      construirLobby(server, intento + 1)
    } else {
      console.error('[Copixts] No pude colocar la sala de espera (place template copixts:lobby). Revisa el log.')
    }
  })
}

// Logo de Copixts Co. en el panel de la plaza: 14x6 mapas (map_20000 a map_20083, carpeta mapas-evento,
// los copia 2-INICIAR-SERVIDOR a world/data) en marcos invisibles. Panel: x -7..6, y 64..69, delante de z=-11.
function colgarLogo(server) {
  cmd(server, 'execute in ' + LOBBY + ' run kill @e[type=minecraft:glow_item_frame,tag=copixts_logo]')
  for (var r = 0; r < 6; r++) for (var c = 0; c < 14; c++) {
    var id = 20000 + r * 14 + c
    cmd(server, 'execute in ' + LOBBY + ' run summon minecraft:glow_item_frame ' + (-7 + c + 0.5) + ' ' + (69 - r + 0.5) + ' -9.5 ' +
      '{Facing:3b,Fixed:1b,Invisible:1b,Invulnerable:1b,Tags:["copixts_logo","copixts_img"],Item:{id:"minecraft:filled_map",Count:1b,tag:{map:' + id + '}}}')
  }
}

// ---------------- inicio del evento ----------------
function salidaAlMundo(server, sel) {
  var c = centro(server)
  // spreadplayers en 1.20.1 NO cambia de dimensión: primero se les lleva al mundo (encima del punto de
  // aparición, que siempre está cargado, con caída lenta por si acaso) y luego se reparten.
  cmd(server, 'effect give ' + sel + ' minecraft:slow_falling 20 0 true')
  cmd(server, 'execute in minecraft:overworld run tp ' + sel + ' ' + c[0] + ' 200 ' + c[1])
  var ok = cmd(server, 'execute in minecraft:overworld run spreadplayers ' + c[0] + ' ' + c[1] + ' 4 60 false ' + sel)
  if (ok <= 0) ok = cmd(server, 'execute in minecraft:overworld run spreadplayers ' + c[0] + ' ' + c[1] + ' 2 200 false ' + sel)
  if (ok <= 0) {
    // si no encuentra sitio para repartirlos, todos al punto de aparición
    cmd(server, 'execute in minecraft:overworld positioned ' + c[0] + ' 0 ' + c[1] + ' positioned over motion_blocking_no_leaves run tp ' + sel + ' ~ ~ ~')
  }
  cmd(server, 'gamemode survival ' + sel)
  cmd(server, 'effect clear ' + sel)
  cmd(server, 'effect give ' + sel + ' minecraft:resistance 30 2 true')
  cmd(server, 'effect give ' + sel + ' minecraft:slow_falling 10 0 true')
}

function programarCuenta(server, s) {
  server.scheduleInTicks((10 - s) * 20 + 1, () => {
    titulo(server, '@a', String(s), 'El evento comienza', s <= 3 ? 'red' : 'gold')
    cmd(server, 'execute as @a at @s run playsound minecraft:block.note_block.hat master @s ~ ~ ~ 1 ' + (s <= 3 ? '0.5' : '1'))
  })
}

function iniciar(server) {
  if (estado(server) == 'iniciado') return false
  guardar(server, 'copixts_estado', 'cuenta')
  cmd(server, 'playsound minecraft:block.bell.use master @a ~ ~ ~ 1 0.6')
  for (var i = 10; i >= 1; i--) programarCuenta(server, i)
  server.scheduleInTicks(10 * 20 + 2, () => {
    var ahora = Date.now()
    guardar(server, 'copixts_estado', 'iniciado')
    guardar(server, 'copixts_inicio_ms', ahora)
    guardar(server, 'copixts_oleada_ms', ahora + MINUTOS_OLEADA * 60000)
    guardar(server, 'copixts_avisado', '')
    cmd(server, 'tag @a[tag=!copixts_staff,gamemode=!creative,gamemode=!spectator] add copixts_salida')
    salidaAlMundo(server, '@a[tag=copixts_salida]')
    cmd(server, 'tag @a remove copixts_salida')
    titulo(server, '@a', 'BIOHAZARD', 'Sobrevive 3 días. La primera horda llega en ' + MINUTOS_OLEADA + ' minutos', 'dark_red')
    cmd(server, 'execute as @a at @s run playsound minecraft:event.raid.horn master @s ~ ~ ~ 1 0.8')
    entregarDia(server, 1)
    console.info('[Copixts] Evento iniciado.')
  })
  return true
}

// ---------------- suministros ----------------
function entregarDia(server, d) {
  if (num(server, 'copixts_dia_entregado', 0) >= d) return
  guardar(server, 'copixts_dia_entregado', d)
  titulo(server, '@a', 'Suministros del día ' + d, 'Revisa tu inventario', 'green')
  msg(server, '@a', 'Llegaron los suministros del día ' + d + '. Los que estén desconectados los reciben al entrar.', 'green')
}
function repartirPendientes(server, n) {
  var hasta = num(server, 'copixts_dia_entregado', 0)
  for (var d = 1; d <= hasta; d++) {
    var cond = 'execute as ' + n + ' at @s if dimension minecraft:overworld if entity @s[gamemode=survival,tag=!copixts_staff,tag=!copixts_sum' + d + ']'
    if (cmd(server, cond) > 0) {
      cmd(server, cond + ' run loot give @s loot copixts:suministros/dia' + d)
      if (d == 2) cmd(server, cond + ' run loot give @s loot copixts:suministros/vehiculo')
      cmd(server, 'tag ' + n + ' add copixts_sum' + d)
    }
  }
}

// ---------------- oleadas ----------------
function lugarValido(server, n) {
  // busca alrededor del jugador (a ~28 bloques) sitios en la superficie: suelo firme (no agua ni lava), 2 de aire libre
  // y que no estén lejísimos en altura (si el jugador está en una cueva profunda, no cuenta)
  var buenos = 0
  for (var i = 0; i < 12 && buenos < 2; i++) {
    var a = (6.283185307179586 * i) / 12   // Math.PI no existe en el Rhino de KubeJS
    var dx = Math.round(Math.cos(a) * 28), dz = Math.round(Math.sin(a) * 28)
    var c = 'execute as ' + n + ' at @s positioned ~' + dx + ' ~ ~' + dz + ' positioned over motion_blocking_no_leaves' +
      ' unless block ~ ~-1 ~ minecraft:water unless block ~ ~-1 ~ minecraft:lava' +
      ' if block ~ ~ ~ minecraft:air if block ~ ~1 ~ minecraft:air if entity @s[distance=..40]'
    if (cmd(server, c) > 0) buenos++
  }
  return buenos >= 2
}
function diaActual(server) {
  var ini = num(server, 'copixts_inicio_ms', 0)
  if (!ini) return 1
  return Math.min(3, Math.floor((Date.now() - ini) / DIA_MS) + 1)
}
function hordaA(server, n) {
  var dur = DURACION_OLEADA[diaActual(server) - 1]
  // tablas propias con zombis de los mods (Spore, The Undead Revamped, Cannibal, Mutant): config\\hordes\\data\\hordes\\horde_data\\tables\\copixts_dia1/2/3.json
  if (cmd(server, 'hordes start ' + n + ' ' + dur + ' hordes:copixts_dia' + diaActual(server)) <= 0) cmd(server, 'hordes start ' + n + ' ' + dur)
  titulo(server, n, '¡HORDA!', 'Los zombis vienen por ti', 'dark_red')
  cmd(server, 'execute as ' + n + ' at @s run playsound minecraft:event.raid.horn master @s ~ ~ ~ 1 0.6')
}
function elegible(server, n) {
  return cmd(server, 'execute as ' + n + ' at @s if dimension minecraft:overworld if entity @s[gamemode=survival,tag=!copixts_staff]') > 0
}
function oleada(server, forzada) {
  var lanzadas = 0
  jugadores(server).forEach(n => {
    if (!elegible(server, n)) return
    if (lugarValido(server, n)) { hordaA(server, n); lanzadas++ }
    else pendientes[n] = { ms: Date.now() + 5 * 60000, intentos: 1 }
  })
  console.info('[Copixts] Oleada lanzada a ' + lanzadas + ' jugador(es)' + (forzada ? ' (manual)' : ''))
  return lanzadas
}

// Prueba: manda una horda a UN jugador aunque sea staff o esté en creativo (solo necesita estar en el mundo)
function probarOleada(ctx, server, n) {
  if (cmd(server, 'execute if entity @a[name=' + n + ']') <= 0) { responder(ctx, n + ' no está conectado.'); return }
  if (!enMundo(server, n)) { responder(ctx, n + ' no está en el mundo del evento (está en la sala de espera u otra dimensión). Usa /evento ir primero.'); return }
  var valido = lugarValido(server, n)
  hordaA(server, n)
  responder(ctx, 'Horda enviada a ' + n + (valido ? '.' : ' (OJO: alrededor no hay sitios buenos para que aparezcan; en una oleada normal no le habría llegado).') +
    ' Aparecen a ~35 bloques en tandas (la primera en unos segundos) y caminan hacia él. En creativo/espectador no te persiguen.')
  contarZombis(ctx, server, n, 15)
  contarZombis(ctx, server, n, 60)
}
function contarZombis(ctx, server, n, seg) {
  server.scheduleInTicks(seg * 20, () => {
    var cerca = cmd(server, 'execute as ' + n + ' at @s if entity @e[type=#copixts:zombis,distance=..48]')
    var lejos = cmd(server, 'execute as ' + n + ' at @s if entity @e[type=#copixts:zombis,distance=..128]')
    responder(ctx, seg + ' s después: ' + cerca + ' zombis a menos de 48 bloques de ' + n + ' y ' + lejos + ' a menos de 128.')
  })
}

// ---------------- reloj del evento ----------------
ServerEvents.tick(event => {
  var server = event.server
  var t = Number(server.getTickCount())
  if (t % 20 != 0) return
  var est = estado(server)

  if (t % 100 == 0) {
    // sala de espera: nadie se hace daño, nadie pasa hambre, nadie se cae al vacío
    // solo se pasa a aventura a quien esté en supervivencia: si un OP se pone en creativo o espectador, se respeta
    cmd(server, 'execute in ' + LOBBY + ' positioned 0 62 0 run effect give @a[distance=..300] minecraft:resistance 12 4 true')
    cmd(server, 'execute in ' + LOBBY + ' positioned 0 62 0 run effect give @a[distance=..300] minecraft:saturation 12 0 true')
    cmd(server, 'execute in ' + LOBBY + ' positioned 0 62 0 run gamemode adventure @a[distance=..300,gamemode=survival,tag=!copixts_staff]')
    cmd(server, 'execute in ' + LOBBY + ' as @a[x=-90,y=-64,z=-90,dx=180,dy=118,dz=180] run tp @s ' + LOBBY_SPAWN)

    jugadores(server).forEach(n => {
      if (est == 'espera') {
        if (!esStaff(server, n) && !enLobby(server, n)) aLobby(server, n)
      } else if (est == 'iniciado') {
        if (!esStaff(server, n) && enLobby(server, n)) salidaAlMundo(server, n)   // llegó tarde
        repartirPendientes(server, n)
      }
    })
  }

  if (est != 'iniciado') return
  var ahora = Date.now()

  // suministros por día (24 h y 48 h después del inicio)
  var d = diaActual(server)
  if (d > num(server, 'copixts_dia_entregado', 0)) entregarDia(server, d)

  // oleadas
  if (leer(server, 'copixts_oleadas', 'si') != 'si') return
  var cada = num(server, 'copixts_oleada_min', MINUTOS_OLEADA) * 60000
  var prox = num(server, 'copixts_oleada_ms', 0)
  if (!prox) { prox = ahora + cada; guardar(server, 'copixts_oleada_ms', prox) }
  if (ahora - prox > 10 * 60000) {           // el servidor estuvo apagado o vacío: no castigar al entrar
    prox = ahora + 15 * 60000; guardar(server, 'copixts_oleada_ms', prox); guardar(server, 'copixts_avisado', '')
  }
  var hay = jugadores(server).some(n => elegible(server, n))
  if (ahora >= prox - AVISO_MS && leer(server, 'copixts_avisado', '') != String(prox) && hay) {
    guardar(server, 'copixts_avisado', prox)
    titulo(server, '@a[gamemode=survival]', '⚠ HORDA EN 1 MINUTO', 'Busca refugio o prepárate para pelear', 'gold')
    cmd(server, 'execute as @a[gamemode=survival] at @s run playsound minecraft:block.bell.use master @s ~ ~ ~ 1 0.5')
  }
  if (ahora >= prox) {
    if (hay) oleada(server, false)
    guardar(server, 'copixts_oleada_ms', ahora + (hay ? cada : 15 * 60000))
  }
  // reintentos para quien no tenía sitio válido (máximo 3, cada 5 minutos)
  Object.keys(pendientes).forEach(n => {
    var p = pendientes[n]
    if (ahora < p.ms) return
    if (elegible(server, n) && lugarValido(server, n)) { hordaA(server, n); delete pendientes[n] }
    else if (p.intentos >= 3) delete pendientes[n]
    else { p.intentos++; p.ms = ahora + 5 * 60000 }
  })
})

ServerEvents.loaded(event => {
  var server = event.server
  if (leer(server, 'copixts_lobby', '') != LOBBY_VERSION) construirLobby(server, 1)
  console.info('[Copixts] Evento en estado: ' + estado(server))
})

PlayerEvents.loggedIn(event => {
  var server = event.server
  var n = String(event.player.getGameProfile().getName())
  server.scheduleInTicks(40, () => {
    var est = estado(server)
    if (est == 'espera' && !esStaff(server, n) && !enLobby(server, n)) aLobby(server, n)
    if (est == 'iniciado' && !esStaff(server, n) && enLobby(server, n)) salidaAlMundo(server, n)
  })
})

// ---------------- comandos ----------------
ServerEvents.commandRegistry(event => {
  var Commands = event.commands, Arguments = event.arguments
  var ok = (ctx, f) => { try { f(ctx.source.server) } catch (e) { responder(ctx, 'Error: ' + e) } return 1 }

  event.register(Commands.literal('evento')
    .requires(s => s.hasPermission(2))
    .executes(ctx => ok(ctx, s => ayuda(ctx)))
    .then(Commands.literal('ayuda').executes(ctx => ok(ctx, s => ayuda(ctx))))
    .then(Commands.literal('estado').executes(ctx => ok(ctx, s => {
      var prox = num(s, 'copixts_oleada_ms', 0)
      var falta = prox ? Math.max(0, Math.round((prox - Date.now()) / 60000)) : '-'
      responder(ctx, 'Estado: ' + estado(s) + ' | día ' + diaActual(s) + ' | suministros entregados hasta el día ' + num(s, 'copixts_dia_entregado', 0) +
        ' | oleadas: ' + leer(s, 'copixts_oleadas', 'si') + ' cada ' + num(s, 'copixts_oleada_min', MINUTOS_OLEADA) + ' min | próxima en ' + falta + ' min')
    })))
    .then(Commands.literal('iniciar').executes(ctx => ok(ctx, s => {
      responder(ctx, iniciar(s) ? 'Cuenta regresiva iniciada.' : 'El evento ya había empezado (usa /evento lobby para volver a la sala de espera).')
    })))
    .then(Commands.literal('intro').executes(ctx => ok(ctx, s => {
      var url = leer(s, 'copixts_intro_url', URL_INTRO)
      cmd(s, 'playvideo "' + url + '" @a 100 1.0 false 20 20 false false')
      responder(ctx, 'Video de intro enviado a todos: ' + url)
    })))
    .then(Commands.literal('iniciar_con_intro')
      .then(Commands.argument('segundos_del_video', Arguments.INTEGER.create(event)).executes(ctx => ok(ctx, s => {
        var seg = Arguments.INTEGER.getResult(ctx, 'segundos_del_video')
        var url = leer(s, 'copixts_intro_url', URL_INTRO)
        cmd(s, 'playvideo "' + url + '" @a 100 1.0 false 20 20 false false')
        s.scheduleInTicks(Math.max(1, seg) * 20 + 20, () => { cmd(s, 'stopvideo @a'); iniciar(s) })
        responder(ctx, 'Intro en pantalla. La cuenta regresiva empieza en ' + seg + ' segundos.')
      }))))
    .then(Commands.literal('intro_url')
      .then(Commands.argument('url', Arguments.GREEDY_STRING.create(event)).executes(ctx => ok(ctx, s => {
        var url = String(Arguments.GREEDY_STRING.getResult(ctx, 'url')).trim()
        guardar(s, 'copixts_intro_url', url)
        responder(ctx, 'Video de intro guardado: ' + url)
      }))))
    .then(Commands.literal('lobby').executes(ctx => ok(ctx, s => {
      guardar(s, 'copixts_estado', 'espera')
      jugadores(s).forEach(n => { if (!esStaff(s, n)) aLobby(s, n) })
      responder(ctx, 'Todos de vuelta a la sala de espera (el evento queda en pausa: sin oleadas).')
    })))
    .then(Commands.literal('logo').executes(ctx => ok(ctx, s => { colgarLogo(s); responder(ctx, 'Logo del panel colgado otra vez (' + cmd(s, 'execute if entity @e[type=minecraft:glow_item_frame,tag=copixts_logo]') + ' de 84 marcos).') })))
    .then(Commands.literal('reconstruir_lobby').executes(ctx => ok(ctx, s => {
      guardar(s, 'copixts_lobby', ''); construirLobby(s, 1); responder(ctx, 'Volviendo a colocar la sala de espera...')
    })))
    .then(Commands.literal('ir').executes(ctx => ok(ctx, s => {
      comoJugador(ctx, 'tag @s add copixts_staff')
      if (comoJugador(ctx, 'execute if entity @s[tag=copixts_staff]') <= 0) { responder(ctx, 'Este comando lo tiene que usar un jugador (desde la consola: /evento staff <nombre>).'); return }
      var c = centro(s)
      // primero al mundo (spreadplayers no cambia de dimensión) y luego a suelo seguro cerca del punto de aparición
      comoJugador(ctx, 'effect give @s minecraft:slow_falling 20 0 true')
      comoJugador(ctx, 'execute in minecraft:overworld run tp @s ' + c[0] + ' 200 ' + c[1])
      if (comoJugador(ctx, 'execute in minecraft:overworld run spreadplayers ' + c[0] + ' ' + c[1] + ' 0 32 false @s') <= 0)
        comoJugador(ctx, 'execute in minecraft:overworld run spreadplayers ' + c[0] + ' ' + c[1] + ' 0 150 false @s')
      comoJugador(ctx, 'tellraw @s ' + JSON.stringify([{ text: '[Copixts Co.] ', color: 'gold', bold: true }, { text: 'Estás en el mundo del evento como staff (no te mandan a la sala). Para volver: /evento volver', color: 'yellow' }]))
    })))
    .then(Commands.literal('volver').executes(ctx => ok(ctx, s => {
      if (comoJugador(ctx, 'execute if entity @s') <= 0) { responder(ctx, 'Este comando lo tiene que usar un jugador.'); return }
      comoJugador(ctx, 'tag @s remove copixts_staff')
      if (estado(s) != 'iniciado') {
        comoJugador(ctx, 'execute in ' + LOBBY + ' run tp @s ' + LOBBY_SPAWN + ' 180 0')
        comoJugador(ctx, 'gamemode adventure @s')
      }
      comoJugador(ctx, 'tellraw @s ' + JSON.stringify([{ text: '[Copixts Co.] ', color: 'gold', bold: true }, { text: 'Ya no eres staff del evento.', color: 'yellow' }]))
    })))
    .then(Commands.literal('staff')
      .then(Commands.argument('jugador', Arguments.WORD.create(event)).executes(ctx => ok(ctx, s => {
        var n = String(Arguments.WORD.getResult(ctx, 'jugador'))
        if (esStaff(s, n)) { cmd(s, 'tag ' + n + ' remove copixts_staff'); responder(ctx, n + ' ya no es staff.') }
        else { cmd(s, 'tag ' + n + ' add copixts_staff'); responder(ctx, n + ' ahora es staff (no lo mueven a la sala, no le llegan hordas).') }
      }))))
    .then(Commands.literal('centro').executes(ctx => ok(ctx, s => {
      var n = quien(ctx); if (!n) { responder(ctx, 'Este comando lo tiene que usar un jugador.'); return }
      // guarda la posición del jugador con comandos (scoreboard) para no depender de métodos de Java
      cmd(s, 'scoreboard objectives add copixts_pos dummy')
      cmd(s, 'execute store result score #x copixts_pos run data get entity ' + n + ' Pos[0]')
      cmd(s, 'execute store result score #z copixts_pos run data get entity ' + n + ' Pos[2]')
      try {
        var sb = s.getScoreboard(), obj = sb.getObjective('copixts_pos')
        guardar(s, 'copixts_centro_x', sb.getOrCreatePlayerScore('#x', obj).getScore())
        guardar(s, 'copixts_centro_z', sb.getOrCreatePlayerScore('#z', obj).getScore())
      } catch (e) { responder(ctx, 'No pude leer tu posición: ' + e); return }
      responder(ctx, 'Los jugadores aparecerán alrededor de aquí al iniciar el evento.')
    })))
    .then(Commands.literal('oleada').executes(ctx => ok(ctx, s => {
      var n = oleada(s, true)
      responder(ctx, 'Oleada lanzada a ' + n + ' jugador(es).' + (n == 0 ? ' Solo les llega a quienes estén en el mundo, en SUPERVIVENCIA y sin ser staff. Para probarla contigo: /evento oleada_a ' + (quien(ctx) || '<jugador>') : ''))
    }))
      .then(Commands.argument('jugador', Arguments.WORD.create(event)).executes(ctx => ok(ctx, s => probarOleada(ctx, s, String(Arguments.WORD.getResult(ctx, 'jugador')))))))
    .then(Commands.literal('oleada_a')
      .then(Commands.argument('jugador', Arguments.WORD.create(event)).executes(ctx => ok(ctx, s => probarOleada(ctx, s, String(Arguments.WORD.getResult(ctx, 'jugador')))))))
    .then(Commands.literal('oleadas')
      .then(Commands.literal('pausar').executes(ctx => ok(ctx, s => { guardar(s, 'copixts_oleadas', 'no'); responder(ctx, 'Oleadas en pausa.') })))
      .then(Commands.literal('reanudar').executes(ctx => ok(ctx, s => {
        guardar(s, 'copixts_oleadas', 'si'); guardar(s, 'copixts_oleada_ms', Date.now() + num(s, 'copixts_oleada_min', MINUTOS_OLEADA) * 60000)
        responder(ctx, 'Oleadas activas. La próxima en ' + num(s, 'copixts_oleada_min', MINUTOS_OLEADA) + ' minutos.')
      })))
      .then(Commands.literal('cada').then(Commands.argument('minutos', Arguments.INTEGER.create(event)).executes(ctx => ok(ctx, s => {
        var m = Math.max(5, Arguments.INTEGER.getResult(ctx, 'minutos'))
        guardar(s, 'copixts_oleada_min', m); guardar(s, 'copixts_oleada_ms', Date.now() + m * 60000)
        responder(ctx, 'Oleadas cada ' + m + ' minutos (la próxima en ' + m + ').')
      })))))
    .then(Commands.literal('dia').then(Commands.argument('numero', Arguments.INTEGER.create(event)).executes(ctx => ok(ctx, s => {
      var d = Math.max(1, Math.min(3, Arguments.INTEGER.getResult(ctx, 'numero')))
      for (var i = num(s, 'copixts_dia_entregado', 0) + 1; i <= d; i++) entregarDia(s, i)
      responder(ctx, 'Suministros entregados hasta el día ' + d + '.')
    }))))
  )
})

function ayuda(ctx) {
  [
    '/evento estado  - cómo va el evento',
    '/evento intro  - muestra el video de intro a todos',
    '/evento iniciar  - cuenta regresiva y todos al mundo',
    '/evento iniciar_con_intro <segundos>  - video y luego inicia',
    '/evento intro_url <enlace>  - cambia el video',
    '/evento lobby  - todos de vuelta a la sala de espera',
    '/evento ir | volver  - tú al mundo como staff / de vuelta',
    '/evento staff <jugador>  - quita o pone staff',
    '/evento centro  - los jugadores aparecerán donde estás',
    '/evento oleada  - lanza una horda ya a todos | /evento oleada_a <jugador>  - prueba con uno (aunque sea staff)',
    '/evento oleadas pausar | reanudar | cada <min>',
    '/evento dia <1-3>  - entrega los suministros hasta ese día',
    '/evento reconstruir_lobby | logo  - vuelve a poner la sala / el logo del panel',
    'Imágenes en paredes: PONER-IMAGEN.bat y luego /function copixts:imagen/<nombre>'
  ].forEach(l => responder(ctx, l))
}
