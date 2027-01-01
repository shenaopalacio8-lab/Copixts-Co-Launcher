// Copixts Co. - control del evento (KubeJS 6, Forge 1.20.1)
// OJO (Rhino de KubeJS): NO usar const/let dentro de bucles ni de try: Rhino deja el primer valor para
// siempre o da "redeclaration of var". Por eso todo es var y los cierres en bucles van en funciones aparte.
// Tampoco existe Math.PI (sale undefined). Probado con el rhino-forge-2001.2.3 del servidor.
//  - Sala de espera: dimensión copixts:lobby (ciudad en ruinas de 100x100). Nadie puede salir de ahí hasta /evento iniciar
//  - /evento iniciar: cuenta regresiva y todos al mundo del evento (repartidos alrededor del punto de aparición)
//  - Oleadas de zombis cada 1h30 (The Hordes) a cada jugador, solo si alrededor hay sitio donde puedan aparecer
//  - Suministros automáticos: día 1 al empezar, día 2 a las 24 h, día 3 a las 48 h (para llegar bien armados al final)
// Casi todo se hace con comandos normales de Minecraft para que sea fácil de revisar y cambiar.
//  - Luna de sangre: cada 5 noches (y cuando quieras con /evento luna), cielo rojo y zombis de todo tipo
//  - 2 vidas por jugador: al gastarlas queda en espectador para siempre (/evento vidas, /evento revivir)
//  - Ping y TPS del servidor arriba a la derecha (pequeño), avión estrellado con /evento avion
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
var INTRO_SEG = 198                      // lo que dura ese video (197,3 s). Si cambias intro.mp4, cambia este número
var INTRO_MARGEN = 12                    // segundos de más: cada PC tarda distinto en abrir el video
// NUNCA mandar "stopvideo" (30/12/2026): WaterVision quita la pantalla sin apagar el reproductor y a los pocos segundos
// Minecraft se cierra de golpe, sin crash report. Lo mismo si se abre otro video encima. Por eso el video siempre termina solo.
function introMs(server) { return num(server, 'copixts_intro_hasta', 0) - Date.now() }
function introEnMarcha(server) { return introMs(server) > 0 }
function introPoner(server, seg) {
  var url = leer(server, 'copixts_intro_url', URL_INTRO)
  guardar(server, 'copixts_intro_auto', '')              // iniciar_con_intro lo cambia a 'si': la cuenta sale sola al terminar
  if (url == URL_INTRO) seg = Math.max(seg, INTRO_SEG)
  guardar(server, 'copixts_intro_hasta', Date.now() + (seg + INTRO_MARGEN) * 1000)
  cmd(server, 'playvideo "' + url + '" @a 100 1.0 false 20 20 false false')
  return seg + INTRO_MARGEN
}
function introOcupada(ctx, server) {
  if (!introEnMarcha(server)) return false
  responder(ctx, 'La intro todavía se está viendo (faltan ' + Math.ceil(introMs(server) / 1000) + ' segundos). Espera a que termine: cortarla puede cerrarles el juego.')
  return true
}

var LUNA_CADA = 5                        // luna de sangre automática cada cuántas noches (durante el evento)
var LUNA_HORDA_SEG = 120                 // en luna de sangre: una horda a cada jugador cada 2 minutos (antes 1,5 y se pisaban: dos hordas a la vez)
var LUNA_HORDA_TICKS = 1100              // duración de cada horda de luna de sangre (~2 tandas; acaba antes de que llegue la siguiente)
var LUNA_TOPE_JUGADOR = 22               // si un jugador ya tiene esta cantidad de zombis a 48 bloques, no se le manda otra horda
var HUD_TICKS = 40                       // cada cuánto se actualiza el ping/TPS de la esquina (2 s)
var MAX_ZOMBIS = 180                     // con más zombis cargados que esto (o TPS < 15) no se mandan hordas nuevas (antes 260)
var TPS_MINIMO = 15
var DIA_ZOMBIS_CADA = 600                // de día, cada 30 s se revisa si hay que traer zombis de los mods cerca de cada jugador
var DIA_ZOMBIS_MAX = [4, 6, 8]           // zombis de mods que como mínimo rondan a cada jugador de día (día 1, 2, 3 del evento)
var VIDAS = 2                            // vidas por jugador durante el evento; al gastarlas queda en espectador para siempre
var ITEMS_LIMPIEZA = 800
var BORDE_TAMANO = 5000                  // borde del mundo (bloques de lado, centrado en 0 0 = de -2500 a 2500): la zona que se pregenera con Chunky                 // si hay más objetos tirados en el suelo, se limpian solos (con aviso)

// MODO PRUEBAS (PRUEBAS-SOLO-STAFF.bat): mundo aparte "mundo-pruebas" y solo entran los OP.
// Lo escribe iniciar.ps1 en cada arranque en kubejs/config/copixts-modo.json
var MODO_PRUEBAS = (function () {
  try { var j = JsonIO.read('kubejs/config/copixts-modo.json'); if (!j) return false; var v = j.pruebas; if (v == null && j.get) v = j.get('pruebas'); return String(v) == 'true' } catch (e) { return false }
})()
var BORDE_PRUEBAS = 1200                 // en el MUNDO DE PRUEBAS el mapa es más pequeño (de -600 a 600) para pregenerarlo en ~5 minutos
function tamBorde() { return MODO_PRUEBAS ? BORDE_PRUEBAS : BORDE_TAMANO }
var pendientes = {}   // jugadores sin sitio válido para la horda: nombre -> {ms, intentos}
var hudError = false

// ---------------- utilidades ----------------
function D(server) { return server.persistentData }
function leer(server, k, def) { var d = D(server); return d.contains(k) ? String(d.getString(k)) : def }
function guardar(server, k, v) { D(server).putString(k, String(v)) }
function num(server, k, def) { var v = Number(leer(server, k, '')); return isNaN(v) || leer(server, k, '') == '' ? def : v }
function estado(server) { return leer(server, 'copixts_estado', 'espera') }

