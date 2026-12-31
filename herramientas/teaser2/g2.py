from base import *
from titulos import Letras
TT={}
VERT=[False]        # True: brazos y cámara del jugador para pantalla vertical
def toma(f): TT[f.__name__]=f; return f
SUE=(80.,281.)                                   # calle larga del este (nueva: no salía en el otro teaser)
CALLE=lambda x0,x1,z0=250,z1=312:(lambda x,y,z:(x>x0)&(x<x1)&(z>z0)&(z<z1))
TARDE=amb(NOCHE,horizonte=(.045,.075,.15),cenit=(.006,.012,.045),luz=(.16,.24,.55),fuerza=.75,niebla=(.045,.07,.14),dens=.016,sol=((-.5,.7,.5),(.5,.66,1),2.0,.03))
ALBA3=amb(ALBA,horizonte=(1.25,.50,.17),cenit=(.10,.14,.28),niebla=(.80,.34,.13),luz=(.45,.48,.68),fuerza=.5,dens=.0095)
ROJA3=amb(ROJA,horizonte=(.34,.035,.028),cenit=(.03,.006,.012),niebla=(.20,.026,.024),luz=(.30,.18,.26),fuerza=.55,dens=.017)
def fijo(a,f):
    """coloca el cuerpo en cada instante: f(t)->dict"""
    def g(t,p): p.update(f(t))
    a.piso=-99; return a.capa(g)
def primera(cam,dur,skin='tu',abajo=1.60,atras=.16):
    """los brazos del jugador, colgados de la cámara"""
    a=Actor(skin,'normal',dur,ap=0,vivo=.6)
    def f(t):
        c=cam(t); d=c['g']-c['o']; yaw=math.degrees(math.atan2(d[0],d[2])); d/=np.linalg.norm(d); o=c['o']-d*atras; return dict(x=o[0],y=o[1]-abajo,z=o[2],yaw=yaw)
    return fijo(a,f)
def rel(cam,v):
    """punto en ejes de la cámara (derecha, arriba, delante) -> mundo"""
    def f(t):
        c=cam(t); d=c['g']-c['o']; d/=np.linalg.norm(d); r=np.cross(d,(0,1,0)); r/=np.linalg.norm(r); u=np.cross(r,d); x=claves(v,t) if isinstance(v,list) else R3(*v); x=x*R3(.60 if VERT[0] else 1,1,1); return c['o']+r*x[0]+u*x[1]+d*x[2]
    return f
def chorro(P,r,t,p,v,n,vida=(.5,1.1),col=(.35,.02,.015),tam=.05,g=9,ab=1.6):
    for _ in range(n): P.echa(t+r.uniform(0,.05),p,tuple(v[k]+r.uniform(-ab,ab) for k in range(3)),r.uniform(*vida),tam*r.uniform(.5,1.4),tam*.4,col,col,1,0,g,0,r.uniform(-9,9))
def polvo(P,r,t,p,n,v=(0,.8,0),ab=.8,tam=(.1,.9),vida=(.7,1.4),col=(.16,.14,.12),al=.18):
    for _ in range(n): P.echa(t+r.uniform(0,.08),tuple(p[k]+r.uniform(-.3,.3) for k in range(3)),tuple(v[k]+r.uniform(-ab,ab) for k in range(3)),r.uniform(*vida),tam[0],tam[1],col,tuple(c*.7 for c in col),al,0,0,1.5,1)
def vuela(q,t0,v,ro=300.,g=15.):
    """sale despedido con giro y vuelve al suelo"""
    q.res={**q.res,'lean':(12,1),'roll':(12,1),'hipy':(12,1)}; q.piso=70; y0=q.base['y']
    def f(t,p):
        e=t-t0
        if e<=0: return
        k=min(1,e*6); p['x']+=v[0]*e; p['z']+=v[2]*e; y=v[1]*e-g/2*e*e; p['y']+=max(y,-.15); en=e if y>-.15 else 2*v[1]/g; p['lean']-=ro*.6*en*k; p['roll']+=ro*.35*en*k; p['bds']+=80*k*math.sin(e*13); p['bis']+=80*k*math.cos(e*11); p['pds']+=55*k*math.sin(e*9); p['pis']+=55*k*math.cos(e*10); p['andar']=0; p['ap']=1-k
    return q.capa(f)
def sale(Z,n,x0,x1,z0,z1,r,sep=.8,evita=()):
    P=[]; k=0
    while len(P)<n and k<n*60:
        k+=1; x,z=r.uniform(x0,x1),r.uniform(z0,z1)
        if not libre(x,z,.3) or any((x-a)**2+(z-b)**2<sep for a,b in P) or any(math.hypot(x-a,z-b)<c for a,b,c in evita): continue
        P.append((x,z))
    return P
