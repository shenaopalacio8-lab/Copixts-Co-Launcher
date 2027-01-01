// =====================================================================================
//  Copixts Co. - VEHÍCULOS ABANDONADOS por el mapa   (28/12/2026)
//    /evento vehiculos           los reparte (o dice cuántos hay si ya están puestos)
//    /evento vehiculos estado    va sitio por sitio y mira si CADA vehículo existe de verdad (1-2 min)
//    /evento vehiculos ir [n]    te lleva al más cercano que no hayas visto (repite para el siguiente)
//    /evento vehiculos rehacer   quita los que nadie ha movido y los reparte de nuevo
//    /evento vehiculos reponer   vuelve a poner los que falten
//    /evento vehiculos borrar    quita los que nadie ha usado... y permite repartirlos otra vez
//  30/12/2026: en las ciudades casi todos caían en el campo de alrededor (se pedía calle de asfalto limpia y está
//  cubierta de hierba). Ahora vale la hierba, pero solo donde haya edificios alrededor (vehEntreEdificios).
//  Se reparten SOLOS cuando Chunky termina de generar el mapa (una sola vez por mundo). Si el servidor se apaga a mitad
//  del reparto, al volver a encender se quitan los que hubiera y se reparten de nuevo, sin escribir nada (29/12/2026).
//  Dónde: calles de las 5 ciudades, gasolineras, moteles, pueblos y cabañas abandonadas.
//  Son vehículos del mod de MrCrayfish. Unos 2 de cada 3 arrancan; al resto le falta el MOTOR (se fabrica o se
//  le quita a otro) y todos salen golpeados. No gastan gasolina (fuelEnabled=false en config del mod).
//  Las ciudades salen de datapacks-evento\copixts-terreno (semilla 2027). En un mundo sin ese terreno solo se
//  usan los sitios de los mods (gasolineras, moteles...).
// =====================================================================================
var VEH_CIUDADES = [                                  // x, z, radio, cuántos
  ['Metrópolis', 1280, 832, 215, 40], ['Ciudad norte', -1088, -1632, 175, 30], ['Ciudad noreste', 2016, -1536, 140, 20],
  ['Ciudad sur', -384, 928, 150, 24], ['Pueblo del sur', 384, 2048, 105, 14]]
var VEH_VERSION = '2'                                 // reparto por calles de verdad (30/12/2026)
var VEH_NOMBRES = { smart_car: 'coche pequeño', mini_bus: 'furgoneta', off_roader: 'todoterreno', moped: 'scooter', golf_cart: 'carrito de golf', mini_bike: 'minimoto',
  dirt_bike: 'moto de campo', atv: 'cuatrimoto', quad_bike: 'quad', dune_buggy: 'buggy', tractor: 'tractor' }
var VEH_SITIOS = [                                    // structure_set del mod, vehículos por sitio, probabilidad, máximo de sitios, repartidos (true) o pegados al edificio
  ['abandoned_urban:gas_station', 2, 1, 22], ['abandoned_urban:motel', 2, 1, 6], ['abandoned_urban:city', 5, 1, 8, true],
  ['abandoned_cabins:abandoned_cabin', 1, 0.5, 10], ['abandoned_urban:fire_tower', 1, 0.5, 5]]
// id, motor, largo (bloques libres), peso en ciudad, peso en el campo
var VEH_TIPOS = [
  ['smart_car', 'electric', 5, 5, 1], ['mini_bus', 'large', 7, 3, 1], ['off_roader', 'large', 7, 4, 4], ['moped', 'small', 3, 2, 1],
  ['golf_cart', 'electric', 5, 1, 1], ['mini_bike', 'small', 3, 1, 1], ['dirt_bike', 'small', 3, 1, 3], ['atv', 'small', 3, 0, 3],
  ['quad_bike', 'small', 3, 0, 2], ['dune_buggy', 'small', 5, 0, 2], ['tractor', 'large', 5, 0, 2]]
var VEH_COLORES = [9408399, 5066061, 12369084, 8073150, 2437522, 3887386, 10329495, 6192150, 14277081]   // tonos apagados
var VEH_ANDA = 0.65                                   // parte que arranca
var VEH_MAPA_MIN = 5000                               // chunks: un mapa entero (el de pruebas tiene ~5.700), no una zona suelta. Pausar no cuenta como terminar
var VEH = null