function cmd(server, c) {
  try { return Number(server.runCommandSilent(c)) || 0 } catch (e) { console.error('[Copixts] Falló el comando: ' + c + ' -> ' + e); return 0 }
}
// Cuántas entidades hay cerca de un jugador. NO usar 'execute as X at @s if entity ...' para contar: con "as" o "at"
// Minecraft devuelve 1 (o 0), no la cantidad, y todos los topes de zombis por jugador fallaban (30/12/2026).
function cuentaCerca(server, n, sel, mover) {         // sel: '@e[...]'; mover: '~-44 ~-10 ~-44' si hace falta
  var p = server.getPlayerList().getPlayerByName(n)
  if (!p) return 0
  return cmd(server, 'execute in ' + String(p.level.dimension) + ' positioned ' + Number(p.getX()).toFixed(2) + ' ' + Number(p.getY()).toFixed(2) + ' ' + Number(p.getZ()).toFixed(2) + (mover ? ' positioned ' + mover : '') + ' if entity ' + sel)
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
  cmd(server, 'gamemode spectator @a[tag=copixts_eliminado,tag=!copixts_otro]')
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

// ¿hay un evento empezado que se dejó en pausa con /evento lobby? (27/12/2026: antes /evento iniciar lo empezaba
// de cero: borraba las muertes, devolvía a los eliminados y el contador volvía al día 1)
function enPausa(server) { return estado(server) == 'espera' && num(server, 'copixts_inicio_ms', 0) > 0 }
// el tiempo corre (la luna final lo congela; si algo la cortó a medias se quedaba congelado para siempre)
// 31/12/2026: el mod TimeControl mueve el tiempo con SU regla (doDaylightCycle_tc) y no hace caso de la de Minecraft. Antes se cambiaba
// solo la de Minecraft, así que el tiempo nunca se paraba (por ejemplo en la luna final).
function tiempoCorre(server, si) {
  var tc = Platform.isLoaded('timecontrol')
  if (tc) cmd(server, 'gamerule doDaylightCycle_tc ' + (si ? 'true' : 'false'))
  cmd(server, 'gamerule doDaylightCycle ' + (si && !tc ? 'true' : 'false'))
}
function soltarTiempo(server) { tiempoCorre(server, true) }
// deja el evento como nuevo: vidas, eliminados, días, suministros, lunas y día 2 (la base colocada se conserva)
function reiniciarTodo(server) {
  try { if (senalEnCurso(d2(server)) || d2(server).lunaFinal) d2quitarTodo(server) } catch (e) { console.warn('[Copixts] reiniciar (día 2): ' + e) }
  quitarCalma(server)
  if (lunaActiva(server)) finLuna(server, true)
  soltarTiempo(server)
  try { d2guardar(server, d2baseDe(d2(server))); d2barrasFuera(server) } catch (e) { console.warn('[Copixts] reiniciar (día 2): ' + e) }
  tablaNueva(server); guardar(server, 'copixts_prot_usos', '')
  guardarMuertes(server, {})
  ;['copixts_inicio_ms', 'copixts_dia_entregado', 'copixts_noches', 'copixts_oleada_ms'].forEach(k => guardar(server, k, 0))
  ;['copixts_dia_fijo', 'copixts_avisado', 'copixts_luna_pedida', 'copixts_sitios'].forEach(k => guardar(server, k, ''))
  guardar(server, 'copixts_luna_revisada', -1)
  guardar(server, 'copixts_estado', 'espera')
  pendientes = {}
  nuevaEra(server)
  cmd(server, 'gamemode adventure @a[gamemode=spectator,tag=!copixts_staff]')
  jugadores(server).forEach(n => { if (!esStaff(server, n)) aLobby(server, n) })
}
// evento nuevo: fuera las marcas de la vez anterior (los desconectados las pierden al volver: ponerAlDia)
var MARCAS = ['copixts_eliminado', 'copixts_sum1', 'copixts_sum2', 'copixts_sum3', 'copixts_dia2']
function nuevaEra(server) {
  var era = num(server, 'copixts_era', 0) + 1
  guardar(server, 'copixts_era', era)
  MARCAS.forEach(t => cmd(server, 'tag @a remove ' + t))
  cmd(server, 'tag @a add copixts_era' + era)
}
// al entrar: si el evento se reinició mientras no estaba, se le quitan las marcas de la vez anterior
function ponerAlDia(server, n) {
  var era = 'copixts_era' + num(server, 'copixts_era', 0)
  if (cmd(server, 'execute if entity @a[name=' + n + ',tag=' + era + ']') > 0) return
  if (num(server, 'copixts_era', 0) > 0) MARCAS.forEach(t => cmd(server, 'tag ' + n + ' remove ' + t))
  cmd(server, 'tag ' + n + ' add ' + era)
}
// sitio de cada jugador al mandarlo a la sala con el evento empezado: /evento continuar lo devuelve ahí
function sitiosMapa(server) { try { return JSON.parse(leer(server, 'copixts_sitios', '') || '{}') || {} } catch (e) { return {} } }
function apuntarSitio(server, n) {
  if (!enMundo(server, n)) return
  var m = sitiosMapa(server); m[n] = posicionDe(server, n); guardar(server, 'copixts_sitios', JSON.stringify(m))
}
function volverASuSitio(server, n) {
  var m = sitiosMapa(server), p = m[n]
  if (!p) { salidaAlMundo(server, n); return }
  delete m[n]; guardar(server, 'copixts_sitios', JSON.stringify(m))
  cmd(server, 'effect give ' + n + ' minecraft:resistance 20 4 true')
  cmd(server, 'effect give ' + n + ' minecraft:slow_falling 6 0 true')
  if (cmd(server, 'execute in minecraft:overworld run tp ' + n + ' ' + (p[0] + 0.5) + ' ' + p[1] + ' ' + (p[2] + 0.5)) <= 0) { salidaAlMundo(server, n); return }
  cmd(server, 'gamemode ' + (eliminado(server, n) ? 'spectator ' : 'survival ') + n)
}
// sigue un evento en pausa: mismas vidas, mismo día, cada uno donde estaba
function continuar(server) {
  // también deshace un /evento fin hecho sin querer (31/12/2026): el progreso sigue guardado
  if (!enPausa(server) && !(estado(server) == 'fin' && num(server, 'copixts_inicio_ms', 0) > 0)) return false
  guardar(server, 'copixts_estado', 'iniciado'); guardar(server, 'copixts_tabla_fin', '')
  if (!d2(server).lunaFinal && !enCalma(server)) soltarTiempo(server)      // en la luna final el tiempo va parado
  guardar(server, 'copixts_oleada_ms', Date.now() + num(server, 'copixts_oleada_min', MINUTOS_OLEADA) * 60000); guardar(server, 'copixts_avisado', '')
  jugadores(server).forEach(n => { if (!esStaff(server, n) || eliminado(server, n)) volverASuSitio(server, n) })
  protGracia(server, 30)
  titulo(server, '@a', 'EL EVENTO CONTINÚA', 'Día ' + diaActual(server) + ' - vuelves donde estabas', 'gold')
  console.info('[Copixts] Evento retomado (día ' + diaActual(server) + ').')
  return true
}
// empieza el día N de verdad: se queda FIJO en ese día (no depende de que hayan pasado 24 h justas)
function empezarDia(server, d) {
  if (estado(server) != 'iniciado') { if (!continuar(server)) return false }
  guardar(server, 'copixts_dia_fijo', d)
  guardar(server, 'copixts_oleada_ms', Date.now() + num(server, 'copixts_oleada_min', MINUTOS_OLEADA) * 60000); guardar(server, 'copixts_avisado', '')
  for (var i = num(server, 'copixts_dia_entregado', 0) + 1; i <= d; i++) entregarDia(server, i)
  server.scheduleInTicks(90, () => {
    titulo(server, '@a', 'DÍA ' + d, ['', 'Sobrevive', 'Algo se escucha en la radio...', 'El final está cerca'][d], 'dark_red')
    cmd(server, 'execute as @a at @s run playsound minecraft:event.raid.horn master @s ~ ~ ~ 1 0.8')
  })
  console.info('[Copixts] Empieza el día ' + d + '.')
  return true
}

// el video termina SOLO en cada PC; cuando ya terminó en todas, cuenta regresiva de 10 s y al mundo
function iniciarConIntro(ctx, server, seg) {
  if (avisoPausa(ctx, server)) return
  if (estado(server) == 'iniciado') { responder(ctx, 'El evento ya había empezado.'); return }
  if (introOcupada(ctx, server)) return
  var suya = leer(server, 'copixts_intro_url', URL_INTRO) != URL_INTRO
  if (suya && seg <= 0) { responder(ctx, 'Tienes otro video puesto: escribe cuántos segundos dura. /evento iniciar_con_intro <segundos>'); return }
  var total = introPoner(server, seg), marca = num(server, 'copixts_intro_hasta', 0)
  guardar(server, 'copixts_intro_auto', 'si')
  server.scheduleInTicks(total * 20, () => { if (num(server, 'copixts_intro_hasta', 0) == marca) { guardar(server, 'copixts_intro_hasta', 0); iniciar(server) } })
  if (!suya && seg > 0 && seg < INTRO_SEG) responder(ctx, 'El número son los segundos que dura el video, no la espera. Uso los ' + INTRO_SEG + ' que dura la intro.')
  responder(ctx, 'Intro en pantalla. Dura ' + Math.floor(total / 60) + ' min ' + total % 60 + ' s; después sale sola la cuenta regresiva de 10 segundos.')
}
function iniciar(server) {
  if (estado(server) == 'iniciado' || enPausa(server)) return false
  if (estado(server) == 'cuenta' && Date.now() - num(server, 'copixts_cuenta_ms', 0) < 20000) return false     // ya hay una cuenta en marcha
  guardar(server, 'copixts_estado', 'cuenta'); guardar(server, 'copixts_cuenta_ms', Date.now())
  cmd(server, 'execute as @a at @s run playsound minecraft:block.bell.use master @s ~ ~ ~ 1 0.6')
  for (var i = 10; i >= 1; i--) programarCuenta(server, i)
  server.scheduleInTicks(10 * 20 + 2, () => {
    if (estado(server) != 'cuenta') return                    // se canceló con /evento lobby durante la cuenta
    var ahora = Date.now()
    guardar(server, 'copixts_estado', 'iniciado')
    guardarMuertes(server, {})
    tablaNueva(server); guardar(server, 'copixts_prot_usos', '')
    nuevaEra(server)
    soltarTiempo(server)
    guardar(server, 'copixts_dia_entregado', 0); guardar(server, 'copixts_dia_fijo', ''); guardar(server, 'copixts_noches', 0); guardar(server, 'copixts_sitios', '')
    guardar(server, 'copixts_inicio_ms', ahora)
    guardar(server, 'copixts_oleada_ms', ahora + MINUTOS_OLEADA * 60000)
    guardar(server, 'copixts_avisado', '')
    cmd(server, 'tag @a[tag=!copixts_staff,gamemode=!creative,gamemode=!spectator] add copixts_salida')
    salidaAlMundo(server, '@a[tag=copixts_salida]')
    protGracia(server, 45)                                    // que nadie muera antes de ver el mundo
    cmd(server, 'tag @a remove copixts_salida')
    cmd(server, 'effect give @a[gamemode=survival] minecraft:blindness 4 0 true')
    cmd(server, 'effect give @a[gamemode=survival] minecraft:nausea 8 0 true')
    if (leer(server, 'copixts_borde', '') == '') ponerBorde(server, tamBorde())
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
  var fijo = num(server, 'copixts_dia_fijo', 0)                 // /evento empezar_dia manda sobre el reloj
  if (fijo) return Math.max(1, Math.min(3, fijo))
  var ini = num(server, 'copixts_inicio_ms', 0)
  if (!ini) return 1
  return Math.min(3, Math.floor((Date.now() - ini) / DIA_MS) + 1)
}
// ---------------- protección contra el lag ----------------
var cacheCarga = { t: -100, zombis: 0, tps: 20 }
function carga(server) {
  var t = Number(server.getTickCount())
  if (t - cacheCarga.t >= 20) {
    cacheCarga.t = t
    cacheCarga.zombis = cmd(server, 'execute in minecraft:overworld if entity @e[type=#copixts:zombis]')
    cacheCarga.tps = tpsDe(server)
  }
  return cacheCarga
}
function servidorAguanta(server, para) {
  var c = carga(server)
  if (c.tps >= TPS_MINIMO && c.zombis < MAX_ZOMBIS) return true
  console.warn('[Copixts] Horda ' + (para || '') + ' aplazada: TPS ' + c.tps.toFixed(1) + ', zombis cargados ' + c.zombis + ' (para no dar lag a todos)')
  return false
}
function limpiarSuelo(server, avisar) {
  var n = cmd(server, 'execute in minecraft:overworld if entity @e[type=minecraft:item]')
  if (avisar) {
    msg(server, '@a', 'Hay ' + n + ' objetos tirados en el suelo: se borran en 30 segundos para que no haya lag. ¡Recoge lo que quieras guardar!', 'gold')
    server.scheduleInTicks(600, () => limpiarSuelo(server, false))
    return n
  }
  var a = cmd(server, 'execute in minecraft:overworld run kill @e[type=minecraft:item,tag=!copixts_muerte]')     // lo que soltó un jugador al morir no se borra (desaparece solo a los 5 min)
  var b = cmd(server, 'execute in minecraft:overworld run kill @e[type=minecraft:experience_orb]')
  msg(server, '@a', 'Suelo limpio: ' + a + ' objetos y ' + b + ' orbes de experiencia borrados.', 'gray')
  console.info('[Copixts] Limpieza: ' + a + ' objetos, ' + b + ' orbes')
  return a
}
function revisarSuelo(server) {
  if (leer(server, 'copixts_limpieza', 'si') != 'si') return
  if (num(server, 'copixts_limpieza_ms', 0) > Date.now()) return
  var n = cmd(server, 'execute in minecraft:overworld if entity @e[type=minecraft:item]')
  if (n >= ITEMS_LIMPIEZA) { guardar(server, 'copixts_limpieza_ms', Date.now() + 3 * 60000); limpiarSuelo(server, true) }
}

function hordaA(server, n) {
  if (!servidorAguanta(server, 'a ' + n)) { pendientes[n] = { ms: Date.now() + 5 * 60000, intentos: 1 }; return }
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
  if (estCalma(ctx, server)) return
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
    var cerca = cuentaCerca(server, n, '@e[type=#copixts:zombis,distance=..48]')
    var lejos = cuentaCerca(server, n, '@e[type=#copixts:zombis,distance=..128]')
    responder(ctx, seg + ' s después: ' + cerca + ' zombis a menos de 48 bloques de ' + n + ' y ' + lejos + ' a menos de 128.')
  })
}

// ---------------- ping y TPS en la esquina superior derecha ----------------
// Lo dibuja KubeJS en el cliente (el launcher ya trae KubeJS): texto pequeño, se actualiza cada 2 s.
function tpsDe(server) {
  var ms = NaN
  try { ms = Number(server.getAverageTickTime()) } catch (e) { }
  if (isNaN(ms) || ms <= 0) {
    try { var a = server.tickTimes, sum = 0; for (var i = 0; i < a.length; i++) sum += Number(a[i]); ms = sum / a.length / 1000000 } catch (e) { }
  }
  if (isNaN(ms) || ms <= 0) ms = 50
  return Math.min(20, 1000 / ms)
}
function pingDe(p) {
  var v = null
  try { v = p.latency } catch (e) { }
  if (v == null || isNaN(Number(v))) { try { v = p.connection.latency } catch (e) { v = null } }
  return v == null || isNaN(Number(v)) ? -1 : Number(v)
}
function tieneTag(p, tag) {
  try { return p.getTags().contains(tag) } catch (e) { }
  try { return p.tags.contains(tag) } catch (e) { }
  return false
}
function corazones(n) { var t = ''; for (var i = 0; i < n; i++) t += '\u2764'; return t }
function textoHud(ping, tps, vidas) {
  var S = '\u00a7'
  var tv = ''
  if (vidas != null) tv = ' ' + S + '8| ' + S + '7Vidas ' + (vidas <= 0 ? S + '8\u2620' : (vidas == 1 ? S + 'c' : S + 'a') + corazones(vidas))
  var cp = ping < 0 ? '7' : ping < 80 ? 'a' : ping < 160 ? 'e' : 'c'
  var ct = tps >= 19 ? 'a' : tps >= 15 ? 'e' : 'c'
  return (MODO_PRUEBAS ? S + 'c' + S + 'lPRUEBAS ' + S + '8| ' : '') + S + '7Ping ' + S + cp + (ping < 0 ? '?' : ping) + 'ms ' + S + '8| ' + S + '7TPS ' + S + ct + (Math.round(tps * 10) / 10).toFixed(1) + tv
}
function pintarUno(p, tps, server) {
  if (tieneTag(p, 'copixts_sin_hud')) { p.paint({ copixts_hud: { remove: true } }); return }
  var vidas = null
  if (server) vidas = vidasDe(server, String(p.getGameProfile().getName()))      // siempre (antes solo con el evento en marcha)
  p.paint({ copixts_hud: { type: 'text', text: textoHud(pingDe(p), tps, vidas), x: -3, y: 3, alignX: 'right', alignY: 'top', scale: 0.75, shadow: true, draw: 'ingame' } })
}
function quitarHud(p) { try { p.paint({ copixts_hud: { remove: true } }) } catch (e) { } }
function pintarHud(server) {
  if (leer(server, 'copixts_hud', 'si') != 'si') return
  var tps = tpsDe(server)
  var l = server.getPlayerList().getPlayers()
  for (var i = 0; i < l.size(); i++) {
    try { pintarUno(l.get(i), tps, server) } catch (e) { if (!hudError) { hudError = true; console.warn('[Copixts] HUD de ping/TPS: ' + e) } }
  }
}
function hudTodos(server, on) {
  guardar(server, 'copixts_hud', on ? 'si' : 'no')
  if (!on) { var l = server.getPlayerList().getPlayers(); for (var i = 0; i < l.size(); i++) quitarHud(l.get(i)) }
  else pintarHud(server)
}

// ---------------- luna de sangre (Enhanced Celestials + hordas de todos los zombis) ----------------
// El cielo rojo y que aparezcan más zombis de los mods por todas partes lo hace Enhanced Celestials
// (datapack copixts-evento: data/enhancedcelestials/.../blood_moon.json, solo sale cuando la pide el evento).
// Además el evento manda hordas de la tabla copixts_luna (TODOS los tipos de zombis, también los grandes).
function horaMC(server) { return cmd(server, 'time query daytime') }      // 0-23999 (13000 = anochece)
function diaMC(server) { return cmd(server, 'time query day') }
function lunaActiva(server) { return num(server, 'copixts_luna_activa', -1) >= 0 }
function lunaSangre(server) {
  guardar(server, 'copixts_luna_activa', diaMC(server))
  guardar(server, 'copixts_luna_horda_ms', Date.now() + 25000)
  cmd(server, 'weather clear')
  cieloRojo(server, 1)
  titulo(server, '@a', 'LUNA DE SANGRE', 'Esta noche salen todos los zombis. Busca refugio.', 'dark_red')
  cmd(server, 'execute as @a at @s run playsound minecraft:entity.wither.spawn master @s ~ ~ ~ 0.6 0.5')
  msg(server, '@a', 'Sale la luna de sangre: aparecen zombis de todo tipo y llegan hordas cada pocos minutos hasta que amanezca. No se puede dormir.', 'red')
  console.info('[Copixts] Luna de sangre.')
}
// Cielo rojo de Enhanced Celestials. Si no la acepta a la primera (p. ej. justo dejó de llover), reintenta.
function cieloRojo(server, intento) {
  if (cmd(server, 'enhancedcelestials setLunarEvent enhancedcelestials:blood_moon') > 0) { console.info('[Copixts] Cielo rojo puesto (intento ' + intento + ').'); return }
  if (intento >= 4) { console.warn('[Copixts] Enhanced Celestials no aceptó la luna de sangre tras 4 intentos. Las hordas salen igual.'); return }
  server.scheduleInTicks(intento * 60, () => { if (lunaActiva(server)) cieloRojo(server, intento + 1) })
}
// Zombis más rápidos y fuertes mientras dure la luna (se renueva cada 10 s)
function zombisFuriosos(server) {
  cmd(server, 'execute in minecraft:overworld run effect give @e[type=#copixts:zombis] minecraft:speed 12 0 true')
  cmd(server, 'execute in minecraft:overworld run effect give @e[type=#copixts:zombis] minecraft:strength 12 0 true')
  cmd(server, 'execute in minecraft:overworld run effect give @e[type=#copixts:zombis] minecraft:resistance 12 0 true')
}
function finLuna(server, forzada) {
  guardar(server, 'copixts_luna_activa', -1)
  if (forzada) cmd(server, 'enhancedcelestials setLunarEvent enhancedcelestials:default')
  titulo(server, '@a', forzada ? 'Se acabó la luna de sangre' : 'Amaneció', 'Sobreviviste a la luna de sangre', 'gold')
}
function hordaLuna(server, n) {
  if (!servidorAguanta(server, 'de luna a ' + n)) return
  // límite por jugador: si ya tiene muchos zombis alrededor, esta vez no se le manda horda
  var cerca = cuentaCerca(server, n, '@e[type=#copixts:zombis,distance=..48]')
  if (cerca >= LUNA_TOPE_JUGADOR) { console.info('[Copixts] Horda de luna a ' + n + ' aplazada: ya tiene ' + cerca + ' zombis cerca'); return }
  if (cmd(server, 'hordes start ' + n + ' ' + LUNA_HORDA_TICKS + ' hordes:copixts_luna') <= 0) cmd(server, 'hordes start ' + n + ' ' + LUNA_HORDA_TICKS)
  cmd(server, 'execute as ' + n + ' at @s run playsound minecraft:entity.zombie.ambient master @s ~ ~ ~ 1 0.5')
}
// ratos sin zombis, hordas ni lunas (otro script puede pedirlos con calmaActiva)
function enCalma(server) { return typeof calmaActiva == 'function' && calmaActiva(server) }
function quitarCalma(server) { try { if (enCalma(server)) calmaFin(server) } catch (e) { console.warn('[Copixts] calma: ' + e) } }
function relojLuna(server, est) {
  if (enCalma(server)) return
  var h = horaMC(server)
  if (lunaActiva(server)) {
    if (h < 12900 || h >= 23000) { finLuna(server, false); return }
    if (Number(server.getTickCount()) % 200 < 20) zombisFuriosos(server)
    if (Date.now() >= num(server, 'copixts_luna_horda_ms', 0)) {
      guardar(server, 'copixts_luna_horda_ms', Date.now() + LUNA_HORDA_SEG * 1000)
      var n = 0
      jugadores(server).forEach(j => { if (elegible(server, j) && lugarValido(server, j)) { hordaLuna(server, j); n++ } })
      if (n) console.info('[Copixts] Horda de luna de sangre a ' + n + ' jugador(es)')
    }
    return
  }
  if (h < 13000 || h >= 13600) return
  var d = diaMC(server)
  if (num(server, 'copixts_luna_revisada', -1) == d) return
  guardar(server, 'copixts_luna_revisada', d)
  if (leer(server, 'copixts_luna_pedida', '') == 'si') { guardar(server, 'copixts_luna_pedida', ''); lunaSangre(server); return }
  if (est != 'iniciado' || leer(server, 'copixts_luna_auto', 'si') != 'si') return
  var noches = num(server, 'copixts_noches', 0) + 1
  guardar(server, 'copixts_noches', noches)
  if (noches % num(server, 'copixts_luna_cada', LUNA_CADA) == 0) lunaSangre(server)
}

// ---------------- avión estrellado (estructura copixts:avion, 70x22x44) ----------------
// Se coloca centrado donde estás, con el suelo de la estructura a la altura del suelo que pisas.
// estructura 112 x 30 x 64 (avión v2 con interior); el suelo de la estructura está a 3 bloques de su base
var ROTACIONES = { '0': ['none', -56, -32], '90': ['clockwise_90', 32, -56], '180': ['180', 56, 32], '270': ['counterclockwise_90', -32, 56] }
function posicionDe(server, n) {
  cmd(server, 'scoreboard objectives add copixts_pos dummy')
  cmd(server, 'execute store result score #x copixts_pos run data get entity ' + n + ' Pos[0]')
  cmd(server, 'execute store result score #y copixts_pos run data get entity ' + n + ' Pos[1]')
  cmd(server, 'execute store result score #z copixts_pos run data get entity ' + n + ' Pos[2]')
  var sb = server.getScoreboard(), obj = sb.getObjective('copixts_pos')
  return [sb.getOrCreatePlayerScore('#x', obj).getScore(), sb.getOrCreatePlayerScore('#y', obj).getScore(), sb.getOrCreatePlayerScore('#z', obj).getScore()]
}
function despejarVegetacion(server, n, girado) {
  // quita árboles, hojas y plantas donde va a quedar el avión (no toca la tierra ni las construcciones)
  // zona: 116 x 26 x 68 bloques (girada si el avión va a 90/270), en trozos porque fill admite 32768 bloques
  var filtros = ['#minecraft:leaves', '#minecraft:logs', 'minecraft:grass', 'minecraft:tall_grass', '#minecraft:flowers', 'minecraft:fern', 'minecraft:large_fern', 'minecraft:snow']
  var largo = 58, ancho = 34, i, a, b
  for (i = 0; i < filtros.length; i++) {
    for (a = -largo; a < largo; a += 29) {
      for (b = -ancho; b < ancho; b += 34) {
        var x1 = girado ? b : a, x2 = girado ? b + 33 : a + 28, z1 = girado ? a : b, z2 = girado ? a + 28 : b + 33
        despejarCuarto(server, n, '~' + x1 + ' ~ ~' + z1 + ' ~' + x2 + ' ~25 ~' + z2, filtros[i])
      }
    }
  }
}
function despejarCuarto(server, n, zona, filtro) {
  cmd(server, 'execute as ' + n + ' at @s run fill ' + zona + ' minecraft:air replace ' + filtro)   // fill admite máx. 32768 bloques
}
function ponerAvion(ctx, server, rot) {
  var n = quien(ctx), hay = leer(server, 'copixts_avion', '')
  if (hay && !estSeguro(ctx, 'avion', 'YA HAY UN AVIÓN en ' + hay + '. Esto pone OTRO donde estás (el viejo no se quita solo)' + (estado(server) == 'iniciado' ? ', encima de lo que haya, con el evento EN MARCHA' : '') + '. Si querías ir a verlo: /evento avion_ir.')) return
  if (!n) { responder(ctx, 'Este comando lo tiene que usar un jugador parado donde quiere el avión.'); return }
  var r = ROTACIONES[String(rot)]
  if (!r) { responder(ctx, 'Rotación no válida: usa 0, 90, 180 o 270.'); return }
  if (!enMundo(server, n)) { responder(ctx, 'Ponte en el mundo del evento (no en la sala de espera) donde quieras el avión.'); return }
  despejarVegetacion(server, n, rot == 90 || rot == 270)
  var ok = cmd(server, 'execute as ' + n + ' at @s run place template copixts:avion ~' + r[1] + ' ~-4 ~' + r[2] + ' ' + r[0])
  if (ok <= 0) { responder(ctx, 'No se pudo colocar el avión (¿está el datapack copixts-evento con avion.nbt? Reinicia el servidor con 2-INICIAR-SERVIDOR).'); return }
  var p = posicionDe(server, n)
  guardar(server, 'copixts_avion', p[0] + ' ' + p[1] + ' ' + p[2])
  guardar(server, 'copixts_centro_x', p[0]); guardar(server, 'copixts_centro_z', p[2])
  responder(ctx, 'Avión estrellado colocado en ' + p.join(' ') + ' (rotación ' + rot + '). También quedó como punto de salida: al iniciar, todos aparecen alrededor de los restos. Si no te gusta: /evento avion otra vez en otro sitio (el anterior hay que quitarlo a mano o restaurar copia).')
}

// acaba el evento para todos: tabla final, sin hordas ni lunas. /evento continuar lo deshace
function eventoFin(s) {
  guardar(s, 'copixts_estado', 'fin'); guardar(s, 'copixts_luna_pedida', '')
  quitarCalma(s)
  if (lunaActiva(s)) finLuna(s, true)
  soltarTiempo(s)
  try {                                                     // el día 2 también termina (antes la luna final programada salía igual)
    var sd = d2(s); sd.tLuna = 0; sd.tSenalProg = 0; sd.lunaFinal = false; if (sd.fase == 'programado') sd.fase = 'off'; d2guardar(s, sd)
    cmd(s, 'bossbar remove copixts:senal_cuenta')
    if (senalEnCurso(sd)) senalCerrar(s, 'finalizado')
  } catch (e) { console.warn('[Copixts] fin (día 2): ' + e) }
  titulo(s, '@a', 'FIN DEL EVENTO', '¡Gracias por jugar Biohazard!', 'gold')
  cmd(s, 'execute as @a at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1')
  tablaFinal(s)
}

// ---------------- otros comandos del evento ----------------
// PvP APAGADO DE FÁBRICA (29/12/2026): se pone al encender el servidor. Solo cambia con /evento pvp on, y queda guardado.
function pvp(server, on) {
  try { server.setPvpAllowed(on) } catch (e) { console.warn('[Copixts] PvP: ' + e) }
  cmd(server, 'team add copixts_jugadores')
  cmd(server, 'team modify copixts_jugadores friendlyFire ' + (on ? 'true' : 'false'))
  cmd(server, 'team modify copixts_jugadores seeFriendlyInvisibles false')
  cmd(server, 'team modify copixts_jugadores nametagVisibility always')
  cmd(server, 'team join copixts_jugadores @a')
  guardar(server, 'copixts_pvp', on ? 'si' : 'no')
}
function pvpOcupado(ctx, server) {                          // ahora mismo el daño entre jugadores lo decide otro script
  if (typeof otroBandoActivo != 'function' || !otroBandoActivo(server)) return false
  EST_CALLA = true; responder(ctx, 'No se cambia: ahora hay dos bandos y el daño entre ellos hace falta. Entre compañeros sigue apagado. Al terminar esta parte vuelve solo a como estaba.'); return true
}
function curar(server, sel) {
  cmd(server, 'effect give ' + sel + ' minecraft:instant_health 1 10 true')
  cmd(server, 'effect give ' + sel + ' minecraft:saturation 3 10 true')
  cmd(server, 'effect clear ' + sel + ' minecraft:poison')
  cmd(server, 'effect clear ' + sel + ' minecraft:wither')
  cmd(server, 'effect clear ' + sel + ' minecraft:hunger')
  cmd(server, 'extinguish ' + sel)
}
function descongelarA(server, sel) {
  ['slowness', 'jump_boost', 'mining_fatigue', 'weakness', 'resistance'].forEach(e => cmd(server, 'effect clear ' + sel + ' minecraft:' + e))
  cmd(server, 'tag ' + sel + ' remove copixts_congelado')
}
function congelar(server, on) {
  var sel = '@a[tag=!copixts_staff,gamemode=!creative,gamemode=!spectator]'
  if (on) {
    cmd(server, 'tag ' + sel + ' add copixts_congelado')
    cmd(server, 'effect give ' + sel + ' minecraft:slowness infinite 255 true')
    cmd(server, 'effect give ' + sel + ' minecraft:jump_boost infinite 200 true')   // salto negativo = no salta
    cmd(server, 'effect give ' + sel + ' minecraft:mining_fatigue infinite 255 true')
    cmd(server, 'effect give ' + sel + ' minecraft:weakness infinite 255 true')
    cmd(server, 'effect give ' + sel + ' minecraft:resistance infinite 4 true')
    titulo(server, '@a', 'PAUSA', 'El evento está detenido un momento', 'aqua')
  } else {
    descongelarA(server, '@a[tag=copixts_congelado]')
    titulo(server, '@a', 'SIGAN', '', 'green')
  }
  guardar(server, 'copixts_congelado', on ? 'si' : 'no')
}

// ---------------- zombis de los mods de día, en la superficie ----------------
// Los zombis de los mods solo aparecen solos a oscuras. Durante el evento, de día, el script trae
// algunos cerca de cada jugador (a 24-40 bloques, sobre el terreno, nunca en el agua), sin pasar
// del mínimo por jugador ni del límite global de lag. No se queman con el sol (copixts_zombis.js).
var ZOMBIS_DIA = [
  ['spore:inf_human', 30, 1], ['spore:inf_villager', 14, 1], ['spore:inf_husk', 10, 1], ['spore:inf_hazmat', 6, 1],
  ['undead_revamp2:thelurker', 12, 1], ['undead_revamp2:therabidus', 10, 1], ['undead_revamp2:theswarmer', 10, 1],
  ['cannibal:cannibal', 6, 1], ['spore:leaper', 5, 2], ['spore:slasher', 4, 2], ['undead_revamp2:thespitter', 5, 2],
  ['undead_revamp2:thehunter', 4, 2], ['undead_revamp2:thebidy', 3, 2], ['spore:knight', 3, 3], ['spore:brute', 2, 3],
  ['undead_revamp2:theheavy', 2, 3], ['cannibal:cannibal_butcher', 2, 3], ['mutantmonsters:mutant_zombie', 1, 3]
]
function elegirZombiDia(dia) {
  var total = 0, i
  for (i = 0; i < ZOMBIS_DIA.length; i++) if (ZOMBIS_DIA[i][2] <= dia) total += ZOMBIS_DIA[i][1]
  var r = Math.random() * total
  for (i = 0; i < ZOMBIS_DIA.length; i++) {
    if (ZOMBIS_DIA[i][2] > dia) continue
    r -= ZOMBIS_DIA[i][1]
    if (r <= 0) return ZOMBIS_DIA[i][0]
  }
  return 'spore:inf_human'
}
function traerZombiDia(server, n, id) {
  var a = Math.random() * 6.283185307179586, d = 24 + Math.random() * 16
  var dx = Math.round(Math.cos(a) * d), dz = Math.round(Math.sin(a) * d)
  return cmd(server, 'execute as ' + n + ' at @s positioned ~' + dx + ' ~ ~' + dz + ' positioned over motion_blocking_no_leaves' +
    ' unless block ~ ~-1 ~ minecraft:water unless block ~ ~-1 ~ minecraft:lava unless block ~ ~-1 ~ #minecraft:leaves' +
    ' run summon ' + id + ' ~ ~ ~ {Tags:["copixts_dia"]}')
}
function zombisDeDia(server, est) {
  if (est != 'iniciado' || lunaActiva(server) || enCalma(server)) return
  var h = horaMC(server)
  if (h >= 12300) return                                     // de noche ya salen solos
  var c = carga(server)
  if (c.tps < TPS_MINIMO || c.zombis >= MAX_ZOMBIS) return
  var dia = diaActual(server), max = DIA_ZOMBIS_MAX[dia - 1], traidos = 0
  jugadores(server).forEach(n => {
    if (!elegible(server, n) || ciuDentro(server, n)) return      // en las ciudades los pone copixts_ciudades.js
    var cerca = cuentaCerca(server, n, '@e[type=#copixts:zombis,distance=..48]')
    var faltan = Math.min(2, max - cerca)
    for (var i = 0; i < faltan; i++) if (traerZombiDia(server, n, elegirZombiDia(dia)) > 0) traidos++
  })
  if (traidos) console.info('[Copixts] Zombis de día traídos: ' + traidos)
}

// ---------------- borde del mundo y cierre de la sesión ----------------
// El mundo se pregenera (Chunky) de -2500 a 2500 alrededor de 0 0 (mundo nuevo del 18/12/2026). Generar terreno nuevo es lo que
// más lag da con muchos jugadores, así que el borde no deja salir de esa zona.
function ponerBorde(server, tam) {
  cmd(server, 'execute in minecraft:overworld run worldborder center 0 0')
  cmd(server, 'execute in minecraft:overworld run worldborder set ' + tam)
  cmd(server, 'execute in minecraft:overworld run worldborder warning distance 30')
  guardar(server, 'copixts_borde', tam)
}
var cierreId = 0, cierreEn = 0          // cuándo se apaga (0 = no hay cierre); lo enseña copixts_estado.js
function avisoCierre(server, id, seg) {
  if (id != cierreId) return
  var m = seg >= 60 ? Math.round(seg / 60) + (seg >= 120 ? ' minutos' : ' minuto') : seg + ' segundos'
  titulo(server, '@a', 'El servidor se cierra en ' + m, 'Busca un lugar seguro. Todo se guarda.', 'gold')
  msg(server, '@a', 'La sesión de hoy termina en ' + m + '. Tu inventario y el mundo se guardan; mañana sigues donde quedaste.', 'gold')
}
function cerrarSesion(server, minutos) {
  cierreId++
  var id = cierreId, total = Math.max(1, minutos) * 60
  cierreEn = Date.now() + total * 1000
  var avisos = [600, 300, 120, 60, 30, 10]
  avisoCierre(server, id, total)
  for (var i = 0; i < avisos.length; i++) if (avisos[i] < total) programarAviso(server, id, total - avisos[i], avisos[i])
  server.scheduleInTicks(total * 20, () => {
    if (id != cierreId) return
    console.info('[Copixts] Cierre de la sesión: guardando y apagando.')
    cmd(server, 'save-all flush')
    cmd(server, 'kick @a La sesión de hoy del evento terminó. ¡Mañana seguimos! (Copixts Co.)')
    server.scheduleInTicks(60, () => { if (id == cierreId) cmd(server, 'stop') })
  })
}
function programarAviso(server, id, enSeg, quedan) {
  server.scheduleInTicks(enSeg * 20, () => avisoCierre(server, id, quedan))
}

// ---------------- vidas ----------------
// Cada jugador tiene VIDAS vidas durante el evento (solo cuentan las muertes en el mundo del evento, en
// supervivencia, con el evento iniciado). Al gastarlas queda en ESPECTADOR para siempre (aunque salga y
// vuelva a entrar). Se guarda en el mundo: copixts_muertes = {"nombre": muertes}.
function muertesMapa(server) {
  try { return JSON.parse(leer(server, 'copixts_muertes', '{}')) || {} } catch (e) { return {} }
}
function guardarMuertes(server, m) { guardar(server, 'copixts_muertes', JSON.stringify(m)) }
function vidasMax(server) { return num(server, 'copixts_vidas_max', VIDAS) }
function vidasDe(server, n) { return Math.max(0, vidasMax(server) - (muertesMapa(server)[n] || 0)) }
function eliminado(server, n) { return vidasDe(server, n) <= 0 }
// 31/12/2026: otro script puede hacer algo distinto con quien se queda sin vidas (otroBando), con quien reaparece (trasRevivir)
// o con quien entra (alEntrarExtra). Si no existen, todo va como siempre.
function aEspectador(server, n) {                          // true = lo ha recogido el otro script
  if (typeof otroBando == 'function' && otroBando(server, n)) return true
  cmd(server, 'tag ' + n + ' add copixts_eliminado')
  cmd(server, 'gamemode spectator ' + n)
  return false
}
function registrarMuerte(server, n) {
  if (estado(server) != 'iniciado') return
  var m = muertesMapa(server)
  m[n] = (m[n] || 0) + 1
  guardarMuertes(server, m)
  tablaMuerte(server, n)
  var quedan = vidasDe(server, n)
  console.info('[Copixts] ' + n + ' murió (' + m[n] + ' muertes, le quedan ' + quedan + ' vidas)')
  if (quedan <= 0) msg(server, '@a', n + ' se quedó sin vidas' + (typeof otroBandoActivo == 'function' && otroBandoActivo(server) ? '.' : ' y ya no puede jugar. Ahora observa como espectador.'), 'dark_red')
  else msg(server, '@a', n + ' murió. Le queda' + (quedan == 1 ? ' 1 vida.' : 'n ' + quedan + ' vidas.'), 'red')
}
function despuesDeRevivir(server, n) {
  if (estado(server) == 'espera') return
  if (eliminado(server, n)) {
    if (aEspectador(server, n)) return
    titulo(server, n, 'ELIMINADO', 'Te quedaste sin vidas. Ahora eres espectador.', 'dark_red')
    cmd(server, 'execute as ' + n + ' at @s run playsound minecraft:entity.wither.death master @s ~ ~ ~ 0.6 0.6')
  } else if (estado(server) == 'iniciado') {
    var q = vidasDe(server, n)
    titulo(server, n, q == 1 ? 'ÚLTIMA VIDA' : 'Te quedan ' + q + ' vidas', q == 1 ? 'Si mueres otra vez, quedas fuera del evento' : '', q == 1 ? 'red' : 'gold')
    if (typeof trasRevivir == 'function') trasRevivir(server, n)
  }
}
function revisarVidasAlEntrar(server, n) {
  if (estado(server) == 'espera') return
  if (eliminado(server, n)) { if (!aEspectador(server, n)) msg(server, n, 'Te quedaste sin vidas en el evento: solo puedes mirar como espectador.', 'red') }
  else cmd(server, 'tag ' + n + ' remove copixts_eliminado')
}
// marca los objetos que caen donde murió un jugador para que ninguna limpieza se los borre
function marcarBotin(server, p) {
  server.scheduleInTicks(4, () => cmd(server, 'execute in minecraft:overworld positioned ' + p[0] + ' ' + p[1] + ' ' + p[2] + ' run tag @e[type=minecraft:item,distance=..7] add copixts_muerte'))
}
function esJugadorReal(e) {
  try { if (e.isPlayer()) return true } catch (x) { }
  try { return e.getGameProfile != undefined && e.getGameProfile() != null } catch (x) { return false }
}

EntityEvents.death(event => {
  var e = event.entity
  if (!esJugadorReal(e)) return
  var server = event.server || e.getServer()
  var n = String(e.getGameProfile().getName())
  if (typeof otroBandoDe == 'function' && otroBandoDe(server, n)) return        // no gasta vidas: lo lleva otro script
  if (protMuerte(server, e, n, event.source)) { event.cancel(); return }        // murió por lag o por un corte (copixts_proteccion.js): se levanta donde estaba
  try { if (elegible(server, n)) registrarMuerte(server, n) } catch (err) { console.warn('[Copixts] vidas: ' + err) }
  try { marcarBotin(server, posicionDe(server, n)) } catch (err) { console.warn('[Copixts] botín de muerte: ' + err) }
})
PlayerEvents.respawned(event => {
  var server = event.server
  var n = String(event.player.getGameProfile().getName())
  server.scheduleInTicks(5, () => despuesDeRevivir(server, n))
})

// ---------------- utilidades de comandos ----------------
var ZOMBIS_INVOCABLES = ['spore:inf_human', 'spore:inf_villager', 'spore:inf_husk', 'spore:inf_hazmat', 'undead_revamp2:thelurker',
  'undead_revamp2:therabidus', 'undead_revamp2:theswarmer', 'undead_revamp2:thespitter', 'undead_revamp2:thehunter', 'cannibal:cannibal', 'minecraft:zombie']
function invocarZombi(server, n, i, total) {
  var a = (6.283185307179586 * i) / total, r = 10 + (i % 3) * 3
  var dx = Math.round(Math.cos(a) * r), dz = Math.round(Math.sin(a) * r)
  var id = ZOMBIS_INVOCABLES[Math.floor(Math.random() * ZOMBIS_INVOCABLES.length)]
  var ok = cmd(server, 'execute as ' + n + ' at @s positioned ~' + dx + ' ~ ~' + dz + ' positioned over motion_blocking_no_leaves run summon ' + id + ' ~ ~ ~')
  if (ok <= 0 && id != 'minecraft:zombie') ok = cmd(server, 'execute as ' + n + ' at @s positioned ~' + dx + ' ~ ~' + dz + ' positioned over motion_blocking_no_leaves run summon minecraft:zombie ~ ~ ~')
  return ok > 0 ? 1 : 0
}
function infoJugador(ctx, server, p) {
  var n = String(p.getGameProfile().getName())
  var donde = enLobby(server, n) ? 'sala' : enMundo(server, n) ? 'mundo' : 'otra dimensión'
  var modo = cmd(server, 'execute if entity @a[name=' + n + ',gamemode=survival]') > 0 ? 'supervivencia' :
    cmd(server, 'execute if entity @a[name=' + n + ',gamemode=adventure]') > 0 ? 'aventura' :
    cmd(server, 'execute if entity @a[name=' + n + ',gamemode=creative]') > 0 ? 'creativo' : 'espectador'
  var ping = pingDe(p)
  responder(ctx, n + ': ' + donde + ', ' + modo + (esStaff(server, n) ? ', STAFF' : '') + ', ping ' + (ping < 0 ? '?' : ping + 'ms'))
}

// ---------------- reloj del evento ----------------
ServerEvents.tick(event => {
  var server = event.server
  var t = Number(server.getTickCount())
  if (t % 20 != 0) return
  var est = estado(server)
  if (t % HUD_TICKS == 0) pintarHud(server)
  if (t % 1200 == 0) revisarSuelo(server)
  if (t % DIA_ZOMBIS_CADA == 0) zombisDeDia(server, est)
  relojLuna(server, est)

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
        if (!esStaff(server, n) && enLobby(server, n)) volverASuSitio(server, n)   // llegó tarde (o estaba en la sala desde la pausa)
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
    if (elegible(server, n) && lugarValido(server, n)) { delete pendientes[n]; hordaA(server, n) }     // (si no aguanta, hordaA la vuelve a apuntar)
    else if (p.intentos >= 3) delete pendientes[n]
    else { p.intentos++; p.ms = ahora + 5 * 60000 }
  })
})

