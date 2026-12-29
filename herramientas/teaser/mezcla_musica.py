# Sonido del teaser CON MÚSICA de Kevin MacLeod (incompetech.com, CC BY 4.0), montada sobre los cortes
import sys,os; sys.path[:0]=['/home/claude/teaser','/home/claude/peli']; os.chdir('/home/claude/peli')
from audio import *; import random,json; from montaje import s,T0,TOT,ORD
P=Pista(TOT); P.b['mus']=np.zeros((P.n,2)); P.b['solo']=np.zeros((P.n,2)); rn=np.random.default_rng(3); CU={}
src=open('mezcla.py').read(); exec(src[src.index('def pon(n,t,'):src.index("AV='e:1-36929-A'")])
a=src.index('BPM=112'); exec(src[a:src.index("colchon(s('s22'),s('s23',1.12)")]); r=random.Random(5)
# La música ya no la pone el colchón de viento ni los tambores: la ponen las pistas de abajo
colchon=lambda*a,**k:None; tambor=lambda*a,**k:None; _br=braam; braam=lambda t,n=38,g=.6,d=2.6:_br(t,26 if n<30 else 38,g*.42,d); _su=subida; subida=lambda a,b,g=.5,metal=True:_su(a,b,g*.7,metal)
W='c:environment/weather/'; GR='c:speech/zombie/speech_zombie_groan'; FE='c:speech/ferals/'
def fin(n): i=ORD.index(n); return T0[ORD[i+1]] if i+1<len(ORD) else TOT
def tiro(t,k='r',g=1.,pan=0.):
    n={'r':'c:fire_gun/rifles/automatic_rifle/outdoor_gunfire/556_auto_rifle_shot_0%d'%r.randint(1,3),'e':'c:fire_gun/shotguns/shotgun_1','p':'c:fire_gun/handguns/handgun_1'}[k]; pon(n,t,.78*g if k=='r' else 1.*g,r.uniform(.92,1.04),pan,rev=.35); P.mete(rampa(filt(tono(EX,1.2)[:int(.25*SR)],40,200),.001,.2)*(.5 if k=='r' else .9)*g,t,pan,'fx',.1)
# ---- 1. la ciudad ----
P.cama(W+'weather_clear/weather_clear_winter' if False else W+'snowing',0,s('c1')+.2,.34,.8,60,2600,fi=.8,fo=.3); P.cama('e:3-117504-B',0,s('c1'),.12,.85,250,2200,fi=1.5,fo=.4)
campana(s('t01',.05),38,.40,7); colchon(s('t01',.2),s('c1',.1),(38,45,50,53),.34,2.,.4,5); campana(s('t01',2.2),45,.18,6,-.4)
pon(GR+'_1',s('t01',1.2),.20,.6,-.45,hi=900,rev=1.1,bus='voz'); pon('mob_husk_idle1',s('t01',2.9),.22,.62,.4,hi=1200,rev=1.,bus='voz'); P.cama('fire_fire',s('t01'),s('t02',.4),.10,1.,120,4000,fi=1.,fo=.4,pan=-.4); P.pon('c:environment/ambient/alarm',s('t01',.8),.05,.8,dur=1.1,fo=.4,hi=1200,rev=1.)
bum(s('t02',.2),.55); campana(s('t02',.2),50,.26,6,.3)
for i in range(7):
    for j in range(3): pon('c:plmove/walk_t_concrete_%d'%r.choice((1,2,4,6,8,10)),s('t02',.32+i*.47+j*.13),(.36,.2,.14)[j],r.uniform(.8,.95),(0,-.4,.4)[j],rev=.15)
