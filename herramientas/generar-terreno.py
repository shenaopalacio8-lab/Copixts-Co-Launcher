#!/usr/bin/env python3
# Copixts Co. - genera el datapack "copixts-terreno": mundo de lomas suaves, algunas montañas, ríos y pocos lagos.
# Lo subterráneo (cuevas, minerales, mods) NO se toca: solo se cambia la altura del suelo y qué bioma va en cada sitio.
# Uso: python3 generar-terreno.py <carpeta con los .jar de mods> <carpeta de salida>
import json,os,sys,zipfile,shutil,glob
MODS,OUT=sys.argv[1],sys.argv[2]; shutil.rmtree(OUT,ignore_errors=True)
TER=zipfile.ZipFile(glob.glob(glob.escape(MODS)+'/Terralith_*.jar')[0]); ter=lambda p:json.loads(TER.read('data/'+p))
def w(p,o): p=os.path.join(OUT,'data',p+'.json'); os.makedirs(os.path.dirname(p),exist_ok=True); json.dump(o,open(p,'w'),separators=(',',':'))
os.makedirs(OUT,exist_ok=True); json.dump({"pack":{"pack_format":15,"description":"Copixts Co. - terreno del evento (lomas, pocas montañas, ríos)"}},open(OUT+'/pack.mcmeta','w'),ensure_ascii=False)
M='minecraft:'; DF='copixts/worldgen/density_function/'; MO='minecraft/worldgen/density_function/overworld/'
# ------------------------------- AJUSTES -------------------------------
BASE=69            # altura del suelo en las praderas
# relieve (ruido -1..1): (valor, bloques sobre BASE). Más de 0.40 = montañas
RELIEVE=[(-0.60,0),(-0.25,1),(-0.08,4),(0.10,10),(0.27,18),(0.40,29),(0.52,56),(0.70,86),(1.0,100)]
LOMAS=[(-0.60,2.2),(-0.10,3.0),(0.10,6.0),(0.30,9.0),(0.50,13.0)]   # ondulación pequeña según el relieve
RIO=[(0.0,-13.0),(0.007,-12.5),(0.014,-8)]        # |ruido| de río: cauce (respecto a BASE) hasta la orilla
RIO_BORDE,RIO_VALLE=0.017,0.13                  # orilla / hasta dónde baja el valle
LAGO_DESDE,LAGO_HASTA=0.64,0.76                 # lagos: cuanto más alto LAGO_DESDE, menos lagos
ESC_RELIEVE,ESC_RIO,ESC_LAGO,ESC_LOMA=0.62,0.50,0.95,1.0
# ------------------------------------------------------------------------
w('copixts/worldgen/noise/relieve',{"firstOctave":-9,"amplitudes":[1.0,0.55,0.22]})
w('copixts/worldgen/noise/lomas',{"firstOctave":-7,"amplitudes":[1.0,0.45]})
w('copixts/worldgen/noise/rios',{"firstOctave":-9,"amplitudes":[1.0,0.35,0.16]})
w('copixts/worldgen/noise/lagos',{"firstOctave":-8,"amplitudes":[1.0,0.3]})
w('copixts/worldgen/noise/clima',{"firstOctave":-10,"amplitudes":[1.0,0.7,0.3]})
w('copixts/worldgen/noise/verde',{"firstOctave":-9,"amplitudes":[1.0,0.7,0.35]})
def ruido(n,s): return {"type":M+"flat_cache","argument":{"type":M+"shifted_noise","noise":n,"shift_x":M+"shift_x","shift_y":0.0,"shift_z":M+"shift_z","xz_scale":s,"y_scale":0.0}}
def suma(*a):
    r=a[0]
    for b in a[1:]: r={"type":M+"add","argument1":r,"argument2":b}
    return r