ServerEvents.loaded(event => {
  var server = event.server
  // trozos de mapa que se quedaron cargados a la fuerza porque el servidor se cerró a mitad de algo: gastaban memoria para siempre
  if (cmd(server, 'execute in minecraft:overworld run forceload query') > 0) { cmd(server, 'execute in minecraft:overworld run forceload remove all'); console.info('[Copixts] Trozos de mapa que se habían quedado cargados: soltados.') }
  pvp(server, leer(server, 'copixts_pvp', 'no') == 'si')
  if (leer(server, 'copixts_lobby', '') != LOBBY_VERSION) construirLobby(server, 1)
  // si el servidor estuvo apagado (entre sesiones del evento), la próxima horda no cae nada más abrir:
  // se da el tiempo completo de nuevo
  if (estado(server) == 'iniciado' && num(server, 'copixts_oleada_ms', 0) < Date.now() + 10 * 60000) {
    guardar(server, 'copixts_oleada_ms', Date.now() + num(server, 'copixts_oleada_min', MINUTOS_OLEADA) * 60000)
    guardar(server, 'copixts_avisado', '')
  }
  // MUNDO NUEVO: la primera vez que arranca se pone el borde y se empieza a pregenerar todo con Chunky
  if (leer(server, 'copixts_pregen', '') == '') {
    server.scheduleInTicks(200, () => empezarPregen(server))
  }
  // el mapa se quedó a medias (el servidor se cayó o se cerró): Chunky pierde la tarea, así que se vuelve a lanzar. Lo hecho se salta
  else if (leer(server, 'copixts_pregen_fin', '') != 'si' && vehTerrenoEvento(server)) server.scheduleInTicks(400, () => seguirPregen(server))
  // mundo de pruebas creado antes de que se pregenerara: generar terreno jugando es lo que más lag da
  if (MODO_PRUEBAS && leer(server, 'copixts_pregen', '').indexOf('sin pregenerar') >= 0) server.scheduleInTicks(200, () => empezarPregen(server))
  if (MODO_PRUEBAS) console.info('[Copixts] *** MODO PRUEBAS: mundo-pruebas, solo entran los OP ***')
  // el tiempo: parado si la luna final (u otro rato con la hora fija) sigue en marcha; si no, corre (otro mod vuelve a poner las reglas al encender)
  server.scheduleInTicks(60, () => { try { tiempoCorre(server, !(d2(server).lunaFinal || enCalma(server))) } catch (e) { console.warn('[Copixts] tiempo: ' + e) } })
  // se apagó durante los 10 s de la cuenta o viendo la intro: se vuelve a la espera (nadie se queda en una cuenta que ya no existe)
  if (estado(server) == 'cuenta') { guardar(server, 'copixts_estado', 'espera'); console.info('[Copixts] El servidor se apagó en plena cuenta regresiva: vuelve a escribir /evento iniciar') }
  if (introMs(server) > 0) { guardar(server, 'copixts_intro_hasta', 0); guardar(server, 'copixts_intro_auto', ''); console.info('[Copixts] El servidor se apagó durante la intro: cuando vuelvan todos, /evento iniciar (o /evento iniciar_con_intro)') }
  console.info('[Copixts] Evento en estado: ' + estado(server))
})

