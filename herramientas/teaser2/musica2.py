# Música original del teaser (compuesta para este video): Re menor, 120 por minuto. Instrumentos reales de dominio público.
from orq import *; from plan import s as T_,INI
D=60.; n_=int(D*SR); BUS={k:np.zeros((n_+SR*6,2),'f4') for k in('cu','me','pe','so')}; r=random.Random(11)
PAN=dict(vi=-.45,va=.15,ce=.35,cb=.5,ho=-.3,tr=.2,tb=.35,tu=.1,pe=0)
def pon(a,t,p=0.,g=1.,b='cu'):
    i=int(max(0,t)*SR); L,R=np.cos((p+1)*np.pi/4)*1.25,np.sin((p+1)*np.pi/4)*1.25; e=min(len(BUS[b]),i+len(a)); 
    if e>i: m=a[:e-i].mean(1,keepdims=True); BUS[b][i:e]+=(a[:e-i]*.5+m*.5)*np.array([L,R],'f4')*g
hu=lambda x=.008:r.uniform(-x,x)
def acorde(I,Ns,t,d,g,v,p,b,at=.06,re_=.35):
    for m in Ns: pon(I.nota(m,d,1,v,at,re_),t+hu(),p+r.uniform(-.08,.08),g,b)
def crece(I,Ns,t,d,g0,g1,v,p,b,re_=.05,vb=.0):
    for m in Ns:
        a=I.nota(m,d,1,v,.15,re_); a*=(np.linspace(g0**.5,g1**.5,len(a))**2)[:,None]; pon(a,t,p,1,b)
def larga(I,m,t,d,g,v,p,b,at=.4,re_=.8,tr=3.2):
    """nota más larga que la grabación: encadena arcos con cruce"""
    x=t
    while x<t+d-.05: q=min(tr,t+d-x); pon(I.nota(m,q+.5,1,v,at if x==t else .5,.6 if x+q<t+d-.05 else re_),x,p,g,b); x+=q
P=VS+'Percussion/'; BD=[wav(f'{P}BDrumNewhit_v7_rr{i}_Sum.wav') for i in(1,2)]; BF=wav(VS+'VSCO 1 Percussion/drums/bass/bdrum_fff_1.wav'); BF2=wav(VS+'VSCO 1 Percussion/drums/bass/bdrum_fff_2.wav')
SN=[wav(f'{P}Snare2-HitSN_v{v}_rr{i}_Sum.wav') for v in(7,9) for i in(1,2)]; SNr=wav(P+'Snare2-rollSN_v5_rr1_Sum.wav'); CR=wav(P+'cymbal-crash1_ff_rr1.wav'); CR2=wav(P+'cymbal-crash1_ff_rr2.wav'); SC=wav(P+'susCymb1-cresc-Long_v1.wav'); SCm=wav(P+'susCymb1-cresc-Median_v1.wav'); SCs=wav(P+'susCymb1-cresc-Short_v1.wav'); GO=wav(P+'gongHit_fff.wav'); GF=wav(P+'gongHit_f.wav'); GS=wav(P+'gongscrape_mf.wav'); BOW=[wav(P+f'susCymb1-bow-{i}.wav') for i in(1,2,3,4)]; ANV=wav(P+'Anvil_Hit1_v3_Sum.wav'); BRK=wav(P+'BrakeDrum1_Hammer_v3_Sum.wav'); RUB=[wav(P+f'bassdrum_rub{i}_v1.wav') for i in(1,2,3,4)]
TOM=[wav(f) for f in sorted(glob.glob(VS+'Percussion/Tumba-HitN_v3*')+glob.glob(VS+'Percussion/Quinto-HitN_v3*')+glob.glob(VC+'Membranophones/Struck Membranophones/Tom 1/Stick/TomH_HitS_v[34]*'))]; print('toms',len(TOM))
ROL=wav(VC+'Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_roll_ff.wav'); BCR=wav(VC+'Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_cresc_med.wav')
TB_=sorted(glob.glob(VC+'Idiophones/Struck Idiophones/Tubular Bells 1/*.wav'))
def recorta(a,d,re_=.05): a=a[:int(d*SR)].copy(); k=min(len(a),int(re_*SR)); a[-k:]*=np.linspace(1,0,k)[:,None]**1.4; return a
def golpe(t,g=1.,cola=2.2,gong=0.,crash=0.):
    """golpe grande: bombos reales a tres alturas, timbal y metal"""
    pon(recorta(vel(BF,.62),cola,cola*.7),t,0,1.0*g,'pe'); pon(recorta(vel(BD[0],.80),1.4,.9),t,-.1,.95*g,'pe'); pon(recorta(BD[1],.9,.6),t,.1,.7*g,'pe'); pon(timbal(N('D2'),1),t,0,.55*g,'pe')
    x=recorta(filt(vel(BF2,.36),24,95),cola*1.2,cola); pon(x/np.abs(x).max(),t,0,.62*g,'pe')
    if gong: pon(recorta(vel(GO,.8),5,3.5),t,-.2,.38*gong,'pe')
    if crash: pon(CR,t,.3,.34*crash,'pe'); pon(CR2,t+.004,-.35,.30*crash,'pe')