pon('c:reload/tube_fed_shotgun/shell_load_02',s('t02',1.7),.22,.9,.3,rev=.2); subida(s('t02',1.2),s('c1')-.02,.40,False)
sordo(s('c1',.02),1.0,1.6); APAGA.append((s('c1',1.55),s('c1',1.9),.25))
# ---- 2. la oscuridad ----
P.cama('c:environment/ambient/underground',s('t03'),fin('t03'),.24,.8,60,2400,fi=.2,fo=.02); P.cama('c:humming/electric',s('t03'),fin('t03'),.03,.6,None,1200,fi=.3,fo=.02)
for q,n in((.4,'step_wood2'),(.85,'item_book_open_flip1'),(1.25,'c:plmove/clear_obstacle/clear_obstacle_3')): pon(n,s('t03',q),.26,.85,.2,rev=.3)
pon(FE+'male_scared_heavy_breathing_1',s('t03',.5),.10,1.35,.1,hi=3000,bus='voz',rev=.2)
for q,g in((2.05,.5),(2.6,.55),(2.85,.6),(3.0,.6)): P.mete(rampa(filt(tono(lee('damage_fallbig'),.4),30,200),0,.5)*g*1.3,s('t03',q),0,'solo',.8)
pon('e:4-107120-A',s('t03',2.1),.16,.7,-.3,dur=1.6,fi=.1,fo=.4,rev=.9,bus='solo'); corazon(s('t03',1.9),s('t03',3.7),.45,84,.6); subida(s('t03',2.2),s('t03',3.66),.55); APAGA.append((s('t03',3.66),s('t03',3.86),.03))
pon('item_elytra_elytra_loop',s('t03',3.62),.16,1.6,dur=.35,fi=.1,fo=.1,hi=1800); bum(s('t03',3.93),1.1,.6,1.4); pon('mob_zombie_villager_say1',s('t03',3.95),.75,.78,-.2,rev=.5,bus='voz'); pon(GR+'_4',s('t03',4.05),.6,.85,.1,rev=.4,bus='voz'); pon(FE+'female_scream_2',s('t03',4.2),.34,1.05,.2,dur=.72,fo=.05,rev=.8,bus='voz')
for q in(4.56,4.66,4.76): pon('c:humming/electric',s('t03',q),.3,1.5,.2,dur=.05)
F4=s('t04'); APAGA.append((s('t03',4.9),F4+.22,.0))
P.cama(W+'night/clear_night_2',F4+.2,fin('t04'),.03,.8,200,3000,fi=.1,fo=.02)
for i,q in enumerate((.25,.95,1.55)): g=(.7,.95,1.35)[i]; sordo(F4+q,g*.9,1.1); pon('c:smash_fail/metal/smash_fail_metal_%d'%(i+1),F4+q,.12*g,.45,rev=1.,bus='solo')
mur=norma(sum(np.resize(estira(filt(tono(lee(n),v),90,1600),8.,.25),8*SR) for n,v in((GR,.7),(GR+'_1',.6),(GR+'_2',.75),('mob_zombie_say2',.6),('mob_husk_idle2',.6)))); 
def horda(t0,t1,g,fi=.3,fo=.1): n=int((t1-t0)*SR); q=np.resize(mur,n); P.mete(rampa(q,fi,fo)*g,t0,-.35,'amb',.5); P.mete(rampa(np.roll(q,2*SR),fi,fo)*g,t0,.35,'amb',.5)
horda(F4+1.55,fin('t04'),.55,.4,.02); subida(F4+1.6,fin('t04')-.01,.5); 
sordo(s('c2',.02),1.05,1.6); inverso(s('t05',.15),'e:5-156999-B',.5,.8,1.2,900)
# ---- 3. sobrevivir ----
A0,A1=s('t05',.15),fin('t10'); BPM=126; b=60/BPM
colchon(A0,s('t08'),(26,38,45,50),.34,.05,.1,8); colchon(s('t08'),s('t10',.1),(24,36,43,51),.34,.05,.1,8); colchon(s('t10',.1),A1,(26,38,45,53),.36,.1,.05,8)
tambor(A0,s('t08',.5),1.15); tambor(s('t08',1.45),s('t10',.95),1.2); braam(A0,38,.85,2.6); horda(A0,A1,.40,.1,.05)
for t in np.arange(A0,s('t06a',.35),.17): pon('c:plmove/walk_t_concrete_%d'%r.choice((1,2,4,6,8,10)),t+r.uniform(-.02,.02),.30,r.uniform(1.,1.2),r.uniform(-.4,.4))
pon(FE+'male_scared_heavy_breathing_2',s('t05',.4),.22,1.1,-.1,bus='voz'); pon('mob_zombie_say1',s('t05',.7),.5,.8,.4,rev=.3,bus='voz'); pon(GR+'_2',s('t05',1.5),.5,.85,-.4,rev=.3,bus='voz'); pon('mob_zombie_say3',s('t05',2.3),.55,.78,.2,rev=.3,bus='voz')
bum(s('t06a',.35),.9); L6=(([.18,.29,.40,.51,.62,1.02,1.13,1.24,1.35,1.70,1.81,1.92,2.03],'r',-.1),([.08,.20,.32,.80,.92,1.04,1.16,1.52,1.64,1.76],'r',.15),([.45,1.42],'e',.4),([.92,1.95],'e',-.4))
for n,(x0,x1) in(('t06a',(.35,1.45)),('t06b',(.05,1.35))):
    for T,k,p in L6: [tiro(s(n,q),k,.75 if k=='r' else .9,p if n=='t06b' else -p) for q in T if x0<=q<x1]