// ---------------- pregenerar el mundo (Chunky) ----------------
// Genera de antemano todo el terreno dentro del borde para que nadie tenga que generarlo jugando
// (es lo que más lag da). 5000 x 5000 = ~98.000 chunks: ~1-2 h en el portátil. Chunky sigue solo
// donde iba si se reinicia el servidor (config\chunky\config.json: continueOnRestart = true).
// En el MUNDO DE PRUEBAS solo de -600 a 600 (~5.600 chunks, ~5 minutos).
function seguirPregen(server) {
  var va = false
  try { va = Java.loadClass('org.popcraft.chunky.ChunkyProvider').get().getApi().isRunning('minecraft:overworld') } catch (e) { }
  if (va) return
  console.info('[Copixts] EL MAPA ESTABA A MEDIAS: se sigue generando (lo que ya estaba hecho se salta).')
  empezarPregen(server)
}
var pregenDesdeCero = false            // ¿en este encendido se lanzó Chunky desde el principio? (lo usa copixts_vehiculos.js)
function empezarPregen(server) {
  pregenDesdeCero = true
  ponerBorde(server, tamBorde())
  var r = tamBorde() / 2
  cmd(server, 'chunky world minecraft:overworld')
  cmd(server, 'chunky center 0 0')
  cmd(server, 'chunky shape square')
  cmd(server, 'chunky radius ' + r)
  cmd(server, 'chunky start')
  cmd(server, 'chunky confirm')
  guardar(server, 'copixts_pregen', 'iniciado')
  console.info('[Copixts] MUNDO NUEVO: pregenerando de -' + r + ' a ' + r + ' con Chunky (' + (MODO_PRUEBAS ? '~5 minutos' : '1-2 horas') + '). Mejor que nadie juegue mientras tanto. Progreso: /evento pregenerar')
  if (MODO_PRUEBAS) msg(server, '@a', 'Generando el terreno del mundo de pruebas (~5 minutos). Hasta que acabe habrá lag; después irá fluido. Progreso: /evento pregenerar', 'gold')
}

