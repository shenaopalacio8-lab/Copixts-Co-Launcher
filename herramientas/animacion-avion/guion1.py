from anim import *; from escena import *
from rig import PX
TO={}   # nombre -> función
ORD=[]
def toma(f): TO[f.__name__]=f; ORD.append(f.__name__); return f
MD=T(-6*PX,11.6*PX,0); MI=T(6*PX,11.6*PX,0)
def enmano(a,mano,R=None,o=(0,0,0)):
    """objeto pegado a la mano del actor"""
    L=(MD if mano=='d' else MI)@T(*o,R)
    return lambda t:a.R[min(a.n-1,max(0,int(round(t*FPS))))][0][5 if mano=='d' else 7]@L
PUB=['s1195','s161','s1912','s1286','s1864','s1343','s1278','s1905v','s1275','s1866','s1833v','s162','s1284','s1863v','s1277','s1195v','s1912v','s1286v','s1948v','s1864v','s1343v','s1275v','s1284v','s162v','s1861v','s1866v','s1277v','s1278v','s1195w','s1905w','s1912w','s1286w','s1864w','s1866w','s1948w','s1343w','s1275w','s1833','s1284w','s1277w','s162w','s1863w','s1861w','s1282w','s1278w','s1282v']
RES_={(52,-2):'cop',(52,3):'anne',(60,2):'vic',(56,2):'juego',(46,-3):'lee',(36,4):'ven',(30,-3):'ami',(30,-2):'ami'}      # asientos con dueño
_as=None
def asientos(D=None):
    """todos los asientos de pasajeros del avión, menos unos pocos vacíos"""
    global _as
    if _as is None:
        import pickle; q=sorted({(k[0],k[2]) for k in pickle.load(open('deco.pkl','rb'))[0]['asientos']}); r=random.Random(21); _as=[]; pas={}
        for u,w in q:
            if (u,w) not in RES_ and r.random()<.13: continue
            _as.append((u,w))
    return _as
