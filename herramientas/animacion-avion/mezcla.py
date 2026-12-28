from audio import *
import pickle,random,sys
sys.argv=['x']; D=pickle.load(open('deco.pkl','rb'))[0]; import guion1 as G,guion2
DUR=[(n,G.TO[n](D)['dur']) for n in G.ORD]; DUR=[(n,int(round(d*30))/30) for n,d in DUR]; T0={}; t=0
for n,d in DUR: T0[n]=t; t+=d
TOT=t; json.dump(dict(t0=T0,tot=TOT,dur=dict(DUR)),open('tiempos.json','w')); s=lambda n,x=0.:T0[n]+x
P=Pista(TOT); r=random.Random(5); AV='e:1-36929-A'; JET='e:5-235956-A'
Z=['mob_zombie_say1','mob_zombie_say2','mob_zombie_say3','mob_zombie_villager_say1','mob_husk_idle1','mob_husk_idle2','c:speech/zombie/speech_zombie_groan','c:speech/zombie/speech_zombie_groan_1','c:speech/zombie/speech_zombie_groan_2','c:speech/zombie/speech_zombie_groan_4']
Z=[z for z in Z if z.startswith('c:') or z in MC]
def zo(t,g=.6,pan=None,v=None,n=None,rev=.25): P.pon(n or r.choice(Z),t,g,v or r.uniform(.72,.95),r.uniform(-.6,.6) if pan is None else pan,rev=rev,bus='voz')
def grito(t,g=.6,f=None,pan=None,v=None,hi=None,rev=.3): P.pon((f if isinstance(f,str) else r.choice(['c:speech/ferals/female_scream_1','c:speech/ferals/female_scream_2'] if f else ['c:speech/ferals/male_scream_1','c:speech/ferals/male_scream_2'])),t,g,v or r.uniform(.92,1.1),r.uniform(-.7,.7) if pan is None else pan,hi=hi,rev=rev,bus='voz')
def dolor(t,f=0,g=.5,pan=0.,v=None): P.pon('c:deal_damage/hurt_%s/hurt_%s_%d'%('f' if f else 'm','f' if f else 'm',r.randint(1,5 if f else 4)),t,g,v or r.uniform(.92,1.08),pan,rev=.2,bus='voz')
def pasos(t0,t1,ritmo,g=.3,pan=0.,pan1=None,k='cloth',v=1.):
    t=t0; i=0
    while t<t1: q=(t-t0)/(t1-t0); P.pon('step_%s%d'%(k,r.randint(1,4 if k=='cloth' else 3)) if 'step_%s1'%k in MC and k!='sand' else 'step_sand1',t,g*r.uniform(.75,1.1),v*r.uniform(.9,1.08),pan+(0 if pan1 is None else (pan1-pan)*q),rev=.08); t+=ritmo*r.uniform(.92,1.08)