function esOp(server, jugador) {
  try { return server.getPlayerList().isOp(jugador.getGameProfile()) } catch (e) { }
  try { return jugador.hasPermissions(2) } catch (e) { }
  return false
}
PlayerEvents.loggedIn(event => {
  var server = event.server
  var n = String(event.player.getGameProfile().getName())
  if (MODO_PRUEBAS && !esOp(server, event.player)) {
    console.info('[Copixts] Modo pruebas: ' + n + ' no es OP, se le saca.')
    server.scheduleInTicks(5, () => cmd(server, 'kick ' + n + ' El servidor est\u00e1 en MODO PRUEBAS: solo puede entrar el staff. Vuelve cuando abra el evento.'))
    return
  }
  if (MODO_PRUEBAS) server.scheduleInTicks(60, () => msg(server, n, 'Est\u00e1s en el MUNDO DE PRUEBAS (solo staff). Nada de aqu\u00ed afecta al mundo del evento. Gu\u00eda: /evento pruebas', 'aqua'))
  ponerAlDia(server, n)
  server.scheduleInTicks(40, () => {
    var est = estado(server)
    // se fue con el evento congelado y ya se descongeló: se le quita al volver
    if (leer(server, 'copixts_congelado', 'no') != 'si') { if (cmd(server, 'execute if entity @a[name=' + n + ',tag=copixts_congelado]') > 0) descongelarA(server, n) }
    if (est == 'espera' && !esStaff(server, n) && !enLobby(server, n)) aLobby(server, n)
    if (est == 'iniciado' && !esStaff(server, n) && enLobby(server, n)) volverASuSitio(server, n)
    cmd(server, 'team join copixts_jugadores ' + n)
    revisarVidasAlEntrar(server, n)
    if (typeof alEntrarExtra == 'function') alEntrarExtra(server, n)
  })
})

