"""Copixts Co. - tablas de botín del DÍA 2 («La señal de radio»).
Salida: servidor-minecraft/kubejs/data/copixts/loot_tables/dia2/*.json
Todos los objetos están comprobados en los mods del servidor (TACZ pack por defecto, lrarmor, backpacked,
lrtactical, cure, radioactive, canned_goods, biohazardchanges). Las armas vienen sin balas en el cargador
(GunCurrentAmmoCount 0): hay que recargar con la munición que viene al lado.
Uso: python herramientas/generar-loot-dia2.py"""
import json, os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAL = os.path.join(RAIZ, 'servidor-minecraft', 'kubejs', 'data', 'copixts', 'loot_tables', 'dia2')
os.makedirs(os.path.join(SAL, 'kit'), exist_ok=True)

# arma -> (munición, modo de disparo)   (comprobado en tacz_default_gun/data/tacz/data/guns/*_data.json)
ARMAS = {
    'hk416d': ('556x45', 'AUTO'), 'scar_l': ('556x45', 'AUTO'), 'm4a1': ('556x45', 'AUTO'), 'g36k': ('556x45', 'AUTO'),
    'aug': ('556x45', 'AUTO'), 'ak47': ('762x39', 'AUTO'), 'hk_g3': ('308', 'SEMI'), 'mk14': ('308', 'SEMI'),
    'fn_fal': ('308', 'SEMI'), 'm1014': ('12g', 'SEMI'), 'spas_12': ('12g', 'SEMI'), 'p90': ('57x28', 'AUTO'),
    'vector45': ('45acp', 'AUTO'), 'm249': ('556x45', 'AUTO'),
}
# qué tan seguido sale cada una en el lanzamiento (la m249 es la joya: rara)
PESO = {'hk416d': 8, 'scar_l': 8, 'm4a1': 8, 'g36k': 7, 'aug': 6, 'ak47': 8, 'hk_g3': 5, 'mk14': 5, 'fn_fal': 5,
        'm1014': 6, 'spas_12': 5, 'p90': 5, 'vector45': 6, 'm249': 2}


def item(nombre, n=1, nbt=None, peso=None):
    e = {'type': 'minecraft:item', 'name': nombre, 'functions': []}
    if nbt:
        e['functions'].append({'function': 'minecraft:set_nbt', 'tag': nbt})
    if isinstance(n, tuple):
        e['functions'].append({'function': 'minecraft:set_count', 'count': {'type': 'minecraft:uniform', 'min': n[0], 'max': n[1]}})
    elif n != 1:
        e['functions'].append({'function': 'minecraft:set_count', 'count': n})
    if not e['functions']:
        del e['functions']
    if peso:
        e['weight'] = peso
    return e


def balas(cal, n):
    return item('tacz:ammo', n, '{AmmoId:"tacz:%s"}' % cal)


def arma(gid):
    cal, modo = ARMAS[gid]
    return item('tacz:modern_kinetic_gun', 1, '{GunId:"tacz:%s",GunFireMode:"%s",GunCurrentAmmoCount:0,HasBulletInBarrel:0b}' % (gid, modo))


def pool(entradas, rolls=1):
    return {'rolls': rolls, 'entries': entradas}


def tabla(nombre, pools):
    with open(os.path.join(SAL, nombre + '.json'), 'w', encoding='utf-8') as f:
        json.dump({'type': 'minecraft:chest', 'pools': pools}, f, indent=2, ensure_ascii=False)


# ---- kits: arma + su munición (2 o 3 tandas)
for gid, (cal, _) in ARMAS.items():
    n = 64 if cal == '12g' else 60
    tabla('kit/' + gid, [pool([arma(gid)]), pool([balas(cal, n)]), pool([balas(cal, (20, 40))])])

# ---- 1) CAJA DE ARMAS del lanzamiento: 1 kit seguro + a veces un segundo, granadas y una pistola
kits = [{'type': 'minecraft:loot_table', 'name': 'copixts:dia2/kit/' + g, 'weight': PESO[g]} for g in ARMAS]
tabla('lanzamiento_armas', [
    pool(kits),
    pool(kits + [{'type': 'minecraft:empty', 'weight': 140}]),                 # ~50 %: segundo kit
    pool([item('lrtactical:throwable', (1, 3), '{ThrowableId:"lrtactical:m67"}', 6),
          item('lrtactical:throwable', (1, 2), '{ThrowableId:"lrtactical:molotov"}', 4)]),
    pool([item('tacz:modern_kinetic_gun', 1, '{GunId:"tacz:glock_17",GunFireMode:"SEMI",GunCurrentAmmoCount:0,HasBulletInBarrel:0b}', 3),
          item('tacz:modern_kinetic_gun', 1, '{GunId:"tacz:m1911",GunFireMode:"SEMI",GunCurrentAmmoCount:0,HasBulletInBarrel:0b}', 3),
          {'type': 'minecraft:empty', 'weight': 4}]),
    pool([balas('9mm', (20, 40)), balas('45acp', (20, 40))]),
])