function vehAzar(n) { return Math.floor(Math.random() * n) }
function vehTipo(ciudad) {
  var k = ciudad ? 3 : 4, t = 0
  for (var i = 0; i < VEH_TIPOS.length; i++) t += VEH_TIPOS[i][k]
  var r = Math.random() * t
  for (var j = 0; j < VEH_TIPOS.length; j++) { r -= VEH_TIPOS[j][k]; if (r < 0) return VEH_TIPOS[j] }
  return VEH_TIPOS[0]
}
function vehNbt(t) {
  var anda = Math.random() < VEH_ANDA
  return '{Tags:["copixts_vehiculo"],Color:' + VEH_COLORES[vehAzar(VEH_COLORES.length)] + ',Health:' + (35 + vehAzar(50)) + 'f' +
    ',WheelStack:{id:"vehicle:standard_wheel",Count:1b}' + (anda ? ',EngineStack:{id:"vehicle:iron_' + t[1] + '_engine",Count:1b}' : '')
}
// ¿cabe aquí? suelo plano, firme, seco y con cielo encima (nada de tejados ni interiores)
var VEH_CALLE = /deepslate|blackstone|cyan_terracotta|basalt|concrete|gravel|andesite|tuff|stone/     // el asfalto de las ciudades
var VEH_HM = null, VEH_BP = null
function vehCabe(ow, x, z, largo, aLoLargoDeX, calle, ciudad) {
  var a = Math.floor(largo / 2), y0 = null
  for (var i = -a; i <= a; i++) for (var j = -1; j <= 1; j++) {
    var px = x + (aLoLargoDeX ? i : j), pz = z + (aLoLargoDeX ? j : i)
    var y = Number(ow.getHeight(ciudad ? VEH_HM.MOTION_BLOCKING_NO_LEAVES : VEH_HM.MOTION_BLOCKING, px, pz))   // en ciudad vale bajo un árbol
    if (y0 == null) y0 = y
    if (y != y0 || y < 60 || y > 130) return null
    if (ciudad) for (var k = 0; k < 3; k++) { var arriba = ow.getBlockState(new VEH_BP(px, y + k, pz)); if (arriba.blocksMotion() || !arriba.getFluidState().isEmpty()) return null }
    for (var b = 1; b <= 4; b++) {
      var e = ow.getBlockState(new VEH_BP(px, y - b, pz))
      if (e.isAir() || !e.getFluidState().isEmpty()) return null
      if (b == 1) {
        var id = String(e.getBlock().getDescriptionId())
        if (/leaves|log|wood|slab|stairs|glass|fence|wall|roof|planks|path|hay|farmland|bricks?$/.test(id) && !/stone_brick|dirt_path/.test(id)) return null
        if (calle && !VEH_CALLE.test(id)) return null
      }
    }
  }
  return y0
}
function vehPegado(x, z) {                              // nunca uno encima de otro
  for (var i = 0; i < VEH.lista.length; i++) if (Math.abs(VEH.lista[i][1] - x) < 8 && Math.abs(VEH.lista[i][3] - z) < 8) return true
  return false
}
// ¿este sitio está DENTRO de la ciudad? = tiene edificios de verdad cerca, por 3 lados o más de 8 (se mira el terreno: el
// mod Lost Cities contesta mal dónde hay edificios en Metrópolis)
var VEH_LADOS = [[1, 0], [0.7, 0.7], [0, 1], [-0.7, 0.7], [-1, 0], [-0.7, -0.7], [0, -1], [0.7, -0.7]]
function vehEntreEdificios(ow, x, y, z) {
  var hay = 0
  for (var i = 0; i < 8; i++) for (var d = 3; d <= 24; d += 2) {
    var px = Math.round(x + VEH_LADOS[i][0] * d), pz = Math.round(z + VEH_LADOS[i][1] * d)
    if (!ow.hasChunk(px >> 4, pz >> 4)) break
    var h = Number(ow.getHeight(VEH_HM.MOTION_BLOCKING_NO_LEAVES, px, pz))
    if (h < y + 7 || /log|wood$|leaves|grass_block|dirt|sand$|podzol|mud$/.test(String(ow.getBlockState(new VEH_BP(px, h - 1, pz)).getBlock().getDescriptionId()))) continue
    if (++hay >= 3) return true
    break
  }
  return false
}
function vehClases() { VEH_HM = Java.loadClass('net.minecraft.world.level.levelgen.Heightmap$Types'); VEH_BP = Java.loadClass('net.minecraft.core.BlockPos') }
function vehCalles(C) {                                // trozos de una ciudad en orden al azar, bien separados primero
  var l = [], r = C[3], buenos = [], resto = []
  for (var cx = (C[1] - r) >> 4; cx <= (C[1] + r) >> 4; cx++) for (var cz = (C[2] - r) >> 4; cz <= (C[2] + r) >> 4; cz++) {
    var dx = cx * 16 + 8 - C[1], dz = cz * 16 + 8 - C[2]
    if (dx * dx + dz * dz <= r * r) l.push([cx, cz])
  }
  l.sort(() => Math.random() - 0.5)
  for (var i = 0; i < l.length; i++) {
    var cerca = false
    for (var j = 0; j < buenos.length && !cerca; j++) cerca = Math.abs(buenos[j][0] - l[i][0]) < 2 && Math.abs(buenos[j][1] - l[i][1]) < 2
    if (cerca) resto.push(l[i]); else buenos.push(l[i])
  }
  return buenos.concat(resto)
}
function vehPonerCalle(server, t) {                    // t = [x, z, radio, true, f, indice de la ciudad]
  var ow = server.overworld(), c = t[5]
  if (VEH.porCiudad[c] >= VEH_CIUDADES[c][4]) return
  for (var i = 0; i < 140; i++) {
    var tipo = vehTipo(true), x = t[0] + vehAzar(16) - 8, z = t[1] + vehAzar(16) - 8, enX = Math.random() < 0.5
    if (vehPegado(x, z)) continue
    var y = vehCabe(ow, x, z, tipo[2], enX, i < 50, true)          // primero sobre asfalto; si no hay, sobre la hierba de la calle
    if (y == null || !vehEntreEdificios(ow, x, y, z)) continue
    if (vehNace(server, tipo, x, y, z, (enX ? 90 : 0) + (Math.random() < 0.5 ? 180 : 0) + vehAzar(9) - 4)) { VEH.porCiudad[c]++; return }
  }
}
function vehInvocar(server, id, x, y, z, nbt) { return cmd(server, 'execute in minecraft:overworld run summon vehicle:' + id + ' ' + (x + 0.5) + ' ' + (y + 0.1) + ' ' + (z + 0.5) + ' ' + nbt) > 0 }
function vehNace(server, tipo, x, y, z, giro) {
  if (!vehInvocar(server, tipo[0], x, y, z, vehNbt(tipo) + ',Rotation:[' + giro + 'f,0f]}')) return false
  VEH.lista.push([tipo[0], x, y, z]); guardar(server, 'copixts_vehiculos_lista', JSON.stringify(VEH.lista))
  return true
}
function vehPoner(server, t) {                         // t = [x, z, radio, ciudad]
  var ow = server.overworld()
  for (var i = 0; i < 160; i++) {
    var r = t[3] || t[5] ? t[2] : Math.min(t[2], 9 + Math.floor(i / 4))   // junto a la gasolinera, y si no cabe, cada vez más lejos
    var tipo = vehTipo(t[3]), x = t[0] + vehAzar(r * 2 + 1) - r, z = t[1] + vehAzar(r * 2 + 1) - r, enX = Math.random() < 0.5
    if (!ow.hasChunk(x >> 4, z >> 4) || vehPegado(x, z)) continue
    var y = vehCabe(ow, x, z, tipo[2], enX, t[3] && i < 120)
    if (y == null) continue
    var giro = (enX ? 90 : 0) + (Math.random() < 0.5 ? 180 : 0) + (t[3] ? vehAzar(9) - 4 : vehAzar(31) - 15)
    if (vehNace(server, tipo, x, y, z, giro)) return true
  }
  return false
}
function vehTrozo(t) { return (t[0] - 24) + ' ' + (t[1] - 24) + ' ' + (t[0] + 24) + ' ' + (t[1] + 24) }
function vehListo(server, t) { return server.overworld().hasChunk(t[0] >> 4, t[1] >> 4) }
function vehPaso(server, id) {                         // revisa 7 sitios a la vez; cada uno carga su terreno, se mira y se suelta
  if (!VEH || VEH.id != id) return
  while (VEH.sig < VEH.cola.length && VEH.cola[VEH.sig][4] === vehPonerCalle && VEH.porCiudad[VEH.cola[VEH.sig][5]] >= VEH_CIUDADES[VEH.cola[VEH.sig][5]][4]) VEH.sig++   // esa ciudad ya está completa
  if (VEH.sig >= VEH.cola.length) { if (VEH.enCurso <= 0) vehFin(server); return }
  if (VEH.enCurso < 7) { VEH.enCurso++; vehAbrir(server, id, VEH.cola[VEH.sig++]) }
  server.scheduleInTicks(8, () => vehPaso(server, id))
}
function vehAbrir(server, id, t) {
  cmd(server, 'execute in minecraft:overworld run forceload add ' + vehTrozo(t))
  server.scheduleInTicks(40, () => vehEspera(server, id, t, 0))
}
function vehEspera(server, id, t, veces) {
  if (!VEH || VEH.id != id) return
  if (!vehListo(server, t) && veces < 15) { server.scheduleInTicks(20, () => vehEspera(server, id, t, veces + 1)); return }
  try { t[4](server, t) } catch (e) { console.error('[Copixts] Vehículos: ' + e) }
  server.scheduleInTicks(20, () => {
    cmd(server, 'execute in minecraft:overworld run forceload remove ' + vehTrozo(t))
    if (VEH && VEH.id == id) { VEH.enCurso--; if (VEH.sig >= VEH.cola.length) vehPaso(server, id) }
  })
}

