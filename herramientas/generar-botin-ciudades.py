# Tablas de botín de las ciudades -> servidor-minecraft/kubejs/data/copixts/loot_tables/ciudad/*.json   (28/12/2026)
import json,os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../servidor-minecraft/kubejs/data/copixts/loot_tables/ciudad'); os.makedirs(OUT,exist_ok=True)
def n(a,b=None): return a if b is None else {"type":"minecraft:uniform","min":a,"max":b}
def it(name,w,a=None,b=None,nbt=None):
    f=[]
    # OJO: primero el NBT y después la cantidad. Sin AmmoId, la munición de TACZ no se apila y la cantidad se queda en 1
    if nbt: f.append({"function":"minecraft:set_nbt","tag":nbt})
    if a is not None: f.append({"function":"minecraft:set_count","count":n(a,b)})
    e={"type":"minecraft:item","name":name,"weight":w}
    if f: e["functions"]=f
    return e
def tb(name,w=1): return {"type":"minecraft:loot_table","name":name,"weight":w}
def nada(w): return {"type":"minecraft:empty","weight":w}
def pool(rolls,*e): return {"rolls":rolls,"entries":list(e)}
def w(name,*pools): json.dump({"type":"minecraft:chest","pools":list(pools)},open(f'{OUT}/{name}.json','w'),indent=1)
C='copixts:ciudad/'; A='biohazard_airdrops:ammo_types/tacz/'
am=lambda t,w,a,b: it('tacz:ammo',w,a,b,'{AmmoId:"tacz:%s"}'%t)
# ---- piezas ----
w('pieza_arma',pool(1,tb(A+'9mm',30),tb(A+'45acp',20),tb(A+'12g',18),tb(A+'556x45',9),tb(A+'762x39',9),tb(A+'50ae',4),tb(A+'357mag',4),tb(A+'308',3),tb(A+'58x42',3)))   # arma con su munición
w('pieza_municion',pool(1,am('9mm',20,14,30),am('45acp',14,12,24),am('12g',14,6,14),am('556x45',11,12,28),am('762x39',11,12,28),am('58x42',5,12,24),am('308',4,6,14),am('50ae',4,8,14),am('357mag',4,8,14)))
w('pieza_comida',pool(1,*[it('canned_goods:'+x,p,1,m) for x,p,m in (('canned_food',10,3),('canned_fish',8,3),('canned_beef',6,2),('canned_chicken',8,3),('canned_apples',8,3),('canned_bread',8,3),('canned_baked_potato',8,3),('canned_carrots',5,2),('canned_mushrooms',5,2),('canned_cookies',5,2),('soda',5,2),('reef_cola',4,2))],
  it('minecraft:bread',8,2,5),it('minecraft:cooked_beef',5,1,4),it('minecraft:apple',6,1,4),it('farmersdelight:hamburger',3,1,2),it('farmersdelight:chicken_sandwich',3,1,2),it('minecraft:golden_carrot',3,1,3)))
w('pieza_medicina',pool(1,it('cure:vaccine',8),it('cure:syringe',5,1,2),it('radioactive:radaway_basic',7,1,2),it('radioactive:radaway_advanced',2),it('minecraft:potion',8,nbt='{Potion:"minecraft:healing"}'),it('minecraft:potion',6,nbt='{Potion:"minecraft:regeneration"}'),it('minecraft:splash_potion',4,nbt='{Potion:"minecraft:healing"}'),it('minecraft:golden_apple',6)))
w('pieza_cosas',pool(1,it('minecraft:iron_ingot',12,1,5),it('minecraft:copper_ingot',8,2,6),it('minecraft:gunpowder',10,2,6),it('minecraft:coal',8,2,6),it('minecraft:torch',10,4,12),it('minecraft:string',6,1,4),it('minecraft:leather',5,1,4),it('minecraft:redstone',4,2,6),it('minecraft:gold_ingot',4,1,3),
  it('minecraft:paper',4,1,5),it('minecraft:diamond',1),it('minecraft:flint_and_steel',3),it('minecraft:compass',2),it('minecraft:water_bucket',2),it('backpacked:backpack',2),
  it('marbledsarsenal:crowbar',4),it('marbledsarsenal:baseball_bat',4),it('marbledsarsenal:pipe_wrench',3),it('marbledsarsenal:fire_axe',2),it('marbledsarsenal:machete',2),it('minecraft:iron_pickaxe',4)))
w('pieza_equipo',pool(1,it('marbledsarsenal:black_plate_carrier_t1',6),it('marbledsarsenal:olive_plate_carrier_t1',6),it('marbledsarsenal:black_plate_carrier_t2',2),it('marbledsarsenal:combat_helmet',6),it('marbledsarsenal:olive_combat_helmet',5),it('marbledsarsenal:cm6m_gas_mask',4),
  it('biohazardchanges:rusted_helmet',5),it('biohazardchanges:rusted_chestplate',5),it('biohazardchanges:rusted_leggings',5),it('biohazardchanges:rusted_boots',5),it('biohazardchanges:riot_shield',2),it('lrtactical:throwable',5,1,2,'{ThrowableId:"lrtactical:m67"}')))
# ---- cofres ----
w('casa',pool(n(2,3),tb(C+'pieza_comida')),pool(1,tb(C+'pieza_municion',55),nada(45)),pool(1,tb(C+'pieza_arma',9),nada(91)),pool(1,tb(C+'pieza_medicina',18),nada(82)),pool(n(1,2),tb(C+'pieza_cosas')),pool(1,tb(C+'pieza_equipo',7),nada(93)))
w('comida',pool(n(4,6),tb(C+'pieza_comida')),pool(1,tb(C+'pieza_municion',25),nada(75)))
w('municion',pool(n(3,5),tb(C+'pieza_municion')),pool(1,tb(C+'pieza_arma',12),nada(88)),pool(1,it('minecraft:gunpowder',1,3,8)))
w('armas',pool(1,tb(C+'pieza_arma')),pool(n(1,3),tb(C+'pieza_municion')),pool(1,tb(C+'pieza_equipo',40),nada(60)))
w('medico',pool(n(2,3),tb(C+'pieza_medicina')),pool(1,tb(C+'pieza_comida')),pool(1,tb(C+'pieza_municion',25),nada(75)))
# gasolineras: con esto se arreglan los vehículos a los que les falta el motor
w('taller',pool(1,it('vehicle:iron_small_engine',22),it('vehicle:iron_large_engine',14),it('vehicle:iron_electric_engine',14),nada(50)),pool(n(1,2),it('vehicle:standard_wheel',5,1,4),it('vehicle:wrench',4),it('vehicle:hammer',3),it('vehicle:spray_can',3),it('vehicle:jerry_can',3),it('vehicle:panel',5,1,3)),pool(n(1,2),tb(C+'pieza_comida')),pool(1,tb(C+'pieza_municion',40),nada(60)),pool(1,tb(C+'pieza_arma',10),nada(90)))
print(sorted(os.listdir(OUT)))