// ---------------- comandos ----------------
ServerEvents.commandRegistry(event => {
  var Commands = event.commands, Arguments = event.arguments
  var ok = estOk

  event.register(Commands.literal('evento')
    .requires(s => s.hasPermission(2))
    .executes(ctx => ok(ctx, s => ayuda(ctx)))
    .then(Commands.literal('ayuda').executes(ctx => ok(ctx, s => ayuda(ctx))))
    .then(Commands.literal('estado').executes(ctx => ok(ctx, s => {
      var prox = num(s, 'copixts_oleada_ms', 0)
      var falta = prox ? Math.max(0, Math.round((prox - Date.now()) / 60000)) : '-'
      responder(ctx, 'Estado: ' + estado(s) + ' | día ' + diaActual(s) + ' | suministros entregados hasta el día ' + num(s, 'copixts_dia_entregado', 0) +
        ' | oleadas: ' + leer(s, 'copixts_oleadas', 'si') + ' cada ' + num(s, 'copixts_oleada_min', MINUTOS_OLEADA) + ' min | próxima en ' + falta + ' min')
      var cadaL = num(s, 'copixts_luna_cada', LUNA_CADA), noches = num(s, 'copixts_noches', 0)
      responder(ctx, 'Luna de sangre: ' + (lunaActiva(s) ? 'AHORA' : leer(s, 'copixts_luna_pedida', '') == 'si' ? 'esta noche' : 'no') +
        ' | automática: ' + leer(s, 'copixts_luna_auto', 'si') + ' cada ' + cadaL + ' noches (faltan ' + (cadaL - (noches % cadaL)) + ')' +
        ' | ping/TPS en pantalla: ' + leer(s, 'copixts_hud', 'si') + ' | PvP: ' + leer(s, 'copixts_pvp', 'no') +
        ' | avión: ' + leer(s, 'copixts_avion', 'no colocado'))
    })))
    .then(Commands.literal('iniciar').executes(ctx => ok(ctx, s => {
      if (avisoPausa(ctx, s) || introOcupada(ctx, s)) return
      responder(ctx, iniciar(s) ? 'Cuenta regresiva iniciada.' : estado(s) == 'cuenta' ? 'La cuenta regresiva ya está en marcha.' : 'El evento ya había empezado (usa /evento lobby para volver a la sala de espera).')
    })))
    .then(Commands.literal('continuar').executes(ctx => ok(ctx, s => {
      responder(ctx, continuar(s) ? 'Evento retomado en el día ' + diaActual(s) + ': cada uno vuelve donde estaba, con sus vidas. Próxima horda en ' + num(s, 'copixts_oleada_min', MINUTOS_OLEADA) + ' min.' :
        estado(s) == 'iniciado' ? 'El evento ya está en marcha (día ' + diaActual(s) + ').' : 'No hay ningún evento en pausa. Para empezar uno nuevo: /evento iniciar')
    })))
    .then(Commands.literal('empezar_dia').then(Commands.argument('numero', Arguments.INTEGER.create(event)).executes(ctx => ok(ctx, s => {
      var d = Math.max(1, Math.min(3, Arguments.INTEGER.getResult(ctx, 'numero')))
      if (estCalma(ctx, s)) return
      if (!empezarDia(s, d)) { responder(ctx, 'El evento todavía no ha empezado: primero /evento iniciar.'); return }
      responder(ctx, 'Empieza el DÍA ' + d + ' (queda fijo en ese día): hordas y zombis del día ' + d + ' y suministros entregados.' + (d == 2 ? ' Para la señal de radio: /senal iniciar 15 (con la base ya puesta).' : ''))
    }))))
    .then(Commands.literal('reiniciar_todo').executes(ctx => ok(ctx, s => {
      responder(ctx, 'ESTO BORRA el progreso del evento: vidas, eliminados, día, suministros entregados y el día 2 (NO toca el mundo, los inventarios ni la base). Si estás seguro: /evento reiniciar_todo confirmar')
    }))
      .then(Commands.literal('confirmar').executes(ctx => ok(ctx, s => { reiniciarTodo(s); responder(ctx, 'Evento como nuevo: todos en la sala y con ' + vidasMax(s) + ' vidas. Para empezar: /evento iniciar') }))))
    .then(Commands.literal('revisar').executes(ctx => ok(ctx, s => revisarTodo(ctx, s))))
    .then(Commands.literal('intro').executes(ctx => ok(ctx, s => {
      if (introOcupada(ctx, s)) return
      introPoner(s, 0)
      responder(ctx, 'Video de intro enviado a todos: ' + leer(s, 'copixts_intro_url', URL_INTRO))
    })))
    .then(Commands.literal('iniciar_con_intro').executes(ctx => ok(ctx, s => iniciarConIntro(ctx, s, 0)))
      .then(Commands.argument('segundos_del_video', Arguments.INTEGER.create(event)).executes(ctx => ok(ctx, s => iniciarConIntro(ctx, s, Arguments.INTEGER.getResult(ctx, 'segundos_del_video'))))))
    .then(Commands.literal('intro_url')
      .then(Commands.argument('url', Arguments.GREEDY_STRING.create(event)).executes(ctx => ok(ctx, s => {
        var url = String(Arguments.GREEDY_STRING.getResult(ctx, 'url')).trim()
        guardar(s, 'copixts_intro_url', url)
        responder(ctx, 'Video de intro guardado: ' + url)
      }))))
    .then(Commands.literal('lobby').executes(ctx => ok(ctx, s => {
      var iba = estado(s) == 'iniciado'
      jugadores(s).forEach(n => { if (!esStaff(s, n) || eliminado(s, n)) { if (iba) apuntarSitio(s, n); aLobby(s, n) } })
      guardar(s, 'copixts_estado', 'espera')
      responder(ctx, 'Todos de vuelta a la sala de espera.' + (enPausa(s) ? ' El evento queda EN PAUSA (sin oleadas). Para seguir donde iban, con sus vidas: /evento continuar' : ''))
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
        // se mira la ETIQUETA, no esStaff(): quien está en creativo cuenta como staff y el comando siempre decía "ya no es staff"
        if (cmd(s, 'execute if entity @a[name=' + n + ']') <= 0) { responder(ctx, n + ' no está conectado (revisa que el nombre esté bien escrito).'); return }
        if (cmd(s, 'execute if entity @a[name=' + n + ',tag=copixts_staff]') > 0) {
          cmd(s, 'tag ' + n + ' remove copixts_staff')
          responder(ctx, n + ' ya no es staff.' + (esCreativo(s, n) ? ' OJO: sigue en creativo/espectador y así el evento tampoco lo toca; para jugar: /gamemode survival ' + n : ''))
        } else { cmd(s, 'tag ' + n + ' add copixts_staff'); responder(ctx, n + ' ahora es staff (no lo mueven a la sala, no le llegan hordas).') }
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
      if (estCalma(ctx, s)) return
      var n = oleada(s, true)
      responder(ctx, 'Oleada lanzada a ' + n + ' jugador(es).' + (n == 0 ? ' Solo les llega a quienes estén en el mundo, en SUPERVIVENCIA y sin ser staff. Para probarla contigo: /evento oleada_a ' + (quien(ctx) || '<jugador>') : ''))
    }))
      .then(Commands.argument('jugador', Arguments.WORD.create(event)).executes(ctx => ok(ctx, s => probarOleada(ctx, s, String(Arguments.WORD.getResult(ctx, 'jugador')))))))
    .then(Commands.literal('oleada_a')
      .then(Commands.argument('jugador', Arguments.WORD.create(event)).executes(ctx => ok(ctx, s => probarOleada(ctx, s, String(Arguments.WORD.getResult(ctx, 'jugador')))))))
    .then(Commands.literal('oleadas')
      .then(Commands.literal('pausar').executes(ctx => ok(ctx, s => { guardar(s, 'copixts_oleadas', 'no'); responder(ctx, 'Oleadas en pausa.') })))
      .then(Commands.literal('reanudar').executes(ctx => ok(ctx, s => {
        if (estCalma(ctx, s)) return
        guardar(s, 'copixts_oleadas', 'si'); guardar(s, 'copixts_oleada_ms', Date.now() + num(s, 'copixts_oleada_min', MINUTOS_OLEADA) * 60000)
        responder(ctx, 'Oleadas activas. La próxima en ' + num(s, 'copixts_oleada_min', MINUTOS_OLEADA) + ' minutos.')
      })))
      .then(Commands.literal('cada').then(Commands.argument('minutos', Arguments.INTEGER.create(event)).executes(ctx => ok(ctx, s => {
        var m = Math.max(5, Arguments.INTEGER.getResult(ctx, 'minutos'))
        guardar(s, 'copixts_oleada_min', m); guardar(s, 'copixts_oleada_ms', Date.now() + m * 60000)
        responder(ctx, 'Oleadas cada ' + m + ' minutos (la próxima en ' + m + ').')
      })))))
    .then(Commands.literal('fin').executes(ctx => ok(ctx, s => {
      if ((estado(s) == 'iniciado' || enPausa(s)) && !estSeguro(ctx, 'fin', 'ESTO ACABA EL EVENTO PARA TODOS (va por el día ' + diaActual(s) + ') y saca la tabla final.' + '')) return
      eventoFin(s)
      responder(ctx, 'Evento terminado: en 5 segundos sale la tabla final en la pantalla de todos (otra vez: /evento tabla mostrar). Ya no hay oleadas ni lunas de sangre. (/evento lobby para volver a la sala. Si fue sin querer: /evento continuar)')
    })))
    .then(Commands.literal('avion').executes(ctx => ok(ctx, s => ponerAvion(ctx, s, 0)))
      .then(Commands.argument('rotacion', Arguments.INTEGER.create(event)).executes(ctx => ok(ctx, s => ponerAvion(ctx, s, Arguments.INTEGER.getResult(ctx, 'rotacion'))))))
    .then(Commands.literal('avion_ir').executes(ctx => ok(ctx, s => {
      var a = leer(s, 'copixts_avion', '')
      if (!a) { responder(ctx, 'Todavía no has colocado el avión (/evento avion).'); return }
      comoJugador(ctx, 'tag @s add copixts_staff')
      comoJugador(ctx, 'execute in minecraft:overworld run tp @s ' + a)
      responder(ctx, 'Estás en el avión (como staff, para que no te muevan).')
    })))
    .then(Commands.literal('luna').executes(ctx => ok(ctx, s => {
      if (estCalma(ctx, s)) return
      guardar(s, 'copixts_luna_pedida', 'si'); guardar(s, 'copixts_luna_revisada', -1)
      responder(ctx, 'La próxima noche habrá luna de sangre. Para ya mismo: /evento luna ahora')
    }))
      .then(Commands.literal('ahora').executes(ctx => ok(ctx, s => {
        if (estCalma(ctx, s)) return
        cmd(s, 'time set 13000'); lunaSangre(s)
        responder(ctx, 'Luna de sangre YA (se hizo de noche). OJO: las hordas solo les llegan a jugadores en SUPERVIVENCIA en el mundo y sin ser staff; en creativo no vas a ver que te ataquen.')
      })))
      .then(Commands.literal('fin').executes(ctx => ok(ctx, s => {
        guardar(s, 'copixts_luna_pedida', '')
        if (lunaActiva(s)) finLuna(s, true)
        responder(ctx, 'Luna de sangre terminada.')
      })))
      .then(Commands.literal('auto')
        .then(Commands.literal('on').executes(ctx => ok(ctx, s => { guardar(s, 'copixts_luna_auto', 'si'); responder(ctx, 'Lunas de sangre automáticas cada ' + num(s, 'copixts_luna_cada', LUNA_CADA) + ' noches.') })))
        .then(Commands.literal('off').executes(ctx => ok(ctx, s => { guardar(s, 'copixts_luna_auto', 'no'); responder(ctx, 'Lunas de sangre automáticas apagadas (solo con /evento luna).') }))))
      .then(Commands.literal('cada').then(Commands.argument('noches', Arguments.INTEGER.create(event)).executes(ctx => ok(ctx, s => {
        var c = Math.max(1, Arguments.INTEGER.getResult(ctx, 'noches'))
        guardar(s, 'copixts_luna_cada', c); guardar(s, 'copixts_noches', 0)
        responder(ctx, 'Luna de sangre automática cada ' + c + ' noches (cuenta desde hoy).')
      })))))
    .then(Commands.literal('hud')
      .then(Commands.literal('on').executes(ctx => ok(ctx, s => { hudTodos(s, true); responder(ctx, 'Ping y TPS visibles arriba a la derecha.') })))
      .then(Commands.literal('off').executes(ctx => ok(ctx, s => { hudTodos(s, false); responder(ctx, 'Ping y TPS ocultos para todos.') })))
      .then(Commands.argument('jugador', Arguments.WORD.create(event)).executes(ctx => ok(ctx, s => {
        var n = String(Arguments.WORD.getResult(ctx, 'jugador'))
        if (cmd(s, 'execute if entity @a[name=' + n + ',tag=copixts_sin_hud]') > 0) { cmd(s, 'tag ' + n + ' remove copixts_sin_hud'); responder(ctx, n + ' vuelve a ver el ping/TPS.') }
        else { cmd(s, 'tag ' + n + ' add copixts_sin_hud'); responder(ctx, n + ' ya no ve el ping/TPS.') }
      }))))
    .then(Commands.literal('traer').executes(ctx => ok(ctx, s => {
      var n = quien(ctx); if (!n) { responder(ctx, 'Úsalo como jugador.'); return }
      cmd(s, 'execute as ' + n + ' at @s run tp @a[name=!' + n + ',tag=!copixts_staff] @s')
      responder(ctx, 'Todos (menos staff) traídos a tu posición.')
    }))
      .then(Commands.argument('jugador', Arguments.WORD.create(event)).executes(ctx => ok(ctx, s => {
        var n = quien(ctx), j = String(Arguments.WORD.getResult(ctx, 'jugador')); if (!n) { responder(ctx, 'Úsalo como jugador.'); return }
        responder(ctx, cmd(s, 'execute as ' + n + ' at @s run tp ' + j + ' @s') > 0 ? j + ' traído.' : j + ' no está conectado.')
      }))))
    .then(Commands.literal('ir_a').then(Commands.argument('jugador', Arguments.WORD.create(event)).executes(ctx => ok(ctx, s => {
      var j = String(Arguments.WORD.getResult(ctx, 'jugador'))
      comoJugador(ctx, 'tag @s add copixts_staff')
      responder(ctx, comoJugador(ctx, 'tp @s ' + j) > 0 ? 'Fuiste hasta ' + j + ' (como staff).' : j + ' no está conectado.')
    }))))
    .then(Commands.literal('curar').executes(ctx => ok(ctx, s => { curar(s, '@a'); responder(ctx, 'Todos curados y alimentados.') }))
      .then(Commands.argument('jugador', Arguments.WORD.create(event)).executes(ctx => ok(ctx, s => {
        var j = String(Arguments.WORD.getResult(ctx, 'jugador')); curar(s, j); responder(ctx, j + ' curado.')
      }))))
    .then(Commands.literal('anuncio').then(Commands.argument('texto', Arguments.GREEDY_STRING.create(event)).executes(ctx => ok(ctx, s => {
      var tx = String(Arguments.GREEDY_STRING.getResult(ctx, 'texto'))
      // el título gigante solo admite unas 24 letras sin salirse de la pantalla; lo largo va debajo, en pequeño, y entero en el chat
      if (tx.length <= 24) titulo(s, '@a', tx, '', 'gold'); else titulo(s, '@a', 'AVISO', tx.length <= 60 ? tx : 'Lee el chat', 'gold')
      msg(s, '@a', tx, 'yellow')
      cmd(s, 'execute as @a at @s run playsound minecraft:block.note_block.pling master @s ~ ~ ~ 1 1')
    }))))
    .then(Commands.literal('hora')
      .then(Commands.literal('dia').executes(ctx => ok(ctx, s => { cmd(s, 'time set 1000'); responder(ctx, 'Es de día.') })))
      .then(Commands.literal('mediodia').executes(ctx => ok(ctx, s => { cmd(s, 'time set 6000'); responder(ctx, 'Mediodía.') })))
      .then(Commands.literal('noche').executes(ctx => ok(ctx, s => { cmd(s, 'time set 13000'); responder(ctx, 'Es de noche.') })))
      .then(Commands.literal('medianoche').executes(ctx => ok(ctx, s => { cmd(s, 'time set 18000'); responder(ctx, 'Medianoche.') }))))
    .then(Commands.literal('clima')
      .then(Commands.literal('despejado').executes(ctx => ok(ctx, s => { cmd(s, 'weather clear'); responder(ctx, 'Cielo despejado.') })))
      .then(Commands.literal('lluvia').executes(ctx => ok(ctx, s => { cmd(s, 'weather rain'); responder(ctx, 'Lluvia.') })))
      .then(Commands.literal('tormenta').executes(ctx => ok(ctx, s => { cmd(s, 'weather thunder'); responder(ctx, 'Tormenta.') }))))
    .then(Commands.literal('pvp')
      .then(Commands.literal('on').executes(ctx => ok(ctx, s => { if (pvpOcupado(ctx, s)) return; pvp(s, true); responder(ctx, 'PvP activado: los jugadores pueden hacerse daño.') })))
      .then(Commands.literal('off').executes(ctx => ok(ctx, s => { if (pvpOcupado(ctx, s)) return; pvp(s, false); responder(ctx, 'PvP desactivado: los jugadores no se pueden hacer daño entre ellos.') }))))
    .then(Commands.literal('congelar').executes(ctx => ok(ctx, s => { congelar(s, true); responder(ctx, 'Jugadores congelados (menos staff). /evento descongelar para seguir.') })))
    .then(Commands.literal('descongelar').executes(ctx => ok(ctx, s => { congelar(s, false); responder(ctx, 'Jugadores descongelados.') })))
    .then(Commands.literal('limpiar_zombis').executes(ctx => ok(ctx, s => {
      if (estCalma(ctx, s)) return
      var n = quien(ctx); if (!n) { responder(ctx, 'Úsalo como jugador (o /evento limpiar_zombis todos).'); return }
      responder(ctx, 'Zombis eliminados cerca de ti: ' + limQuitar(s, 'execute as ' + n + ' at @s', '@e[type=#copixts:zombis,tag=!copixts_jefe,distance=..64]'))
    }))
      .then(Commands.literal('todos').executes(ctx => ok(ctx, s => { if (estCalma(ctx, s)) return; responder(ctx, 'Zombis eliminados en todo el mundo cargado: ' + limQuitar(s, 'execute in minecraft:overworld', '@e[type=#copixts:zombis,tag=!copixts_jefe]')) })))
      .then(Commands.argument('radio', Arguments.INTEGER.create(event)).executes(ctx => ok(ctx, s => {
        if (estCalma(ctx, s)) return
        var n = quien(ctx), r = Math.max(1, Arguments.INTEGER.getResult(ctx, 'radio')); if (!n) { responder(ctx, 'Úsalo como jugador.'); return }
        responder(ctx, 'Zombis eliminados a menos de ' + r + ' bloques: ' + limQuitar(s, 'execute as ' + n + ' at @s', '@e[type=#copixts:zombis,tag=!copixts_jefe,distance=..' + r + ']'))
      }))))
    .then(Commands.literal('ping').executes(ctx => ok(ctx, s => {
      var l = s.getPlayerList().getPlayers(), lista = []
      for (var i = 0; i < l.size(); i++) lista.push([String(l.get(i).getGameProfile().getName()), pingDe(l.get(i))])
      lista.sort((a, b) => b[1] - a[1])
      var c = carga(s)
      responder(ctx, 'TPS ' + c.tps.toFixed(1) + ' | zombis cargados ' + c.zombis + ' | ' + lista.length + ' jugadores')
      responder(ctx, lista.length ? lista.map(p => p[0] + ' ' + (p[1] < 0 ? '?' : p[1] + 'ms')).join(', ') : 'nadie conectado')
      var malos = lista.filter(p => p[1] >= 200).length
      if (malos) responder(ctx, malos + ' con ping alto (200 ms o más): es su conexión o la ruta de playit, no el servidor si el TPS está en 20.')
    })))
    .then(Commands.literal('lag').executes(ctx => ok(ctx, s => {
      var c = carga(s)
      responder(ctx, 'TPS ' + c.tps.toFixed(1) + (c.tps >= 19 ? ' (perfecto)' : c.tps >= 15 ? ' (aceptable)' : ' (LAG en el servidor)') +
        ' | zombis cargados: ' + c.zombis + ' (máx. para hordas ' + MAX_ZOMBIS + ')' +
        ' | objetos en el suelo: ' + cmd(s, 'execute in minecraft:overworld if entity @e[type=minecraft:item]') +
        ' | entidades totales: ' + cmd(s, 'execute in minecraft:overworld if entity @e') +
        ' | limpieza automática: ' + leer(s, 'copixts_limpieza', 'si'))
      if (c.tps < 15) responder(ctx, 'Para bajar el lag: /evento limpiar_suelo, /evento limpiar_zombis todos o /evento oleadas pausar.')
    })))
    .then(Commands.literal('limpiar_suelo').executes(ctx => ok(ctx, s => { responder(ctx, 'Objetos borrados: ' + limpiarSuelo(s, false)) }))
      .then(Commands.literal('aviso').executes(ctx => ok(ctx, s => { limpiarSuelo(s, true); responder(ctx, 'Avisado: se limpia en 30 segundos.') })))
      .then(Commands.literal('auto')
        .then(Commands.literal('on').executes(ctx => ok(ctx, s => { guardar(s, 'copixts_limpieza', 'si'); responder(ctx, 'Limpieza automática: si hay más de ' + ITEMS_LIMPIEZA + ' objetos tirados, se borran (con 30 s de aviso).') })))
        .then(Commands.literal('off').executes(ctx => ok(ctx, s => { guardar(s, 'copixts_limpieza', 'no'); responder(ctx, 'Limpieza automática apagada.') })))))
    .then(Commands.literal('jugadores').executes(ctx => ok(ctx, s => {
      var l = s.getPlayerList().getPlayers()
      if (l.size() == 0) { responder(ctx, 'Nadie conectado.'); return }
      for (var i = 0; i < l.size(); i++) infoJugador(ctx, s, l.get(i))
    })))
    .then(Commands.literal('zombis').then(Commands.argument('cantidad', Arguments.INTEGER.create(event)).executes(ctx => ok(ctx, s => {
      var n = quien(ctx); if (!n) { responder(ctx, 'Úsalo como jugador.'); return }
      if (estCalma(ctx, s)) return
      var k = Math.max(1, Math.min(30, Arguments.INTEGER.getResult(ctx, 'cantidad')))
      var hechos = 0
      for (var i = 0; i < k; i++) hechos += invocarZombi(s, n, i, k)
      responder(ctx, hechos + ' zombis de mods invocados alrededor de ti (a 10-16 bloques).')
    }))))
    .then(Commands.literal('suministros').then(Commands.argument('jugador', Arguments.WORD.create(event)).executes(ctx => ok(ctx, s => {
      var j = String(Arguments.WORD.getResult(ctx, 'jugador')), d = Math.max(1, num(s, 'copixts_dia_entregado', 1))
      var r = cmd(s, 'loot give ' + j + ' loot copixts:suministros/dia' + d)
      responder(ctx, r > 0 ? 'Suministros del día ' + d + ' entregados otra vez a ' + j + '.' : j + ' no está conectado.')
    }))
      .then(Commands.argument('dia', Arguments.INTEGER.create(event)).executes(ctx => ok(ctx, s => {
        var j = String(Arguments.WORD.getResult(ctx, 'jugador')), d = Math.max(1, Math.min(3, Arguments.INTEGER.getResult(ctx, 'dia')))
        var r = cmd(s, 'loot give ' + j + ' loot copixts:suministros/dia' + d)
        responder(ctx, r > 0 ? 'Suministros del día ' + d + ' entregados a ' + j + '.' : j + ' no está conectado.')
      })))))
    .then(Commands.literal('mandar_lobby').then(Commands.argument('jugador', Arguments.WORD.create(event)).executes(ctx => ok(ctx, s => {
      var j = String(Arguments.WORD.getResult(ctx, 'jugador'))
      if (cmd(s, 'execute if entity @a[name=' + j + ']') <= 0) { responder(ctx, j + ' no está conectado.'); return }
      aLobby(s, j); responder(ctx, j + ' enviado a la sala de espera.' + (estado(s) == 'iniciado' && !esStaff(s, j) ? ' OJO: el evento está en marcha, así que en unos segundos vuelve solo a donde estaba.' : ''))
    }))))
    .then(Commands.literal('mandar_mundo').then(Commands.argument('jugador', Arguments.WORD.create(event)).executes(ctx => ok(ctx, s => {
      var j = String(Arguments.WORD.getResult(ctx, 'jugador'))
      if (cmd(s, 'execute if entity @a[name=' + j + ']') <= 0) { responder(ctx, j + ' no está conectado.'); return }
      salidaAlMundo(s, j); responder(ctx, j + ' enviado al mundo del evento (cerca del punto de salida).' + (estado(s) == 'iniciado' ? '' : ' OJO: el evento no está en marcha, así que la sala lo recogerá en unos segundos (menos si es staff).'))
    }))))
    .then(Commands.literal('cerrar').then(Commands.argument('minutos', Arguments.INTEGER.create(event)).executes(ctx => ok(ctx, s => {
      var m = Math.max(1, Arguments.INTEGER.getResult(ctx, 'minutos'))
      cerrarSesion(s, m)
      responder(ctx, 'El servidor se guarda y se apaga en ' + m + ' minuto(s), con avisos a todos. Para cancelar: /evento cerrar_cancelar')
    }))))
    .then(Commands.literal('cerrar_cancelar').executes(ctx => ok(ctx, s => {
      cierreId++; cierreEn = 0
      titulo(s, '@a', 'Cierre cancelado', 'El servidor sigue abierto', 'green')
      responder(ctx, 'Cierre cancelado.')
    })))
    .then(Commands.literal('borde').executes(ctx => ok(ctx, s => { ponerBorde(s, tamBorde()); responder(ctx, 'Borde del mundo: ' + tamBorde() + ' bloques de lado, centrado en 0 0 (la zona pregenerada).') }))
      .then(Commands.argument('tamano', Arguments.INTEGER.create(event)).executes(ctx => ok(ctx, s => {
        var t = Math.max(200, Arguments.INTEGER.getResult(ctx, 'tamano'))
        // el borde mata a quien queda fuera: no se achica con gente al otro lado
        var fuera = jugadores(s).filter(n => { if (!enMundo(s, n)) return false; var p = posicionDe(s, n); return Math.max(Math.abs(p[0]), Math.abs(p[2])) > t / 2 - 5 })
        if (fuera.length) { EST_CALLA = true; responder(ctx, 'No se cambia: con ' + t + ' bloques quedarían FUERA del borde, y el borde mata: ' + fuera.join(', ') + '. Tráelos antes al centro (/evento traer).'); return }
        ponerBorde(s, t)
        responder(ctx, 'Borde del mundo: ' + t + ' bloques de lado' + (t > tamBorde() ? ' (OJO: más allá de ' + tamBorde() + ' el terreno no está generado y dará lag).' : '.'))
      }))))
    .then(Commands.literal('perfil').executes(ctx => ok(ctx, s => {
      comoJugador(ctx, 'spark profiler start --timeout 60 --thread *')
      responder(ctx, 'Midiendo qué da lag durante 60 s (spark). Al terminar sale un enlace en el chat: mándaselo a Claude. Mientras tanto juega normal (muévete por donde va lento).')
    })))
    .then(Commands.literal('pregenerar').executes(ctx => ok(ctx, s => {
      cmd(s, 'chunky progress')
      responder(ctx, 'El progreso de Chunky sale en la consola del servidor. Pausar: /evento pregenerar pausa | seguir: /evento pregenerar seguir | empezar de cero: /evento pregenerar empezar')
    }))
      .then(Commands.literal('pausa').executes(ctx => ok(ctx, s => { cmd(s, 'chunky pause'); responder(ctx, 'Pregeneración en pausa (se retoma con /evento pregenerar seguir).') })))
      .then(Commands.literal('seguir').executes(ctx => ok(ctx, s => { cmd(s, 'chunky continue'); responder(ctx, 'Pregeneración retomada.') })))
      .then(Commands.literal('empezar').executes(ctx => ok(ctx, s => { empezarPregen(s); responder(ctx, 'Pregeneración empezada: de -' + (tamBorde() / 2) + ' a ' + (tamBorde() / 2) + '.') }))))
    .then(Commands.literal('vidas').executes(ctx => ok(ctx, s => {
      var m = muertesMapa(s), l = s.getPlayerList().getPlayers(), partes = []
      for (var i = 0; i < l.size(); i++) { var n = String(l.get(i).getGameProfile().getName()); partes.push(n + ' ' + vidasDe(s, n)) }
      var fuera = Object.keys(m).filter(n => eliminado(s, n))
      responder(ctx, 'Vidas por jugador (máx. ' + vidasMax(s) + '): ' + (partes.length ? partes.join(', ') : 'nadie conectado'))
      responder(ctx, 'Eliminados: ' + (fuera.length ? fuera.join(', ') : 'ninguno'))
    }))
      .then(Commands.literal('max').then(Commands.argument('numero', Arguments.INTEGER.create(event)).executes(ctx => ok(ctx, s => {
        var v = Math.max(1, Arguments.INTEGER.getResult(ctx, 'numero')); guardar(s, 'copixts_vidas_max', v)
        responder(ctx, 'Ahora cada jugador tiene ' + v + ' vidas en total (las muertes ya contadas siguen contando).')
      }))))
      .then(Commands.argument('jugador', Arguments.WORD.create(event)).then(Commands.argument('numero', Arguments.INTEGER.create(event)).executes(ctx => ok(ctx, s => {
        var n = String(Arguments.WORD.getResult(ctx, 'jugador')), v = Math.max(0, Arguments.INTEGER.getResult(ctx, 'numero'))
        var m = muertesMapa(s); m[n] = Math.max(0, vidasMax(s) - v); guardarMuertes(s, m)
        if (v <= 0) aEspectador(s, n); else if (typeof quitaBando == 'function' && quitaBando(s, n)) { cmd(s, 'tag ' + n + ' remove copixts_eliminado'); cmd(s, 'gamemode survival ' + n); trasRevivir(s, n) }
        responder(ctx, n + ' ahora tiene ' + v + ' vida(s).' + (v > 0 ? ' Si estaba eliminado: /evento revivir ' + n : ''))
      })))))
    .then(Commands.literal('revivir').then(Commands.argument('jugador', Arguments.WORD.create(event)).executes(ctx => ok(ctx, s => {
      var n = String(Arguments.WORD.getResult(ctx, 'jugador'))
      var m = muertesMapa(s); m[n] = vidasMax(s) - 1; guardarMuertes(s, m)
      cmd(s, 'tag ' + n + ' remove copixts_eliminado')
      if (typeof quitaBando == 'function') quitaBando(s, n)
      if (cmd(s, 'execute if entity @a[name=' + n + ']') > 0) {
        salidaAlMundo(s, n); if (typeof trasRevivir == 'function') trasRevivir(s, n)
        titulo(s, n, 'REVIVISTE', 'Tienes 1 vida. No la desperdicies.', 'green')
        responder(ctx, n + ' revivió con 1 vida y volvió al mundo.')
      } else responder(ctx, n + ' tendrá 1 vida cuando vuelva a entrar.')
    }))))
    .then(Commands.literal('modo').executes(ctx => ok(ctx, s => responder(ctx, MODO_PRUEBAS ? 'MODO PRUEBAS: mundo-pruebas, solo entran los OP. Para volver al evento: stop y 2-INICIAR-SERVIDOR.bat' : 'Modo normal (mundo del evento).'))))
    .then(Commands.literal('pruebas').executes(ctx => ok(ctx, s => guiaPruebas(ctx))))
    .then(Commands.literal('simular_dia').then(Commands.argument('numero', Arguments.INTEGER.create(event)).executes(ctx => ok(ctx, s => {
      var d = Math.max(1, Math.min(3, Arguments.INTEGER.getResult(ctx, 'numero')))
      if (estado(s) != 'iniciado') { responder(ctx, 'Primero /evento iniciar (el día se cuenta desde el inicio).'); return }
      if (estCalma(ctx, s)) return
      guardar(s, 'copixts_inicio_ms', Date.now() - (d - 1) * DIA_MS - 60000); guardar(s, 'copixts_dia_fijo', '')
      responder(ctx, 'Ahora el evento va por el DÍA ' + d + ': las hordas usan la tabla del día ' + d + ' y los zombis de día son los del día ' + d + '. Suministros: /evento dia ' + d)
    }))))
    .then(Commands.literal('dia').then(Commands.argument('numero', Arguments.INTEGER.create(event)).executes(ctx => ok(ctx, s => {
      var d = Math.max(1, Math.min(3, Arguments.INTEGER.getResult(ctx, 'numero')))
      for (var i = num(s, 'copixts_dia_entregado', 0) + 1; i <= d; i++) entregarDia(s, i)
      responder(ctx, 'Suministros entregados hasta el día ' + d + '.')
    }))))
  )
})

