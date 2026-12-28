// =====================================================================================
//  Copixts Co. - ZOMBIS EN LAS CIUDADES   (28/12/2026)
//  Cuando un jugador está en una de las 5 ciudades, o en un pueblo, motel o gasolinera abandonada, el script mantiene
//  zombis a su alrededor de DÍA y de NOCHE: en la calle y DENTRO de los edificios, a la altura del jugador (no en los
//  tejados). Aparecen a 18-36 bloques y fuera de su vista. Un grupo de amigos juntos comparte los mismos zombis.
//  Respeta los límites contra el lag: MAX_ZOMBIS, TPS mínimo y copixts_limite.js. En luna de sangre no añade (ya hay hordas).
//    /evento ciudades                 lista de ciudades con coordenadas
//    /evento ciudades zombis [n]      prueba: pone n zombis (8 por defecto) cerca de ti
// =====================================================================================
var CIU_CADA = 160                                    // cada 8 s se revisa a cada jugador
var CIU_ZOMBIS = { ciudad: [10, 14, 18], city: [8, 12, 15], motel: [5, 7, 9], gas_station: [3, 4, 6], abandoned_cabin: [3, 4, 5], fire_tower: [3, 4, 5] }   // cuántos rondan al jugador el día 1, 2 y 3
var CIU_POR_VEZ = 3                                   // como mucho, los que aparecen de golpe por jugador
var CIU_NORMALES = 0.35                               // parte que son zombis normales (reforzados); el resto, de los mods
var CIU_RADIO = 44                                    // se cuentan los zombis a esta distancia
var ciuZonas = null, CIU_BP = null, CIU_V3 = null, CIU_CC = null

function ciuLista(server) {                           // [tipo, x, z, radio]
  if (ciuZonas) return ciuZonas
  var l = []
  if (vehTerrenoEvento(server)) for (var i = 0; i < VEH_CIUDADES.length; i++) l.push(['ciudad', VEH_CIUDADES[i][1], VEH_CIUDADES[i][2], VEH_CIUDADES[i][3] + 25])
  try { var z = JSON.parse(leer(server, 'copixts_zonas', '') || '[]') || []; for (var j = 0; j < z.length; j++) l.push(z[j]) } catch (e) { }
  ciuZonas = l
  return l
}
function ciuZonaDe(server, x, z) {
  var l = ciuLista(server)
  for (var i = 0; i < l.length; i++) { var dx = x - l[i][1], dz = z - l[i][2]; if (dx * dx + dz * dz <= l[i][3] * l[i][3]) return l[i] }
  return null
}
function ciuDentro(server, n) {                        // la usa zombisDeDia: en ciudad los pone este script (aquel los dejaría en los tejados)
  var p = server.getPlayerList().getPlayerByName(n)
  return !!p && ciuZonaDe(server, Number(p.getX()), Number(p.getZ())) != null
}
function ciuPasa(e) { return !e.blocksMotion() && e.getFluidState().isEmpty() }
// busca un hueco de pie (suelo firme y 2 bloques libres) cerca de la altura y; null si no hay
function ciuSuelo(ow, x, y, z) {
  for (var k = 5; k >= -9; k--) {
    if (!ciuPasa(ow.getBlockState(new CIU_BP(x, y + k, z)))) continue
    if (!ciuPasa(ow.getBlockState(new CIU_BP(x, y + k + 1, z)))) continue
    var s = ow.getBlockState(new CIU_BP(x, y + k - 1, z))
    if (!s.blocksMotion() || !s.getFluidState().isEmpty()) continue
    if (/leaves|fence|wall|glass|pane/.test(String(s.getBlock().getDescriptionId()))) continue
    return y + k
  }
  return null
}
function ciuSeVe(ow, ent, x, y, z) {                  // ¿lo tendría delante de los ojos?
  if (!ent) return false
  try {
    var R = ow.clip(new CIU_CC(ent.getEyePosition(1.0), new CIU_V3(x + 0.5, y + 1.5, z + 0.5), 'collider', 'none', ent))
    return String(R.getType()) == 'MISS'
  } catch (e) { return false }
}
function ciuPoner(server, x, y, z, cuantos, dia, ent) {
  if (!CIU_BP) { CIU_BP = Java.loadClass('net.minecraft.core.BlockPos'); CIU_V3 = Java.loadClass('net.minecraft.world.phys.Vec3'); CIU_CC = Java.loadClass('net.minecraft.world.level.ClipContext') }
  var ow = server.overworld(), puestos = 0
  for (var i = 0; i < cuantos * 14 && puestos < cuantos; i++) {
    var a = Math.random() * 6.283185307179586, d = 18 + Math.random() * 18
    var px = Math.floor(x + Math.cos(a) * d), pz = Math.floor(z + Math.sin(a) * d)
    if (!ow.hasChunk(px >> 4, pz >> 4)) continue
    var py = ciuSuelo(ow, px, Math.floor(y) + (i % 3 == 2 ? 6 : 0), pz)          // a veces, el piso de arriba
    if (py == null) continue
    if (d < 30 && ciuSeVe(ow, ent, px, py, pz)) continue
    var id = Math.random() < CIU_NORMALES ? 'minecraft:zombie' : elegirZombiDia(dia)
    if (cmd(server, 'execute in minecraft:overworld run summon ' + id + ' ' + (px + 0.5) + ' ' + py + ' ' + (pz + 0.5) + ' {Tags:["copixts_ciudad"]}') > 0) puestos++
  }
  return puestos
}
function ciuRevisar(server) {
  if (lunaActiva(server)) return
  var c = carga(server)
  if (c.tps < TPS_MINIMO || c.zombis >= MAX_ZOMBIS) return
  var dia = diaActual(server), total = 0
  server.getPlayerList().getPlayers().forEach(p => {
    if (c.zombis + total >= MAX_ZOMBIS) return
    var n = String(p.getGameProfile().getName())
    var z = ciuZonaDe(server, Number(p.getX()), Number(p.getZ()))
    if (!z || Number(p.getY()) < 50 || !elegible(server, n)) return
    var meta = (CIU_ZOMBIS[z[0]] || CIU_ZOMBIS.gas_station)[dia - 1]
    var cerca = cmd(server, 'execute as ' + n + ' at @s positioned ~-' + CIU_RADIO + ' ~-10 ~-' + CIU_RADIO + ' if entity @e[type=#copixts:zombis,dx=' + (CIU_RADIO * 2) + ',dy=26,dz=' + (CIU_RADIO * 2) + ']')   // sin contar los de las cuevas
    var faltan = Math.min(CIU_POR_VEZ, meta - cerca, MAX_ZOMBIS - c.zombis - total)
    if (faltan > 0) total += ciuPoner(server, Number(p.getX()), Number(p.getY()), Number(p.getZ()), faltan, dia, p)
  })
  if (total) console.info('[Copixts] Zombis de ciudad: ' + total)
}
ServerEvents.tick(event => {
  if (Number(event.server.getTickCount()) % CIU_CADA != 70) return
  try { ciuRevisar(event.server) } catch (e) { console.error('[Copixts] Zombis de ciudad: ' + e) }
})