def braam(t,m,d=2.2,g=1.,sube=0):
    """metales graves todos juntos, al máximo"""
    for I,ns,p,q in((TUl,(m,),.1,.9),(TBl,(m+12,m+12,m+19 if False else m+12),.3,.62),(TBl,(m+7+12,),-.3,.36),(HOl,(m+12,m+24),-.4,.5),(CBl,(m,),.4,.75),(CEl,(m+12,),.3,.6)):
        for x in ns: a=I.nota(x,min(d,2.6),1,1.,.012,d*.45); k=np.exp(-np.arange(len(a))/SR/(d*.75))[:,None]; b=np.tanh(a*k*2.6)*.62; pon(b,t+hu(.005),p,q*g,'me')
def redoble(t0,t1,g0=.1,g1=1.,paso=.0625):
    t=t0
    while t<t1-.01: k=(t-t0)/(t1-t0); pon(SN[r.randrange(4)],t+hu(.003),r.uniform(-.2,.2),(g0+(g1-g0)*k**1.7)*.5,'pe'); t+=paso
def sube(a,t1,g=1.,b='pe',p=0.):
    """termina justo en t1"""
    k=np.argmax(np.convolve(np.abs(a).max(1),np.ones(2400)/2400,'same')); pon(recorta(a[:k+1200],(k+1200)/SR,.04),t1-k/SR,p,g,b)
Q=.125      # semicorchea
def ostinato(t0,t1,pat,I,g,p,b,v=.95,ac=(1,.55,.7,.55),d=.16,oct_=0,cre=None,paso=Q):
    k=0; t=t0
    while t<t1-.01:
        m=pat(t) if callable(pat) else pat; m=m[k%len(m)]
        if m is not None: h=1 if cre is None else cre[0]+(cre[1]-cre[0])*(t-t0)/(t1-t0); pon(I.nota(m+oct_,d,1,v if ac[k%4]>.8 else .6,0,.09),t+hu(.004),p,g*ac[k%4]*h*r.uniform(.92,1.06),b)
        k+=1; t=t0+k*paso