def carne(t,g=.5): P.pon('c:melee_hit_flesh/default/unarmed_hit_flesh_%d'%r.randint(1,5),t,g,r.uniform(.85,1.1),r.uniform(-.2,.2),rev=.12)
def ropa(t,g=.25): P.pon('step_cloth%d'%r.randint(1,4),t,g,r.uniform(1.1,1.5),r.uniform(-.3,.3))
def metal(t,g=.5,v=1.,pan=0.): P.pon('c:smash_fail/metal/smash_fail_metal_%d'%r.randint(1,4),t,g,v*r.uniform(.9,1.1),pan,rev=.3)
# ---- camas: avión por fuera / por dentro ----
P.cama(JET,0,s('s03')+.25,1.0,.8,40,5200,fi=1.6,fo=.35,env=[(0,.35),(s('s02'),.75),(s('s02',2.5),1.15),(s('s03'),.9)]); P.cama(AV,0,s('s03')+.2,.8,.62,30,900,fi=2.); P.cama('e:3-117504-A',0,s('s03'),.35,1.,200,5000,fi=2.,fo=.3)
cab0,cab1=s('s03'),s('s29'); P.cama(AV,cab0-.1,cab1,.55,.7,35,380,fi=.3,fo=.1); P.cama('e:3-117504-B',cab0,cab1,.20,.9,250,2600,fi=.5,fo=.1)
# s03: aviso del capitán (voz real por los parlantes, sin entenderse) y ronquidos
P.pon('note_pling',s('s03',.5),.32,.84,rev=.5); P.pon('note_pling',s('s03',.95),.32,.67,rev=.5)
for i,(q,n) in enumerate(((1.7,'c:speech/ferals/male_mumbling_1'),(2.45,'c:speech/ferals/male_mumbling_2'),(3.5,'c:speech/ferals/old_man_hesitant_ranbling'),(4.8,'c:speech/ferals/male_mumbling_2'),(5.6,'c:speech/ferals/male_mumbling_1'))): P.pon(n,s('s03',q),.34,.92,lo=480,hi=2900,rev=.45,bus='voz')
P.pon('e:4-184235-A',s('s03',1.0),.10,1.,-.5,dur=4.6,fi=.4,fo=.4); P.pon('e:3-151557-A',s('s03',3.2),.10,1.,.6,fi=.2,fo=.3); pasos(s('s03',.4),s('s03',6.2),.62,.12,.1)
P.pon('e:1-20545-A',s('s04',0),.34,1.,-.35,dur=3.9,fi=.1,fo=.2); P.pon('e:3-112557-A',s('s04',1.36),.22,1.,.1,dur=1.,fo=.3); ropa(s('s04',1.4),.35); ropa(s('s04',2.),.2)
for i in range(17): P.pon('c:smash_fail/plastic/smash_fail_plastic_1',s('s05',.1+i*.2+r.uniform(-.05,.05)),.10,1.9*r.uniform(.9,1.2),r.uniform(-.2,.3))
P.pon('c:speech/ferals/male_heavy_breathing_1',s('s05',2.3),.18,1.25,.2,dur=.6); ropa(s('s05',1.2)); ropa(s('s05',2.3))
P.pon('item_book_open_flip1',s('s06',1.25),.5,1.,-.1); P.pon('item_book_open_flip2',s('s06',2.1),.42,1.05,-.1); P.pon('e:3-142604-A',s('s06',.3),.10,1.,.7,dur=1.2,fo=.2)
P.cama('e:5-179496-A',s('s07'),s('s08'),.28,1.,150,3000,fi=.4,fo=.4); P.pon('e:3-108160-A',s('s07',.5),.18,1.,.2,dur=2.6,fi=.3,fo=.4)
P.pon('e:1-33658-A',s('s08',1.15),.30,1.05,-.25,dur=2.2,fo=.4); P.pon('e:1-30043-A',s('s08',1.35),.18,1.,.25,dur=2.1,fi=.05,fo=.4); ropa(s('s08',2.15),.4)
# s09 levantarse
P.pon('e:5-233260-A',s('s09',.9),.30,.9,0,dur=1.5,fi=.2,fo=.4); P.pon('e:3-118194-A',s('s09',2.9),.22,.8,.1,dur=1.5,fi=.05,fo=.3); [ropa(s('s09',q),.4) for q in(.9,1.35,2.4,3.2,3.7,4.1)]; pasos(s('s09',4.4),s('s09',6.9),.46,.30,.1,-.2); P.pon('e:4-197454-A',s('s09',4.2),.10,1.,.6,dur=2.6,fo=.4)
pasos(s('s10',.1),s('s10',4.6),.40,.36); [ropa(s('s10',q),.3) for q in(1.,2.45)]; P.pon('c:humming/electric',s('s10',2.65),.22,.8,0,rev=.2); P.pon('c:humming/electric',s('s10',3.4),.2,.7,0,rev=.2); P.pon('ambient_cave_cave13',s('s10',1.5),.30,.8,fi=1.,rev=.3)
pasos(s('s11',.1),s('s11',1.7),.42,.36,-.2,.1)
for q in(2.42,2.75,3.08): P.pon('c:smash_fail/door_wood/door_smash_fail_%d'%r.randint(1,4),s('s11',q),.55,1.25,.1,rev=.3)
P.pon('mob_husk_idle1' if 'mob_husk_idle1' in MC else Z[0],s('s11',3.9),.26,.62,.2,hi=700,rev=.4,bus='voz'); P.pon('c:humming/electric',s('s11',3.5),.2,.8,rev=.2)
P.pon('block_iron_door_open1',s('s12',.72),.5,.85,.1,rev=.3); P.pon('e:4-107120-A',s('s12',1.55),.42,.72,.15,dur=2.0,fi=.15,fo=.3,rev=.3); zo(s('s12',1.75),.5,.15,.6,'c:speech/zombie/speech_zombie_groan_1'); zo(s('s12',2.75),.6,.15,.66,'mob_zombie_say2'); P.cama('latido',s('s11',3.2),s('s13',.2),.55,1.,None,900,fi=1.4,fo=.1); P.pon('ambient_cave_cave18',s('s12',0),.35,.7,rev=.3); P.pon('c:speech/ferals/male_scared_heavy_breathing_1',s('s12',2.3),.42,1.,-.1,bus='voz'); P.pon('c:speech/ferals/male_scared_heavy_breathing_2',s('s12',3.0),.45,1.05,-.1,bus='voz')
# s13-s14 ataque
zo(s('s13',.02),1.,.1,.95,'mob_zombie_villager_say1' if 'mob_zombie_villager_say1' in MC else Z[0]); grito(s('s13',.28),.75,'c:speech/ferals/male_scream_1',-.1,1.06); P.pon('damage_hit2',s('s13',.56),.6,.8); P.pon('c:smash_success/hit_vehicle/hit_vehicle1',s('s13',1.05),.6,.8,rev=.3); metal(s('s13',1.06),.5,.7)
P.cama('mob_warden_heartbeat_2',s('s13',1.),s('s17',5.2),.40,1.5,None,300,fi=.5,fo=.8)
for i,q in enumerate(np.arange(.05,3.4,.36)): (zo(s('s14',q),.55,.15) if i%2==0 else dolor(s('s14',q),0,.42,-.15)); ropa(s('s14',q+.1),.45)
for q in(.9,1.9,2.8): P.pon('random_anvil_land' if False else 'damage_hit1',s('s14',q),.4,.9); metal(s('s14',q+.05),.32,.8)
for q in np.arange(.1,3.3,.27): P.pon('step_wood%d'%r.randint(1,3),s('s14',q),.2,r.uniform(.8,1.1),r.uniform(-.2,.2))
P.pon('c:deal_damage/hurt_m/hurt_m_2',s('s14',3.38),.55,.95,-.1,bus='voz'); carne(s('s14',3.5),.8); P.pon('damage_hit3',s('s14',3.52),.6,.85); metal(s('s14',3.88),.55,.7,.2); pasos(s('s14',4.1),s('s14',5.3),.2,.4,0.,-.2); P.pon('c:speech/ferals/male_scared_heavy_breathing_1',s('s14',4.3),.5,1.1,bus='voz'); zo(s('s14',4.7),.9,.1,.9); P.pon('damage_fallbig',s('s14',5.95),.8,.85,rev=.2); dolor(s('s14',6.),0,.55)
# s15 cabina de pilotos
P.pon('c:smash_fail/plastic/smash_fail_plastic_2',s('s15',1.0),.35,1.6); P.pon('c:smash_fail/plastic/smash_fail_plastic_2',s('s15',1.4),.35,1.7); P.pon('e:5-243036-A',s('s15',1.45),.42,1.,.35,dur=1.1,fo=.2); P.cama('c:humming/electric',s('s15'),s('s16'),.07,.6,None,2000,fi=.1,fo=.1)
P.pon('damage_fallbig',s('s15',3.18),.5,.6,hi=420,rev=.3); P.pon('c:smash_success/hit_vehicle/hit_vehicle3',s('s15',3.2),.35,.6,hi=500,rev=.3); grito(s('s15',3.9),.35,'c:speech/ferals/male_scream_2',0,.95,520); P.pon('c:speech/ferals/old_man_hesitant_ranbling',s('s15',4.05),.22,1.,-.3,bus='voz')
P.pon('damage_fallbig',s('s16',.5),.5,.65,hi=600,rev=.3); grito(s('s16',1.75),.5,'c:speech/ferals/male_scream_1',.2,.95,900); ropa(s('s16',2.4),.4); P.pon('c:humming/electric',s('s16',1.75),.2,.8); P.pon('c:speech/ferals/male_scared_heavy_breathing_2',s('s16',2.8),.35,.95,-.1,bus='voz'); P.pon('c:speech/ferals/female_anguish_heavy_breathing_1',s('s16',2.5),.3,1.,.2,bus='voz')
for i,q in enumerate(np.arange(.05,3.2,.4)): (zo(s('s17',q),.6,-.1) if i%2 else dolor(s('s17',q),0,.45,.15)); ropa(s('s17',q+.15),.5); P.pon('step_wood%d'%r.randint(1,3),s('s17',q+.2),.35,.9)
P.pon('c:melee_hit_flesh/big_cutting/big_cutting_flesh_1',s('s17',3.42),.95,.85,rev=.2); grito(s('s17',3.5),1.,'c:speech/ferals/male_scream_2',.05,1.02); [ (carne(s('s17',q),.55),P.pon('c:melee_hit_flesh/big_cutting/big_cutting_flesh_2',s('s17',q+.05),.4,r.uniform(.8,1.1))) for q in(3.8,4.15,4.45,4.8)]; zo(s('s17',4.),.7,0.,.8); P.pon('c:speech/ferals/male_heavy_breathing_1',s('s17',4.9),.35,.75,bus='voz',fo=.4)
# s18 transformación
P.pon('mob_zombie_infect',s('s18',1.6),.75,.62,rev=.5); P.pon('ambient_cave_cave7',s('s18',.1),.4,.7,rev=.3); [P.pon('c:smash_fail/wood_furn/smash_fail_wood_%d'%r.randint(1,4),s('s18',q),.30,2.0*r.uniform(.8,1.1),rev=.2) for q in(1.1,1.75,2.3,2.95,4.05,4.3)]; pasos(s('s18',.3),s('s18',4.4),.62,.4,.2,.6,'cloth',.75); zo(s('s18',2.55),.65,0.,.55,'c:speech/zombie/speech_zombie_groan_2'); zo(s('s18',3.6),1.,0.,.7,'mob_zombie_say3'); zo(s('s18',4.9),.9,0.,.6,'mob_zombie_villager_say1' if 'mob_zombie_villager_say1' in MC else None)
# s19 azafata
pasos(s('s19',.05),s('s19',1.5),.42,.34,.5,.1); zo(s('s19',.7),.35,-.3,.6); P.pon('c:speech/ferals/female_mad_whisper_2',s('s19',1.45),.30,.95,.2,bus='voz'); zo(s('s19',2.05),.95,-.2,.85); grito(s('s19',2.3),.95,1,.1,1.); P.pon('damage_hit3',s('s19',2.9),.5); carne(s('s19',3.2),.6); P.pon('damage_fallbig',s('s19',3.65),.6,.9)
# s20 dormido
P.pon('e:4-191297-A',s('s20',0),.36,1.,-.1,dur=1.95,fi=.05,fo=.05); pasos(s('s20',.1),s('s20',1.2),.55,.35,.4,.1,'cloth',.8); zo(s('s20',.8),.5,.3,.6); P.pon('c:melee_hit_flesh/big_cutting/big_cutting_flesh_2',s('s20',2.),.9,.85,rev=.2); grito(s('s20',2.12),.95,0,-.1,.94); [carne(s('s20',q),.5) for q in(2.4,2.8,3.3,3.8)]; grito(s('s20',2.75),.6,'c:speech/ferals/male_scream_1',-.5,1.15); zo(s('s20',3.3),.7,.1); ropa(s('s20',3.05),.5)
grito(s('s21',.85),1.,'c:speech/ferals/female_scream_2',0,1.06); grito(s('s21',1.6),.6,'c:speech/ferals/male_scream_2',.4,1.12); P.pon('block_iron_door_close2',s('s21',1.9),.25,.7)
# alarma desde s21 hasta la caída
def alarma(a,b,g,hi=None):
    t=a
    while t<b: P.pon('c:environment/ambient/alarm',t,g,.86,dur=1.0,fo=.1,hi=hi,rev=.15); t+=1.62
