# Banda sonora estilo tráiler: música y golpes hechos con grabaciones reales (campanas, viento, sirena, truenos), pocos sonidos y muchos silencios
from audio import *
import pickle,random,sys
sys.argv=['x']; D=pickle.load(open('deco.pkl','rb'))[0]; import guion1 as G,guion2
DUR=[(n,int(round(G.TO[n](D)['dur']*30))/30) for n in G.ORD]; T0={}; t=0
for n,d in DUR: T0[n]=t; t+=d
TOT=t; json.dump(dict(t0=T0,tot=TOT,dur=dict(DUR)),open('tiempos.json','w')); s=lambda n,x=0.:T0[n]+x
P=Pista(TOT); P.b['mus']=np.zeros((P.n,2)); P.b['solo']=np.zeros((P.n,2)); rn=np.random.default_rng(3); CU={}
def pon(n,t,*a,**k):
    if isinstance(n,str): CU.setdefault(n,[]).append(round(t,1))
    P.pon(n,t,*a,**k)
def norma(a): return a/max(1e-9,np.abs(a).max())
def estira(a,dur,win=.35):
    """alarga una grabación sin cambiarle el tono (paulstretch): convierte un golpe en una textura"""
    W=int(win*SR)//2*2; w=np.hanning(W); n=int(dur*SR); o=np.zeros(n+W*2); paso=W//2; k=n//paso+1; a=np.concatenate([a,np.zeros(W)])
    for i in range(k):
        p=int((len(a)-W-1)*i/max(1,k-1)); F=np.abs(np.fft.rfft(a[p:p+W]*w)); q=np.fft.irfft(F*np.exp(1j*rn.uniform(0,6.283,len(F))),W)*w; o[i*paso:i*paso+W]+=q
    return norma(o[:n])
def rampa(a,fi,fo): a=a.copy(); i,f=min(len(a),int(fi*SR)),min(len(a),int(fo*SR)); a[:i]*=np.linspace(0,1,i)**1.5 if i else 1; a[-f:]*=np.linspace(1,0,f)**1.5; return a
HZ=lambda m:440*2**((m-69)/12)       # nota midi
VI=norma(bucle(lee('e:5-117773-A')*.6+lee('e:3-117504-A')[:len(lee('e:5-117773-A'))]*.6,int(26*SR),1.5))
def colchon(t0,t1,notas,g=.3,fi=2.,fo=2.,bri=5,aire=.05,pan=.35):
    """acorde tocado con viento real: se deja pasar solo cada nota y sus armónicos"""
    n=int((t1-t0)*SR); L=2**int(np.ceil(np.log2(n)))
    for c in(-1,1):
        v=np.roll(np.resize(VI,L),int(rn.integers(0,len(VI)))); F=np.fft.rfft(v); f=np.fft.rfftfreq(L,1/SR); M=np.zeros(len(f))
        for m in notas:
            for h in range(1,bri+1):
                f0=HZ(m)*h*(1+c*.0012*h*.5); b=.55+.35*h; k0,k1=np.searchsorted(f,(f0-6*b,f0+6*b)); q=np.exp(-((f[k0:k1]-f0)/b)**2); e=np.sqrt((np.abs(F[k0:k1])**2*q*q).sum()+1e-9); M[k0:k1]=np.maximum(M[k0:k1],q/e/h**1.15)
        a=np.fft.irfft(F*M,L)[:n]; a=a/np.sqrt((a*a).mean())*.16; a+=filt(v[:n],300,2200)*aire; P.mete(rampa(a,fi,fo)*g,t0,c*pan,'mus',.35)
TR=lee('e:5-156999-D'); EX=lee('c:explosion/huge/explosion_huge_1'); SI=lee('e:1-54084-A')
def bum(t,g=1.,v=.62,cola=2.2,bus='mus',bri=140):
    """golpe grave de tráiler"""
    a=tono(EX,v)[:int(cola*SR)]; P.mete(rampa(filt(a,26,bri,4),.002,cola*.8)*2.1*g,t,0,bus,.5); b=tono(TR,.8)[:int(cola*1.3*SR)]; P.mete(rampa(filt(b,30,220),.01,cola)*.9*g,t,0,bus,.4); P.pon('mob_warden_heartbeat_2',t,.9*g,.62,0,hi=160,bus=bus)
