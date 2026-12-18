// Copixts Co. - SPAWNERS CON ZOMBIS DE LOS MODS (KubeJS 6, Forge 1.20.1)
// Las ciudades (Lost Cities) y otras estructuras traen jaulas generadoras (spawners) de zombis normales.
// La primera vez que una de esas jaulas intenta sacar un zombi normal, se convierte PARA SIEMPRE en una jaula
// de un zombi de los mods (Spore, The Undead Revamped, Cannibal), elegido al azar con estos pesos.
// Funciona también con las jaulas de zonas que ya estaban generadas. Es un script de arranque: para que un
// cambio aquí haga efecto hay que reiniciar el servidor (no basta /reload).
// Igual que en el script del evento: solo var (el Rhino de KubeJS falla con const/let en bucles/try).

var SPAWNER_ZOMBIS_NORMALES = { 'minecraft:zombie': true, 'minecraft:husk': true, 'minecraft:zombie_villager': true, 'minecraft:drowned': true }
var SPAWNER_REEMPLAZOS = [
  ['spore:inf_human', 30], ['spore:inf_villager', 12], ['spore:inf_husk', 10], ['spore:inf_hazmat', 10],
  ['spore:leaper', 5], ['spore:slasher', 4], ['spore:knight', 3], ['spore:brute', 2],
  ['undead_revamp2:thelurker', 12], ['undead_revamp2:therabidus', 12], ['undead_revamp2:theswarmer', 10],
  ['undead_revamp2:thespitter', 7], ['undead_revamp2:thehunter', 5], ['undead_revamp2:thebidy', 4],
  ['undead_revamp2:theheavy', 3], ['undead_revamp2:clogger', 2], ['cannibal:cannibal', 6]
]

var SpEntityType = Java.loadClass('net.minecraft.world.entity.EntityType')
var SpMobSpawnType = Java.loadClass('net.minecraft.world.entity.MobSpawnType')
var spAvisado = false
var spConvertidas = 0

function spElegir() {
  var total = 0, i
  for (i = 0; i < SPAWNER_REEMPLAZOS.length; i++) total += SPAWNER_REEMPLAZOS[i][1]
  var r = Math.random() * total
  for (i = 0; i < SPAWNER_REEMPLAZOS.length; i++) {
    r -= SPAWNER_REEMPLAZOS[i][1]
    if (r <= 0) return SPAWNER_REEMPLAZOS[i][0]
  }
  return SPAWNER_REEMPLAZOS[0][0]
}
function spTipo(id) {
  var o = SpEntityType.byString(id)
  return o.isPresent() ? o.get() : null
}

ForgeEvents.onEvent('net.minecraftforge.event.entity.living.MobSpawnEvent$FinalizeSpawn', function (e) {
  try {
    if (!SpMobSpawnType.SPAWNER.equals(e.getSpawnType())) return
    var sp = e.getSpawner()
    if (sp == null) return
    var id = String(e.getEntity().getEncodeId())
    if (!SPAWNER_ZOMBIS_NORMALES[id]) return
    var be = null
    try { be = sp.getSpawnerBlockEntity() } catch (x) { be = null }
    var lvl = e.getLevel().getLevel()
    var pos = be != null ? be.getBlockPos() : e.getEntity().blockPosition()
    var t = null, nuevo = ''
    for (var k = 0; k < 6 && t == null; k++) { nuevo = spElegir(); t = spTipo(nuevo) }
    if (t == null) return
    sp.setEntityId(t, lvl, lvl.getRandom(), pos)
    if (be != null) be.setChanged()
    e.setSpawnCancelled(true)          // este zombi normal no sale; la jaula ya saca el nuevo en el próximo ciclo
    spConvertidas++
    if (spConvertidas <= 20 || spConvertidas % 50 == 0)
      console.info('[Copixts] Jaula en ' + pos.getX() + ' ' + pos.getY() + ' ' + pos.getZ() + ': ' + id + ' -> ' + nuevo + ' (' + spConvertidas + ' convertidas)')
  } catch (err) {
    if (!spAvisado) { spAvisado = true; console.error('[Copixts] No pude cambiar una jaula de zombis: ' + err) }
  }
})