def por(a,b): return {"type":M+"mul","argument1":a,"argument2":b}
def spl(c,p):
    q=[]
    for i,(x,y) in enumerate(p):
        d=0.0
        if 0<i<len(p)-1:                                   # pendiente monótona (sin rebotes)
            a=(y-p[i-1][1])/(x-p[i-1][0]); b=(p[i+1][1]-y)/(p[i+1][0]-x); d=0.0 if a*b<=0 else 2*a*b/(a+b)
        q.append({"location":x,"value":y,"derivative":d})
    return {"type":M+"spline","spline":{"coordinate":c,"points":q}}
C=lambda n:'copixts:'+n
w(DF+'relieve',ruido(C('relieve'),ESC_RELIEVE)); w(DF+'loma',ruido(C('lomas'),ESC_LOMA)); w(DF+'lago',ruido(C('lagos'),ESC_LAGO))
w(DF+'rio',{"type":M+"flat_cache","argument":{"type":M+"abs","argument":ruido(C('rios'),ESC_RIO)}})
w(DF+'clima',ruido(C('clima'),1.0)); w(DF+'verde',ruido(C('verde'),0.9))
# tierra = 0 en el agua, 1 lejos de ella
w(DF+'seco',{"type":M+"flat_cache","argument":{"type":M+"min","argument1":spl(C('rio'),[(RIO_BORDE,0.0),(RIO_VALLE,1.0)]),"argument2":spl(C('lago'),[(0.18,1.0),(LAGO_DESDE,0.0)])}})
suelo=por(C('seco'),suma(spl(C('relieve'),RELIEVE),por(C('loma'),spl(C('relieve'),LOMAS))))
agua={"type":M+"min","argument1":spl(C('rio'),RIO+[(RIO_BORDE+0.009,-2.6),(0.055,0.0)]),"argument2":spl(C('lago'),[(LAGO_DESDE-0.10,0.0),(LAGO_DESDE,-2.6),(LAGO_DESDE+0.05,-8.5),(LAGO_HASTA+0.1,-13.0)])}
w(DF+'altura',{"type":M+"flat_cache","argument":{"type":M+"cache_2d","argument":suma(suelo,agua)}})
w(MO+'offset',{"type":M+"flat_cache","argument":{"type":M+"cache_2d","argument":suma((BASE-128)/128.0,por(1/128.0,C('altura')))}})
# factor alto = suelo liso; más bajo en montaña = laderas algo irregulares
w(MO+'factor',{"type":M+"flat_cache","argument":{"type":M+"cache_2d","argument":spl(C('altura'),[(0,9.0),(12,7.5),(30,5.6),(60,4.6)])}})
w(MO+'jaggedness',{"type":M+"flat_cache","argument":{"type":M+"cache_2d","argument":spl(C('altura'),[(45,0.0),(85,0.10)])}})
# (constante disfrazada: con un número suelto Minecraft llena el registro de avisos en cada chunk)
siempre=lambda v,o:{"type":M+"range_choice","input":M+"y","min_inclusive":-100000.0,"max_exclusive":100000.0,"when_in_range":v,"when_out_of_range":o}
# sin arcos, dunas, púas ni cortes raros de Terralith en la superficie
w('terralith/worldgen/density_function/overworld/extra_terrain_sum',siempre(-64.0,64.0))
w('terralith/worldgen/density_function/overworld/subtract_terrain_sum',siempre(64.0,-64.0))
# ---- parámetros para repartir biomas ----
# continentalidad: -1 = agua; tierra = la de siempre pero sin mar (las cuevas especiales la usan)
enagua={"type":M+"min","argument1":spl(C('rio'),[(RIO_BORDE-0.004,-1.0),(RIO_BORDE-0.002,1.0)]),"argument2":spl(C('lago'),[(LAGO_DESDE+0.005,1.0),(LAGO_DESDE+0.012,-1.0)])}
w(DF+'enagua',{"type":M+"flat_cache","argument":enagua})
NR=MO+'noise_router/'
w(NR+'continents',{"type":M+"flat_cache","argument":{"type":M+"range_choice","input":C('enagua'),"min_inclusive":-2.0,"max_exclusive":0.0,"when_in_range":-1.0,"when_out_of_range":{"type":M+"clamp","input":suma(0.45,por(0.6,M+"overworld/continents")),"min":0.05,"max":1.0}}})
# erosión: 1 = llano, -1 = montaña (sale de la altura real, así el bosque va donde hay loma)
w(NR+'erosion',{"type":M+"flat_cache","argument":spl(suma(por(C('seco'),spl(C('relieve'),RELIEVE)),0.0) if 0 else C('alto'),[(0,0.9),(5,0.35),(14,0.0),(30,-0.42),(70,-1.0)])})
w(DF+'alto',{"type":M+"flat_cache","argument":por(C('seco'),spl(C('relieve'),RELIEVE))})
w(NR+'temperature',{"type":M+"add","argument1":0,"argument2":C('clima')}); w(NR+'vegetation',{"type":M+"add","argument1":0,"argument2":C('verde')})
# ---------------------------- BIOMAS ----------------------------
dim=ter('minecraft/dimension/overworld.json'); cuevas=[b for b in dim['generator']['biome_source']['biomes'] if (b['parameters']['depth'] if not isinstance(b['parameters']['depth'],list) else b['parameters']['depth'][0])>=0.1 and ('cave' in b['biome'] or b['biome'] in('minecraft:deep_dark',))]
L=[]
def B(b,T=(-1,1),H=(-1,1),E=(-1,1),W=(-1,1),C_=(0.0,1.2)):
    for d in(0.0,1.0): L.append({"biome":b,"parameters":{"temperature":list(T),"humidity":list(H),"continentalness":list(C_),"erosion":list(E),"weirdness":list(W),"depth":d,"offset":0.0}})