def sordo(t,g=1.,cola=2.6):
    """golpe sordo y seco, como una puerta enorme"""
    a=tono(lee('damage_fallbig'),.42); P.mete(filt(a,30,260,4)*2.4*g,t,0,'solo',.9); bum(t,g,.55,cola,'solo',95)
    P.mete(rampa(filt(tono(lee('c:smash_success/metal/smash_success_metal'),.33),60,900),.001,1.)*.30*g,t,0,'solo',1.2)
def braam(t,nota=38,g=.6,dur=2.6):
    """el 'BRAAM' de los tráileres: una sirena antigua bajada varias octavas"""
    base=575.; i0=int(2.*SR); a=np.zeros(int(dur*SR))
    for m,k,des in((nota,1.,1.),(nota,.8,1.006),(nota+12,.55,.996),(nota+19,.28,1.003),(nota-12,.7,1.)):
        v=HZ(m)/base*des; q=tono(SI[i0:i0+int(len(a)*v)+2000],v)[:len(a)]; a[:len(q)]+=norma(q)*k
    a=np.tanh(norma(a)*3.2); e=np.minimum(1,np.arange(len(a))/SR/.05)*np.exp(-np.arange(len(a))/SR*1.1); a=filt(a,32,1500); P.mete(rampa(a*e,.0,.5)*g,t,-.25,'mus',.7); P.mete(rampa(np.roll(a,600)*e,.0,.5)*g,t,.25,'mus',.7); bum(t,g*.9)
def subida(t0,t1,g=.5,metal=True):
    """tensión que crece y se corta de golpe"""
    n=int((t1-t0)*SR); x=np.linspace(0,1,n); v=np.resize(VI,n); o=np.zeros(n); N=14
    for i in range(N):                 # filtro que sube
        w=np.clip(1-np.abs(x*(N-1)-i),0,1); fc=180*(2600/180)**(i/(N-1)); o+=filt(v,fc*.7,fc*1.4)*w
    ph=np.cumsum(.12*2**(x*1.3)); q=np.interp(ph%(len(SI)-4*SR)+SR,np.arange(len(SI)),SI); o=norma(o)*.55+norma(filt(q,60,900))*.4
    if metal: m=estira(lee('c:smash_fail/metal/smash_fail_metal_2'),t1-t0,.18)[:n]; o[:len(m)]+=m*.4*x[:len(m)]
    P.mete(rampa(o*x**2.6,.05,.004)*g,t0,0,'mus',.12)
def inverso(t1,n,g=.4,v=1.,dur=1.2,hi=None):
    a=tono(lee(n),v)[:int(dur*SR)]; a=np.concatenate([a,np.zeros(max(0,int(dur*SR)-len(a)))]); a=filt(a,40,hi) if hi else a; e=np.exp(-np.arange(len(a))/SR*2.2/dur*1.6); a=(a*e)[::-1]; P.mete(a*g,t1-len(a)/SR,0,'mus',.1); CU.setdefault(n+' (al revés)',[]).append(round(t1,1))
CAM=lee('e:5-198373-A')
def campana(t,nota=50,g=.3,dur=6.,pan=0.,bus='mus'): v=HZ(nota)/328.; a=tono(CAM,v)[:int(dur*SR)]; P.mete(rampa(filt(a,50,3500),.004,dur*.8)*g,t,pan,bus,.8)
def corazon(t0,t1,g=.4,bpm=60,sube=0.):
    t=t0
    while t<t1: q=(t-t0)/(t1-t0); P.pon('latido' if False else 'mob_warden_heartbeat_2',t,g*(.7+.5*q),1.02,0,hi=190,bus='mus'); P.pon('mob_warden_heartbeat_2',t+.24,g*.62*(.7+.5*q),.92,0,hi=150,bus='mus'); t+=60/(bpm*(1+sube*q))
TIC=lee('e:1-62849-A'); 
def ticks(t0,t1,g=.1,paso=1.):
    i=int(np.abs(TIC).argmax()); a=TIC[max(0,i-400):i+int(.16*SR)]; k=0; t=t0
    while t<t1: q=(t-t0)/(t1-t0); P.mete(rampa(tono(a,.8 if k%2 else .9),0,.05)*g*(.6+.7*q),t,.12 if k%2 else -.12,'mus',.6); t+=paso; k+=1