# acordes (raíz del bajo, notas del metal/cuerda)
AC=dict(Dm=('D2',('D3','A3','D4','F4')),Bb=('Bb1',('D3','Bb3','D4','F4')),F=('F1',('C3','A3','C4','F4')),C=('C2',('C3','G3','C4','E4')),Gm=('G1',('D3','Bb3','D4','G4')),A=('A1',('C#3','A3','C#4','E4')),As=('A1',('D3','A3','D4','E4')))
def N2(x): return N(x.replace('Bb','A#').replace('Eb','D#'))
def raiz(c): return N2(AC[c][0])
def notas(c): return [N2(x) for x in AC[c][1]]
# ---------------- 0. GANCHO (0-4) ----------------
golpe(0,1.1,2.,.5,.8); braam(0,N('D1')+12,2.4,1.)
crece(VIt,(N('A4'),N2('Bb4'),N('E5')),0.02,2.72,.10,.62,1.,-.4,'cu'); crece(VAt,(N('D4'),N('D#4')),0.02,2.72,.12,.6,1.,.2,'cu'); crece(CEt,(N('D2'),N('A2')),0.02,2.72,.2,.7,1.,.3,'cu')
ostinato(.0,2.72,[N('D2'),N('D2'),N('D#2'),N('D2')],CEs,.75,.35,'cu',cre=(.7,1.2)); ostinato(.0,2.72,[N('D2')],CBs,.6,.5,'cu',cre=(.7,1.2),paso=.25)
for i in range(11): pon(TOM[i%4],i*.25,(-.4,.4)[i%2],.40+.03*i,'pe'); i%2==0 and pon(timbal(N('D2')),i*.25,0,.35+.03*i,'pe')
for t,g in((.92,.8),(1.42,.7),(1.98,.95)): golpe(t,g,1.2)
sube(SCm,2.74,.75); golpe(2.76,1.25,1.9,.0,0)
pon(recorta(BOW[1],1.9,1.2),2.85,.3,.10,'so'); larga(VIl,N('A5'),2.8,1.3,.05,.2,-.3,'cu',.3,.5)
# ---------------- 1. DÍA 1 (4-13) ----------------
MOT=[('D4',0,.75),('E4',.75,.25),('F4',1.,1.),('A4',2.,1.),('G4',3.,.45)]     # tema del evento
def tema(t0,I,g,v,p,oct_=0,k=1.,b='me',at=.05): [pon(I.nota(N(n)+oct_,d*k,1,v,at,.22),t0+x*k,p,g,b) for n,x,d in MOT]
for c,t,d in(('Dm',4.0,2.0),('Bb',6.0,1.5)):
    larga(CBl,raiz(c),t,d,.42,.5,.45,'cu',.25,.4); larga(CEl,raiz(c)+12,t,d,.36,.5,.3,'cu',.3,.4); [larga(VAl,m,t,d,.20,.5,.1,'cu',.35,.4) for m in notas(c)[1:3]]; [larga(VIl,m+12,t,d,.16,.5,-.35,'cu',.4,.4) for m in notas(c)[2:]]