// un sitio de los mods: se mira si ahí de verdad salió la gasolinera, el motel...
function vehSitio(conf) {
  return (server, t) => {
    var it = server.overworld().getChunk(t[0] >> 4, t[1] >> 4).getAllStarts().values().iterator(), caja = null
    while (it.hasNext()) { var s = it.next(); if (s.isValid() && VEH.estructuras[conf[0]].contains(s.getStructure())) caja = s.getBoundingBox() }
    if (!caja) return
    var cx = Math.floor((Number(caja.minX()) + Number(caja.maxX())) / 2), cz = Math.floor((Number(caja.minZ()) + Number(caja.maxZ())) / 2)
    var r = Math.min(40, Math.floor(Math.max(Number(caja.maxX()) - Number(caja.minX()), Number(caja.maxZ()) - Number(caja.minZ())) / 2) + 8)
    VEH.zonas.push([conf[0].split(':')[1], cx, cz, Math.min(120, Math.floor(Math.max(Number(caja.maxX()) - Number(caja.minX()), Number(caja.maxZ()) - Number(caja.minZ())) / 2) + 10)])   // para los zombis (copixts_ciudades.js)
    if ((VEH.cuenta[conf[0]] || 0) >= conf[3] || Math.random() > conf[2]) return
    VEH.cuenta[conf[0]] = (VEH.cuenta[conf[0]] || 0) + 1
    VEH.sitios.push([conf[0], cx, cz])
    for (var i = 0; i < conf[1]; i++) vehPoner(server, [cx, cz, r, false, null, conf[4]])
  }
}
function vehEmpezar(server, por) {
  if (VEH) return false
  vehClases()
  VEH = { id: Date.now(), quien: por, cola: [], sig: 0, enCurso: 0, lista: [], cuenta: {}, sitios: [], zonas: [], estructuras: {}, porCiudad: [0, 0, 0, 0, 0] }
  guardar(server, 'copixts_vehiculos', 'a medias')
  var lim = Math.floor(num(server, 'copixts_borde', BORDE_TAMANO) / 2) - 60
  if (vehTerrenoEvento(server)) for (var c = 0; c < VEH_CIUDADES.length; c++) {
    var calles = vehCalles(VEH_CIUDADES[c])
    for (var k = 0; k < calles.length; k++) VEH.cola.push([calles[k][0] * 16 + 8, calles[k][1] * 16 + 8, 8, true, vehPonerCalle, c])
  }
  try { vehBuscarSitios(server, lim) } catch (e) { console.error('[Copixts] Vehículos: no pude buscar gasolineras y moteles: ' + e) }
  vehDecir(server, 'Repartiendo vehículos abandonados por el mapa (' + VEH.cola.length + ' sitios que revisar, unos 5 minutos).', 'aqua')
  vehPaso(server, VEH.id)
  return true
}
function vehTerrenoEvento(server) { return cmd(server, 'execute if predicate copixts:terreno_evento') > 0 }
function vehBuscarSitios(server, lim) {
  var Reg = Java.loadClass('net.minecraft.core.registries.Registries'), RL = Java.loadClass('net.minecraft.resources.ResourceLocation'), HS = Java.loadClass('java.util.HashSet')
  var reg = server.registryAccess().registryOrThrow(Reg.STRUCTURE_SET), semilla = server.overworld().getSeed()
  for (var i = 0; i < VEH_SITIOS.length; i++) {
    var conf = VEH_SITIOS[i], set = reg.get(new RL(conf[0]))
    if (!set) { console.warn('[Copixts] Vehículos: no existe ' + conf[0]); continue }
    var h = new HS(), it = set.structures().iterator(); while (it.hasNext()) h.add(it.next().structure().value())
    VEH.estructuras[conf[0]] = h
    var p = set.placement(), paso = Number(p.spacing()), m = Math.ceil(lim / 16 / paso) + 1, l = [], f = vehSitio(conf)
    for (var a = -m; a <= m; a++) for (var b = -m; b <= m; b++) {
      var q = p.getPotentialStructureChunk(semilla, a * paso, b * paso), x = Number(q.x) * 16 + 8, z = Number(q.z) * 16 + 8
      if (Math.abs(x) < lim && Math.abs(z) < lim) l.push([x, z, 0, false, f])
    }
    l.sort(() => Math.random() - 0.5)
    for (var n = 0; n < l.length; n++) VEH.cola.push(l[n])
  }
}
function vehDecir(server, texto, color) { msg(server, '@a[tag=copixts_staff]', texto, color || 'yellow'); console.info('[Copixts] Vehículos: ' + texto) }
function vehFin(server) {
  var n = VEH.lista.length, l = VEH.lista, s = VEH.sitios
  guardar(server, 'copixts_vehiculos', n)
  guardar(server, 'copixts_vehiculos_lista', JSON.stringify(l)); guardar(server, 'copixts_vehiculos_ver', VEH_VERSION); guardar(server, 'copixts_vehiculos_rev', '')
  guardar(server, 'copixts_zonas', JSON.stringify(VEH.zonas)); ciuZonas = null
  console.info('[Copixts] Vehículos puestos: ' + JSON.stringify(l)); console.info('[Copixts] Sitios con vehículos: ' + JSON.stringify(s))
  vehDecir(server, 'Listo: ' + n + ' vehículos repartidos por ciudades, gasolineras, moteles, pueblos y cabañas.', 'green')
  if (leer(server, 'copixts_vehiculos_aviso', '') == '') { guardar(server, 'copixts_vehiculos_aviso', 'si'); vehDecir(server, 'EL MAPA ESTÁ COMPLETO. Escribe stop y vuelve a abrir el servidor una vez, para que vuelva el mod Harder Spawners.', 'gold') }
  VEH = null
  vehComprobar(server, null, false)                     // y se mira uno por uno que estén de verdad
}