// aviso común de /evento iniciar e iniciar_con_intro cuando hay un evento en pausa
function avisoPausa(ctx, server) {
  if (!enPausa(server)) return false
  responder(ctx, 'Hay un evento EN PAUSA (día ' + diaActual(server) + '). Para seguir con las mismas vidas: /evento continuar. Para borrar todo y empezar de cero: /evento reiniciar_todo confirmar y luego /evento iniciar')
  return true
}
// REVISIÓN ANTES DE ABRIR: dice qué está bien y qué falta (no cambia nada)
function revisarTodo(ctx, server) {
  var bien = [], mal = []
  var mira = (ok, si, no) => { if (ok) bien.push(si); else mal.push(no) }
  var c = carga(server), est = estado(server), s = d2(server), t = d2tipo(s)
  mira(!MODO_PRUEBAS, 'mundo del evento', 'Estás en el MUNDO DE PRUEBAS: para el evento, stop y 2-INICIAR-SERVIDOR.bat')
  mira(c.tps >= 19, 'TPS ' + c.tps.toFixed(1), 'TPS ' + c.tps.toFixed(1) + ' (debería ser 20): cierra juegos y programas en la PC del servidor; mira la RAM en el Administrador de tareas')
  mira(cmd(server, 'execute in ' + LOBBY + ' if entity @e[type=minecraft:glow_item_frame,tag=copixts_logo]') > 0 || leer(server, 'copixts_lobby', '') == LOBBY_VERSION, 'sala de espera', 'La sala de espera no está: /evento reconstruir_lobby')
  mira(leer(server, 'copixts_avion', '') != '', 'avión en ' + leer(server, 'copixts_avion', ''), 'Falta el avión: ve al sitio y /evento avion')
  var bd = num(server, 'copixts_borde', 0)
  mira(bd >= tamBorde(), 'borde ' + bd, bd ? 'El BORDE está en ' + bd + ' y debería estar en ' + tamBorde() + ' (las ciudades y la base quedan fuera): /evento borde' : 'El mundo no tiene borde: /evento borde')
  // gamerule sin valor devuelve el actual: 0 = tiempo congelado
  // el mod TimeControl mueve el tiempo con su propia regla y deja la de Minecraft en false al encender: eso NO es estar congelado
  mira(cmd(server, 'gamerule doDaylightCycle' + (Platform.isLoaded('timecontrol') ? '_tc' : '')) > 0  || s.lunaFinal || enCalma(server), enCalma(server) ? 'tiempo parado a propósito' : 'el tiempo corre', 'El TIEMPO ESTÁ CONGELADO (no anochece): /gamerule doDaylightCycle_tc true  (al iniciar o continuar el evento se arregla solo)')
  var piezas = t.piezas ? t.n * t.n : 0
  mira(s.base && (!piezas || (s.colocando || 0) >= piezas), 'base del día 2 en ' + d2coords(s), s.base ? 'La base del día 2 está a medias (' + (s.colocando || 0) + '/' + piezas + ' piezas): espera, o /evento dia2 borrar y ponla otra vez' : 'Falta la base del día 2: párate donde la quieras y /evento dia2 base (hazlo antes de abrir, sin gente)')
  if (est == 'espera' && !enPausa(server)) bien.push('listo para /evento iniciar')
  if (enPausa(server)) mal.push('Hay un evento EN PAUSA en el día ' + diaActual(server) + ': /evento continuar (sigue) o /evento reiniciar_todo confirmar (de cero)')
  if (est == 'iniciado') bien.push('evento en marcha, día ' + diaActual(server))
  if (leer(server, 'copixts_oleadas', 'si') != 'si' && !enCalma(server)) mal.push('Las oleadas están en pausa: /evento oleadas reanudar')
  if (leer(server, 'copixts_congelado', 'no') == 'si') mal.push('Los jugadores están congelados: /evento descongelar')
  mira(leer(server, 'copixts_pvp', 'no') != 'si', 'PvP apagado', 'El PvP está ENCENDIDO (los jugadores se pueden pegar): /evento pvp off')
  mira(leer(server, 'copixts_proteccion', 'si') == 'si', 'protección contra lag y desconexión', 'La protección contra lag y desconexión está APAGADA: /evento proteccion on')
  var sinT = ['dia1', 'dia2', 'dia3', 'luna'].filter(k => { try { return !JsonIO.readJson('config/hordes/data/hordes/horde_data/tables/copixts_' + k + '.json') } catch (x) { return true } })
  mira(!sinT.length, 'tablas de las hordas', 'Faltan las tablas de hordas (' + sinT.join(', ') + ') en config\\hordes\\data\\hordes\\horde_data\\tables: saldrían solo zombis normales')
  if (vehTerrenoEvento(server)) {
    mira(leer(server, 'copixts_pregen_fin', '') == 'si', 'mapa completo', 'El MAPA no está terminado: deja el servidor encendido sin jugadores hasta que la consola diga EL MAPA ESTÁ COMPLETO')
    var nv = leer(server, 'copixts_vehiculos', '')
    var ev = vehEstadoTexto(server)
    mira(ev[0] == 'bien' || ev[0] == 'info', nv + ' vehículos', 'Vehículos: ' + ev[1])
  }
  var fuera = Object.keys(muertesMapa(server)).filter(n => eliminado(server, n))
  if (fuera.length) mal.push('Eliminados (sin vidas): ' + fuera.join(', ') + '. Si es de una prueba: /evento revivir <jugador>')
  var crea = jugadores(server).filter(n => esCreativo(server, n) && cmd(server, 'execute if entity @a[name=' + n + ',tag=copixts_staff]') <= 0 && !eliminado(server, n))
  if (crea.length) mal.push('En creativo/espectador sin ser staff: ' + crea.join(', ') + ' (el evento no los toca)')
  responder(ctx, '--- REVISIÓN: ' + (mal.length ? mal.length + ' cosa(s) por mirar' : 'TODO LISTO') + ' ---')
  responder(ctx, 'Bien: ' + (bien.join(' | ') || '-'))
  mal.forEach(m => msg(server, quien(ctx) || '@a[tag=copixts_staff]', '\u2716 ' + m, 'red'))
  if (mal.length) console.info('[Copixts] Revisión: ' + mal.join(' | '))
}