FUE=lambda t,L,e=900,c=(1,.42,.12):[((x,y+1.4,z),c,e*k*titila(t,i*1.7),.4) for i,(x,y,z,k) in enumerate(L)]
# ============ 1. GANCHO: eres tú y te alcanzan ============
@toma
def h1():
    d=2.8; X,Z0=84.,281.; r=Rn(4)
    K=[(0,(X,77.60,Z0),(X+4,77.55,Z0+.1),62,-4),(.45,(X-.25,77.58,Z0),(X+4,77.62,Z0-.2),60,5),(.95,(X-.75,77.62,Z0+.05),(X+4,77.45,Z0),58,-2),(1.22,(X-1.0,77.64,Z0+.05),(X+4,77.50,Z0+.2),60,0),(1.42,(X-1.1,77.60,Z0),(X+1.5,77.60,Z0+2.6),62,-9),(1.72,(X-1.5,77.2,Z0-.25),(X+.2,77.9,Z0+1.9),64,-22),(1.98,(X-1.9,76.42,Z0-.45),(X-.6,78.6,Z0+.55),70,-12),(2.2,(X-1.9,76.36,Z0-.45),(X-.75,79.2,Z0+.2),70,4),(d,(X-1.9,76.40,Z0-.45),(X-.8,79.0,Z0+.1),62,-3)]
    KV=[(t,o,g,f+14,ro) for t,o,g,f,ro in K]; G=[(0.02,.03),(.5,.03),(.93,.03),(1.42,.05),(1.98,.10),(2.3,.04)]
    cam,camv=camara(K,5,.05,golpes=G),camara(KV,5,.05,golpes=G); cam=camv if VERT[0] else cam; Z=[]; P=Part()
    # el primero ya está encima en el primer cuadro
    a=zombi('z_paciente',d,'zcorre',x=X+1.06,y=76,z=Z0+.05,yaw=-90,bds=96,bis=88,bde=34,bie=40,tp=16,hp=-10,hr=-10); a.k(.20,'o',x=X+.80,hp=-12,hr=16,tp=15).k(.42,'i',x=X+.60,hp=-22,hr=-8,tp=15).k(.66,'o',x=X+.52,hp=-10,hr=18,tp=15).k(.90,x=X+.46,hp=-20,hr=-14,tp=17).k(1.12,'o',x=X+1.6,tp=-14,hp=-28,bds=130,bis=120).k(1.5,'i',lean=-70,hipy=-6,x=X+2.3); Z.append(a)
    b=zombi('z_policia',d,'zcorre',x=X+2.2,y=76,z=Z0+4.4,yaw=-140,bds=100,bis=92,bde=30,bie=36,tp=18,hp=-12); b.k(1.0,'l',x=X+1.2,z=Z0+3.4).k(1.40,'l',x=X-.35,z=Z0+1.05,yaw=-145,hp=-14,hr=10).k(1.72,x=X-.95,z=Z0+.75,yaw=-150,hr=-14,tp=30).k(2.05,x=X-.95,z=Z0+.35,yaw=-125,tp=52,hp=-34,hr=12).k(2.4,tp=56,hr=-10,hp=-28).k(d,tp=62,hr=8,hp=-36); Z.append(b)
    # corro de caras que tapa el cielo
    for i,(n,an,t0,dst) in enumerate((('z_obrero',20,1.72,.95),('z_enfermero',85,1.85,1.0),('z_traje2',150,2.0,1.1),('z_corredor',-40,1.95,1.05),('z_paciente2',-100,2.1,1.15),('z_policia2',200,2.2,1.2))):
        cx,cz=X-1.55,Z0-.35; w=an*G_; x1,z1=cx+math.cos(w)*dst,cz+math.sin(w)*dst; yw=math.degrees(math.atan2(cx-x1,cz-z1)); q=zombi(n,d,'zcorre',x=x1+math.cos(w)*5.5+ (3.5 if abs(an)<90 else 0),y=76,z=z1+math.sin(w)*4.5,yaw=yw,bds=90,bis=84,tp=16,hp=-8); q.k(t0-.35,'l',x=x1+math.cos(w)*2.6,z=z1+math.sin(w)*2.2).k(t0+.15,'l',x=x1,z=z1,tp=20).k(t0+.42,'o',tp=54,hp=-22,bds=80,bis=70,hr=r.uniform(-18,18)).k(d,tp=60,hp=-30,hr=r.uniform(-18,18)); Z.append(q)
    for i,(x,z) in enumerate(sale(None,26,X+7,X+22,Z0-7,Z0+7,r,1.6)):
        q=zombi(TODOS[(i*5+1)%16],d,'zcorre',x=x,y=76,z=z,yaw=-90+(z-Z0)*3,bds=r.uniform(70,110),bis=r.uniform(60,100),tp=r.uniform(8,20)); q.k(d,'l',x=x-r.uniform(4.2,5.6)*d*.62,z=z+(Z0-z)*.35); q.paso=2; Z.append(q)
    m=primera(cam,d); m.base.update(bda=10,bia=10); f=lambda t:float(cam(t)['fov'])
    m.ik('bd',lambda t:rel(cam,[(0,(.20,-.34,.62)),(.5,(.24,-.30,.50)),(.93,(.22,-.32,.60)),(1.08,(.24,-.24,.95)),(1.35,(.42,-.42,.60)),(1.7,(.5,-.1,.55)),(2.05,(.34,-.05,.75)),(2.4,(.20,.05,.66)),(d,(.28,-.05,.7))])(t),[(0,1)],(-.7,-1,.1)); m.ik('bi',lambda t:rel(cam,[(0,(-.22,-.26,.60)),(.5,(-.24,-.22,.44)),(.93,(-.22,-.26,.60)),(1.08,(-.26,-.20,.95)),(1.35,(-.30,-.30,.7)),(1.7,(-.1,.0,.7)),(2.05,(-.36,.0,.70)),(2.4,(-.26,.10,.62)),(d,(-.3,.02,.72))])(t),[(0,1)],(.7,-1,.1))
    chorro(P,r,.93,(X+.2,77.5,Z0),(2.4,1.2,0),30,ab=1.2); chorro(P,r,1.45,(X-.7,77.5,Z0+.5),(-1.5,1.5,0),34,tam=.045)
    F=[(91,76,276.2,1.5),(97,76,285.4,1.7),(88.5,76,286.6,1.2)]; q=Rn(2); [fuego(P,q,x,y,z,0,d,k,17) for x,y,z,k in F]; mas(P,ceniza(140,((X-4,76,275),(X+14,81,287)),5,(.4,.24,.12),(.4,.5,.2),10,0,.026))
    def foco(t): c=cam(t); g=c['g']-c['o']; g/=np.linalg.norm(g); return [(c['o']-g*.25+R3(0,.42,0),g-R3(0,.12,0),(1,.93,.82),claves([(0,(80,)),(.8,(80,)),(1.12,(190,)),(1.4,(110,)),(1.98,(125,)),(d,(105,))],t)[0]*(1 if not 1.42<t<1.50 else .3),74,.05)]
    return Toma(d,[m]+Z,cam,TARDE,recorte=CALLE(74,140),part=P,focos=foco,luces=lambda t:FUE(t,F,900)+[((X-1.2,79.4,Z0-2),(.45,.6,1),60,.8)]),camv