// ---------- comprobar que existen DE VERDAD (30/12/2026). Carga cada sitio, espera a sus entidades y mira si está ----------
var VEHC = null
function vehListaGuardada(server) { try { return JSON.parse(leer(server, 'copixts_vehiculos_lista', '') || '[]') || [] } catch (e) { return [] } }
function vehCiudadDe(x, z) { for (var i = 0; i < VEH_CIUDADES.length; i++) { var c = VEH_CIUDADES[i], dx = x - c[1], dz = z - c[2], r = c[3] + 25; if (dx * dx + dz * dz <= r * r) return i } return -1 }
function vehHay(server, v) { return cmd(server, 'execute in minecraft:overworld positioned ' + v[1] + ' ' + v[2] + ' ' + v[3] + ' if entity @e[tag=copixts_vehiculo,distance=..12]') > 0 }
function vehComprobar(server, n, reponer) {             // n = a quién contestarle (null = al staff)
  var l = vehListaGuardada(server)
  if (VEH || VEHC || !l.length) return false
  vehClases()
  VEH_CP = Java.loadClass('net.minecraft.world.level.ChunkPos')
  VEHC = { n: n, l: l, sig: 0, enCurso: 0, bien: 0, faltan: [], repuestos: 0, reponer: reponer, dentro: 0, enCiudad: [0, 0, 0, 0, 0], campo: 0 }
  vehComprobarPaso(server)
  return true
}
function vehComprobarPaso(server) {
  var C = VEHC; if (!C) return
  if (C.sig >= C.l.length && C.enCurso <= 0) { VEHC = null; vehComprobado(server, C); return }
  while (C.sig < C.l.length && C.enCurso < 6) {
    var v = C.l[C.sig++]; C.enCurso++
    cmd(server, 'execute in minecraft:overworld run forceload add ' + v[1] + ' ' + v[3]); vehComprobarUno(server, C, v, 0)
  }
  server.scheduleInTicks(10, () => vehComprobarPaso(server))
}
function vehComprobarUno(server, C, v, veces) {
  server.scheduleInTicks(10, () => {
    if (!server.overworld().areEntitiesLoaded(VEH_CP.asLong(v[1] >> 4, v[3] >> 4)) && veces < 40) { vehComprobarUno(server, C, v, veces + 1); return }
    server.scheduleInTicks(2, () => {
      try {
        var c = vehTerrenoEvento(server) ? vehCiudadDe(v[1], v[3]) : -1, hay = vehHay(server, v)
        if (!hay && C.reponer) {
          var tipo = VEH_TIPOS.filter(t => t[0] == v[0])[0]
          if (tipo && vehInvocar(server, tipo[0], v[1], v[2], v[3], vehNbt(tipo) + '}')) { C.repuestos++; hay = true }
        }
        if (hay) { C.bien++; if (c >= 0) C.enCiudad[c]++; else C.campo++ } else C.faltan.push(v)
        if (c >= 0) { if (vehEntreEdificios(server.overworld(), v[1], v[2], v[3])) C.dentro++ }
      } catch (e) { console.error('[Copixts] Vehículos (comprobar): ' + e); C.faltan.push(v) }
      cmd(server, 'execute in minecraft:overworld run forceload remove ' + v[1] + ' ' + v[3]); C.enCurso--
    })
  })
}
function vehComprobado(server, C) {
  var r = { ms: Date.now(), total: C.l.length, bien: C.bien, faltan: C.faltan.length, dentro: C.dentro, ciudad: C.enCiudad, campo: C.campo }
  guardar(server, 'copixts_vehiculos_rev', JSON.stringify(r))
  var a = C.n || '@a[tag=copixts_staff]'
  if (C.repuestos) msg(server, a, C.repuestos + ' vehículos vueltos a poner.', 'green')
  var e = vehEstadoTexto(server); estPinta(server, a, '/evento vehiculos', e)
  C.faltan.slice(0, 8).forEach(v => msg(server, a, 'No está: ' + (VEH_NOMBRES[v[0]] || v[0]) + ' en ' + v[1] + ' ' + v[2] + ' ' + v[3], 'red'))
  if (C.faltan.length) console.info('[Copixts] Vehículos que no están: ' + JSON.stringify(C.faltan))
}
function vehEstadoTexto(server) {                       // [resultado, texto] con lo último que se comprobó
  var v = leer(server, 'copixts_vehiculos', ''), r = null
  if (VEH) return ['marcha', VEH.borrando ? 'quitando los vehículos...' : 'repartiendo: ' + VEH.lista.length + ' puestos hasta ahora.']
  if (VEHC) return ['marcha', 'mirando uno por uno: ' + (VEHC.sig - VEHC.enCurso) + ' de ' + VEHC.l.length + '.']
  if (v == '' || v == 'borrados') return ['mal', 'no hay vehículos repartidos: /evento vehiculos']
  if (v == 'a medias') return ['mal', 'el reparto se quedó a medias: /evento vehiculos']
  try { r = JSON.parse(leer(server, 'copixts_vehiculos_rev', '') || 'null') } catch (e) { }
  if (!r) return ['info', v + ' apuntados, sin comprobar todavía: /evento vehiculos estado']
  var enC = 0; for (var i = 0; i < r.ciudad.length; i++) enC += r.ciudad[i]
  var donde = enC ? ' ' + VEH_CIUDADES.map((c, k) => c[0] + ' ' + r.ciudad[k]).join(' | ') + ' | campo, gasolineras, moteles y pueblos ' + r.campo + '.' : ''
  if (r.faltan) return ['mal', 'faltan ' + r.faltan + ' de ' + r.total + ' (alguien se los llevó o desaparecieron). Volver a ponerlos: /evento vehiculos reponer.' + donde]
  if (enC && leer(server, 'copixts_vehiculos_ver', '') != VEH_VERSION) return ['mal', 'existen los ' + r.total + ', pero en las ciudades solo ' + r.dentro + ' de ' + enC + ' están entre los edificios: el resto quedó en el campo de alrededor. Arréglalo con: /evento vehiculos rehacer']
  return ['bien', 'los ' + r.total + ' existen y están en su sitio.' + donde]
}
var VEH_VISTOS = {}
function vehIr(ctx, server, num) {                      // te pone al lado de uno y comprueba que esté
  var n = quien(ctx), l = vehListaGuardada(server)
  if (!n) { responder(ctx, 'Este comando lo tiene que usar un jugador.'); return }
  if (!l.length) { responder(ctx, 'No hay vehículos repartidos: /evento vehiculos'); return }
  var k = num - 1, vistos = VEH_VISTOS[n] || (VEH_VISTOS[n] = {})
  if (num <= 0) {
    if (Object.keys(vistos).length >= l.length) vistos = VEH_VISTOS[n] = {}
    var p = posicionDe(server, n), mejor = 1e18; k = 0
    for (var i = 0; i < l.length; i++) { if (vistos[i]) continue; var dx = l[i][1] - p[0], dz = l[i][3] - p[2], d = dx * dx + dz * dz; if (d < mejor) { mejor = d; k = i } }
  }
  if (k >= l.length) { responder(ctx, 'Hay ' + l.length + ' vehículos: elige del 1 al ' + l.length + '.'); return }
  vistos[k] = true
  var v = l[k], c = vehTerrenoEvento(server) ? vehCiudadDe(v[1], v[3]) : -1
  cmd(server, 'tag ' + n + ' add copixts_staff')
  cmd(server, 'effect give ' + n + ' minecraft:slow_falling 10 0 true')
  cmd(server, 'execute in minecraft:overworld run tp ' + n + ' ' + (v[1] + 0.5) + ' ' + (v[2] + 5) + ' ' + (v[3] + 0.5) + ' 0 90')     // encima, mirando hacia abajo
  server.scheduleInTicks(40, () => {
    estPinta(server, n, 'vehículo ' + (k + 1) + ' de ' + l.length, vehHay(server, v) ? ['bien', (VEH_NOMBRES[v[0]] || v[0]) + ' en ' + v[1] + ' ' + v[2] + ' ' + v[3] + (c >= 0 ? ' (' + VEH_CIUDADES[c][0] + ')' : '') + ', justo debajo de ti. El siguiente: /evento vehiculos ir']
      : ['mal', 'el de ' + v[1] + ' ' + v[2] + ' ' + v[3] + ' no está: alguien se lo llevó o desapareció. /evento vehiculos reponer'])
  })
}
function vehBorrar(server, luego) {                           // recorre los sitios y quita los que siguen donde se pusieron
  var l = []; try { l = JSON.parse(leer(server, 'copixts_vehiculos_lista', '') || '[]') || [] } catch (e) { }
  VEH_CP = Java.loadClass('net.minecraft.world.level.ChunkPos')
  VEH = { id: Date.now(), cola: l, sig: 0, enCurso: 0, quitados: 0, lista: [], borrando: true, luego: luego }
  vehBorrarPaso(server)
}
var VEH_CP = null
function vehBorrarPaso(server) {
  if (VEH.sig >= VEH.cola.length) {
    if (VEH.enCurso > 0) { server.scheduleInTicks(20, () => vehBorrarPaso(server)); return }
    var n = VEH.quitados, luego = VEH.luego
    guardar(server, 'copixts_vehiculos', luego ? 'a medias' : 'borrados'); guardar(server, 'copixts_vehiculos_lista', ''); VEH = null
    if (luego) { console.info('[Copixts] Vehículos: quitados ' + n + ' del reparto que quedó a medias.'); luego(); return }
    vehDecir(server, n + ' vehículos quitados (los que alguien se llevó lejos siguen ahí). Para repartir otros: /evento vehiculos', 'green'); guardar(server, 'copixts_vehiculos_rev', '')
    return
  }
  if (VEH.enCurso < 4) {
    var v = VEH.cola[VEH.sig++]; VEH.enCurso++
    cmd(server, 'execute in minecraft:overworld run forceload add ' + v[1] + ' ' + v[3]); vehBorrarUno(server, v, 0)
  }
  server.scheduleInTicks(6, () => vehBorrarPaso(server))
}
function vehBorrarUno(server, v, veces) {
  server.scheduleInTicks(20, () => {
    // las entidades cargan un poco después que el terreno: sin esperar, no se borraría nada
    if (!server.overworld().areEntitiesLoaded(VEH_CP.asLong(v[1] >> 4, v[3] >> 4)) && veces < 20) { vehBorrarUno(server, v, veces + 1); return }
    VEH.quitados += cmd(server, 'execute in minecraft:overworld positioned ' + v[1] + ' ' + v[2] + ' ' + v[3] + ' run kill @e[tag=copixts_vehiculo,distance=..12]')
    cmd(server, 'execute in minecraft:overworld run forceload remove ' + v[1] + ' ' + v[3]); VEH.enCurso--
  })
}