APAGA=[]; TAPA=[]                      # silencios (t0,t1,nivel) y momentos 'bajo el agua' (t0,t1)
def pasos(t0,t1,ritmo,g,pan=0.,pan1=0.,k='cloth',v=.85):
    t=t0; i=0; r=random.Random(int(t0*10)); m=4 if k=='cloth' else 3
    while t<t1: q=(t-t0)/(t1-t0); P.pon(f'step_{k}{i%m+1}',t,g*r.uniform(.7,1.1),v*r.uniform(.9,1.1),pan+(pan1-pan)*q,rev=.12); t+=ritmo*r.uniform(.94,1.07); i+=1
AV='e:1-36929-A'; JET='e:5-235956-A'; r=random.Random(5)
# ============ 1. LA NOCHE (s01-s08) ============
P.cama(JET,0,s('s03')+.25,.62,.8,40,3600,fi=2.4,fo=.35,env=[(0,.3),(s('s02'),.6),(s('s02',2.5),1.15),(s('s03'),.8)]); P.cama(AV,0,s('s03')+.2,.55,.62,30,700,fi=2.5)
campana(.7,38,.42,8); colchon(.3,s('s03',1.),(38,45,50,53),.30,2.5,2.5,4); bum(s('s02'),.30,cola=1.8)
P.cama(AV,s('s03')-.1,s('s29'),.40,.7,35,320,fi=.4,fo=.1); P.cama('e:3-117504-B',s('s03'),s('s21',1.9),.10,.9,250,2000,fi=.6,fo=.4)
colchon(s('s03',.2),s('s09',1.),(38,45,53,57),.17,2.5,3,5)
pon('note_pling',s('s03',.5),.18,.84,rev=.8); pon('note_pling',s('s03',.95),.18,.67,rev=.8); pon('c:speech/ferals/male_mumbling_1',s('s03',1.8),.17,.92,lo=480,hi=2600,rev=.7,bus='voz'); pon('c:speech/ferals/old_man_hesitant_ranbling',s('s03',3.2),.16,.92,lo=480,hi=2600,rev=.7,bus='voz')
pon('e:1-20545-A',s('s04',.0),.12,1.,-.4,dur=2.6,fi=.2,fo=.6); pon('item_book_open_flip1',s('s06',1.3),.28,1.,-.1,rev=.1); pon('e:1-33658-A',s('s08',1.15),.13,1.02,-.2,dur=1.9,fi=.05,fo=.7)
campana(s('s05'),45,.16,6,.4); campana(s('s07'),41,.18,7,-.4)
# ============ 2. ALGO ANDA MAL (s09-s12) ============
colchon(s('s09'),s('s12',.6),(38,45,51,57),.24,2.5,.5,5); pon('step_cloth2',s('s09',1.0),.22,.8); pon('e:3-118194-A',s('s09',3.2),.12,.8,.1,dur=1.2,fi=.05,fo=.5); pasos(s('s09',4.6),s('s09',6.9),.47,.18,.1,-.2); pasos(s('s10',.2),s('s10',4.6),.5,.26); pasos(s('s11',.2),s('s11',1.7),.5,.28,-.2,.1)
ticks(s('s10'),s('s11',3.6),.12,1.); pon('c:humming/electric',s('s10',2.65),.13,.8,rev=.3); campana(s('s10',2.65),39,.30,6)
for i,q in enumerate((2.28,2.61,2.94)): P.mete(rampa(filt(tono(lee('c:smash_fail/door_wood/door_smash_fail_%d'%(i%3+1)),1.15),70,2600),0,.1)*(.5+.05*i),s('s11',q),.1,'fx',.9)
APAGA.append((s('s11',3.7),s('s12',.7),.12)); pon(Z:='mob_husk_idle1',s('s11',4.1),.22,.58,.2,hi=600,rev=.9,bus='solo')
pon('e:4-107120-A',s('s12',.72),.34,.70,.15,dur=2.3,fi=.1,fo=.4,rev=.8,bus='solo'); corazon(s('s12',.4),s('s12',3.3),.42,66,.5); subida(s('s12',1.4),s('s12',3.5),.42,False); pon('c:speech/zombie/speech_zombie_groan_1',s('s12',1.9),.40,.62,.15,rev=.5,bus='voz')
APAGA.append((s('s12',3.5),s('s13',.10),.0))
# ============ 3. EL ATAQUE (s13-s18) ============
bum(s('s13',.12),1.1); pon('mob_zombie_villager_say1',s('s13',.08),.75,.8,.1,rev=.3,bus='voz'); pon('c:speech/ferals/male_scream_1',s('s13',.32),.50,1.02,-.1,dur=.85,fo=.3,rev=.5,bus='voz'); pon('c:smash_success/hit_vehicle/hit_vehicle1',s('s13',1.05),.5,.7,rev=.5); bum(s('s13',1.05),.6)
colchon(s('s13'),s('s15'),(38,39,45),.26,.1,.4,6)
for i,q in enumerate((0.,.45,.9,1.4,1.9,2.35,2.8)): P.pon('mob_warden_heartbeat_2',s('s14',q),.75 if i%2==0 else .45,.8,0,hi=170,bus='mus')
pon('c:speech/zombie/speech_zombie_groan_4',s('s14',.75),.36,.8,.2,rev=.2,bus='voz'); pon('c:deal_damage/hurt_m/hurt_m_1',s('s14',1.9),.34,.95,-.15,rev=.2,bus='voz'); pon('c:smash_fail/metal/smash_fail_metal_1',s('s14',2.8),.22,.7,rev=.4); pon('step_cloth3',s('s14',1.3),.3,.8); pon('step_cloth4',s('s14',2.4),.3,.8)
pon('c:melee_hit_flesh/default/unarmed_hit_flesh_3',s('s14',3.5),.6,.85,rev=.3); bum(s('s14',3.5),.75); pasos(s('s14',4.35),s('s14',5.55),.2,.32); subida(s('s14',3.9),s('s14',5.86),.5); pon('damage_fallbig',s('s14',5.88),.7,.7,rev=.4); bum(s('s14',5.88),.9)
APAGA.append((s('s15',.02),s('s15',.35),.25)); P.cama('c:humming/electric',s('s15'),s('s16'),.045,.6,None,1500,fi=.2,fo=.1); pon('e:5-243036-A',s('s15',1.45),.22,1.,.35,dur=1.,fo=.3); P.pon('damage_fallbig',s('s15',3.18),.45,.5,hi=260,rev=.9,bus='solo'); campana(s('s15',3.3),39,.22,5)
P.pon('damage_fallbig',s('s16',.5),.5,.5,hi=300,rev=.9,bus='solo'); P.pon('damage_fallbig',s('s16',1.75),.62,.46,hi=340,rev=.9,bus='solo'); ticks(s('s16',.1),s('s16',3.6),.14,.5); subida(s('s16',1.9),s('s17'),.34,False)
colchon(s('s17'),s('s17',3.32),(38,44,50),.30,.1,.02,7); corazon(s('s17'),s('s17',3.2),.55,96,.5); pon('c:speech/ferals/male_scared_heavy_breathing_1',s('s17',.15),.34,.95,0,rev=.1,bus='voz'); pon('c:speech/ferals/male_scared_heavy_breathing_2',s('s17',1.9),.38,.95,0,rev=.1,bus='voz')
pon('mob_zombie_say3',s('s17',.72),.55,.62,.1,rev=.2,bus='voz'); pon('c:speech/zombie/speech_zombie_groan',s('s17',2.42),.5,.66,-.1,rev=.2,bus='voz'); subida(s('s17',1.2),s('s17',3.34),.62)
APAGA.append((s('s17',3.36),s('s17',3.62),0.)); bum(s('s17',3.62),.8,.5,2.6); pon('c:melee_hit_flesh/big_cutting/big_cutting_flesh_1',s('s17',3.72),.42,.75,rev=.5); pon('c:speech/ferals/male_scream_2',s('s17',3.66),.30,.9,.05,hi=750,rev=1.2,fo=.5,bus='voz'); colchon(s('s17',3.7),s('s19'),(38,45,51),.20,1.2,.6,4)
corazon(s('s17',4.4),s('s18',1.6),.38,54,-.45); pon('mob_zombie_infect',s('s18',1.75),.42,.55,rev=.9); inverso(s('s18',3.62),'e:5-156999-B',.55,.8,1.8,500); bum(s('s18',3.65),.7); pon('c:speech/zombie/speech_zombie_groan_2',s('s18',4.2),.5,.6,0.,rev=.5,bus='voz'); subida(s('s18',4.),s('s18',5.55),.36,False); braam(s('s18',5.58),33,.62,2.4)
# ============ 4. EL BROTE (s19-s25) ============
APAGA.append((s('s19',.0),s('s19',.25),.5)); pasos(s('s19',.1),s('s19',1.5),.42,.2,.5,.1); pon('mob_husk_idle2',s('s19',1.95),.5,.75,-.3,rev=.3,bus='voz'); bum(s('s19',2.88),.8); pon('damage_hit3',s('s19',2.9),.45,.8,rev=.3)
colchon(s('s19'),s('s21',1.9),(38,44,51),.22,.4,.05,6); pon('step_cloth1',s('s20',.4),.25,.7,.4); pon('step_cloth2',s('s20',1.),.28,.7,.25); bum(s('s20',2.),.8); pon('c:melee_hit_flesh/big_cutting/big_cutting_flesh_2',s('s20',2.02),.42,.75,rev=.4); subida(s('s20',2.4),s('s21',.72),.5)
pon('c:speech/ferals/female_scream_2',s('s21',.78),.72,1.02,0,rev=.8,fo=.4,bus='voz')                 # el grito: uno solo, y lo tapa el corte a rojo
APAGA.append((s('s21',1.76),s('s21',1.9),0.)); braam(s('s21',1.9),38,.95,2.8)
al=lee('c:environment/ambient/alarm')                                                                   # alarma lejana, solo tres veces
for q,g in((s('s21',2.5),.15),(s('s22',1.9),.10),(s('s26',.2),.07)): P.pon('c:environment/ambient/alarm',q,g,.80,dur=1.1,fo=.4,hi=1500,rev=1.)
mult=norma(sum(np.resize(estira(filt(tono(lee(n),v),250,2600),14.,.22),int(14*SR))*1. for n,v in(('c:speech/ferals/female_scream_1',.86),('c:speech/ferals/male_scream_1',.8),('e:1-30043-A',.7),('c:speech/ferals/female_scream_2',.74))))
def multitud(t0,t1,g,fi=.6,fo=.6): n=int((t1-t0)*SR); a=np.resize(mult,n); P.mete(rampa(filt(a,300,1900),fi,fo)*g,t0,-.35,'amb',.9); P.mete(rampa(filt(np.roll(a,SR*3),300,1900),fi,fo)*g,t0,.35,'amb',.9)
multitud(s('s22'),s('s23',1.1),.26,.3,.3); multitud(s('s23',2.2),s('s26'),.22,.8,.2)
BPM=112; b=60/BPM
def tambor(t0,t1,g=.6):
    i=0; t=t0
    while t<t1-.05:
        k=(1.,0.,.40,.72,0.,.50,.85,.35)[i%8]
        if k: a=tono(EX,.95+.05*(i%3))[:int(.42*SR)]; P.mete(rampa(filt(a,38,230 if k>.6 else 420,3),.002,.34)*1.5*k*g,t,(-.12,.12)[i%2],'mus',.22)
        t+=b/2; i+=1