pon('mob_zombie_hurt1',s('t06a',.7),.5,.75,.2,rev=.3,bus='voz'); pon('c:mon_death/zombie_death/zombie_death_2',s('t06b',.6),.5,.8,-.4,rev=.3,bus='voz'); pon('c:fire_gun/brass_eject_1',s('t06b',.3),.2,1.); pon('mob_zombie_say2',s('t06b',.8),.5,.8,-.3,rev=.3,bus='voz')
[tiro(s('t07',q),'r',1.) for q in(.10,.21,.32,.43,.74,.85,.96,1.07)]; pon(FE+'male_scream_1',s('t07',.45),.30,.9,.05,dur=.8,fo=.25,rev=.3,bus='voz'); pon('c:fire_gun/brass_eject',s('t07',.5),.2,1.1,.3)
# hachazo a cámara lenta: todo se aspira y vuelve con el golpe
[tiro(s('t08',q),'r',.7,.3) for q in(.2,.31,.42)]; pon('mob_zombie_villager_say2',s('t08',.02),.55,.9,-.3,rev=.2,bus='voz'); subida(s('t08',.1),s('t08',1.0),.35,False); H=s('t08',1.04); APAGA.append((s('t08',.55),H-.02,.16)); inverso(H,'item_elytra_elytra_loop',.4,.9,.45); pon('c:melee_swing/big_cutting/big_cutting_swing_1',H-.16,.7,.5,rev=.3,bus='solo')
sordo(H,1.0,1.2); P.pon('c:melee_hit_flesh/big_cutting/big_cutting_flesh_1',H,.9,.7,rev=.5,bus='solo'); P.pon('c:smash_success/plastic/smash_success_plastic_1',H+.01,.4,.6,-.1,rev=.6,bus='solo'); pon('mob_zombie_hurt2',H+.1,.45,.5,-.1,rev=.5,bus='voz'); TAPA.append((H+.08,s('t08',1.42)))
# todoterreno
V=s('t09',.2); P.cama('c:engine_working_external/v8/engine_working_external_v8',V-.25,fin('t09')+.35,.85,1.25,50,4200,fi=.5,fo=.5,env=[(V-.25,.15),(V+1.,.7),(s('t09',2.2),1.7),(fin('t09')+.35,.5)]); braam(V,36,.7,2.4)
for i,q in enumerate((.55,.8,1.05,1.35,1.6,1.9,2.15)): pon('c:smash_success/hit_vehicle/hit_vehicle1',s('t09',q),.30+.06*i,r.uniform(.7,.9),r.uniform(-.2,.2),rev=.25); pon('c:melee_hit_flesh/big_bash/big_bash_flesh_%d'%(i%2+1),s('t09',q),.3+.05*i,.8,rev=.2)
pon('c:vehicle/horn_medium/horn_medium',s('t09',.7),.22,.8,-.1,rev=.6); pon('e:4-204777-A',s('t09',1.9),.15,1.) ; pon('mob_zombie_say3',s('t09',1.7),.5,.7,.3,rev=.3,bus='voz')
# azotea: casi se cae
bum(s('t10',.1),.7); pon('c:deal_damage/hurt_m/hurt_m_2',s('t10',.25),.4,.95,.1,rev=.3,bus='voz'); P.cama(W+'snowing',s('t10',.1),fin('c3'),.22,1.1,80,2600,fi=.1,fo=.3); pon('step_cloth3',s('t10',.42),.5,.8,-.2); pon('damage_fallbig',s('t10',.55),.5,.8,-.2)
pon('c:melee_hit_flesh/default/unarmed_hit_flesh_3',s('t10',.74),.7,.8,rev=.3); APAGA.append((s('t10',.95),s('t10',1.32),.12)); pon('c:plmove/clear_obstacle/clear_obstacle_2',s('t10',1.0),.5,.7,rev=.3,bus='solo'); sordo(s('t10',1.02),.75,1.2); pon(FE+'male_scream_2',s('t10',1.05),.30,1.05,.1,dur=.6,fo=.3,rev=.6,bus='solo')
pon('c:deal_damage/hurt_m/hurt_m_4',s('t10',1.75),.42,.85,-.1,rev=.3,bus='voz'); tambor(s('t10',1.45),A1,1.25); subida(s('t10',1.3),A1-.01,.6); pon('step_cloth4',s('t10',2.5),.4,.8)
sordo(s('c3',.02),1.15,1.8)
# ---- 4. la azotea ----
R0,R1=s('t11',.1),fin('t11'); braam(R0,33,.8,3.2); colchon(R0,R1,(33,45,52,57,60),.40,.5,.05,7); colchon(R0+2.,R1,(57,64,69),.20,1.8,.05,4); horda(R0,R1,.55,1.2,.05); corazon(R0+.3,R0+2.6,.45,72,.3)
campana(R0+.1,45,.28,6,.3); campana(R0+2.7,52,.22,5,-.3)
pon('c:reload/tube_fed_shotgun/shell_load_04',s('t11',.7),.36,.95,-.2,rev=.3); pon('c:reload/pocket_pistol/pocket_pistol_load_01',s('t11',1.2),.26,1.,.3,rev=.3); pon('c:reload/mag_fed_bolt_action_rifle/bolt_action_rifle_load_02',s('t11',1.5),.25,1.1,.1,dur=1.3,rev=.3)
for q,n,p in((.9,GR,-.6),(1.8,'mob_zombie_say2',.5),(2.7,GR+'_4',-.3),(3.4,GR+'_1',.5),(4.1,'mob_husk_idle2',-.5)): pon(n,s('t11',q),.36,.68,p,rev=.8,bus='voz')
for q in(2.9,3.4,3.9,4.4,4.65,4.9,5.1): bum(s('t11',q),.35+.12*(q-2.9),.7,.8)
subida(s('t11',2.6),R1-.01,.75); APAGA.append((R1-.005,R1+.12,0.))
# ---- 5. la bengala ----
N=s('n1'); corazon(N+.25,s('t12',1.7),.62,58,.1); P.pon(FE+'male_heavy_breathing_1',s('t12',.05),.34,.82,0,rev=.25,bus='solo')
E=s('t12',1.72); pon('c:fire/ignition',E-.16,.9,1.05,-.25,rev=.4,bus='solo'); bum(E,.9,.7,1.6); hiss=norma(filt(np.resize(lee('fire_fire'),12*SR),900,7000)*.6+filt(np.resize(lee('item_elytra_elytra_loop'),12*SR),1800,8000)); k=int((fin('t13')-E)*SR); P.mete(rampa(hiss[:k],.03,.01)*.20,E,-.15,'solo',.15)
horda(E+.4,fin('t13'),.8,1.5,.01); colchon(E,fin('t13'),(26,38,44,51),.36,.6,.02,8); bum(s('t13'),1.,.5,2.); braam(s('t13',.05),31,.9,3.)
for q,n,p in((.4,'mob_zombie_say1',-.6),(.8,GR+'_2',.6),(1.2,'mob_husk_idle1',-.2),(1.6,GR+'_4',.3)): pon(n,s('t13',q),.5,.7,p,rev=.6,bus='voz')
G0=s('t13',1.95); sordo(G0,.9,1.2); tambor(G0,fin('t13')-.05,1.5); pon('mob_zombie_villager_say1',G0,.8,.75,-.3,rev=.5,bus='voz'); pon('mob_zombie_villager_say2',G0+.3,.8,.7,.3,rev=.5,bus='voz'); [pon('c:plmove/walk_t_concrete_%d'%r.choice((1,2,4,6,8,10)),t,.3,r.uniform(.9,1.2),r.uniform(-.8,.8)) for t in np.arange(G0,fin('t13'),.06)]
subida(s('t13',.9),fin('t13')-.01,.95); tiro(s('t13',3.35),'r',.5); APAGA.append((fin('t13')-.01,s('fin',.5),0.))
# ---- 6. final ----
X=lambda q:s('fin',q); campana(X(.62),50,.40,6,0,'solo'); P.mete(rampa(filt(tono(EX,1.)[:SR],36,200),.002,.8)*.9,X(.62),0,'solo',.6); colchon(X(.5),X(2.3),(38,45,50),.24,.4,.02,5); subida(X(1.0),X(2.24),.6); APAGA.append((X(2.24),X(2.34),0.)); sordo(X(2.35),1.6,2.2); braam(X(2.36),26,.9,3.6); colchon(X(2.4),TOT,(26,38,45,50),.30,.05,2.4,7); campana(X(3.38),50,.26,5,-.2,'solo'); sordo(X(4.15),.9,1.8); campana(X(4.17),57,.30,5,.2,'solo'); corazon(X(5.),X(7.4),.40,56,-.1); pon(GR+'_1',X(6.1),.22,.55,.3,hi=900,rev=1.2,bus='voz')