G_=math.pi/180
# ============ 2. DÍA 1: te dan la mano ============
def grupo(L,d,**k):
    O=[]
    for n,x,z,w,yw in L:
        a=Actor(n,'normal',d,x=x,y=76,z=z,yaw=yw,hp=-3,**k)
        if w in('fusil','escopeta'): dosmanos(a,w,[(0,BA)])
        elif w: a.base.update(bde=20); unamano(a,w,[(0,(-28,0,0))])
        O.append(a)
    return O
@toma
def r1():
    d=3.5; X,Z0=82.,281.
    K=[(0,(X,76.55,Z0),(X+2.6,77.48,Z0+.30),52,-14),(.7,(X,76.56,Z0),(X+2.6,77.42,Z0+.20),52,-8),(1.35,(X+.05,76.60,Z0),(X+2.5,77.36,Z0+.15),52,-5),(2.05,(X+.25,77.30,Z0+.05),(X+4,77.7,Z0+.15),50,4),(2.5,(X+.3,77.62,Z0+.05),(X+6,77.75,Z0),52,0),(d,(X+.35,77.62,Z0+.1),(X+6,77.7,Z0-.6),52,1)]
    fo=lambda t:claves([(0,(X+.9,77,Z0)),(.8,(X+1.6,77.4,Z0+.2)),(2.1,(X+1.8,77.4,Z0+.2)),(2.6,(X+5,77.4,Z0))],t); fs=lambda t:1.
    cam=camara(K,3,.03,fo,4.5,golpes=[(1.38,.02)]); camv=camara([(t,o,(g[0],g[1],g[2]+(.42 if t<2.2 else 0)),f+14,ro) for t,o,g,f,ro in K],3,.03,fo,4.5,golpes=[(1.38,.02)]); cam=camv if VERT[0] else cam
    c=Actor('copixts','normal',d,x=X+1.95,y=76,z=Z0+.42,yaw=-96,tp=40,hp=-26,pds=30,pdk=40,pis=-14,pik=16,vivo=1.2); c.k(1.4,tp=42,hp=-28).k(2.05,'j',x=X+1.9,tp=10,hp=-6,pds=6,pdk=6,pis=-4,pik=4,z=Z0+.5).k(2.4,hp=0,tp=2,hy=0,yaw=-96,x=X+1.95,z=Z0+.5).k(3.05,'j',yaw=20,x=X+3.0,z=Z0+1.75).k(d,yaw=48,hy=14)
    AG=lambda t:claves([(0,(X+1.18,76.70,Z0-.06)),(.5,(X+.98,76.72,Z0-.02)),(.95,(X+.90,76.72,Z0+.03)),(1.4,(X+.90,76.74,Z0+.03)),(2.05,(X+1.15,77.16,Z0+.06)),(2.3,(X+1.18,77.14,Z0+.08)),(2.6,(X+1.5,76.9,Z0+.3))],t)
    c.ik('bd',AG,[(0,1),(2.25,1),(2.55,0)],(-.5,-1,-.3)); c.boca=None; c.cosas.append(('fusil',lambda t,W:W('torso')@Mt((.0,-.02,-.30),giro(90,-55,0)))) if False else None
    m=primera(cam,d,abajo=1.52,atras=.22); m.ik('bd',lambda t:claves([(0,rel(cam,(.35,-.7,.3))(0)),(.45,rel(cam,(.30,-.42,.48))(.45)),(.95,AG(.95)+R3(-.06,-.01,.05)),(1.4,AG(1.4)+R3(-.06,-.01,.05)),(2.05,AG(2.05)+R3(-.05,-.02,0)),(2.25,AG(2.25)+R3(-.05,-.02,0)),(2.6,rel(cam,(.35,-.75,.3))(2.6))],t),[(0,1)],(-.6,-1,.2)); m.ik('bi',rel(cam,(-.45,-.9,.2)),[(0,1)],(.6,-1,.2))
    L=grupo([('bombera',X+4.2,Z0-1.9,'hacha',-84),('soldado',X+4.6,Z0+2.1,'fusil',-98),('motera',X+6.0,Z0-3.6,'escopeta',-80),('exploradora',X+6.3,Z0+.5,'machete',-92),('granjero',X+7.4,Z0+3.7,'escopeta',-100),('medico',X+7.2,Z0-1.2,'pistola',-86),('anne',X+8.8,Z0+1.9,'bate',-95),('soldadora',X+9.2,Z0-3.4,'llave',-84),('cocinero',X+10,Z0-.2,'cuchilla',-90)],d)
    for i,a in enumerate(L): a.k(2.3+.05*i,'j',hy=0).k(2.9+.05*i,hy=(-10,12)[i%2],ty=(-4,4)[i%2])
    F2=[]; r=Rn(6)
    for i,(x,z) in enumerate(sale(None,26,X+11.5,X+30,Z0-7,Z0+7,r,1.8)): q=Actor(('bombera','soldado','motera','exploradora','granjero','medico','soldadora','cocinero')[i%8],'normal',d,x=x,y=76,z=z,yaw=-90+r.uniform(-16,16)); q.paso=2; F2.append(q)
    P=ceniza(200,((X,76,Z0-6),(X+22,83,Z0+6)),2,(1.,.6,.3),(-.5,.2,.2),12,.6,.02)
    return Toma(d,[m,c]+L+F2,cam,amb(ALBA3,dens=.0105,sol=((1,.17,-.05),(1,.56,.26),8,.02)),lejos=astro((1,.17,-.05),(1,.68,.32),26,78,900,(X,77,Z0)),recorte=CALLE(74,175,235,325),part=P,luces=lambda t:[((X-1.6,78.6,Z0-1.),(.60,.68,.95),75,1.2),((X+.2,78.4,Z0+2.2),(1,.8,.6),30,.8),((X-.45,77.35,Z0+.35),(1,.86,.70),46,.3)]),camv