colchon(s('s22'),s('s23',1.12),(26,38,45,51),.34,.3,.02,8); tambor(s('s22'),s('s23',1.1),1.); braam(s('s22',3.55),39,.72,2.6)
pon('mob_zombie_say1',s('s22',.8),.42,.72,-.4,rev=.4,bus='voz'); pasos(s('s22',.3),s('s22',4.6),.19,.17,-.3,.7); pon('damage_fallbig',s('s22',2.35),.5,.75,rev=.3); pon('c:deal_damage/hurt_m/hurt_m_3',s('s22',2.42),.38,.95,.1,rev=.3,bus='voz'); pon('c:speech/zombie/speech_zombie_groan_4',s('s22',5.6),.4,.72,.2,rev=.3,bus='voz')
# la maleta: todo se apaga, silbido, golpe seco y vuelve la música
subida(s('s23'),s('s23',1.14),.40,False); inverso(s('s23',1.36),'item_elytra_elytra_loop',.30,1.5,.32); APAGA.append((s('s23',1.14),s('s23',1.375),.10))
H0=s('s23',1.385); sordo(H0,.95); P.pon('c:smash_success/plastic/smash_success_plastic_1',H0,.75,.62,rev=.7,bus='solo'); P.pon('damage_hit3',H0,.7,.6,rev=.5,bus='solo'); TAPA.append((H0+.05,s('s23',1.95))); pon('mob_zombie_hurt1',s('s23',1.62),.45,.55,.1,rev=.6,bus='voz')
bum(s('s23',2.02),.7); colchon(s('s23',1.95),s('s26',.1),(26,38,45,50),.34,.2,.1,8); tambor(s('s23',2.02),s('s25',4.75),1.); pon('c:smash_fail/plastic/smash_fail_plastic_1',s('s23',2.25),.3,.7,-.3,rev=.3)
pon('mob_zombie_say2',s('s23',2.9),.5,.74,.2,rev=.3,bus='voz'); pon('c:deal_damage/hurt_m/hurt_m_4',s('s23',3.55),.34,1.,-.2,rev=.2,bus='voz'); pon('c:melee_hit_flesh/default/unarmed_hit_flesh_5',s('s23',4.31),.6,.8,rev=.3); bum(s('s23',4.31),.7); pasos(s('s23',5.05),s('s23',6.6),.2,.3,0,-.7)
braam(s('s24'),36,.80,3.); pon('c:speech/zombie/speech_zombie_groan_1',s('s24',1.4),.40,.68,-.4,rev=.6,bus='voz'); pon('mob_zombie_villager_say1',s('s24',2.7),.36,.60,.4,rev=.6,bus='voz')
braam(s('s25'),33,.72,2.4); pasos(s('s25',.1),s('s25',2.0),.2,.42,0,0,'wood',.7); pon('damage_fallbig',s('s25',2.2),.5,.8,rev=.2); pasos(s('s25',2.9),s('s25',4.8),.17,.5,0,0,'wood',.7); pon('mob_zombie_say3',s('s25',2.65),.6,.8,0.,rev=.3,bus='voz'); subida(s('s25',2.2),s('s26',.42),.62)
# ============ 5. LA CABINA (s26-s28) ============
APAGA.append((s('s26',.02),s('s26',.44),.15))
for i,q in enumerate((.45,1.05,1.6,2.05,2.5,2.9,3.3)):
    g=.55+.075*i; P.mete(rampa(filt(tono(lee('mob_zombie_metal%d'%(i%3+1)),.62-.015*i),45,1800),0,.05)*g,s('s26',q),0,'solo',1.); P.mete(rampa(filt(tono(EX,.8)[:SR],30,170),.002,.7)*1.3*g,s('s26',q),0,'solo',.4)