// se reparten solos al acabar la pregeneración (una vez por mundo). Chunky arranca DESPUÉS que KubeJS: se le pide el
// aviso a los 5 s de encender (y también tras /reload)
// 29/12/2026: antes, si los vehículos quedaban "a medias", ya no se escuchaba a Chunky: el mapa nunca se daba por
// completo y Harder Spawners no volvía. Además, si el servidor se caía generando, Chunky seguía "por donde iba" y los
// trozos que no llegaron a guardarse quedaban vacíos (264 el 28/12). Ahora el mapa solo vale si en ESTE encendido se dio
// una pasada completa desde el principio (lo ya hecho se salta: 1-2 minutos).
var vehPregenLista = false, vehAviso = 0
// marca para iniciar.ps1: con ella vuelve a poner Harder Spawners, que se aparta mientras se genera el mapa
function vehMarcaMapa() { try { JsonIO.write((MODO_PRUEBAS ? 'mundo-pruebas' : 'world') + '/copixts-mapa.json', { listo: true }) } catch (e) { console.error('[Copixts] No pude marcar el mapa como listo: ' + e) } }
function vehFaltan(server) { var v = leer(server, 'copixts_vehiculos', ''); return v == '' || v == 'a medias' }
function vehPedirAviso(server) {
  vehAviso++
  if (leer(server, 'copixts_pregen_fin', '') == 'si') { vehMarcaMapa(); vehAviso = 99; if (vehFaltan(server)) vehRepartir(server); return }
  try {
    Java.loadClass('org.popcraft.chunky.ChunkyProvider').get().getApi().onGenerationProgress(e => { if (e.complete() && Number(e.chunks()) >= VEH_MAPA_MIN && String(e.world()).indexOf('overworld') >= 0) vehPregenLista = true })
    vehAviso = 99
  } catch (e) { if (vehAviso == 5) console.warn('[Copixts] Vehículos: no se podrán repartir solos al acabar el mapa (' + e + '). Usa: evento vehiculos') }
}
function vehRepartir(server) {
  if (VEH) return
  if (leer(server, 'copixts_vehiculos', '') != 'a medias') { vehEmpezar(server, ''); return }
  vehBorrar(server, () => vehEmpezar(server, ''))
}
ServerEvents.tick(event => {
  if (Number(event.server.getTickCount()) % 100 != 0) return
  var s = event.server
  if (vehAviso < 5) vehPedirAviso(s)
  if (!vehPregenLista) return
  vehPregenLista = false
  if (vehTerrenoEvento(s) && !pregenDesdeCero) {
    console.info('[Copixts] Chunky terminó, pero el servidor se había apagado a mitad: se repasa el mapa entero por si quedó algún hueco (1-2 minutos).')
    empezarPregen(s); return
  }
  guardar(s, 'copixts_pregen_fin', 'si')
  vehMarcaMapa()
  console.info('[Copixts] EL MAPA YA ESTÁ GENERADO.' + (vehFaltan(s) ? ' Ahora se reparten los vehículos: espera a "EL MAPA ESTÁ COMPLETO" antes de apagar.' : ''))
  if (vehFaltan(s)) vehRepartir(s)
})