B(M+'river',C_=(-1.2,-0.4))
FR,DE=(-1,0.40),(0.40,1.2)            # clima normal / desierto
LL,LO,AL=(0.40,1.0),(-0.20,0.40),(-1.2,-0.20)   # llano, loma, alto
# LLANO: praderas; zonas muertas donde está seco; un poco de bosque claro donde está muy verde
B(M+'savanna',FR,(-1.2,-0.24),LL); B(M+'plains',FR,(-0.24,0.26),LL); B(M+'forest',FR,(0.26,1.2),LL)
# LOMAS: bosque (y pradera donde está seco)
B(M+'plains',FR,(-1.2,-0.26),LO); B(M+'forest',FR,(-0.26,0.16),LO); B(M+'birch_forest',FR,(0.16,0.36),LO,(-1.2,0)); B(M+'forest',FR,(0.16,0.36),LO,(0,1.2)); B(M+'dark_forest',FR,(0.36,1.2),LO)
# ALTO: bosque espeso y árboles gigantes
B(M+'old_growth_pine_taiga',FR,(-1.2,-0.15),AL); B(M+'old_growth_spruce_taiga',FR,(-0.15,0.2),AL); B(M+'old_growth_birch_forest',FR,(0.2,1.2),AL,(-1.2,0)); B(M+'old_growth_spruce_taiga',FR,(0.2,1.2),AL,(0,1.2))
# DESIERTO
B(M+'desert',DE,(-1.2,1.2),(-0.20,1.0)); B(M+'old_growth_pine_taiga',DE,(-1.2,1.2),AL)
dim['generator']['biome_source']['biomes']=L+cuevas; w('minecraft/dimension/overworld',dim)
# ---- árboles muertos ----
def arbol(tronco,placer): return {"type":M+"tree","config":{"trunk_provider":{"type":M+"simple_state_provider","state":{"Name":tronco,"Properties":{"axis":"y"}}},"trunk_placer":placer,"foliage_provider":{"type":M+"simple_state_provider","state":{"Name":M+"air"}},"foliage_placer":{"type":M+"blob_foliage_placer","radius":0,"offset":0,"height":0},"dirt_provider":{"type":M+"simple_state_provider","state":{"Name":M+"coarse_dirt"}},"minimum_size":{"type":M+"two_layers_feature_size","limit":1,"lower_size":0,"upper_size":1},"decorators":[],"ignore_vines":True,"force_dirt":False}}
T=lambda t,b,a=0,c=0:{"type":M+t,"base_height":b,"height_rand_a":a,"height_rand_b":c}
CF='copixts/worldgen/configured_feature/'; PF='copixts/worldgen/placed_feature/'
w(CF+'muerto_ramas',arbol(M+'spruce_log',T('fancy_trunk_placer',6,5,0))); w(CF+'muerto_oscuro',arbol(M+'dark_oak_log',T('fancy_trunk_placer',8,5,0))); w(CF+'muerto_horquilla',arbol(M+'oak_log',T('forking_trunk_placer',4,2,2))); w(CF+'muerto_tocon',arbol(M+'stripped_spruce_log',T('straight_trunk_placer',2,2,0)))
def colocado(f,filtros): return {"feature":f,"placement":filtros+[{"type":M+"in_square"},{"type":M+"surface_water_depth_filter","max_water_depth":0},{"type":M+"heightmap","heightmap":"OCEAN_FLOOR"},{"type":M+"block_predicate_filter","predicate":{"type":M+"would_survive","state":{"Name":M+"oak_sapling","Properties":{"stage":"0"}}}},{"type":M+"biome"}]}
sel=lambda *a:{"type":M+"random_selector","config":{"features":[{"chance":c,"feature":{"feature":f,"placement":[]}} for f,c in a[:-1]],"default":{"feature":a[-1],"placement":[]}}}
w(CF+'muertos',sel((C('muerto_oscuro'),0.22),(C('muerto_horquilla'),0.35),(C('muerto_tocon'),0.25),C('muerto_ramas')))
uno_de=lambda n:[{"type":M+"rarity_filter","chance":n}]; varios=lambda n:[{"type":M+"count","count":n}]
w(PF+'muertos_zona',colocado(C('muertos'),varios(1))); w(PF+'muertos_pradera',colocado(C('muertos'),uno_de(7))); w(PF+'muertos_desierto',colocado(C('muertos'),uno_de(16)))
w(PF+'arbol_suelto',colocado(M+'trees_plains',uno_de(9)))
def bioma(n,quita=(),pon=(),**k):
    j=ter(f'minecraft/worldgen/biome/{n}.json'); f=j['features']
    while len(f)<11: f.append([])
    f[9]=[x for x in f[9] if x not in quita]+list(pon); j.update(k); w('minecraft/worldgen/biome/'+n,j)