colchon(s('s26',.5),s('s27',.1),(38,39,44),.22,2.5,.02,6); pon('c:speech/ferals/male_scared_heavy_breathing_1',s('s26',1.75),.22,1.05,.2,bus='voz'); subida(s('s26',1.6),s('s27',.06),.45)
bum(s('s27',.12),1.25,.6,2.4); pon('c:smash_success/metal/smash_success_metal_1',s('s27',.10),.75,.62,rev=.8); pon('mob_zombie_woodbreak',s('s27',.08),.6,.6,rev=.5); pon('mob_irongolem_damage1',s('s27',.12),.4,.6,rev=.5); pon('mob_zombie_say1',s('s27',.5),.8,.85,0.,rev=.4,bus='voz')
colchon(s('s27',.1),s('s29'),(26,38,44,51),.32,.05,.05,8); bum(s('s28',.75),.8); pon('c:deal_damage/hurt_m/hurt_m_2',s('s28',.8),.42,.85,-.2,rev=.3,bus='voz'); corazon(s('s28',1.),s('s28',3.6),.42,104,.3); braam(s('s28',3.7),31,.85,3.); pon('c:speech/zombie/speech_zombie_groan_2',s('s28',2.2),.34,.75,.2,rev=.3,bus='voz')
P.cama(AV,s('s28',3.8),s('s29',.05),.6,1.15,60,2200,fi=2.4,fo=.05); subida(s('s28',4.2),s('s29',.68),.65)
# ============ 6. LA CAÍDA (s29-s32) ============
P.cama('e:2-160888-A',s('s29'),s('s30'),.55,1.,60,4200,fi=.2,fo=.1); P.cama(JET,s('s29'),s('s30'),.6,1.15,60,5000,fi=.1,fo=.1); bum(s('s29',.7),1.2,.7,2.2); pon('random_explode3',s('s29',.7),.7,.7,.2,rev=.3); P.cama('e:5-186924-A',s('s29',.75),s('s30'),.28,1.,80,2600,fi=.3,fo=.1); colchon(s('s29'),s('s32',2.),(26,33,38,44),.36,.2,.02,8); braam(s('s29',2.6),29,.6,2.6)
P.cama('item_elytra_elytra_loop',s('s30'),s('s31'),.75,1.,100,3200,fi=.15,fo=.1); P.cama(AV,s('s30'),s('s31'),.6,1.25,40,1200,fi=.1,fo=.1); multitud(s('s30'),s('s31',.2),.46,.2,.2); tambor(s('s30',.1),s('s31'),1.15); pon('c:smash_fail/metal/smash_fail_metal_3',s('s30',1.1),.34,.6,-.4,rev=.4); pon('e:4-204777-A',s('s30',2.4),.18,.9,.3,dur=1.6,fo=.6,rev=.3); pon('c:smash_fail/metal/smash_fail_metal_4',s('s30',3.5),.38,.55,.4,rev=.4)
P.cama('e:2-160888-A',s('s31'),s('s32',2.05),.85,1.12,60,4500,fi=.1,fo=.02,env=[(s('s31'),.6),(s('s32',2.),1.7)]); P.cama('e:4-251959-A',s('s31'),s('s32',2.05),.55,1.,60,5000,fi=.3,fo=.02,env=[(s('s31'),.5),(s('s32',2.0),1.5)]); braam(s('s31',.05),26,.7,3.2); subida(s('s31',.6),s('s32',2.05),.9)
APAGA.append((s('s32',2.04),s('s32',2.155),0.)); H1=s('s32',2.16); bum(H1,1.5,.5,2.); P.pon('c:explosion/huge/explosion_huge_2',H1,.8,.85,rev=.5); P.cama('e:3-103401-C',H1,s('s32',3.6),.38,.45,None,1600,fi=.02,fo=.8); P.pon('c:smash_success/metal/smash_success_metal_1',H1+.1,.5,.5,-.2,rev=.6)
bum(s('s32',2.76),1.8,.45,3.6); P.pon('c:explosion/huge/explosion_huge_1',s('s32',2.76),1.2,.75,rev=.9); P.pon('random_explode4',s('s32',2.78),.7,.5,rev=.7); P.pon('e:4-204777-B',s('s32',2.95),.24,.85,-.2,dur=2.2,fo=1.2,rev=.6)
# ============ 7. SILENCIO Y AMANECER (s33-s37) ============
pit=filt(tono(estira(CAM,9.,.6),3.4),2200,5200); pit=norma(pit)[:int(2.6*SR)]; pit=np.resize(pit,int(5.2*SR)); P.mete(rampa(pit,.8,3.4)*.045,s('s32',3.4),0,'mus',.2)      # pitido en los oídos
corazon(s('s32',4.3),s('s33',5.8),.38,50,-.1); colchon(s('s33',.6),s('s37',.4),(38,45,50,54,57),.36,4.5,2.5,5,.03); campana(s('s33',1.),50,.24,8); campana(s('s34',.2),45,.18,8,-.3); campana(s('s35',.2),54,.16,8,.3); campana(s('s36',.2),50,.18,8); campana(s('s36',7.6),57,.16,7,.2)
F0=s('s33',.8); FI=s('s38'); P.cama('e:1-17808-A',F0,FI,.36,1.,150,5000,fi=3,fo=.5); P.cama('e:5-179496-A',F0,FI,.34,.9,80,1300,fi=3,fo=.6)
for n_,q,v in(('c:speech/ferals/male_heavy_breathing_1',s('s34',.6),.85),('c:deal_damage/hurt_m/hurt_m_2',s('s34',4.7),.8),('c:deal_damage/hurt_m/hurt_m_3',s('s35',3.1),.88),('c:speech/ferals/male_heavy_breathing_1',s('s36',2.6),.78),('c:deal_damage/hurt_m/hurt_m_1',s('s36',4.7),.8)): pon(n_,q,.34,v,0.,rev=.25,bus='voz')
pon('damage_fallbig',s('s34',4.75),.30,.7,hi=700); pon('step_grass2',s('s34',2.3),.25,.7); pon('step_grass2',s('s34',7.2),.25,.65); pon('step_cloth2',s('s35',3.6),.22,.75); pon('damage_fallbig',s('s36',4.75),.30,.66,hi=700); pon('step_sand1',s('s36',7.5),.28,.7); pon('step_sand1',s('s36',8.5),.28,.66)
colchon(s('s37'),s('s37',4.5),(26,38,44,51),.36,1.6,.1,8); pon('c:speech/zombie/speech_zombie_groan',s('s37',.6),.42,.55,-.2,rev=.8,bus='voz'); pon('mob_husk_idle1',s('s37',2.),.42,.55,.25,rev=.8,bus='voz'); subida(s('s37',1.2),s('s37',4.52),.62); APAGA.append((s('s37',4.53),s('s38',.35),0.))
# ============ 8. FINAL: COPIXTS CO. / BIOHAZARD ============
X=lambda q:s('s38',q); colchon(X(.3),X(5.1),(38,45,50),.22,1.8,.05,5)
for i,(q,nt) in enumerate(((1.17,50),(1.69,57),(2.21,62))): campana(X(q),nt,.30,5,(-.25,.25,0)[i],'solo'); P.mete(rampa(filt(tono(EX,1.1)[:int(.5*SR)],40,240),.002,.4)*.75,X(q),0,'solo',.6)
inverso(X(3.4),'item_elytra_elytra_loop',.16,1.2,1.); campana(X(3.42),38,.42,6,0,'solo'); bum(X(3.42),.45,.6,1.8,'solo')
subida(X(3.7),X(5.2),.62); APAGA.append((X(5.2),X(5.34),0.)); sordo(X(5.35),1.45,1.0); APAGA.append((X(6.38),X(6.54),.12)); sordo(X(6.55),1.6,2.0); colchon(X(5.4),TOT,(26,38,45),.30,.05,2.6,7); corazon(X(7.6),X(9.6),.30,56,-.1); campana(X(6.6),38,.30,4,0,'solo')
# ============ mezcla ============
def curva(L,base=1.,ra=.012):
    c=np.full(P.n,base)
    for a,b_,v in L: i,j=int(a*SR),int(b_*SR); k=int(ra*SR); c[i:j]=np.minimum(c[i:j],v); c[max(0,i-k):i]=np.minimum(c[max(0,i-k):i],np.linspace(1,v,k)[-len(c[max(0,i-k):i]):]); m=len(c[j:j+k]); c[j:j+k]=np.minimum(c[j:j+k],np.linspace(v,1,k)[:m])
    return c