function guiaPruebas(ctx) {
  [
    '--- GUÍA DE PRUEBAS (en orden) ---',
    (MODO_PRUEBAS ? 'Estás en el MUNDO DE PRUEBAS (solo OP).' : 'OJO: esto es el mundo del EVENTO, no el de pruebas.'),
    '1) Sala: /evento estado | /evento intro | entra otro OP y mira la sala',
    '2) Avión: ve a una playa y /evento avion  -> /evento avion_ir',
    '3) Inicio: /evento iniciar (cuenta y todos al avión) | vuelve a sala: /evento lobby',
    '4) Ponte jugador: /evento staff <tu nombre> (quita staff) y /gamemode survival',
    '5) Hordas: /evento oleada_a <tú> | /evento zombis 10 | /evento luna ahora | /evento luna fin',
    '6) Días: /evento simular_dia 2 | /evento dia 2 (suministros) | /evento simular_dia 3',
    '7) Vidas: muere 2 veces -> espectador | /evento revivir <tú> | /evento vidas',
    '8) Día 2: /evento dia2 base | dia2 senal | acércate | jefes | cajas | dia2 luna_final 2 | dia2 reiniciar',
    '9) Otros: /evento ping | lag | hud | pvp | congelar | traer | cerrar 1 + cerrar_cancelar',
    'Al terminar: stop y abre 2-INICIAR-SERVIDOR.bat para volver al mundo del evento.'
  ].forEach(l => responder(ctx, l))
}
function ayuda(ctx) {
  [
    '--- EVENTO ---',
    '/evento estado  - cómo va el evento | /evento modo  - normal o pruebas | /evento pruebas  - guía para probar todo',
    '/evento simular_dia <1-3>  - hace como si el evento fuera por ese día (pruebas)',
    '/evento intro  - muestra el video de intro a todos',
    '/evento revisar  - ANTES DE ABRIR: dice qué está listo y qué falta',
    'TODOS los comandos se comprueban solos y contestan BIEN, MAL o ERROR. A mano: /evento <comando> estado  | todos de golpe: /evento estado todo',
    '/evento tickets  - problemas que mandan los jugadores con /ayuda | tickets listo <n> | tickets aviso',
    '/evento iniciar  - DÍA 1: cuenta regresiva y todos al mundo (vidas y suministros desde cero)',
    '/evento empezar_dia <2|3>  - DÍAS 2 Y 3: retoma el evento en ese día (vidas intactas) y da los suministros',
    '/evento continuar  - sigue después de /evento lobby, cada uno donde estaba | /evento reiniciar_todo  - borra el progreso (pide confirmar)',
    '/evento iniciar_con_intro  - video completo (3 min 18 s) y luego inicia solo. No hace falta poner segundos',
    '/evento intro_url <enlace>  - cambia el video',
    '/evento lobby  - PAUSA: todos a la sala (luego /evento continuar)',
    '/evento ir | volver  - tú al mundo como staff / de vuelta',
    '/evento staff <jugador>  - quita o pone staff',
    '/evento centro  - los jugadores aparecerán donde estás',
    '/evento oleada  - lanza una horda ya a todos | /evento oleada_a <jugador>  - prueba con uno (aunque sea staff)',
    '/evento oleadas pausar | reanudar | cada <min>',
    '/evento dia <1-3>  - entrega los suministros hasta ese día',
    '/evento fin  - termina el evento (sin oleadas ni lunas)',
    '--- DÍA 2: LA SEÑAL DE RADIO ---',
    '/evento dia2  - base militar, señal de radio, 3 jefes, suministros y luna de sangre final (ver /evento dia2 ayuda)',
    '--- AVIÓN ---',
    '/evento avion [0|90|180|270]  - pone el avión estrellado donde estás (y lo deja como punto de salida)',
    '/evento avion_ir  - te lleva al avión',
    '--- LUNA DE SANGRE ---',
    '/evento luna  - esta noche | luna ahora | luna fin | luna auto on|off | luna cada <noches>',
    '--- JUGADORES ---',
    '/evento vidas  - vidas de cada uno | vidas <jugador> <n> | vidas max <n> | /evento revivir <jugador>',
    '/evento traer [jugador]  - trae a todos (o a uno) | /evento ir_a <jugador>',
    '/evento curar [jugador]  - cura y alimenta | /evento congelar | descongelar',
    '/evento pvp on|off  - apagado de fábrica | /evento limpiar_zombis [radio|todos]',
    '/evento tabla [mostrar|quitar]  - zombis, mobs, muertes, días y horas de cada uno (sale sola con /evento fin) | jugadores: /tabla',
    '/evento proteccion [on|off|probar <jugador>]  - nadie muere por lag o por un corte de internet',
    '--- MUNDO Y PANTALLA ---',
    '/evento hora dia|mediodia|noche|medianoche | /evento clima despejado|lluvia|tormenta',
    '/evento anuncio <texto>  - título grande para todos',
    '/evento hud on|off | hud <jugador>  - ping y TPS arriba a la derecha',
    '--- LAG Y PING ---',
    '/evento ping  - ping de cada jugador | /evento lag  - TPS, zombis, objetos tirados | /evento perfil  - mide qué da lag (60 s, da un enlace)',
    '/evento ensayo_carga [jugadores]  - simula 50 jugadores (o los que digas) y mide si la PC aguanta | ensayo_carga parar',
    '/evento limpiar_suelo [aviso] | limpiar_suelo auto on|off  - borra objetos tirados',
    '--- SESIONES LARGAS ---',
    '/evento cerrar <minutos>  - avisa a todos, guarda y apaga el servidor | /evento cerrar_cancelar',
    '/evento borde [tamaño]  - borde del mundo (5000 = zona pregenerada; se pone solo)',
    '/evento pregenerar [pausa|seguir|empezar]  - generar el terreno de antemano (Chunky)',
    '/evento vehiculos  - los reparte por el mapa | vehiculos estado  - mira si existen uno por uno | ir [n]  - te lleva al siguiente | rehacer | reponer | borrar',
    '/evento ciudades  - dónde están las ciudades y pueblos | ciudades zombis [n]  - prueba: zombis cerca de ti',
    '--- ÚTILES ---',
    '/evento jugadores  - dónde está cada uno, modo, staff y ping',
    '/evento zombis <cantidad>  - invoca zombis de mods alrededor (pruebas, máx. 30)',
    '/evento suministros <jugador> [dia]  - vuelve a dar los suministros',
    '/evento mandar_lobby <jugador> | mandar_mundo <jugador>',
    '/evento reconstruir_lobby | logo  - vuelve a poner la sala / el logo del panel',
    'Imágenes en paredes: PONER-IMAGEN.bat y luego /function copixts:imagen/<nombre>'
  ].forEach(l => responder(ctx, l))
}