# ============ 3. SAQUEA: vista desde dentro del cofre ============
M1,M2='#4a321c','#6b4a2a'
prop('cofre',[(-.95,-.06,-.62,.95,0,.62,M1),(-.95,0,-.62,-.86,.62,.62,M2),(.86,0,-.62,.95,.62,.62,M2),(-.95,0,-.62,.95,.62,-.54,M2),(-.95,0,.54,.95,.62,.62,M2)]+[(x,0,s*.545-.012,x+.012,.62,s*.545+.012,'#2a1a0e') for s in(-1,1) for x in np.arange(-.8,.85,.22)]+[(-.97,.46,-.64,-.80,.56,.64,'#5a5f66'),(.80,.46,-.64,.97,.56,.64,'#5a5f66')],1.)
prop('tapa_c',[(-.97,0,0,.97,.10,1.24,M2),(-.97,.10,.06,.97,.17,1.18,M1),(-.30,-.02,1.2,.30,.14,1.28,'#5a5f66'),(-.97,-.01,.2,.97,.0,.24,'#2a1a0e'),(-.97,-.01,.6,.97,.0,.64,'#2a1a0e'),(-.97,-.01,1.0,.97,.0,1.04,'#2a1a0e')],1.)
prop('botiquin',[(-.20,0,-.13,.20,.22,.13,'#b42018'),(-.05,.06,.13,.05,.18,.14,'#f0eee8'),(-.10,.10,.13,.10,.14,.14,'#f0eee8'),(-.08,.22,-.02,.08,.26,.02,N if False else '#1b1c1f')],1.)
prop('municion',[(-.16,0,-.10,.16,.20,.10,'#4d5338'),(-.17,.16,-.11,.17,.22,.11,'#3e432c'),(-.10,.05,.10,.10,.12,.105,'#d8a828')],1.)
prop('lata',[(-.07,0,-.07,.07,.20,.07,'#8d9299'),(-.072,.04,-.072,.072,.15,.072,'#a01c18')],1.)
@toma
def c1():
    d=2.55; X,Y,Z0=80.,76.0,275.2; c0=R3(X,Y,Z0)
    K=[(0,(X+.10,Y+.08,Z0-.34),(X+.02,Y+1.3,Z0+.62),86,3),(1.3,(X+.08,Y+.09,Z0-.32),(X+.0,Y+1.3,Z0+.62),82,-1),(d,(X+.05,Y+.12,Z0-.30),(X-.02,Y+1.3,Z0+.66),76,-4)]
    cam=camara(K,7,.012); camv=camara([(t,o,g,f+16,ro) for t,o,g,f,ro in K],7,.012)
    AB=lambda t:claves([(0,(0,)),(.18,(4,)),(.34,(2,)),(.75,(104,)),(.95,(98,)),(d,(100,))],t)[0]
    e=Actor('exploradora','normal',d,x=X-.42,y=76,z=Z0+1.30,yaw=172,lean=8,tp=28,hp=4,vivo=1.3); g=Actor('granjero:b','normal',d,x=X+.58,y=76,z=Z0+1.42,yaw=194,lean=6,tp=22,hp=4,vivo=1.3); s=Actor('medico','normal',d,x=X+.05,y=76.05,z=Z0+2.2,yaw=182,tp=14,hp=10); 
    for q in(e,g,s): q.piso=70
    e.k(.8,tp=28,hp=4).k(1.25,'o',tp=40,hp=-2,lean=14).k(1.7,tp=42,hp=-2); g.k(.95,tp=22,hp=4).k(1.5,'o',tp=36,hp=-2,hr=8,lean=12); s.k(1.2,tp=14).k(1.8,tp=26,hy=6)
    FUS=R3(X-.50,Y+.20,Z0+.02)
    MD=[(0,(X-.55,Y+.95,Z0+.72)),(1.15,(X-.52,Y+.98,Z0+.70)),(1.65,(X-.42,Y+.42,Z0+.24)),(1.85,(X-.42,Y+.42,Z0+.24)),(2.3,(X-.10,Y+1.05,Z0+.60)),(d,(X-.15,Y+1.15,Z0+.70))]
    e.ik('bd',lambda t:claves(MD,t),[(0,.0),(1.1,0),(1.35,1)],(-.6,-.4,.2)); e.ik('bi',(lambda t:R3(X-.02,Y+.66,Z0+.60)),[(0,1)],(.6,-.6,.2)); g.ik('bi',lambda t:R3(X+.80,Y+.66,Z0+.60),[(0,1)],(.6,-.6,.2)); g.ik('bd',lambda t:R3(X+.40,Y+.66,Z0+.60),[(0,1)],(-.6,-.6,.2))
    P=Part(); r=Rn(3); mas(P,ceniza(70,((X-.8,Y+.2,Z0-.5),(X+.8,Y+1.5,Z0+.9)),4,(1,.75,.45),(.02,-.03,.02),6,.4,.006))
    def co(t):
        k=suave((t-1.8)/.5); p=FUS+(R3(X-.10,Y+1.1,Z0+.66)-R3(X-.42,Y+.42,Z0+.24))*k; an=AB(t); m=max(0,1-(t/.35)) if t<.35 else 0
        return [('cofre',Mt(c0)),('tapa_c',Mt(c0+R3(0,.62,-.62),giro(0,an))),('fusil',Mt(p,giro(10+20*k,34+20*k,-14))),('botiquin',Mt(c0+R3(.62,.44,.0),giro(-60))),('municion',Mt(c0+R3(.64,.22,.0),giro(12))),('municion',Mt(c0+R3(.66,0,.30),giro(-18))),('municion',Mt(c0+R3(.64,.22,.26),giro(8))),('lata',Mt(c0+R3(.62,.44,.3))),('lata',Mt(c0+R3(-.30,0,.40),giro(30))),('pistola',Mt(c0+R3(.30,.03,.10),giro(-130,0,90))),('lata',Mt(c0+R3(.12,0,.42)))]
    ab=lambda t:min(1,max(0,AB(t)/80)); T=Toma(d,[e,g,s],cam,amb(ALBA3,dens=.010,cenit=(.16,.24,.46),fuerza=.8,sol=((.55,.75,-.35),(1,.78,.52),5,.03)),recorte=CALLE(66,96,252,292),part=P,cosas=co,luces=lambda t:[((X-.1,Y+1.7,Z0-.1),(1,.88,.70),52*ab(t),.25),((X,Y+.45,Z0-.35),(1,.84,.64),7*ab(t)+.05,.3),((X-1.,Y+2.2,Z0+.2),(.6,.72,1),26,.5)]); return T,camv