L_=int(3.4*SR); ir=np.stack([rn.normal(0,1,L_)*(np.exp(-np.arange(L_)/SR*2.1)*.6+np.exp(-np.arange(L_)/SR*7)) for _ in(0,1)],1); ir[:int(.018*SR)]*=.2; ir=np.stack([filt(ir[:,k],120,3600) for k in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(P.rv,ir[:,k])[:P.n] for k in(0,1)],1); ap=curva(APAGA); apw=curva([(a,b_,max(v,.0)) for a,b_,v in APAGA],1.,.05)
B=P.b; m=(B['amb']*.60+B['fx']*.86+B['voz']*.92+B['mus']*.80)
for a,b_ in TAPA:                       # bajo el agua
    i,j=int(a*SR),int(b_*SR); q=np.stack([filt(m[:,c],25,240) for c in(0,1)],1); w=np.zeros(P.n); w[i:j]=1; w=np.convolve(w,np.ones(1500)/1500,'same')[:,None]; m=m*(1-w)+q*w*.9
m=m*ap[:,None]+B['solo']*.85+wet*.34*apw[:,None]; m=np.stack([filt(m[:,i],28,None)-.52*filt(m[:,i],None,115)+.22*filt(m[:,i],1500,6500) for i in(0,1)],1)      # menos subgrave y más presencia: que se entienda en celular
e=np.sqrt(np.convolve((m**2).mean(1),np.ones(int(.05*SR))/int(.05*SR),'same')); g=np.minimum(1,(.42/np.maximum(e,1e-6))**.55); g=np.convolve(g,np.ones(2400)/2400,'same'); m*=g[:,None]      # compresor suave
m=np.tanh(m*1.05)*.93; f=int(1.*SR); m[-f:]*=np.linspace(1,0,f)[:,None]
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-15.5:TP=-1.5:LRA=20','-ar',str(SR),'mezcla.wav'],input=m.astype('<f4').tobytes(),check=True)
json.dump(USO,open('usados.json','w'),indent=1); print('total',round(TOT,2),len(USO),'grabaciones'); print({k:v for k,v in CU.items() if len(v)>2})
print('gritos:',{k:v for k,v in CU.items() if 'scream' in k})