tema(4.25,HOl,.55,.6,-.3); pon(recorta(vel(GF,.9),3.5,2.5),4.0,-.2,.16,'pe'); pon(timbal(N('D2'),1),4.0,0,.35,'pe'); pon(timbal(N2('Bb1'),1),6.0,0,.4,'pe'); sube(SC,7.5,.55); redoble(6.75,7.5,.03,.5)
# el cofre: un golpe seco y arranca el pulso
golpe(7.5,.7,.6); [pon(BRK,t,.2,.10,'pe') for t in(7.68,7.80)]; golpe(8.0,.75,1.0,0,.4)
arD=[N(x) for x in('D3','D3','A3','D3','F3','D3','A3','E3')]; arB=[N2(x) for x in('D3','D3','Bb3','D3','F3','D3','Bb3','F3')]; arF=[N(x) for x in('C3','C3','A3','C3','F3','C3','A3','F3')]; arC=[N(x) for x in('C3','C3','G3','C3','E3','C3','G3','E3')]; arG=[N2(x) for x in('D3','D3','Bb3','D3','G3','D3','Bb3','G3')]; arA=[N(x) for x in('C#3','C#3','A3','C#3','E3','C#3','A3','E3')]
AR=dict(Dm=arD,Bb=arB,F=arF,C=arC,Gm=arG,A=arA,As=arD)
def tramo(L,g=1.,bat=1,vio=1,met=1.,crash=1,bajo=1.):
    """bloque completo de orquesta: [(acorde, inicio, fin)]"""
    for i,(c,a,b) in enumerate(L):
        R=raiz(c); ostinato(a,b,AR[c],CEs,.62*g,.3,'cu'); ostinato(a,b,AR[c],VAs,.42*g,.0,'cu',oct_=12); ostinato(a,b,[R,None,R,R],CBs,.72*g*bajo,.45,'cu',ac=(1,.8,.8,.8))
        if vio: ostinato(a,b,AR[c],VIs,.40*g,-.45,'cu',oct_=24)
        if met: 
            d=b-a; acorde(TUl,(R,),a,min(d,2.)*.9,.52*g*met,.95,.1,'me',.02,.25); acorde(TBl,notas(c)[:2],a,min(d,2.)*.9,.34*g*met,.95,.3,'me',.02,.25); acorde(HOl,notas(c)[1:],a,min(d,2.)*.95,.25*g*met,.9,-.35,'me',.03,.3)
            [pon(TBs.nota(m,.2,1,.95,0,.1),a+x,.3,.30*g*met,'me') for x in(.75,1.5,1.75) if a+x<b-.05 for m in notas(c)[:3]]
        if crash and i%2==0: pon(CR if i%4==0 else CR2,a,(-.3,.3)[i%4//2],.24*g*crash,'pe')
        if bat:
            t=a; k=0
            while t<b-.01:
                q=k%16
                if q in(0,3,6,10,12): pon(recorta(vel(BD[k%2],.92),.8,.5),t+hu(.003),0,(.78 if q in(0,6,12) else .55)*g*bat,'pe'); q in(0,6) and pon(recorta(vel(BF,.7),.9,.7),t,0,.5*g*bat,'pe')
                if q in(4,12): pon(SN[2+k%2],t+hu(.003),.05,.62*g*bat,'pe'); pon(TOM[k%4],t,.2,.4*g*bat,'pe')
                if q in(2,7,9,14,15): pon(TOM[(k*3)%4],t+hu(.004),(-.45,.45)[k%2],.34*g*bat,'pe')
                if q in(0,8): pon(timbal(R if R>=38 else R+12),t,0,.42*g*bat,'pe')
                k+=1; t=a+k*Q
tramo([('Dm',8.0,10.0)],.55,.55,0,.0,0); tramo([('Bb',10.,11.),('F',11.,12.),('C',12.,13.)],.82,.9,1,.8,1); tema(10.,HOs,.0,.8,-.3)
[pon(TRl.nota(N(n),d,1,.8,.03,.2),t,.2,.26,'me') for n,t,d in(('D5',10.,.7),('F5',10.75,.7),('E5',11.5,.45),('F5',12.,.45),('G5',12.5,.45))]; [pon(HOl.nota(N(n),d,1,.9,.03,.2),t,-.35,.34,'me') for n,t,d in(('D4',10.,.7),('F4',10.75,.7),('E4',11.5,.45),('F4',12.,.45),('G4',12.5,.45))]
sube(SCs,13.0,.4); golpe(13.02,1.0,2.6,.35,0)
# ---------------- 2. NO HABLES (13-20) ----------------
larga(CBl,N('D1')+12,13.1,4.2,.30,.2,.4,'cu',.8,.3); larga(CEl,N('D#2'),14.3,3.0,.10,.2,.3,'cu',1.2,.2); pon(recorta(RUB[0],2.5,1.),13.6,-.3,.20,'so'); pon(recorta(BOW[0],2.6,1.2),14.2,.4,.09,'so'); pon(recorta(BOW[2],2.2,.8),15.0,-.4,.10,'so')
crece(VIt,(N('G#5'),N('A5')),14.8,1.28,.01,.16,.3,-.3,'cu'); crece(VAt,(N('D#5'),),15.0,1.08,.01,.12,.3,.2,'cu')
X=13+3.02
golpe(X,.95,1.4,.2,0); acorde(VIt,(N('G#5'),N('A5'),N('D6')),X,.55,.34,1.,-.3,'cu',.0,.12); acorde(VAs,(N('D#5'),N('E5')),X,.2,.5,1.,.1,'cu',0,.1); braam(X,N('D#2'),1.1,.55); crece(CEt,(N('D#2'),N('E2')),X+.05,.58,.1,.6,1.,.3,'cu'); crece(VIt,(N('A5'),N2('Bb5'),N('E6')),X+.05,.58,.08,.6,1.,-.3,'cu')
X=13+3.66; golpe(X,1.3,1.6,.5,.9); braam(X,N('D1')+12,1.5,1.); acorde(VIl,(N('G#5'),N('A5'),N2('Bb5'),N('E6')),X,.6,.35,1.,-.3,'cu',.0,.2); acorde(TRs,(N('G#4'),N('A4'),N('D#5')),X,.3,.5,1.,.2,'me',0,.2); acorde(HOl,(N('D#3'),N('E3'),N('A3')),X,.6,.4,1.,-.3,'me',.0,.2)
ostinato(17.0,19.4,[N('D2'),N('D#2')],CEs,.55,.3,'cu',cre=(1,.45)); pon(recorta(ROL,2.2,.9),17.3,0,.42,'pe'); [pon(CEl.nota(N(n),.7,1,.9,.05,.3),t,.3,.34,'cu') for n,t in(('G#2',17.5),('F2',18.1),('D#2',18.7))]; crece(VAt,(N('D#4'),N('A4')),17.5,1.9,.25,.04,.8,.1,'cu',.3); golpe(17.52,.7,1.)
pon(recorta(GS,.9,.1)[::-1].copy(),19.08,-.2,.30,'so'); sube(BCR,19.98,.7)
# ---------------- 3. DÍA 2 (20-32) ----------------
golpe(20.0,1.35,2.8,.6,1.); braam(20.0,N('D1')+12,2.6,1.05)
tramo([('Dm',20.,22.),('Bb',22.,24.),('Gm',24.,25.5),('A',25.5,26.45)],1.,1.,1,.9,1)
ML=[('D5',20.,1.),('F5',21.,.5),('E5',21.5,.5),('D5',22.,1.),('A#4',23.,.5),('D5',23.5,.5),('G5',24.,.75),('F5',24.75,.75),('E5',25.5,.9)]
for n,t,d in ML: pon(TRl.nota(N(n),d,1,1.,.02,.15),t,.2,.34,'me'); pon(HOl.nota(N(n)-12,d,1,1.,.03,.2),t,-.35,.42,'me'); pon(VIl.nota(N(n)+12,d,1,1.,.03,.2),t,-.45,.30,'cu'); pon(VIl.nota(N(n),d,1,1.,.03,.2),t,-.3,.26,'cu')
redoble(25.5,26.42,.2,.9)
# explosión a cámara lenta: todo se detiene y solo queda la cola
X=25.5+.96; golpe(X,1.5,3.4,.7,1.); larga(CBl,N('D1')+12,X+.1,1.9,.34,.6,.4,'cu',.1,.4); [larga(VIl,N(n),X+.2,1.75,.13,.3,-.3,'cu',.5,.3) for n in('A5','D6')]; pon(recorta(BOW[3],1.8,.9),X+.25,.3,.12,'so'); sube(SCm,28.5,.6)
# el mutante: tres pisadas y el rugido
Y=28.5; golpe(Y,1.0,1.2,0,.5); ostinato(Y,Y+2.28,[N('D2'),N('D2'),N('D#2'),N('D2')],CEs,.60,.3,'cu'); ostinato(Y,Y+2.28,[N('D2'),None],CBs,.62,.45,'cu')
for i,q in enumerate((.38,.92,1.46)): golpe(Y+q,1.1+.12*i,1.3,0,0); braam(Y+q,(N('D1')+12,N('D#1')+12,N('F1'))[i],.75,.85)
braam(Y+1.62,N('F#1'),1.,.9); crece(VIt,(N('A5'),N2('Bb5')),Y+.4,1.9,.05,.5,1.,-.3,'cu'); golpe(Y+2.30,1.45,2.2,.6,1.); braam(Y+2.30,N('D1')+12,1.6,1.1); redoble(Y+2.5,31.94,.1,.8); crece(TBl,(N('D3'),N('G#3')),Y+2.45,1.02,.1,.6,1.,.3,'me'); sube(SCs,31.97,.7)
# ---------------- 4. DÍA 3 (32-42.5) ----------------
golpe(32.02,1.1,3.6,.7,0); pon(recorta(vel(wav(TB_[0]),.5),5,3.),32.05,.2,.0,'so')
larga(CBl,N('D1')+12,32.3,6.4,.30,.4,.4,'cu',.8,.8); larga(CEl,N('A2'),32.8,5.8,.16,.3,.3,'cu',1.,.8)
CH=Inst(S_+'Cello Section/susvib/*.wav')
for n,t,d in(('A3',32.75,1.2),('F3',34.,.5),('E3',34.5,.5),('D3',35.,1.4),('D3',36.5,.5),('E3',37.,.5),('F3',37.5,.9)): pon(CH.nota(N(n),d,1,.6,.12,.45),t,.2,.42,'cu'); pon(VAl.nota(N(n)+12,d,1,.4,.15,.5),t,-.1,.14,'cu')
pon(timbal(N('D2'),1),35.5,0,.4,'pe')
for q,g in((1.42,.45),(1.62,.55),(1.95,.75)): pon(recorta(vel(BD[0],.8),.9,.6),35.5+q,0,.6*g*1.6,'pe'); acorde(VIt,(N('G#5'),N('A5')),35.5+q,.18,.22*g,.8,-.3,'cu',0,.2)
sube(RUB[2],38.4,.25,'so')
# FALTAS TÚ: el tema del comienzo vuelve bajito y crece hasta la carga
for c,t,d in(('Bb',38.5,1.),('F',39.5,1.),('C',40.5,1.),('As',41.5,.5),('A',42.,.5)):
    k=(t-38.5)/4; larga(CBl,raiz(c),t,d,.34+.2*k,.4+.4*k,.45,'cu',.12,.3); larga(CEl,raiz(c)+12,t,d,.34+.15*k,.5+.4*k,.3,'cu',.12,.3); [larga(VAl,m,t,d,.18+.12*k,.5+.4*k,.1,'cu',.15,.3) for m in notas(c)[1:3]]; [larga(VIl,m+12,t,d,.15+.14*k,.5+.4*k,-.35,'cu',.15,.3) for m in notas(c)[2:]]
[pon(HOl.nota(N(n),d,1,v,.05,.3),t,-.3,g,'me') for n,t,d,v,g in(('D4',38.5,.7,.5,.40),('E4',39.25,.25,.5,.40),('F4',39.5,.95,.6,.46),('G4',40.5,.95,.8,.52),('A4',41.5,.95,.95,.60))]
ostinato(40.5,42.47,lambda t:arC if t<41.5 else arA if t>=42 else arD,CEs,.5,.3,'cu',cre=(.4,1.3)); ostinato(41.5,42.47,lambda t:arA if t>=42 else arD,VIs,.42,-.4,'cu',oct_=24,cre=(.5,1.2)); redoble(40.75,42.47,.04,.95); sube(SC,42.5,.7); [pon(timbal(N('A2')-12+12),t,0,.2+.10*i,'pe') for i,t in enumerate((41.5,41.75,42.,42.125,42.25,42.375))]
# ---------------- 5. LA CARGA (42.5-47) ----------------
golpe(42.5,1.4,2.4,.6,1.2); tramo([('Dm',42.5,43.5),('Bb',43.5,44.5),('F',44.5,45.5),('C',45.5,46.25),('A',46.25,46.98)],1.12,1.15,1,1.05,1); golpe(44.5,1.,1.4,0,.8)
ML=[('D5',42.5,.55),('E5',43.06,.18),('F5',43.25,.7),('D5',44.,.45),('A5',44.5,.7),('G5',45.25,.22),('G5',45.5,.7),('A5',46.25,.72)]
for n,t,d in ML: [pon(TRl.nota(N(n)+x,d,1,1.,.015,.15),t+hu(),p,g,'me') for x,p,g in((0,.2,.44),(-12,.35,.30))]; pon(HOl.nota(N(n)-12,d,1,1.,.02,.2),t,-.35,.54,'me'); pon(VIl.nota(N(n)+12,d,1,1.,.02,.2),t,-.45,.38,'cu'); pon(VIl.nota(N(n),d,1,1.,.02,.2),t,-.3,.32,'cu'); pon(VAl.nota(N(n)-12,d,1,1.,.02,.2),t,.1,.3,'cu')
redoble(46.25,46.97,.35,1.1); sube(SCm,46.99,.8)
CORTA=[(2.70,2.75,0),(19.45,19.98,.15),(46.985,47.48,.05)]
# ---------------- 6. FINAL (47.5-60) ----------------
Z=47.5; golpe(Z,1.6,3.8,.9,1.1); braam(Z,N('D1')+12,3.0,1.15); [larga(VIl,N(n),Z,3.4,.17,.8,-.35,'cu',.02,.5) for n in('D5','A5')]; [larga(VAl,N(n),Z,3.4,.2,.8,.1,'cu',.02,.5) for n in('F4','A4')]
for q in(1.,1.5,2.): pon(recorta(vel(BD[0],.85),1.,.7),Z+q,0,.65,'pe'); pon(timbal(N('D2')),Z+q,0,.4,'pe')
Z1=Z+3.55+.45; golpe(Z1,1.2,2.6,.35,.7); braam(Z1,N2('Bb1'),2.2,.7); [larga(VIl,N(n),Z1-.4,2.9,.17,.7,-.35,'cu',.3,.4) for n in('D5','F5')]; [larga(VAl,N2(n),Z1-.4,2.9,.18,.7,.1,'cu',.3,.4) for n in('Bb4','F4')]; pon(recorta(vel(BD[0],.85),1.,.7),Z+4.8,0,.5,'pe'); sube(SCm,Z+6.63,.45)
Z2=Z+6.65; golpe(Z2,1.35,3.,.5,.9); braam(Z2,N('F1')+0,2.,.6)
tramo([('F',Z2,Z2+1.4),('C',Z2+1.4,Z2+2.8),('Dm',Z2+2.8,Z2+4.2),('Bb',Z2+4.2,Z2+4.85)],.62,.62,1,.55,.6)
[pon(HOl.nota(N(n),d,1,.85,.04,.3),Z2+t,-.3,.42,'me') for n,t,d in(('A4',0,1.2),('G4',1.4,1.2),('F4',2.8,.65),('G4',3.5,.65),('A4',4.2,.6))]; [pon(VIl.nota(N(n)+12,d,1,.85,.04,.3),Z2+t,-.4,.26,'cu') for n,t,d in(('A4',0,1.2),('G4',1.4,1.2),('F4',2.8,.65),('G4',3.5,.65),('A4',4.2,.6))]; golpe(Z+9.,.9,1.2,0,.3)
CORTA.append((Z+11.52,59.5,.12)); golpe(59.5,1.2,.6)
crece(VIt,(N('A5'),N2('Bb5'),N('E6')),59.5,.5,.4,.7,1.,-.3,'cu',.01)
# ============ mezcla ============
def reverb(d,hi,lo,sem):
    q=np.random.default_rng(sem); n=int(d*SR*1.6); a=q.normal(0,1,(n,2))*np.exp(-np.arange(n)/SR*6.9/d)[:,None]; a[:int(.018*SR)]*=0; a=filt(a,lo,hi); return (a/np.sqrt((a**2).sum(0))).astype('f4')
def conv(a,h): return np.stack([fftconvolve(a[:,c],h[:,c])[:len(a)] for c in(0,1)],1)
SALA=reverb(2.3,5200,180,2)
G=dict(cu=1.45,me=1.05,pe=.86,so=1.25); RV=dict(cu=.42,me=.40,pe=.22,so=.7)
pe=BUS['pe']; pe=np.tanh(pe*1.15)/1.15
seco=BUS['cu']*G['cu']+BUS['me']*G['me']+pe*G['pe']+BUS['so']*G['so']; env=BUS['cu']*G['cu']*RV['cu']+BUS['me']*G['me']*RV['me']+pe*G['pe']*RV['pe']+BUS['so']*G['so']*RV['so']
w=np.ones(len(seco),'f4')
for a,b,x in CORTA: i,j=int(a*SR),int(b*SR); w[i:j]=x*np.linspace(1,.2,j-i)
w=np.convolve(w,np.ones(480)/480,'same'); mus=(seco*w[:,None]+conv(env*w[:,None],SALA)*.9*np.maximum(w,.25)[:,None])[:n_]
mus=filt(mus,28); np.save('/home/claude/t2/mus.npy',mus.astype('f4'))
if __name__=='__main__':
    print('pico',np.abs(mus).max()); sf.write('/home/claude/t2/mus.wav',mus/np.abs(mus).max()*.95,SR)
    e=np.sqrt(np.convolve((mus**2).mean(1),np.ones(SR//2)/(SR//2),'same'))[SR//4::SR//2]; print('nivel cada 0,5 s (dB):',' '.join(f'{20*np.log10(max(x,1e-6)):.0f}' for x in e))