# ============ 4. CONDUCE ============
@toma
def k1():
    d=3.0; v=13.; x0,Z0=-44.,216.4; r=Rn(8); P=Part(); XC=lambda t:x0+v*t; ZC=lambda t:Z0+.45*math.sin(t*1.9)
    M=lambda t:Mt((XC(t),76+.05*abs(math.sin(t*9))+.03*math.sin(t*23),ZC(t)),giro(90-5*math.cos(t*1.9),1.0*math.sin(t*11),2.0*math.sin(t*7)))
    a=Actor('soldadora','normal',d,x=0,y=0,z=0,ap=0,hipy=0,pds=84,pdk=70,pis=84,pik=70,bds=60,bis=60,bde=20,bie=20); a.k(1.1,hy=0).k(1.5,hy=-50,ty=-14).k(2.1,hy=0,ty=0)
    b=Actor('motera','normal',d,x=0,y=0,z=0,tp=6,hp=-4); T_=[.42,1.18,2.12]; e=Actor('granjero:b','normal',d,x=0,y=0,z=0,ap=0,hipy=0,pds=84,pdk=70,pis=84,pik=70); e.k(.6,hy=0).k(1.0,hy=60,ty=26,bds=90).k(2.4,hy=30,ty=14)
    dosmanos(b,'escopeta',[(0,AP)]); retro(b,T_,2.4)
    Z=[]
    for i in range(34):
        f=i//6; x=x0-6.2-f*1.7+r.uniform(-.7,.7); z=Z0+(i%6-2.5)*1.35+r.uniform(-.4,.4); q=zombi(TODOS[(i*7+2)%16],d,'zcorre',x=x,y=76,z=z,yaw=90+r.uniform(-8,8),bds=r.uniform(70,110),bis=r.uniform(60,100),tp=r.uniform(10,24)); q.k(d,'l',x=x+(v*r.uniform(.80,.93))*d,z=z+(Z0-z)*.2); q.paso=1 if f<2 else 2; Z.append(q)
    # uno salta y se cuelga de atrás; le vuelan la cabeza con la escopeta
    s=zombi('z_obrero',d,'zcorre',x=x0-4.8,y=76,z=Z0+.1,yaw=90,bds=100,bis=94,tp=12,hp=-10); s.k(1.25,'l',x=x0-4.8+(v+1.6)*1.25).k(1.62,'l',x=x0-3.45+v*1.62).k(2.14,'l',x=x0-3.25+v*2.14,tp=20)
    s.k(1.2,'o',y=76).k(1.45,'o',y=77.15).k(1.65,'i',y=76.72); s.piso=70; vuela(s,2.14,(4.5,4.6,1.4),420); s.kk['x'].append((d,x0-3.25+v*2.14,'l')); Z.insert(0,s)
    for k in range(int(d*46)):
        t=k/46; m=M(t)
        for q in(-1,1): p=(m@R3(q*1.05,.1,-1.9,1))[:3]; P.echa(t,p,(r.uniform(1,4),r.uniform(.5,1.6),q*.8+r.uniform(-.5,.5)),r.uniform(.7,1.2),.14,.85,(.40,.24,.14),(.30,.18,.11),.13,0,0,1.5,1)
    chorro(P,r,2.14,(XC(2.14)-2.8,77.9,Z0),(6,2,.5),60,tam=.06,ab=2.4)
    T=Toma(d,[a,b,e]+Z,None,amb(ALBA3,dens=.0085,horizonte=(1.15,.55,.22),sol=((.30,.46,-.85),(1,.66,.38),7,.02)),recorte=CALLE(-100,60,185,250),part=P); T.monta=[(a,lambda t:M(t)@Mt((-.47,.62,-.35))),(b,lambda t:M(t)@Mt((.05,1.95,-1.55),giro(180))),(e,lambda t:M(t)@Mt((.47,.62,-.35)))]
    G=[(q,.03) for q in T_]+[(1.62,.03)]; h=mano_cam(61,.05)
    def cam_(ox,oy,oz,gx,gy,gz,fov):
        def c(t):
            m=M(t); u=suave(t/d); a_,b_=h(t); s_=sum(k*math.exp(-(t-t0)*7)*math.sin((t-t0)*70) for t0,k in G if t>=t0); o=(m@R3(ox[0]+(ox[1]-ox[0])*u,oy[0]+(oy[1]-oy[0])*u,oz[0]+(oz[1]-oz[0])*u,1))[:3]+a_+R3(0,s_,0); g=(m@R3(gx,gy,gz,1))[:3]+b_; return dict(o=o,g=g,fov=fov,roll=-3+5*u+s_*40,foco=None,f=None)
        return c
    T.cam=cam_((3.3,2.7),(1.5,2.3),(2.3,3.4),-.1,1.45,-1.9,54); camv=cam_((2.7,2.3),(1.9,2.7),(3.0,4.0),.0,1.75,-2.2,68)
    T.disp0=(b,T_); T.M=M
    def lu(t):
        m=M(t); L=[(tuple((m@R3(-1.6,3.4,3.6,1))[:3]),(.62,.70,1),170,.8)]
        return L+(fogon([b],t)[1] if hasattr(b,'disp') else [])
    def co(t):
        m=M(t); return [('carro',m),('faros',m,.012),('pilotos',m)]+[('rueda',m@Mt(p,rig.rx(v*t/.5))) for p in props.RUEDAS]+(fogon([b],t,14)[0] if hasattr(b,'disp') else [])
    T.luces=lu; T.cosas=co; T.despues=lambda:tiros(b,T_,P,5); return T,camv