# ============ MÚSICA ============
MU='/home/claude/musica/t/'; GM=1.18; CAN=np.zeros((P.n,2)); CANR=np.zeros((P.n,2)); USAD={}
def trozo(f,ini,dur,vel=1.):
    fi=f'rubberband=tempo={vel}:pitchq=quality:transients=smooth' if vel!=1 else 'anull'; r=subprocess.run(['ffmpeg','-v','error','-ss',str(ini),'-t',str(dur*vel+.3),'-i',MU+f+'.ogg','-af',fi,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True); a=np.frombuffer(r.stdout,'<f4').reshape(-1,2).astype(float).copy(); USAD[f]=1; return a[:int(dur*SR)]
def cancion(f,ini,t0,t1,db,fi=.01,fo=.02,vel=1.,rev=.0,env=None):
    """pone la pista f desde su segundo ini en t0..t1, a db de volumen medio"""
    a=trozo(f,ini,t1-t0,vel); a*=10**(db/20)/np.sqrt((a**2).mean()); n=len(a); e=np.ones(n); k=max(1,int(fi*SR)); e[:k]*=np.sin(np.linspace(0,np.pi/2,k))**1.5; k=max(1,int(fo*SR)); e[-k:]*=np.cos(np.linspace(0,np.pi/2,k))
    if env: e*=10**(np.interp(np.linspace(t0,t1,n),[q[0] for q in env],[q[1] for q in env])/20)
    a*=e[:,None]; i=int(t0*SR); m=min(n,P.n-i); CAN[i:i+m]+=a[:m]; CANR[i:i+m]+=a[:m]*rev
# 1. amanecer y grupo: metales solemnes; un acorde entra justo con el grupo y otro con el letrero
VR=3./(T0['c1']-T0['t02']); cancion('death-of-kings',65.06-(T0['t02']-.35)*VR,.35,s('t03')+.35,-15.5,1.6,1.1,VR,.12,[(0,-3),(T0['t02']-.2,-1),(T0['t02'],1),(T0['c1'],2.5),(s('t03'),-2)])
# 2. almacén: zumbido grave y cuerdas que se tensan hasta el susto
REV=s('t03',3.93); cancion('the-dread',10,s('t03'),s('t03',3.66),-20,1.2,.02,1,0,[(s('t03'),-6),(s('t03',3.6),3)]); cancion('unseen-horrors',151.7-(REV-s('t03',.9)),s('t03',.9),s('t03',3.66),-19,1.2,.02,1,.25,[(s('t03',.9),-9),(s('t03',3.6),1)])
cancion('unseen-horrors',151.75,REV,s('t03',4.95),-13,.005,.03,1,.2); cancion('the-dread',19.5,T0['t04']+.25,s('t05',.15)-.05,-17,.25,.25,1,0,[(T0['t04'],-5),(fin('t04'),4),(s('t05'),-3)])
# 3. acción: el corte de cada escena cae en un golpe de la orquesta
A9=s('t05',.15); cancion('volatile-reaction',105.34,A9,T0['c3']+.05,-12.,.004,.12,1,.10,[(A9,0),(T0['t06a'],-1.5),(T0['t07'],-1.5),(T0['t08'],0),(T0['t09'],1),(T0['c3'],2.)])
# 4. azotea: la melodía épica entra debajo del letrero y se abre con la imagen
cancion('for-the-fallen',57.83-(T0['t11']-T0['c3']-.25),T0['c3']+.25,T0['n1']+.03,-12.5,1.5,.04,1,.3,[(T0['c3'],-9),(T0['t11']-.05,-4),(T0['t11'],0),(T0['n1'],3.)])
# 5. bengala: casi silencio, y el final de la orquesta con la horda (el último golpe cae en el corte a negro)
cancion('the-dread',60,s('t12',1.75),T0['t13']+.1,-19,.8,.1,1,0,[(s('t12',1.75),-4),(T0['t13'],4)]); cancion('volatile-reaction',156.63,T0['t13'],T0['t13']+7.2,-13.5,.004,2.,1,.25,[(T0['t13'],1),(T0['n2'],3),(T0['n2']+.5,2),(T0['fin']+1.6,-8)])
# 6. título: metales finales
cancion('death-of-kings',109.06,s('fin',2.35),TOT,-14.5,.004,2.2,1,.3,[(s('fin',2.35),2),(s('fin',4.1),2),(s('fin',6.3),2),(TOT,4)])
i=src.index('def curva('); m_=src[i:src.index("json.dump(USO,open('usados.json'")]
u="e=np.sqrt(np.convolve((m**2)"; assert u in m_
m_=m_.replace(u,"""
def suav(x,a): return np.convolve(x,np.ones(int(a*SR))/int(a*SR),'same')
_g=suav(np.abs(B['solo']).max(1),.05)*1.3+suav(np.abs(B['fx']).max(1),.04)*1.0+suav(np.abs(B['voz']).max(1),.06)*.5; _d=suav(1/(1+1.5*_g),.08)      # la música se aparta un poco con los golpes y los tiros
_c=CAN.copy()
for a,b_ in TAPA+[(s('t08',.55),s('t08',1.02))]:                       # cámara lenta: la música se oye como bajo el agua
    i,j=int(a*SR),int(b_*SR); q=np.stack([filt(_c[:,c],25,420) for c in(0,1)],1); w=np.zeros(P.n); w[i:j]=1; w=suav(w,.03)[:,None]; _c=_c*(1-w)+q*w*.8
_x=curva([(s('t10',.97),s('t10',1.3),.22)],1.,.03); _c*=(_d*_x)[:,None]
_wr=np.stack([fftconvolve(CANR[:,k]*_x,ir[:,k])[:P.n] for k in(0,1)],1)
m=m*.62+(_c+_wr*.5)*GM
"""+u); m_=m_.replace("'mezcla.wav'","'/home/claude/teaser/mezcla_musica.wav'").replace('I=-15.5','I=-14.5'); exec(m_)
np.save('/tmp/can.npy',((_c+_wr*.5)*GM).astype('f4')); np.save('/tmp/mix.npy',m.astype('f4')); json.dump(USO,open('/home/claude/teaser/usados.json','w'),indent=1); print('total',round(TOT,2),len(USO),'grabaciones')