alarma(s('s21',1.9),s('s26'),.17,3200); alarma(s('s26',2.05),s('s29'),.24); alarma(s('s30'),s('s31'),.17,3000)
P.cama('mob_warden_heartbeat_2',s('s22'),s('s29'),.34,1.7,None,320,fi=.5,fo=.2)
# s22 estampida
for q in(.1,.5,.95,1.5,2.1,2.7,3.4,4.2,5.1,5.9): grito(s('s22',q),r.uniform(.45,.75),r.random()<.55)
for q in np.arange(0,6.9,.42): zo(s('s22',q+r.uniform(0,.2)),r.uniform(.35,.65))
for k in range(7): pasos(s('s22',k*.32),s('s22',4.2+k*.32),.21,.30,r.uniform(-.5,.5),r.uniform(.2,.8))
P.pon('damage_fallbig',s('s22',2.35),.8,.9); dolor(s('s22',2.4),0,.7); [dolor(s('s22',q),0,.6,.2) for q in(3.4,4.3,5.0)]; grito(s('s22',5.4),.8,'c:speech/ferals/male_scream_1',.2,1.); [carne(s('s22',q),.5) for q in(4.6,5.2,5.8,6.3)]; [metal(s('s22',q),.3,.8) for q in(1.3,3.0,4.9)]
P.pon('ambient_cave_cave18',s('s22'),.4,.6)
# s23 tú peleas
zo(s('s23',.3),.8,-.5,.9); pasos(s('s23',.1),s('s23',1.25),.2,.4,-.6,-.1); P.pon('c:speech/ferals/male_heavy_breathing_1',s('s23',.2),.35,1.1,.3,dur=.8,bus='voz'); dolor(s('s23',1.12),0,.6,.2); P.pon('c:smash_success/plastic/smash_success_plastic_1',s('s23',1.32),.9,.7,rev=.2); P.pon('damage_hit3',s('s23',1.32),.9,.75); P.pon('mob_zombie_hurt1',s('s23',1.38),.8,.85,-.1,bus='voz'); metal(s('s23',1.95),.6,.7,-.2); P.pon('damage_fallbig',s('s23',2.05),.6,.8); zo(s('s23',2.4),.9,-.3); P.pon('damage_hit2',s('s23',2.85),.6)
for i,q in enumerate(np.arange(2.95,4.5,.34)): (dolor(s('s23',q),0,.5,.2) if i%2 else zo(s('s23',q),.65,-.2)); ropa(s('s23',q),.5)
carne(s('s23',4.62),.9); P.pon('damage_hit1',s('s23',4.63),.8,.8); P.pon('mob_zombie_hurt2',s('s23',4.7),.7,.85,-.2,bus='voz'); P.pon('damage_fallbig',s('s23',5.5),.55,.8,-.3); pasos(s('s23',5.35),s('s23',6.6),.2,.45,.2,.8); grito(s('s23',4.95),.5,1,.4)
for q in np.arange(0,4.1,.36): zo(s('s24',q),r.uniform(.35,.7),None,r.uniform(.6,.85))
[grito(s('s24',q),.4,r.random()<.5,None,None,1500) for q in(.4,1.6,2.9)]; [carne(s('s24',q),.4) for q in(.7,1.3,2.1,3.)]
# s25 corre hacia la cabina
pasos(s('s25',.05),s('s25',2.0),.2,.55,0,0,'cloth',.85); pasos(s('s25',2.9),s('s25',4.8),.17,.65,0,0,'cloth',.85); metal(s('s25',1.4),.6,.8,.3); P.pon('damage_fallsmall' if 'damage_fallsmall' in MC else 'damage_fallbig',s('s25',2.2),.7,.9); zo(s('s25',.2),.8,0.,.9); zo(s('s25',1.45),.7,0.,.8); zo(s('s25',2.6),.9,0.,.75); zo(s('s25',3.5),.9,0.,.95); zo(s('s25',4.2),1.,0.,1.0)
# s26-28 puerta
for i,q in enumerate((.45,1.05,1.6,2.05,2.5,2.9,3.3)): P.pon('mob_zombie_metal%d'%(i%3+1),s('s26',q),.65+.06*i,.8-.02*i,rev=.35); P.pon('c:smash_success/hit_vehicle/hit_vehicle%d'%(i%4+1),s('s26',q),.35+.05*i,.75,rev=.2); 
[zo(s('s26',q),.45,0.,.7) for q in(.7,1.4,2.3,3.05)]; P.pon('c:speech/ferals/old_man_hesitant_ranbling',s('s26',1.1),.35,1.05,-.3,bus='voz'); P.pon('c:speech/ferals/male_scared_heavy_breathing_1',s('s26',2.4),.4,1.,.3,bus='voz')
P.pon('mob_zombie_woodbreak',s('s27',.08),1.,.7,rev=.4); P.pon('c:smash_success/metal/smash_success_metal_1',s('s27',.1),1.,.75,rev=.4); P.pon('mob_irongolem_damage1',s('s27',.12),.6,.7); metal(s('s27',.55),.7,.6); zo(s('s27',.35),1.1,0.,1.); grito(s('s27',.7),.8,'c:speech/ferals/male_scream_2',-.4,1.05); pasos(s('s27',.2),s('s27',1.4),.2,.5)
P.pon('c:melee_hit_flesh/big_cutting/big_cutting_flesh_1',s('s28',.78),.95,.85); grito(s('s28',.85),1.,'c:speech/ferals/male_scream_1',-.2,.95); P.pon('c:deal_damage/hurt_m/hurt_m_1',s('s28',1.9),.6,1.,.1,bus='voz'); [ (zo(s('s28',q),.65,-.2),ropa(s('s28',q+.1),.4)) for q in(1.3,1.9,2.6,3.1,4.6,5.5)]; [dolor(s('s28',q),0,.5,.1) for q in(2.3,2.8)]; zo(s('s28',2.9),.9,.3); P.pon('c:melee_hit_flesh/big_cutting/big_cutting_flesh_2',s('s28',3.7),.9,.9); grito(s('s28',3.75),.9,'c:speech/ferals/male_scream_2',.2,1.05); P.pon('damage_hit2',s('s28',3.95),.5,.8,-.2); [carne(s('s28',q),.45) for q in(1.2,1.7,2.4,4.1,4.6)]
P.cama(AV,s('s28',3.8),s('s29',.05),.8,1.15,60,3000,fi=2.2,fo=.05); P.cama('e:5-117773-A',s('s28',4.4),s('s29'),.5,1.2,150,6000,fi=1.6,fo=.05)
# s29 caída
P.cama('e:2-160888-A',s('s29'),s('s30'),.95,1.,60,7000,fi=.15,fo=.1); P.cama(JET,s('s29'),s('s30'),.9,1.15,60,9000,fi=.1,fo=.1); P.pon('random_explode3' if 'random_explode3' in MC else 'random_explode1',s('s29',.7),.95,.75,.2); P.pon('c:explosion/default/explosion_default_1',s('s29',.7),.7,.8,.2); P.cama('e:5-186924-A',s('s29',.7),s('s30'),.5,1.,80,4000,fi=.2,fo=.1); P.cama('item_elytra_elytra_loop',s('s29',1.),s('s30'),.5,1.,None,None,fi=1.5,fo=.1)
P.cama('item_elytra_elytra_loop',s('s30'),s('s31'),.7,1.1,100,6000,fi=.1,fo=.1); P.cama(AV,s('s30'),s('s31'),.9,1.25,40,2500,fi=.1,fo=.1); P.cama('e:3-103401-C',s('s30'),s('s31'),.30,.6,None,3000,fi=.4,fo=.2)
for q in np.arange(.1,4.8,.45): grito(s('s30',q),r.uniform(.4,.75),r.random()<.5)
[metal(s('s30',q),r.uniform(.4,.7),.8,r.uniform(-.6,.6)) for q in np.arange(.3,4.8,.38)]; [zo(s('s30',q),.6) for q in(1.2,2.4,3.3,4.2)]; [P.pon('damage_fallbig',s('s30',q),.6,.9,r.uniform(-.5,.5)) for q in(1.6,2.7,3.6,4.4)]; P.pon('e:4-204777-A',s('s30',2.2),.4,1.,.3,dur=1.8,fo=.4)
P.cama('e:2-160888-A',s('s31'),s('s32'),1.,1.12,60,8000,fi=.1,fo=.1); P.cama('e:5-186924-A',s('s31'),s('s32'),.7,1.,80,5000,fi=.1,fo=.1); P.cama('e:5-117773-A',s('s31'),s('s32'),.7,1.2,100,7000,fi=.1,fo=.1)
P.cama('e:4-251959-A',s('s32'),s('s32',2.6),1.,1.,60,9000,fi=.4,fo=.2,env=[(s('s32'),.35),(s('s32',2.1),1.5),(s('s32',2.6),1.)]); P.cama('e:2-160888-A',s('s32'),s('s32',2.7),.9,1.2,60,8000,fi=.2,fo=.2,env=[(s('s32'),.4),(s('s32',2.1),1.4),(s('s32',2.7),.8)])
P.pon('c:explosion/huge/explosion_huge_2',s('s32',2.14),1.1,.85); P.pon('damage_fallbig',s('s32',2.15),1.,.5); [metal(s('s32',2.2+i*.16),.8,.55,r.uniform(-.4,.4)) for i in range(9)]; P.cama('e:3-103401-C',s('s32',2.2),s('s32',3.9),.8,.45,None,2500,fi=.05,fo=.4)
P.pon('c:explosion/huge/explosion_huge_1',s('s32',2.74),1.5,.8); P.pon('random_explode4' if 'random_explode4' in MC else 'random_explode1',s('s32',2.76),1.1,.55); P.pon('random_explode1',s('s32',3.2),.9,.6,.3); P.pon('e:4-204777-B',s('s32',2.9),.6,.9,-.2,dur=2.4,fo=.8); P.pon('c:smash_success/metal/smash_success_metal_1',s('s32',2.8),.9,.5); [P.pon('c:smash_success/hit_vehicle/hit_vehicle%d'%r.randint(1,4),s('s32',3.2+i*.22),.5*(1-i*.07),.6,r.uniform(-.7,.7),rev=.3) for i in range(9)]
# silencio, latido, respiración
P.cama('latido',s('s32',4.5),s('s34',2.),.75,.9,None,700,fi=.6,fo=1.5); P.pon('c:speech/ferals/male_heavy_breathing_1',s('s33',.1),.30,.8,bus='voz',rev=.3)
F0=s('s33',.8); FI=s('s38'); P.cama('e:1-17808-A',F0,FI,.62,1.,120,None,fi=2.4,fo=.4); P.cama('e:4-181563-A',F0,FI,.35,1.,300,None,fi=2.4,fo=.4,pan=.4); P.cama('e:3-117504-A',F0,FI,.45,1.,90,2200,fi=2.4,fo=.5); P.cama('e:5-179496-A',F0,FI,.28,.9,80,1500,fi=3,fo=.5)
for q in(2.5,4.4,5.8): metal(s('s33',q),.16,.5,r.uniform(-.7,.7))
def esfuerzo(n,ts,f=0,pan=0.,v=1.):
    for i,(q,k) in enumerate(ts): P.pon({'r':'c:speech/ferals/male_heavy_breathing_1' if not f else 'c:speech/ferals/female_anguish_heavy_breathing_2','q':'c:deal_damage/hurt_m/hurt_m_%d'%(i%4+1) if not f else 'c:deal_damage/hurt_f/hurt_f_%d'%(i%5+1),'j':'c:speech/ferals/male_scared_heavy_breathing_%d'%(i%2+1)}[k],s(n,q),.52 if k!='r' else .42,v*r.uniform(.88,1.),pan,bus='voz')