def quien(u,w): i=asientos().index((u,w)); return PUB[(i*17+u//2)%len(PUB)]
def publico(dur,x0,x1,quitar=(),desp=0.,sk=None,modo='dormir'):
    """pasajeros de fondo en todos los asientos a la vista"""
    L=[]
    for i,(u,w) in enumerate(asientos()):
        if not x0<=u<=x1 or (u,w) in quitar or (u,w) in RES_: continue
        n=quien(u,w)
        if n in quitar: n=PUB[(PUB.index(n)+5)%len(PUB)]
        r=random.Random(u*31+w*7); m=r.randrange(5)
        if r.random()<.80: a=dormido(n,u,w,dur,m)
        else: a=sentado(n,u,w,dur,hp=r.uniform(2,16),hy=r.uniform(-24,24),vivo=1.2); a.manos=r.choice([MU,RG,AB,CR])
        a.paso=6; a.fondo=1; a.clave=(n,u,w); L.append(a)
    return L
def caos(dur,x0,x1,quitar=(),sem=0,zz=.24):
    """pasajeros durante el ataque: se tapan la cabeza, tiemblan, están inconscientes o ya se convirtieron"""
    L=[]
    for u,w in asientos()+list(RES_):
        if not x0<=u<=x1 or (u,w) in quitar: continue
        n=quien(u,w) if (u,w) not in RES_ else PUB[(u*3+w)%len(PUB)]; r=random.Random(u*31+w*7+sem); q=r.random()
        if q<zz: a=sentado(n+':z',u,w,dur,vivo=2.2,tp=r.uniform(8,24),hp=r.uniform(-14,16),hr=r.uniform(-16,16),hy=r.uniform(-34,34),bds=r.uniform(40,78),bis=r.uniform(30,70),bde=20,bie=26); e=ruido(u*w+sem,1.1); a.capa(lambda t,p,e=e:p.update(hy=p['hy']+16*e(t),hr=p['hr']+9*e(t+3),tp=p['tp']+5*e(t+7)))
        elif q<zz+.40: a=sentado(n+':b',u,w,dur,tp=r.uniform(26,38),hp=r.uniform(14,28),hy=r.uniform(-14,14)); a.manos=TP; f=r.uniform(4.5,6.5); a.capa(lambda t,p,f=f:p.update(tp=p['tp']+1.3*math.sin(t*f*6.28),hp=p['hp']+1.*math.sin(t*f*5.1)))
        elif q<zz+.62: a=sentado(n+':c',u,w,dur,vivo=.1,tp=r.uniform(14,30),hp=30,hr=r.uniform(-20,20),tr=r.uniform(-16,16)); a.manos=RG
        else: a=sentado(n+':b',u,w,dur,vivo=2.,tp=r.uniform(-8,4),hp=r.uniform(-10,4),hy=r.uniform(-50,50)); a.manos=AB; e=ruido(u*w+5+sem,.8); a.capa(lambda t,p,e=e:p.update(hy=p['hy']+22*e(t),tp=p['tp']+3*e(t+2)))
        a.paso=3; a.fondo=1; L.append(a)
    return L
def cabina(t,cx,modo='noche',k=1.):
    """luces de la cabina cerca de cx"""
    L=[]; us=[u for u in range(13,78,4)]; us=sorted(us,key=lambda u:abs(u-cx))[:9]
    fl=1.
    for u in us:
        if modo=='noche': c=(1.5,1.02,.56); f=k
        elif modo=='falla': f=k*(.15 if (math.sin(t*31+u)+math.sin(t*17.3+u*2))>.7 else 1.); c=(1.5,1.02,.56)
        else: f=k*(.35+.65*max(0,math.sin(t*5.2+u*.12))**2)*(1 if math.sin(t*23+u*3)>-.75 else .2); c=(1.35,.13,.07)
        L.append(((u+.5,4.5,.5),tuple(q*f for q in c),7.))
    for u in sorted(range(12,70,5),key=lambda u:abs(u-cx))[:4]:
        for z in(-2.6,3.6): L.append(((u,1.75,z),(.09*k,.19*k,.52*k) if modo!='rojo' else (.35,.06,.05),4.6))
    return L
NOCHE=dict(ZC=(.0015,.004,.013),HC=(.012,.024,.06),MD=tuple(np.array((-.45,.42,.79))/np.linalg.norm((-.45,.42,.79))),MC=(3.2,3.3,3.8),ST=1.6,MS=.075)
def cab(t,cx,modo='noche',k=1.,**x):
    d=dict(luces=cabina(t,cx,modo,k),amb=((.040,.050,.088),(.030,.030,.044)) if modo!='rojo' else ((.12,.035,.035),(.07,.025,.03)),luz=((-.25,1,.2),(.17,.15,.16) if modo!='rojo' else (.35,.07,.05),(cx,-.2,.5),9.5),niebla=((.012,.018,.035) if modo!='rojo' else (.05,.012,.012),.016),borde=(.28,.38,.8) if modo!='rojo' else (.9,.2,.15),cielo=NOCHE,lamp=.8 if modo!='rojo' else .3,lejos=300,post=dict(EXP=2.3 if modo!='rojo' else 1.75))
    d.update(x); return d
def S(dur,deco,act,cam,env,**k): return dict(dur=dur,deco=deco,act=act,cam=cam,env=env,**k)
def pm(a,t,h='d',d=.07,o=(0,0,0)):
    i=min(a.n-1,max(0,int(round(t*FPS)))); W=a.R[i][1]; m=W['b'+h+'I']; y=m[:3,1]/np.linalg.norm(m[:3,1]); return W['mano'+h]-y*d+np.array(o)
def mano_cam(sem,amp,f=.9):
    a=[ruido(sem+i*7,f) for i in range(5)]; return lambda t:(np.array([a[0](t),a[1](t),a[2](t)])*amp,a[3](t)*amp*14,a[4](t)*amp)
def cam(ks,mov=.012,sem=1,f=.9,sac=None):
    """ks: [(t,ojo,mira,fov,roll,ease)]"""
    e=[(k[0],np.array(k[1],float),k[5] if len(k)>5 else 'j') for k in ks]; g=[(k[0],np.array(k[2],float),k[5] if len(k)>5 else 'j') for k in ks]; q=[(k[0],np.array([k[3],k[4] if len(k)>4 else 0.]),k[5] if len(k)>5 else 'j') for k in ks]; h=mano_cam(sem,mov,f)
    def fn(t):
        d,r,z=h(t); s=sac(t) if sac else 0.; n=ruido(sem+99,7.)(t),ruido(sem+98,8.)(t),ruido(sem+97,6.)(t); a=pista(q,t); o=pista(e,t)+d*.6+np.array(n)*s; return o,pista(g,t)+d+np.array(n[::-1])*s*.8,a[0],a[1]+r+n[2]*s*18
    return fn
# ---------- exterior ----------
def cielo_env(t,**k):
    d=dict(luces=[],amb=((.022,.034,.075),(.008,.013,.03)),luz=(NOCHE['MD'],(.20,.25,.40),(0,0,0),52),niebla=((.012,.024,.06),.0021),cielo=NOCHE,borde=(0,0,0),gem=1.25,lamp=1.6,lejos=1600); d.update(k); return d
def nave(D,t,Mv=E4,vel=60,tren=False,fuego_=False):
    """mundos, vidrios, props y luces del avión exterior"""
    ob=[('ext',Mv),('mot',Mv)]+([('tren',Mv)] if tren else [])
    for z in(-13.5,14.5): ob.append(('fan',Mv@T(35.6-44,-5.5,z-.5,rig.rx(t*38))))
    b=(t%1.1)<.09 or .2<(t%1.1)<.28; pr=[('luzr',Mv@T(5.4,-.2,33)),('luzg',Mv@T(5.4,-.2,-33))]+([('luzb',Mv@T(6.4,0,33)),('luzb',Mv@T(6.4,0,-33)),('luzb',Mv@T(42,14,0))] if b else [])+([('luzr',Mv@T(-6,6.4,.0))] if .55<(t%1.1)<.72 else [])
    f=lambda p:(Mv@np.append(p,1))[:3]; L=[(f((5.4,.4,32)),(5,.3,.2),9),(f((5.4,.4,-32)),(.3,5,.5),9)]
    if b: L+=[(f((5,3,30)),(16,16,18),26),(f((5,3,-30)),(16,16,18),26),(f((38,11,0)),(14,14,16),22)]
    return ob,pr,L
def tierra(t,vel,y=-185): return [(k,T(t*vel*.8-60,y,0)) for k in('lejos','isla','llano','pueblos')]
def nubes(t,vel,y=-26,ox=0,oz=0,Lp=616):
    o=(t*vel+ox)%Lp; return [('nubes',T(o+i*Lp-Lp,y,oz+j*Lp)) for i in(0,1) for j in(-1,0)]
@toma
def s01(D):
    d=7.5; K=cam([(0,(-96,17,62),(-8,1,0),44,-1.5),(d,(-70,5,46),(-2,1.5,0),36,0,'l')],.25,3,.12)
    def env(t):
        r=math.sin(t*.5)*1.6; Mv=T(0,math.sin(t*.7)*.5,0,giro(0,0,0)@rig.rx(r*rig.G)); ob,pr,L=nave(D,t,Mv); return cielo_env(t,obj=ob+nubes(t,34,-30)+tierra(t,34),pr=pr,luces=L,vid=[('ext_v',Mv)],post=dict(EXP=1.15,FADE=min(1,t/2.2)))
    return S(d,'cielo',[],K,env,txt=[(1.6,7.2,'vuelo')])
@toma
def s02(D):
    d=5; K=cam([(0,(-40,5.5,46),(-12,-.5,6),42,2),(d,(-22,1.6,40),(-6,-2.0,8),36,-2,'l')],.10,5,.3)
    def env(t):
        r=2+math.sin(t*.8+1)*1.2; Mv=T(0,0,0,rig.rx(r*rig.G)); ob,pr,L=nave(D,t+3,Mv); return cielo_env(t,obj=ob+nubes(t+9,60,-20,120,60)+tierra(t+7,34),pr=pr,luces=L,vid=[('ext_v',Mv)],post=dict(EXP=1.15))
    return S(d,'cielo',[],K,env)
# ---------- cabina tranquila ----------
def fijos(d,x0,x1,no=()):
    """personajes con papel, en su sitio, mientras no son protagonistas"""
    L=[]
    if 'cop' not in no and x0<=52<=x1: L.append(sentado('copixts',52,-2,d,hp=6,hy=8))
    if 'anne' not in no and x0<=52<=x1: L.append(sentado('anne',52,3,d,hp=16,hy=-8))
    if 'vic' not in no and x0<=60<=x1: L.append(dormido('s1494',60,2,d,0))
    if 'juego' not in no and x0<=56<=x1: L.append(sentado('s1948',56,2,d,hp=30,bds=52,bis=52,bde=58,bie=58,bdg=26,big=26))
    if 'lee' not in no and x0<=46<=x1: L.append(sentado('s1279',46,-3,d,hp=26,bds=46,bis=46,bde=50,bie=50,bdg=18,big=18))
    if 'ven' not in no and x0<=36<=x1: L.append(sentado('s1290',36,4,d,yaw=-38,hy=30,hp=-4))
    if 'ami' not in no and x0<=30<=x1: L+= [sentado('s1861',30,-3,d,hy=-14,hp=18),sentado('s1863',30,-2,d,hy=16,hp=18)]
    return L
@toma
def s03(D):
    d=6.5; az=Actor('azafata','normal',d,x=49,z=.5,y=-1,yaw=-90,bds=40,bis=40,bde=38,bie=38,hp=4); az.k(d,'l',x=43.6); az.capa(lambda t,p:p.update(hy=p['hy']+16*math.sin(t*1.1),bds=40,bis=40,bde=38,bie=38))
    A=[az]+publico(d,30,66)+fijos(d,28,66)
    return S(d,'cab',A,cam([(0,(32.4,.95,.62),(44,.0,.5),56,0),(d,(35.8,.42,.42),(47,-.12,.5),50,0,'l')],.014,2,.35),lambda t:cab(t,40),pr=lambda t:[('carrito',T(az.w(t,'pelvis')[0]-.72,-1,.5))],txt=None)
@toma
def s04(D):
    d=4.; a=sentado('s1343:c',48,-2,d,hp=6,vivo=.5); a.k(1.2,'i',hp=38,tp=13).k(1.42,'o',hp=-10,tp=-3,hy=6).k(1.9,hp=2,hy=22).k(2.7,hy=-20,hp=6).k(3.5,'i',hy=-4,hp=20,tp=5); a.cara(1.38,'s1343').cara(2.95,'s1343:c').cara(3.1,'s1343').cara(3.3,'s1343:c'); a.res['hp']=(4.2,.42)
    b=dormido('s161',48,-3,d,2); 
    return S(d,'cab',[a,b]+publico(d,48,66,((48,-3),(48,-2)))+fijos(d,50,66),cam([(0,(45.95,.62,.35),(48.4,.30,-1.65),39,0),(d,(46.15,.55,.15),(48.4,.30,-1.6),36,0,'l')],.010,4,.5),lambda t:cab(t,47,k=1.15))
@toma
def s05(D):
    d=3.8; a=sentado('s1948',56,2,d,hp=30,tp=9,bds=50,bis=50,bde=62,bie=62,bdg=30,big=30); a.k(.9,tr=7,hr=6,bds=54).k(1.25,'o',tr=-9,hr=-9).k(1.9,tr=2,hr=0).k(2.35,'o',tp=-4,hp=8,bds=88,bis=88,bde=40,bie=40).k(2.9,tp=2,hp=14).k(3.6,tp=9,hp=30,bds=50,bis=50,bde=62,bie=62); a.capa(lambda t,p:p.update(bdg=p['bdg']+2.2*math.sin(t*37),big=p['big']+2.2*math.sin(t*31),bde=p['bde']+1.5*math.sin(t*29))); a.cara(2.3,'s1948:b').cara(3.,'s1948')
    con=lambda t:a.w(t,'pecho')+np.array((-.27,-.09,0))
    a.ik('bd',lambda t:con(t)+np.array((.03,-.03,-.17)),[(0,1)]).ik('bi',lambda t:con(t)+np.array((.03,-.03,.17)),[(0,1)])
    pr=lambda t:[('consola',T(*con(t),giro(90,0,0)@rig.rx((-28)*rig.G)@rig.rz(-a.P[min(a.n-1,int(t*30))]['tr']*rig.G*1.5)))]
    def env(t): p=con(t); return cab(t,54,k=.75,luces=cabina(t,54,k=.7)[:14]+[(tuple(p+np.array((.14,.1,0))),(.5,1.0,1.5),1.5)])
    return S(d,'cab',[a]+publico(d,54,66)+fijos(d,54,66,('juego',)),cam([(0,(54.3,.75,.95),(56.3,.22,2.5),42,0),(d,(54.42,.68,1.25),(56.3,.24,2.48),38,0,'l')],.010,6,.5),env,pr=pr)
@toma
def s06(D):
    d=3.4; a=sentado('s1279',46,-3,d,hp=28,tp=5,bds=44,bis=44,bde=56,bie=56,bdg=24,big=24,hy=8); lib=lambda t:(a.w(0,'manod')+a.w(0,'manoi'))/2+np.array((-.02,.05,0))
    a.ik('bd',lambda t:lib(t)+pista([(0,np.array((.0,-.03,.14)),'j'),(1.1,np.array((0,-.03,.14)),'j'),(1.4,np.array((-.02,.05,.13)),'j'),(1.95,np.array((-.02,.12,-.05)),'j'),(2.4,np.array((0,.03,-.10)),'j'),(2.9,np.array((0,-.03,.14)),'j')],t),[(0,1)]).ik('bi',lambda t:lib(t)+np.array((0,-.03,-.14)),[(0,1)]); a.k(1.5,hy=-6).k(2.6,hy=8)
    Rl=giro(-90,0,0)@rig.rx(-38*rig.G)
    def pr(t):
        L=[('libro',T(*lib(t),Rl))]; q=pista([(1.35,0.,'j'),(2.2,1.,'j')],t)
        if .01<q<.99: L.append(('hoja',T(*lib(t),Rl)@T(0,.047,0,rig.rz(q*math.pi))))
        return L
    return S(d,'cab',[a]+publico(d,46,66,((46,-2),(46,2),(48,-2)))+fijos(d,46,66,('lee',)),cam([(0,(44.0,.95,-.9),(46.2,.2,-2.5),40,0),(d,(44.25,.95,-1.15),(46.15,.18,-2.5),36,0,'l')],.009,7,.5),lambda t:cab(t,45,k=.8,luces=cabina(t,45,k=.7)[:14]+[((46.2,1.7,-2.4),(2.1,1.6,1.0),2.6,(0,-1,0,.72))]),pr=pr)
@toma
def s07(D):
    d=3.6; a=sentado('s1290',36,4,d,yaw=-24,hy=20,hp=-10,tp=6,x=36.3,z=4.72); a.ik('bi',lambda t:np.array((36.5,.42,5.72)),[(0,0),(.8,0),(1.4,1)]).k(1.6,hy=30,hp=-14,tr=4).k(2.8,hr=9,hp=-6)
    return S(d,'cab',[a]+publico(d,36,66,((36,4),))+fijos(d,36,66,('ven',)),cam([(0,(35.05,.62,5.72),(36.45,.40,4.72),46,0),(d,(35.2,.56,5.74),(36.45,.42,4.72),41,0,'l')],.008,8,.4),lambda t:cab(t,36,k=.35,luces=cabina(t,36,k=.35)+[((35.6,.9,6.6),(1.0,1.3,2.3),3.6)],cielo={**NOCHE,'MD':tuple(np.array((.13,.11,1))/np.linalg.norm((.13,.11,1))),'MS':.05,'MC':(3,3.1,3.5)},obj=nubes(t,16,-9,0,60)))
@toma
def s08(D):
    d=3.8; a=sentado('s1861',30,-3,d,hy=-20,hp=22,tr=6,bds=50,bde=62,bdg=14); b=sentado('s1863',30,-2,d,hy=20,hp=22,tr=-6)
    for q,s in((a,0),(b,.16)):
        q.k(1.0+s,hp=20).k(1.25+s,'o',hp=-16,tp=-7).k(2.4+s,hp=10,tp=9).k(3.4+s,hp=20,tp=2); q.capa(lambda t,p,s=s:p.update(tp=p['tp']+(2.6*math.sin(t*26) if 1.2+s<t<2.9 else 0),hp=p['hp']+(3*math.sin(t*26-1) if 1.2+s<t<2.9 else 0)))
    a.cara(1.15,'s1861:b').cara(2.9,'s1861'); b.cara(1.3,'s1863:b').cara(3.,'s1863'); b.k(1.9,bis=30).k(2.15,'o',bis=62,bie=30,bia=-20,big=30).k(2.35,bis=40).k(2.55,'o',bis=60).k(3.1,bis=32,bia=2)
    pr=lambda t:[('movil',T(*pm(a,t,'d',.05,(0,.04,0)),giro(80,0,0)@rig.rx(-24*rig.G)))]
    return S(d,'cab',[a,b]+publico(d,30,66,((30,-4),))+fijos(d,32,66),cam([(0,(27.75,.62,-.75),(30.3,.17,-2.0),42,0),(d,(27.9,.58,-1.15),(30.3,.18,-2.0),40,0,'l')],.010,9,.5),lambda t:cab(t,31,k=.9,luces=cabina(t,31,k=.85)[:14]+[(tuple(a.w(t,'manod',1)+np.array((.16,.12,0))),(.7,1.1,1.5),1.5)]),pr=pr)
# ---------- se levanta y va al baño ----------
@toma
def s09(D):
    d=7.; v=sentado('s1494:c',60,2,d,hp=26,hr=8); u=60
    v.cara(.55,'s1494').cara(1.0,'s1494:b').cara(2.0,'s1494:c').cara(2.2,'s1494')
    v.k(.5,hp=26).k(.9,hp=-8,tp=-7,hr=0).k(1.35,hp=-22,tp=-10,bds=168,bis=160,bde=22,bie=30,bda=12,bia=12).k(1.8,tr=6,bds=172).k(2.35,'o',hp=6,tp=6,tr=0,bds=30,bis=34,bde=36,bie=36,bda=3,bia=3).k(2.9,hy=62,hp=0).k(3.35,hy=10,tp=30,hp=-14)
    v.ik('bi',lambda t:np.array((58.7,.13,2.2)) if False else np.array((58.72,.16,2.42)),[(2.7,0),(3.2,1),(4.35,1),(4.75,0)]); v.ik('bd',lambda t:np.array((60.25,-.24,2.06)),[(2.9,0),(3.25,1),(3.75,1),(4.05,0)])
    v.k(3.3,ap=0,hipy=0,pds=82,pdk=76,pis=80,pik=78,x=60.33,y=-1.09,z=2.5).k(4.05,ap=1,pds=0,pdk=4,pis=4,pik=8,y=-1,x=60.16,tp=12,hp=0).k(4.5,tp=3,bds=4,bis=6,bde=10,bie=12)
    v.k(4.4,z=2.5,yaw=-90).k(5.35,z=.75,x=60.3,yaw=-30).k(5.9,yaw=60,x=60.7,z=.55).k(7.,'l',x=62.6,z=.5,yaw=90)
    c=sentado('copixts',58,-3,d,hp=4,hy=14); c.k(3.6,hy=14).k(4.3,hy=-46,hp=0).k(6.2,hy=-70).k(6.8,hy=-30,hp=8)
    return S(d,'cab',[v,c]+publico(d,54,66,((58,3),(58,-3),(58,2),(56,2),(56,3)))+fijos(d,54,66,('vic','juego')),cam([(0,(57.55,.62,.35),(60.3,.02,2.35),42,0),(2.6,(57.4,.72,.2),(60.3,.18,2.2),44,0),(d,(57.0,.95,-.1),(60.6,.25,1.0),50,0)],.012,10,.5),lambda t:cab(t,59,k=1.1))
@toma
def s10(D):
    d=4.6; v=Actor('s1494','normal',d,x=62.4,y=-1,z=.5,yaw=90,hp=4); v.k(d,'l',x=70.2); v.ik('bi',lambda t:np.array((64.6,.16,-1.05)) if t<1.9 else np.array((66.62,.16,-1.05)),[(.7,0),(1.0,.9),(1.4,.9),(1.7,0),(2.1,0),(2.45,.9),(2.8,.9),(3.1,0)]); v.k(1.8,hy=34).k(2.6,hy=-10).k(3.4,hy=0)
    v.capa(lambda t,p:p.update(roll=p['roll']+2.2*math.sin(t*2.1)))
    def env(t): return cab(t,68,'falla' if t>2.6 else 'noche',1.)
    return S(d,'cab',[v]+publico(d,50,66)+fijos(d,50,66,('vic',)),cam([(0,(73.4,.35,.95),(66,.05,.45),36,0),(d,(73.2,.5,.8),(68.5,.22,.5),40,0,'l')],.013,11,.6),env)
BANO_L=[((75.5,2.3,3.9),(.10,.16,.12),3.2)]
def puerta(ang): return ('puerta',T(75,-1,2.12,rig.ry(ang*rig.G)))
@toma
def s11(D):
    d=5.; v=Actor('s1494','normal',d,x=72.2,y=-1,z=.45,yaw=90); v.k(1.7,'l',x=75.0,z=.6).k(1.2,yaw=90).k(1.95,yaw=8,x=75.45,z=.95)
    k=lambda t:np.array((75.42,.42,2.0-.13*(1 if False else 0)-(.16*abs(math.sin((t-2.25)*9.5)) if 2.25<t<3.24 else 0)))
    v.ik('bd',k,[(1.9,0),(2.25,1),(3.25,1),(3.6,0)]).k(2.1,hp=2).k(3.7,hy=36,tp=12,tr=-10,hp=6,z=1.12).k(4.6,hy=30)
    return S(d,'cab',[v]+publico(d,58,66),cam([(0,(72.6,.9,-.55),(75.3,.12,1.4),52,0),(d,(73.0,.78,-.35),(75.4,.16,1.5),44,0,'l')],.012,12,.6),lambda t:cab(t,74,'falla' if t>3.4 else 'noche',.95,luces=cabina(t,74,'falla' if t>3.4 else 'noche',.95)[:15]),pr=lambda t:[puerta(0)])
@toma
def s12(D):
    d=3.6; v=Actor('s1494','normal',d,x=75.45,y=-1,z=1.05,yaw=4,hy=20,tp=8); v.k(.5,hy=0,tp=3).k(1.5,z=.8,hp=3).k(2.6,z=.55,tp=-6,hp=-4,bds=20,bis=22,bde=34,bie=34).cara(2.35,'s1494:b')
    ang=lambda t:-pista([(0,0.,'j'),(.7,0.,'j'),(1.25,16.,'o'),(1.6,20.,'j'),(3.1,96.,'j')],t)*1.
    z=zombi('s1798',d,x=75.5,y=-1,z=4.3,yaw=180,hp=42,tp=30,hipy=-3,pds=30,pdk=60,pis=22,pik=48,bds=12,bis=10,bde=10,bie=14); z.k(1.7,hp=42).k(2.5,hp=-4,tp=14,hr=14).k(3.3,'o',hipy=0,pds=0,pdk=2,pis=0,pik=2,z=3.6,bds=60,bis=52)
    return S(d,'cab',[v,z],cam([(0,(74.55,.72,-.35),(75.6,.35,2.6),46,0),(d,(74.9,.62,.0),(75.55,.25,3.4),36,0)],.011,13,.7),lambda t:cab(t,75,'falla',.55,luces=cabina(t,75,'falla',.55)[:11]+[((75.5,2.4,4.2),(.05,.14,.07),3.4),((75.5,.9,2.9),(.22,.03,.02),1.6*min(1,max(.01,t-1.7)))]),pr=lambda t:[puerta(ang(t))])