P=C
w(PF+'arbustos_secos',{"feature":M+'patch_dead_bush',"placement":[{"type":M+"count","count":2},{"type":M+"in_square"},{"type":M+"heightmap","heightmap":"WORLD_SURFACE_WG"},{"type":M+"biome"}]})
bioma('plains',(M+'trees_plains',),(P('arbol_suelto'),P('muertos_pradera')))
sv=ter('minecraft/worldgen/biome/savanna.json'); ef=dict(sv['effects']); ef.update({"grass_color":0x9A9150,"foliage_color":0x8A7B45,"fog_color":0xB9B49E,"sky_color":0x93A0A6})
bioma('savanna',(M+'trees_savanna',M+'patch_tall_grass'),(P('arbustos_secos'),P('muertos_zona')),effects=ef,temperature=0.9,has_precipitation=True,downfall=0.3)
bioma('desert',(),(P('muertos_desierto'),))
# ---- aparición: pradera llana cerca del centro ----
ns=ter('minecraft/worldgen/noise_settings/overworld.json'); ns['spawn_target']=[{"temperature":[-1.0,0.3],"humidity":[-0.18,0.2],"continentalness":[0.05,1.0],"erosion":[0.6,1.0],"weirdness":[-1.0,1.0],"depth":0.0,"offset":0.0}]; w('minecraft/worldgen/noise_settings/overworld',ns)
# ---- ciudades grandes (Lost Cities): sitios llanos elegidos para la semilla 2027 ----
LC=zipfile.ZipFile(glob.glob(glob.escape(MODS)+'/lostcities-*.jar')[0])
CIUDADES=[('metropolis',1280,832,235),('norte',-1088,-1632,195),('noreste',2016,-1536,160),('sur',-384,928,170),('pueblo_sur',384,2048,125)]
for n,x,z,r in CIUDADES: w('copixts/lostcities/predefinedcities/'+n,{"dimension":M+"overworld","chunkx":x>>4,"chunkz":z>>4,"radius":r,"citystyle":"citystyle_standard"})
KD=zipfile.ZipFile(glob.glob(glob.escape(MODS)+'/Keerdm*.jar')[0]); KZ='keerdm_zombie_essentials:'
no={"excluding":["#minecraft:is_ocean","#minecraft:is_river","#minecraft:is_beach"]}
ws=json.loads(KD.read('data/keerdm_zombie_essentials/lostcities/worldstyles/testworld.json')); ws['citystyles']=[{"factor":1.0,"citystyle":"citystyle_standard"}]; ws['settings']={"railwayavoidance":"ignore","railpartheight6":1}
ws['multisettings']={"areasize":10,"minimum":1,"maximum":4,"correctstylefactor":0.8,"attempts":50}
# edificios sueltos en medio del campo (gasolineras, restaurante, cabañas, torres eléctricas, molinos, búnker)
ws['scattered']={"areasize":10,"chance":0.5,"weightnone":10,"list":[{"name":n,"weight":p,"maxheightdiff":d,"biomes":no} for n,p,d in [('highway_gas_station',14,3),('highway_restaurant',8,3),(KZ+'zombie_cabin',12,4),('cabin',6,2),(KZ+'powerline_north',7,6),(KZ+'powerline_west',7,6),(KZ+'wind_turbine',3,8),(KZ+'bunker',4,3),('radiotower',3,3)]]}
# Keerdm trae una lista de materiales más vieja que Lost Cities: le faltan 2 (telarañas y cadenas) y cada edificio daba error
pal=json.loads(KD.read('data/lostcities/lostcities/palettes/common.json')); tiene={x['char'] for x in pal['palette']}
pal['palette']+=[x for x in json.loads(LC.read('data/lostcities/lostcities/palettes/common.json'))['palette'] if x['char'] not in tiene]; w('lostcities/lostcities/palettes/common',pal)
w('copixts/lostcities/worldstyles/evento',ws)
# ---- pueblos abandonados más grandes y frecuentes; más gasolineras y moteles ----
AU=zipfile.ZipFile(glob.glob(glob.escape(MODS)+'/abandoned_urban-*.jar')[0]); au=lambda p:json.loads(AU.read('data/abandoned_urban/worldgen/'+p+'.json'))
c=au('structure/city'); c.update(max_distance_from_center=112,size=7); w('abandoned_urban/worldgen/structure/city',c)
for n,(sp,se) in {'city':(62,40),'gas_station':(40,26),'motel':(56,36)}.items(): k=au('structure_set/'+n); k['placement'].update(spacing=sp,separation=se); w('abandoned_urban/worldgen/structure_set/'+n,k)
# ---- botín y zombis de las ciudades (28/12/2026). Tablas: kubejs/data/copixts/loot_tables/ciudad (generar-botin-ciudades.py) ----
B='copixts:ciudad/'
w('lostcities/lostcities/conditions/chestloot',{"values":[{"factor":f,"value":B+t} for t,f in (('casa',54),('comida',15),('municion',14),('armas',7),('medico',10))]})
for Z,pre in ((KD,'data/keerdm_zombie_essentials/lostcities/parts/'),(KD,'data/lostcities/lostcities/parts/')):    # cabañas: sus barriles salían vacíos
    for n in Z.namelist():
        if n.startswith(pre) and ('zombie_cabin' in n or n.endswith('/cabin.json')):
            j=json.loads(Z.read(n)); q=j['palette']; q=q if isinstance(q,list) else q['palette']
            for x in q:
                if 'barrel' in str(x.get('block')): x['loot']='chestloot'
            w(n[5:-5],j)