# ============ 5. EL CHAT DE VOZ ============
import pasillo
@toma
def v1():
    d=4.5; r=Rn(3); P=ceniza(80,((-1.4,.2,-.5),(1.4,2.6,6)),4,(.5,.5,.52),(.03,-.02,.02),10,0,.007)
    a=Actor('anne','normal',d,x=-.74,y=0,z=.62,yaw=164,tp=14,hp=6,hy=0,pds=96,pdk=128,pis=70,pik=126,hipy=-.6,vivo=2.2); m=Actor('medoff','normal',d,x=.72,y=0,z=.66,yaw=196,tp=12,hp=8,pds=72,pdk=124,pis=98,pik=130,hipy=-.6,vivo=2.2); m.skins=[(-1,'medoff'),(1.55,'medoff:b'),(1.72,'medoff'),(1.84,'medoff:b'),(2.02,'medoff'),(2.12,'medoff:b'),(2.34,'medoff'),(3.35,'medoff:b')]; a.skins=[(-1,'anne'),(3.1,'anne:b')]
    m.cosas=[c for c in m.cosas if c[0]!='h_medico']; m.k(1.2,hy=0,ty=0).k(1.5,hy=-34,ty=-6,hp=4).k(2.5,hy=-34).k(3.1,hy=0,hp=-4,ty=0).k(3.5,'o',hp=-14,tp=2); a.k(1.5,hy=0).k(1.75,hy=30,ty=8).k(2.35,hy=34).k(3.0,'o',hy=10,ty=4,hp=0).k(3.4,'o',hy=0,hp=-12,tp=4)
    a.ik('bi',lambda t:claves([(0,(-.50,.62,.35)),(2.25,(-.50,.62,.35)),(2.6,(.30,1.10,.50)),(3.3,(.30,1.10,.50)),(3.6,(-.2,1.0,.1))],t),[(0,1)],(.4,-1,-.4)); a.ik('bd',lambda t:claves([(0,(-.94,.60,.32)),(3.3,(-.94,.60,.32)),(3.6,(-1.0,1.05,.1))],t),[(0,1)],(-.4,-1,-.4)); m.ik('bi',lambda t:claves([(0,(.96,.58,.35)),(3.3,(.96,.58,.35)),(3.6,(1.05,1.0,.1))],t),[(0,1)],(.4,-1,-.4)); m.ik('bd',lambda t:claves([(0,(.52,.58,.32)),(3.4,(.52,.58,.32)),(3.65,(.5,1.1,.0))],t),[(0,1)],(-.4,-1,-.4))
    Z=[]; tz=3.0
    for i,(x,z,w,vx) in enumerate(((-1.5,4.4,90,.30),(1.45,5.2,-90,-.30),(-1.1,6.4,90,.30),(1.2,7.3,-96,-.34),(-1.3,7.9,80,.38),(.75,8.9,-80,-.3),(-.9,9.9,100,.3),(1.2,10.8,-90,-.3))):
        n=TODOS[(i*5)%16]; q=zombi(n,d,x=x,y=0,z=z,yaw=w,bds=14,bis=10,hp=16,tp=12); t1=2.55+.03*i; q.k(t1,'l',x=x+vx*t1).k(t1+.05,x=x+vx*t1); q.kk['yaw']=[(-.001,w,'j'),(2.55,w,'j'),(tz+.28+.05*(i%3),180.,'o')]; q.k(tz-.12,hy=0,hp=16).k(tz+.06+.03*(i%4),'o',hy=(-68 if w<0 else 68)*-1*(-1 if w<0 else -1)*1.,hp=-6).k(tz+.4,hy=0,bds=96,bis=88,hp=-10,tp=12); q.skins=[(-1,n+':o'),(tz+.03*(i%4),n+':z')]
        if i<5: q.k(tz+.5,z=z).k(d,'i',z=max(1.9,z-5.2))
        Z.append(q)
    # el que no habían visto: cae sobre el estante, encima de ellos
    s=zombi('z_paciente',d,x=-.05,y=.55,z=2.6,yaw=180,bds=120,bis=112,tp=10,hp=-14); s.piso=-9; s.skins=[(-1,'z_paciente:z')]; s.ver=lambda t:t>3.62; s.k(3.62,z=2.5,y=.1).k(3.9,'o',z=1.25,y=.62,tp=40,hp=-30,bds=100,bis=92).k(4.2,z=.95,tp=54,hr=14).k(d,z=.7,tp=60,hr=-10); Z.append(s)
    cam=camara([(0,(.0,1.36,-2.45),(-.0,1.13,2),44,0),(2.4,(.0,1.36,-2.0),(-.0,1.16,2),42,0),(3.0,(.0,1.36,-1.9),(-.0,1.20,2),42,0),(3.35,(.0,1.34,-2.0),(-.0,1.20,2),46,2),(d,(.0,.95,-1.55),(.0,1.15,2),52,-5)],11,.012,lambda t:claves([(0,(0,.9,.4)),(2.45,(0,.9,.4)),(2.95,(0,1.3,5.5)),(3.55,(0,1.3,5)),(3.8,(0,1.,.6))],t),1.6,golpes=[(3.02,.012),(3.75,.06),(4.1,.04)])
    camv=camara([(0,(.0,1.42,-3.35),(-.0,1.02,1),66,0),(2.4,(.0,1.42,-3.0),(-.0,1.05,1),65,0),(3.0,(.0,1.42,-2.9),(-.0,1.08,1),65,0),(3.35,(.0,1.40,-3.0),(-.0,1.08,1),66,2),(d,(.0,1.05,-1.35),(.0,1.2,2),66,-5)],11,.012,lambda t:claves([(0,(0,.9,.4)),(2.45,(0,.9,.4)),(2.95,(0,1.3,5.5)),(3.55,(0,1.3,5)),(3.8,(0,1.,.6))],t),1.6,golpes=[(3.02,.012),(3.75,.06),(4.1,.04)])
    on=lambda t:1. if t<3.62 else (0. if int((t-3.62)*22)%2 else 1.)
    return Toma(d,[a,m]+Z,cam,dict(horizonte=(0,0,0),cenit=(0,0,0),luz=(.10,.17,.38),fuerza=.9,niebla=(.010,.020,.042),dens=.05,sol=None),escena=pasillo.pasillo,luces=lambda t:[((0,2.7,12.5),(.30,.52,1),900,.35),((.0,2.75,5.2),(.34,.56,1),150,.25),((.0,2.75,8.6),(.30,.5,1),150,.25),((-1.0,1.9,-1.5),(1,.80,.56),48*on(t),.25),((1.5,1.9,-1.1),(.45,.62,1),26*on(t),.25)]+([((0,1.7,-.9),(1,.18,.10),34*(1-min(1,(t-3.02)/.5)),.3)] if t>3.02 else []),part=P,cosas=lambda t:[('caja',Mt((-1.02,0,1.32),giro(4),.98)),('caja',Mt((.0,0,1.42),giro(-6),.98)),('caja',Mt((1.0,0,1.34),giro(9),.98)),('linterna',Mt((-.05,.03,-.15),giro(-20)),.02)]),camv