ServerEvents.commandRegistry(event => {
  var Commands = event.commands
  var ok4 = estOk
  var ocupado = (ctx, s) => {
    if (VEH) { responder(ctx, VEH.borrando ? 'Se están quitando los vehículos: espera un momento.' : 'Ya se están repartiendo: ' + VEH.lista.length + ' puestos hasta ahora.'); return true }
    if (VEHC) { responder(ctx, 'Se están comprobando los vehículos (' + VEHC.sig + ' de ' + VEHC.l.length + '): espera a que termine.'); return true }
    if (vehTerrenoEvento(s) && leer(s, 'copixts_pregen_fin', '') != 'si') { responder(ctx, 'El mapa todavía se está generando. Los vehículos se ponen solos al terminar: no hace falta este comando.'); return true }
    return false
  }
  event.register(Commands.literal('evento').requires(s => s.hasPermission(2))
    .then(Commands.literal('vehiculos').executes(ctx => ok4(ctx, s => {
      if (ocupado(ctx, s)) return
      var v = leer(s, 'copixts_vehiculos', '')
      if (v != '' && v != 'borrados' && v != 'a medias') { responder(ctx, 'Ya hay ' + v + ' vehículos repartidos. Comprobarlos: /evento vehiculos estado | ir a verlos: /evento vehiculos ir | repartir otra vez: /evento vehiculos rehacer'); return }
      if (v == 'a medias') vehRepartir(s); else vehEmpezar(s, quien(ctx))
      responder(ctx, 'Repartiendo vehículos por el mapa. Tarda unos 7 minutos; al acabar avisa.')
    })).then(Commands.literal('estado').executes(ctx => ok4(ctx, s => {
      if (ocupado(ctx, s)) return
      if (vehComprobar(s, quien(ctx), false)) responder(ctx, 'Mirando los ' + VEHC.l.length + ' vehículos uno por uno. Tarda 1-2 minutos; aquí sale el resultado.')
      else estPinta(s, quien(ctx), '/evento vehiculos', vehEstadoTexto(s))
    }))).then(Commands.literal('reponer').executes(ctx => ok4(ctx, s => {
      if (ocupado(ctx, s)) return
      responder(ctx, vehComprobar(s, quien(ctx), true) ? 'Mirando uno por uno y volviendo a poner los que falten. Tarda 1-2 minutos.' : 'No hay vehículos repartidos: /evento vehiculos')
    }))).then(Commands.literal('rehacer').executes(ctx => ok4(ctx, s => {
      if (ocupado(ctx, s)) return
      if (estado(s) == 'iniciado' && !estSeguro(ctx, 'vehiculos', 'EL EVENTO ESTÁ EN MARCHA: se quitan los vehículos que nadie ha movido y se reparten otra vez (10 minutos con más carga).')) return
      guardar(s, 'copixts_vehiculos', 'a medias'); vehRepartir(s)      // si se apaga a mitad, sigue solo al volver a encender
      responder(ctx, 'Quitando los vehículos que nadie ha movido y repartiéndolos de nuevo, ahora en las calles. Tarda unos 10 minutos: no apagues el servidor hasta que avise.')
    }))).then(Commands.literal('ir').executes(ctx => ok4(ctx, s => vehIr(ctx, s, 0)))
      .then(Commands.argument('numero', event.arguments.INTEGER.create(event)).executes(ctx => ok4(ctx, s => vehIr(ctx, s, Math.max(1, event.arguments.INTEGER.getResult(ctx, 'numero'))))))
    ).then(Commands.literal('borrar').executes(ctx => ok4(ctx, s => {
      if (ocupado(ctx, s)) return
      if (estado(s) == 'iniciado' && !estSeguro(ctx, 'vehiculos', 'EL EVENTO ESTÁ EN MARCHA: se quitan los vehículos que nadie ha movido y no quedan más.')) return
      vehBorrar(s); responder(ctx, 'Quitando los vehículos que nadie ha movido...')
    })))))
})