# edificios de Abandoned Urban: cada cofre o barril lleva botín del evento (muchos venían vacíos o con libros) y sus jaulas, zombis
import nbtlib,io,gzip
S=nbtlib.String
COFRE={'military':['armas','municion'],'bigrig':['municion','taller'],'bus':['casa'],'gas_station_loot':['taller','comida','municion'],'gas_station':['taller'],'motel':['casa','casa','medico'],'ff_restaurant':['comida'],'fire_tower':['armas','medico','municion'],'observatory':['medico','casa'],'train':['municion','armas'],'plane_crash':['casa','medico']}
BARRIL={'military':['municion','medico'],'bigrig':['taller','casa'],'ff_restaurant':['comida','comida','casa'],'gas_station_loot':['comida','taller'],'gas_station':['comida'],'observatory':['casa','municion','medico'],'train':['casa','municion','comida'],'plane_crash':['casa','comida','medico']}
JAULA={'minecraft:skeleton':'spore:inf_human','minecraft:stray':'spore:inf_human','minecraft:cave_spider':'minecraft:zombie','minecraft:vindicator':'minecraft:zombie_villager','minecraft:witch':'spore:inf_villager'}
tot={}
for n in AU.namelist():
    if not n.endswith('.nbt'): continue
    f=nbtlib.File.parse(io.BytesIO(gzip.decompress(AU.read(n)))); k=n.split('/')[-1][:-4]; c1=c2=0; cambia=False
    for b in f['blocks']:
        q=str(f['palette'][int(b['state'])]['Name'])
        if q in('minecraft:chest','minecraft:trapped_chest','minecraft:barrel'):
            l=(BARRIL if q.endswith('barrel') else COFRE).get(k,['casa','comida','casa','municion','casa','medico','casa','comida','municion','casa','comida','casa','medico','armas'])
            i_=c1 if q.endswith('barrel') else c2; t=l[i_%len(l)]
            if q.endswith('barrel'): c1+=1
            else: c2+=1
            d=b.get('nbt') or nbtlib.Compound(); d.pop('Items',None); d.pop('LootTableSeed',None); d['id']=S(q); d['LootTable']=S(B+t); b['nbt']=d; cambia=True; tot[t]=tot.get(t,0)+1
        elif q=='minecraft:spawner' and 'nbt' in b and 'SpawnData' in b['nbt']:
            e=b['nbt']['SpawnData']['entity']; e['id']=S(JAULA.get(str(e['id']),str(e['id']))); b['nbt'].pop('SpawnPotentials',None); cambia=True
    if cambia:
        o=io.BytesIO(); f.write(o); r=os.path.join(OUT,n); os.makedirs(os.path.dirname(r),exist_ok=True); open(r,'wb').write(gzip.compress(o.getvalue(),mtime=0))
print('contenedores de Abandoned Urban con botín:',tot)
json.dump([c for c in CIUDADES],open(OUT+'/ciudades.json','w'))
# marca para que los scripts sepan que este mundo lleva el terreno del evento (copixts_vehiculos.js)
w('copixts/predicates/terreno_evento',{"condition":"minecraft:random_chance","chance":1.0})
print('biomas de superficie',len(L)//2,'entradas de cuevas',len(cuevas))
