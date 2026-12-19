// Copixts Co. - ARMAS Y MUNICIÓN EN LOS COFRES DEL MUNDO
// A cada tabla de cofre de esta lista se le añade la tabla copixts:armas/cofre
// (kubejs\data\copixts\loot_tables\armas\cofre.json):
//   ~27 % de probabilidad: un arma TACZ con su munición (pistola, subfusil, escopeta, fusil...)
//   ~50 % de probabilidad: munición suelta (9mm, .45, 12g, 5.56, 7.62, .308, 5.8)
// Con Lootr cada jugador tiene su propio contenido en cada cofre, así que hay para todos.
// Para cambiar la probabilidad: el "weight" de "minecraft:empty" en cofre.json (más alto = menos armas).
// Los ids van SIN "chests/" (KubeJS lo añade solo). Cambios: /reload o reiniciar.

var COFRES_CON_ARMAS = [
  // Ciudades (Lost Cities)
  'lostcities:lostcitychest', 'lostcities:raildungeonchest',
  // Vanilla
  'minecraft:simple_dungeon', 'minecraft:abandoned_mineshaft', 'minecraft:shipwreck_supply', 'minecraft:shipwreck_treasure',
  'minecraft:pillager_outpost', 'minecraft:desert_pyramid', 'minecraft:jungle_temple', 'minecraft:ruined_portal',
  'minecraft:stronghold_corridor', 'minecraft:stronghold_crossing', 'minecraft:woodland_mansion', 'minecraft:igloo_chest',
  'minecraft:buried_treasure', 'minecraft:underwater_ruin_big', 'minecraft:underwater_ruin_small', 'minecraft:ancient_city',
  'minecraft:village/village_weaponsmith', 'minecraft:village/village_armorer', 'minecraft:village/village_toolsmith',
  'minecraft:village/village_plains_house', 'minecraft:village/village_desert_house', 'minecraft:village/village_savanna_house',
  'minecraft:village/village_snowy_house', 'minecraft:village/village_taiga_house', 'minecraft:village/village_butcher',
  'minecraft:village/village_cartographer', 'minecraft:village/village_mason', 'minecraft:village/village_shepherd',
  'minecraft:village/village_tannery', 'minecraft:village/village_temple', 'minecraft:village/village_fisher'
]

ServerEvents.chestLootTables(event => {
  var n = 0
  for (var i = 0; i < COFRES_CON_ARMAS.length; i++) {
    try {
      event.modify(COFRES_CON_ARMAS[i], table => {
        table.addPool(pool => { pool.addLootTable('copixts:armas/cofre') })
      })
      n++
    } catch (e) {
      console.warn('[Copixts] No pude añadir armas al cofre ' + COFRES_CON_ARMAS[i] + ': ' + e)
    }
  }
  console.info('[Copixts] Armas y munición añadidas a ' + n + ' tablas de cofres')
})
