// =====================================================================================
//  Copixts Co. - LÍMITE DE ZOMBIS (anti-lag)
//  Problema (19/12/2026): con la luna de sangre llegó a haber 1.710 zombis cargados con un solo
//  jugador, y en la base militar no paraban de salir. Muchos zombis de los mods quedan "persistentes"
//  y Minecraft deja de contarlos para su límite natural, así que se acumulan sin fin.
//
//  Ahora cada zombi nuevo (de cualquier origen: aparición natural, luna de sangre, hordas, refuerzos de
//  zombi, zonas de la base) se revisa ANTES de entrar al mundo:
//    1) Por CELDA de 2 x 2 chunks (32 x 32 bloques, toda la altura): si ya hay  limite_por_2x2_chunks
//       zombis ahí, no aparece.
//    2) Alrededor (radio_cerca bloques): si ya hay  limite_cerca  (o  limite_luna_cerca  durante la luna
//       de sangre) no aparece.
//  Y cada 10 s, si a algún jugador le rodean más de la cuenta (por zombis viejos que se cargan), se
//  retiran los más lejanos sin soltar botín (bajan al vacío).
//  Los 3 jefes del día 2 (etiqueta copixts_jefe) nunca se bloquean.
//  Números en kubejs/config/copixts-senal.json (limite_*, radio_cerca) y /senal recargar.
// =====================================================================================

var LIM_PREFIJOS = ['spore:', 'undead_revamp2:', 'cannibal:', 'mutantmonsters:mutant_zombie']
var LIM_VANILLA = { 'minecraft:zombie': true, 'minecraft:husk': true, 'minecraft:drowned': true, 'minecraft:zombie_villager': true }
var LIM_CACHE = { t: -1, celdas: {}, cerca: {} }
var LIM_BLOQUEADOS = 0

function limEsZombi(id) {
  if (LIM_VANILLA[id]) return true
  for (var i = 0; i < LIM_PREFIJOS.length; i++) if (id.indexOf(LIM_PREFIJOS[i]) == 0) return true
  return false
}
function limCfg(k, def) { try { return senalCfg(k, def) } catch (e) { return def } }
function limTopes(server) {
  var luna = false
  try { luna = lunaActiva(server) } catch (e) { luna = false }
  return {
    celda: Math.max(2, Math.round(limCfg('limite_por_2x2_chunks', 8))),
    cerca: Math.max(6, Math.round(luna ? limCfg('limite_luna_cerca', 26) : limCfg('limite_cerca', 45))),
    radio: Math.max(16, Math.round(limCfg('radio_cerca', 64))),
    luna: luna
  }
}
// ¿cabe un zombi más en (x, z)? Cuenta lo que hay en su celda de 2x2 chunks y alrededor.
// Se guarda la cuenta durante el tick: si salen 20 de golpe (una horda) no se repite el cálculo 20 veces.
function limCabe(server, dim, x, y, z) {
  var tk = Number(server.getTickCount())
  if (LIM_CACHE.t != tk) { LIM_CACHE.t = tk; LIM_CACHE.celdas = {}; LIM_CACHE.cerca = {} }
  var tp = limTopes(server)
  var cx = Math.floor(x / 32) * 32, cz = Math.floor(z / 32) * 32, key = dim + ' ' + cx + ' ' + cz
  if (LIM_CACHE.celdas[key] == null) LIM_CACHE.celdas[key] = cmd(server, 'execute in ' + dim + ' if entity @e[type=#copixts:zombis,x=' + cx + ',y=-64,z=' + cz + ',dx=31,dy=383,dz=31]')
  if (LIM_CACHE.celdas[key] >= tp.celda) return false
  if (LIM_CACHE.cerca[key] == null) LIM_CACHE.cerca[key] = cmd(server, 'execute in ' + dim + ' positioned ' + (cx + 16) + ' ' + Math.round(y) + ' ' + (cz + 16) + ' if entity @e[type=#copixts:zombis,distance=..' + tp.radio + ']')
  if (LIM_CACHE.cerca[key] >= tp.cerca) return false
  LIM_CACHE.celdas[key]++; LIM_CACHE.cerca[key]++
  return true
}
// quita entidades SIN botín (al vacío, debajo de su sitio). sel: selector; desde: 'execute in ...' o 'execute as X at @s'
function limQuitar(server, desde, sel) {
  var n = cmd(server, desde + ' as ' + sel + ' at @s run tp @s ~ ~-500 ~')
  if (n > 0) limVacio(server)
  return n
}
// 30/12/2026: los que caen al vacío en un trozo de mapa quieto (sin nadie cerca) no terminaban de morir: seguían contando
// como zombis vivos y frenaban las hordas. Ahora se borran en el momento (sin botín).
function limVacio(server) {
  try {
    var it = server.overworld().getAllEntities().iterator(), l = []
    while (it.hasNext()) { var e = it.next(); if (Number(e.getY()) < -300 && e.isLiving() && !e.isPlayer()) l.push(e) }
    l.forEach(e => e.discard())
    return l.length
  } catch (e) { console.warn('[Copixts] Límite de zombis (vacío): ' + e); return 0 }
}

// 31/12/2026: event.cancel() de KubeJS funciona LANZANDO una excepción. Dentro de un try/catch se la tragaba el catch y el
// zombi aparecía igual: este límite nunca bloqueó nada (solo servía la limpieza de cada 10 s). Por eso cancel() va fuera.
EntityEvents.spawned(event => {
  var fuera = false
  try {
    var e = event.entity
    if (!e.isLiving()) return
    var id = String(e.getEncodeId())
    if (!limEsZombi(id)) return
    var pd = e.getPersistentData()
    if (pd.getBoolean('copixts_lim')) return                 // ya pasó la revisión (se está volviendo a cargar)
    if (e.getTags().contains('copixts_jefe')) { pd.putBoolean('copixts_lim', true); return }
    var server = event.server, dim = String(event.level.getDimension())
    if (!limCabe(server, dim, e.getX(), e.getY(), e.getZ())) { fuera = true; LIM_BLOQUEADOS++ }
    else pd.putBoolean('copixts_lim', true)
  } catch (err) { }
  if (fuera) event.cancel()
})

// cada 10 s: nadie con más zombis alrededor de la cuenta (zombis viejos que se cargan con el terreno)
ServerEvents.tick(event => {
  var server = event.server, tk = Number(server.getTickCount())
  if (tk % 200 != 15) return
  try {
    var tp = limTopes(server), sobrante = 6, quitados = 0
    jugadores(server).forEach(n => {
      var desde = 'execute as ' + n + ' at @s'
      var c = cuentaCerca(server, n, '@e[type=#copixts:zombis,tag=!copixts_jefe,distance=..' + tp.radio + ']')
      if (c > tp.cerca + sobrante) quitados += limQuitar(server, desde, '@e[type=#copixts:zombis,tag=!copixts_jefe,distance=..' + tp.radio + ',sort=furthest,limit=' + (c - tp.cerca) + ']')
    })
    if (quitados) console.info('[Copixts] Límite de zombis: ' + quitados + ' retirados (tope ' + tp.cerca + ' a ' + tp.radio + ' bloques' + (tp.luna ? ', luna de sangre' : '') + ')')
    if (tk % 1200 == 15 && LIM_BLOQUEADOS) { console.info('[Copixts] Límite de zombis: ' + LIM_BLOQUEADOS + ' apariciones bloqueadas en el último minuto'); LIM_BLOQUEADOS = 0 }
  } catch (e) { console.error('[Copixts] límite de zombis: ' + e) }
})