# ---- 2) CAJA DE EQUIPO: 2 piezas de armadura militar (no el conjunto entero), mochila y herramientas
ARM = []
for juego, p in [('defender', 5), ('attacker', 5), ('sniper', 3), ('scout', 4)]:
    for parte in ['helmet', 'chestplate', 'leggings', 'boots']:
        ARM.append(item('lrarmor:%s_%s' % (juego, parte), 1, None, p))
tabla('lanzamiento_equipo', [
    pool(ARM, rolls=2),
    pool([item('backpacked:backpack', 1, None, 6), {'type': 'minecraft:empty', 'weight': 4}]),  # 60 %
    pool([item('biohazardchanges:riot_shield', 1, None, 3), item('minecraft:shield', 1, None, 5), {'type': 'minecraft:empty', 'weight': 4}]),
    pool([item('minecraft:iron_pickaxe', 1, None, 4), item('minecraft:iron_axe', 1, None, 4), item('minecraft:diamond_pickaxe', 1, None, 1)]),
    pool([item('vehicle:wrench', 1, None, 3), item('vehicle:hammer', 1, None, 2), item('minecraft:spyglass', 1, None, 3),
          item('minecraft:compass', 1, None, 3), {'type': 'minecraft:empty', 'weight': 3}]),
    pool([item('minecraft:iron_ingot', (8, 16)), item('minecraft:gunpowder', (8, 16))], rolls=2),
    pool([item('minecraft:torch', (16, 32))]),
])

# ---- 3) CAJA MÉDICA Y COMIDA
tabla('lanzamiento_medico', [
    pool([item('minecraft:golden_apple', (2, 3))]),
    pool([item('cure:vaccine', (1, 2), None, 6), {'type': 'minecraft:empty', 'weight': 4}]),
    pool([item('radioactive:radaway_basic', (1, 2), None, 6), item('radioactive:radaway_advanced', 1, None, 2)]),
    pool([item('minecraft:potion', 1, '{Potion:"minecraft:strong_healing"}', 5), item('minecraft:potion', 1, '{Potion:"minecraft:regeneration"}', 4),
          item('minecraft:splash_potion', 1, '{Potion:"minecraft:healing"}', 4)], rolls=3),
    pool([item('canned_goods:canned_fish', (3, 5), None, 4), item('canned_goods:canned_baked_potato', (3, 5), None, 4),
          item('canned_goods:canned_apples', (3, 5), None, 4)], rolls=3),
    pool([item('minecraft:golden_carrot', (4, 8), None, 3), item('minecraft:bread', (6, 10), None, 3), item('minecraft:cooked_beef', (4, 8), None, 3)]),
    pool([item('minecraft:enchanted_golden_apple', 1, None, 1), {'type': 'minecraft:empty', 'weight': 9}]),   # 10 %: la joya médica
])

# ---- cajas pequeñas repartidas por la base (cuartel, comunicaciones, contenedores): poco, pero algo
tabla('caja', [
    pool([balas('9mm', (6, 16), ), balas('556x45', (6, 16)), balas('12g', (4, 10)), balas('762x39', (6, 16)),
          balas('45acp', (6, 16)), {'type': 'minecraft:empty', 'weight': 3}], rolls=2),
    pool([item('canned_goods:canned_fish', (1, 2), None, 3), item('canned_goods:canned_apples', (1, 2), None, 3),
          item('minecraft:bread', (1, 3), None, 4), item('minecraft:cooked_porkchop', (1, 2), None, 2), {'type': 'minecraft:empty', 'weight': 3}]),
    pool([item('minecraft:golden_apple', 1, None, 2), item('radioactive:radaway_basic', 1, None, 2), item('cure:vaccine', 1, None, 1),
          item('minecraft:paper', (1, 4), None, 4), item('minecraft:string', (2, 5), None, 4), item('minecraft:iron_nugget', (3, 9), None, 4),
          item('lrtactical:throwable', 1, '{ThrowableId:"lrtactical:m67"}', 1), {'type': 'minecraft:empty', 'weight': 6}]),
    pool([item('biohazardchanges:iron_helmet', 1, None, 2), item('biohazardchanges:iron_boots', 1, None, 2),
          item('lrarmor:scout_helmet', 1, None, 1), {'type': 'minecraft:empty', 'weight': 20}]),
])
print('Tablas del día 2 en', SAL)
for r, _, fs in os.walk(SAL):
    for f in fs:
        print('  ', os.path.relpath(os.path.join(r, f), SAL))
