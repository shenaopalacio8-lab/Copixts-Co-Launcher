// Copixts Co. - ZOMBIS MÁS DIFÍCILES
// Cada zombi, al aparecer por primera vez, recibe mejoras (se marcan para no aplicarlas dos veces):
//  ZOMBIS NORMALES (zombie, husk, drowned, zombie villager): el doble de vida, más daño, más rápidos,
//    te huelen desde lejos (64 bloques), casi no se dejan empujar, algo de armadura, llaman refuerzos
//    y NO se queman con el sol.
//  ZOMBIS DE LOS MODS (Spore, The Undead Revamped, Cannibal): te siguen desde más lejos, un poco más
//    rápidos y tampoco se queman con el sol (para que salgan de día).
// Los valores están aquí abajo. Cambios: /reload.
// Solo var (el Rhino de KubeJS falla con const/let en bucles/try).

var ZOMBI_DURO = { vida: 40, dano: 6, velocidad: 0.30, seguir: 64, empuje: 0.6, armadura: 4, refuerzos: 0.05 }   // refuerzos: antes 0.2 (cada golpe podía traer otro zombi, en cadena)
var ZOMBIS_NORMALES_IDS = { 'minecraft:zombie': true, 'minecraft:husk': true, 'minecraft:drowned': true, 'minecraft:zombie_villager': true }
var ZOMBIS_MODS_PREFIJOS = ['spore:', 'undead_revamp2:', 'cannibal:', 'mutantmonsters:mutant_zombie']
var MODS_SEGUIR = 56, MODS_VELOCIDAD = 1.12

var ZAttr = Java.loadClass('net.minecraft.world.entity.ai.attributes.Attributes')
var ZEffect = Java.loadClass('net.minecraft.world.effect.MobEffectInstance')
var ZEffects = Java.loadClass('net.minecraft.world.effect.MobEffects')
var zAvisado = false

function zBase(e, attr, valor) {
  var a = e.getAttribute(attr)
  if (a != null) a.setBaseValue(valor)
}
function zMult(e, attr, f) {
  var a = e.getAttribute(attr)
  if (a != null) a.setBaseValue(a.getBaseValue() * f)
}
function zEsMod(id) {
  for (var i = 0; i < ZOMBIS_MODS_PREFIJOS.length; i++) if (id.indexOf(ZOMBIS_MODS_PREFIJOS[i]) == 0) return true
  return false
}
function zSinSol(e) {
  e.addEffect(new ZEffect(ZEffects.FIRE_RESISTANCE, -1, 0, false, false))   // -1 = para siempre
}

EntityEvents.spawned(event => {
  var e = event.entity
  try {
    if (!e.isLiving()) return             // proyectiles de los mods (p. ej. spore:thrown_block) no son zombis
    var id = String(e.getEncodeId())
    var normal = ZOMBIS_NORMALES_IDS[id] == true
    if (!normal && !zEsMod(id)) return
    var pd = e.getPersistentData()
    if (pd.getBoolean('copixts_duro')) return
    pd.putBoolean('copixts_duro', true)
    if (normal) {
      zBase(e, ZAttr.MAX_HEALTH, ZOMBI_DURO.vida)
      zBase(e, ZAttr.ATTACK_DAMAGE, ZOMBI_DURO.dano)
      zBase(e, ZAttr.MOVEMENT_SPEED, ZOMBI_DURO.velocidad)
      zBase(e, ZAttr.FOLLOW_RANGE, ZOMBI_DURO.seguir)
      zBase(e, ZAttr.KNOCKBACK_RESISTANCE, ZOMBI_DURO.empuje)
      zBase(e, ZAttr.ARMOR, ZOMBI_DURO.armadura)
      zBase(e, ZAttr.SPAWN_REINFORCEMENTS_CHANCE, ZOMBI_DURO.refuerzos)
      e.setHealth(ZOMBI_DURO.vida)
    } else {
      var f = e.getAttribute(ZAttr.FOLLOW_RANGE)
      if (f != null && f.getBaseValue() < MODS_SEGUIR) f.setBaseValue(MODS_SEGUIR)
      zMult(e, ZAttr.MOVEMENT_SPEED, MODS_VELOCIDAD)
    }
    zSinSol(e)
  } catch (err) {
    if (!zAvisado) { zAvisado = true; console.warn('[Copixts] No pude mejorar un zombi (' + err + ')') }
  }
})