esfuerzo('s34',[(.5,'r'),(1.9,'q'),(2.9,'j'),(3.9,'q'),(4.75,'q'),(5.2,'r'),(5.9,'q'),(6.9,'j'),(7.5,'r')]); P.pon('e:3-125418-A',s('s34',2.3),.32,1.,.1,dur=1.4,fo=.3); [P.pon('step_grass2' if 'step_grass2' in MC else 'step_sand1',s('s34',q),.5,.7) for q in(1.4,2.3,3.2,3.6,6.4,7.2,7.8)]; P.pon('damage_fallbig',s('s34',4.75),.55,.9)
esfuerzo('s35',[(.4,'r'),(1.9,'j'),(3.0,'q'),(3.35,'q'),(3.9,'q'),(5.,'r')],0,-.2,.95); esfuerzo('s35',[(2.7,'q'),(3.7,'q'),(4.7,'r')],1,.25); pasos(s('s35',.1),s('s35',1.5),.5,.45,.5,.1,'grass2'[:5] if False else 'sand'); [ropa(s('s35',q),.4) for q in(2.2,3.1,4.0)]
esfuerzo('s36',[(.4,'r'),(1.8,'j'),(2.8,'q'),(4.0,'q'),(4.75,'q'),(5.3,'r'),(6.0,'q'),(7.0,'q'),(8.0,'r')]); P.pon('e:2-85292-A',s('s36',2.2),.32,1.,0,dur=1.3,fo=.3); P.pon('damage_fallbig',s('s36',4.75),.55,.9); [P.pon('step_sand1',s('s36',q),.55,.8) for q in(1.4,2.4,3.4,6.3,7.4,8.1,8.7)]; zo(s('s36',8.2),.32,.4,.55,None,.6)
zo(s('s37',.5),.5,.1,.6); zo(s('s37',1.2),.6,-.3,.65); zo(s('s37',1.9),.7,.3,.6); zo(s('s37',2.6),.8,-.1,.7); zo(s('s37',3.1),.9,.2,.65); zo(s('s37',3.7),1.1,0.,.62,'mob_zombie_say3'); pasos(s('s37',.4),s('s37',4.2),.45,.35,0,0,'wood',.8); P.pon('ambient_cave_cave18',s('s37',.3),.5,.6)
P.pon('random_explode1',s('s38',1.0),.8,.42,rev=.6); P.pon('c:smash_success/metal/smash_success_metal',s('s38',1.0),.55,.4,rev=.6); P.pon('mob_zombie_infect',s('s38',2.55),.3,.6,rev=.5); P.cama('latido',s('s38',.2),TOT,.45,.85,None,600,fi=.8,fo=1.5); zo(s('s38',3.9),.35,0,.55,None,.7)
# ---- mezcla final ----
rn=np.random.default_rng(1); L=int(1.1*SR); ir=np.stack([rn.normal(0,1,L)*np.exp(-np.arange(L)/SR*5.2) for _ in range(2)],1); ir=np.stack([filt(ir[:,k],220,4200) for k in(0,1)],1); ir/=np.sqrt((ir**2).sum(0)); rv=getattr(P,'rv',np.zeros(P.n)); wet=np.stack([fftconvolve(rv,ir[:,k])[:P.n] for k in(0,1)],1)
amb,fx,voz=P.b['amb'],P.b['fx'],P.b['voz']; e=np.abs(fx+voz).max(1); k=int(.12*SR); e=np.convolve(e,np.ones(k)/k,'same'); duck=1-.38*np.clip(e*2.2,0,1); m=amb*duck[:,None]*.62+fx*.72+voz*.85+wet*.30
m=np.stack([filt(m[:,i],28,None) for i in(0,1)],1); m=np.tanh(m*1.15)*.92; f=int(.9*SR); m[-f:]*=np.linspace(1,0,f)[:,None]
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-15:TP=-1.2:LRA=14','-ar',str(SR),'mezcla.wav'],input=m.astype('<f4').tobytes(),check=True)
json.dump(USO,open('usados.json','w'),indent=1); print('total',TOT,len(USO),'grabaciones')