ServerEvents.commandRegistry(event => {
  var Commands = event.commands, Arguments = event.arguments
  var ok5 = (ctx, f) => { try { f(ctx.source.server) } catch (e) { responder(ctx, 'Error: ' + e) } return 1 }
  var probar = (ctx, s, n) => {
    var v = ctx.source.getPosition(), p = null
    try { p = ctx.source.getPlayer() } catch (e) { }
    responder(ctx, 'Zombis puestos cerca: ' + ciuPoner(s, Number(v.x()), Number(v.y()), Number(v.z()), Math.max(1, Math.min(20, n)), diaActual(s), p) + ' de ' + n + ' (si hay muchos cerca, el límite contra el lag no deja más).')
  }
  event.register(Commands.literal('evento').requires(s => s.hasPermission(2))
    .then(Commands.literal('ciudades').executes(ctx => ok5(ctx, s => {
      if (vehTerrenoEvento(s)) for (var i = 0; i < VEH_CIUDADES.length; i++) responder(ctx, VEH_CIUDADES[i][0] + ':  /execute in minecraft:overworld run tp @s ' + VEH_CIUDADES[i][1] + ' 110 ' + VEH_CIUDADES[i][2])
      var l = ciuLista(s), n = {}, t = ''
      for (var j = 0; j < l.length; j++) n[l[j][0]] = (n[l[j][0]] || 0) + 1
      for (var k in n) t += (t ? ', ' : '') + n[k] + ' ' + ({ ciudad: 'ciudades', city: 'pueblos', motel: 'moteles', gas_station: 'gasolineras', abandoned_cabin: 'cabañas', fire_tower: 'torres' }[k] || k)
      responder(ctx, 'Sitios con zombis: ' + (t || 'ninguno (este mundo no lleva el terreno del evento)'))
      for (var m = 0, q = 0; m < l.length && q < 8; m++) if (l[m][0] == 'city') { q++; responder(ctx, 'Pueblo abandonado: ' + l[m][1] + ' ' + l[m][2]) }
    })).then(Commands.literal('zombis').executes(ctx => ok5(ctx, s => probar(ctx, s, 8)))
      .then(Commands.argument('cantidad', Arguments.INTEGER.create(event)).executes(ctx => ok5(ctx, s => probar(ctx, s, Arguments.INTEGER.getResult(ctx, 'cantidad'))))))))
})