@toma
def a1():     # se lo llevan arrastrando
    d=2.0; P=Part(); r=Rn(5); Zs=lambda t:claves([(0,(.2,)),(.25,(.2,)),(.45,(.55,)),(.7,(.62,)),(1.0,(1.5,)),(d,(8.2,))],t)[0]
    a=Actor('medoff:b','normal',d,x=.12,y=0,z=0,yaw=180,lean=64,ap=0,hipy=-9.2,hp=-40,tp=-10,pds=-22,pdk=4,pis=-24,pik=6,vivo=2); a.cosas=[c for c in a.cosas if c[0]!='h_medico']; a.piso=-9; a.capa(lambda t,p:p.update(z=1.1+Zs(t),y=.02,x=.12+.10*math.sin(t*5),roll=9*math.sin(t*7),pds=-22+14*math.sin(t*15),pis=-22+14*math.cos(t*13)))
    MA=lambda s:(lambda t:R3(.12+s*.34+.05*math.sin(t*9+s),.05+.10*max(0,math.sin(t*10+(s>0)*3.1)),-.62+max(0,Zs(t)-.62)+Zs(min(t,.7))*.2)); a.ik('bd',MA(-1),[(0,1)],(-.8,.6,0)); a.ik('bi',MA(1),[(0,1)],(.8,.6,0))
    Z=[]
    for s,n in((-1,'z_policia'),(1,'z_enfermero2')):
        q=zombi(n,d,x=s*.55,y=0,z=0,yaw=190 if s<0 else 170,tp=40,hp=-34,bds=70,bis=70); q.capa((lambda s:lambda t,p:p.update(z=3.1+Zs(t)))(s)); q.ik('bd',(lambda s:lambda t:R3(s*.2-.12,.35,2.42+Zs(t)))(s),[(0,1)],(-.6,-.6,0)); q.ik('bi',(lambda s:lambda t:R3(s*.2+.12,.35,2.42+Zs(t)))(s),[(0,1)],(.6,-.6,0)); Z.append(q)
    for i in range(7): q=zombi(TODOS[(i*3+1)%16],d,x=(-1.1,.9,0,-.6,1.2,.4,-1.2)[i],y=0,z=5.4+i*.9,yaw=180,bds=80,bis=70); q.k(d,'l',z=6.4+i*.9); Z.append(q)
    for k in range(20): t=.3+k*.085; polvo(P,r,t,(.1,.06,.2+Zs(t)),2,(0,.3,-.3),.3,(.05,.4),(.5,.9),(.12,.14,.18),.12)
    LK=lambda t:Mt((-.52,.075,-.10+.02*t),giro(10-16*suave(t/.5)+22*suave((t-.8)/1.),2,40*t)); ld=lambda t:LK(t)[:3,2]
    cam=camara([(0,(.05,.30,-1.55),(.08,.42,2),52,-7),(.7,(.05,.27,-1.45),(.10,.40,2),50,-5),(d,(.05,.30,-1.15),(.05,.62,6),46,3)],15,.02,lambda t:(0,.4,max(.1,Zs(t)-.2)),2.4,golpes=[(.28,.03),(.72,.03)]); camv=camara([(0,(.08,.40,-1.75),(.10,.55,2),66,-7),(.7,(.08,.36,-1.65),(.10,.52,2),64,-5),(d,(.05,.38,-1.3),(.05,.75,6),60,3)],15,.02,lambda t:(0,.4,max(.1,Zs(t)-.2)),2.4,golpes=[(.28,.03),(.72,.03)])
    return Toma(d,[a]+Z,cam,dict(horizonte=(0,0,0),cenit=(0,0,0),luz=(.10,.17,.38),fuerza=.7,niebla=(.008,.016,.034),dens=.075,sol=None),escena=pasillo.pasillo,part=P,focos=lambda t:[(LK(t)[:3,3]+ld(t)*.28,ld(t)+R3(0,.05,0),(1,.92,.76),260,56,.03)],haces=lambda t:[(LK(t)[:3,3]+ld(t)*.26,ld(t),4,.05,1.2,(1,.92,.78),.07)],luces=lambda t:[((0,2.7,12.5),(.30,.52,1),900,.35),((.3,1.5,-1.1),(1,.76,.52),24,.3),((.9,2.6,2.6+Zs(t)),(.40,.60,1),70,.3)],cosas=lambda t:[('linterna',LK(t),1.),('caja',Mt((-1.35,0,.9),giro(34),.9)),('caja',Mt((1.45,0,1.2),giro(-20),.9))]),camv
