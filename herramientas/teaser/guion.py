from toma import *
Rn=random.Random
CIU=lambda z0,z1,x0=-30,x1=75:(lambda x,y,z:(z>z0)&(z<z1)&(x>x0)&(x<x1))
PRO=['z_obrero','z_traje','z_policia','z_paciente','z_enfermero','z_corredor']; COM=['s1343','s162','s1863','s1912','s1833','s1864','s1905','s1948','s1798']
def zn(i,r=None): return PRO[i%6] if (r or Rn(i*7)).random()<.62 else COM[(i*5)%9]
def ceniza(n,caja,sem=1,col=(.30,.27,.25),v=(.35,-.45,.1),d=12,em=0,tam=.035):
    """ceniza o brasas que flotan"""
    P=Part(); r=Rn(sem); (x0,y0,z0),(x1,y1,z1)=caja
    for _ in range(n): P.echa(r.uniform(-d,d*.6),(r.uniform(x0,x1),r.uniform(y0,y1),r.uniform(z0,z1)),tuple(c+r.uniform(-.3,.3) for c in v),d,tam*r.uniform(.5,1.4),tam*.8,col,col,1,em,0,0,r.uniform(-2,2))
    return P
def mas(P,Q): P.l+=Q.l; return P
def fuego(P,rng,x,y,z,t0,t1,k=1.,ritmo=16,ambiente=None):
    t=t0-2.5; q=rng.uniform
    while t<t1:
        t+=rng.expovariate(ritmo*1.6); P.echa(t,(x+q(-.42,.42)*k,y+q(0,.25),z+q(-.42,.42)*k),(q(-.2,.2),q(1.0,2.6)*k**.5,q(-.2,.2)),q(.35,.8),q(.16,.27)*k,.04*k,(2.3,.62,.05),(1.3,.10,.01),1,1)
        if rng.random()<.16: P.echa(t+.3,(x+q(-.3,.3)*k,y+1.3*k,z+q(-.3,.3)*k),(q(.3,.8),q(1.5,2.4),q(-.3,.3)),q(3,5),.35*k,1.7*k,*(((.06,.055,.055),(.10,.09,.09)) if not ambiente else ((.17,.055,.02),(.46,.165,.05))),.17,0,0,.1,q(-.5,.5))
        if rng.random()<.12: P.echa(t,(x,y+.6*k,z),(q(-.8,.8),q(2,4),q(-.8,.8)),q(1,2.4),.05,.02,(6,2.4,.5),(4,.8,.1),1,1,.6,.3)
def titila(t,s=0): return .82+.13*math.sin(t*23+s)+.08*math.sin(t*37+s*2)+.05*math.sin(t*61+s)
def astro(d,col,em,tam,dist=900,c=(21,77,260)):
    d=R3(*d); d/=np.linalg.norm(d); y=math.degrees(math.atan2(d[0],d[2])); R=giro(y,math.degrees(math.asin(d[1]))); return lambda t:[cub(R3(*c)+d*dist,(tam,tam,1),col,em,R)]
ALBA2=amb(ALBA,horizonte=(1.25,.44,.12),cenit=(.07,.085,.16),niebla=(.80,.29,.085),luz=(.42,.44,.62),fuerza=.42,dens=.0105)
TT={}
def toma(f): TT[f.__name__]=f; return f
# ---------------- 1. LA CIUDAD ----------------
@toma
def t01():     # amanecer: la avenida muerta, siluetas lejanas que arrastran los pies
    d=4.0; r=Rn(4); Z=[]
    for i in range(16):
        x,z=r.uniform(11,33),r.uniform(262,300); a=zombi(zn(i),d,x=x,y=76,z=z,yaw=r.uniform(120,240),bds=r.uniform(10,50),bis=r.uniform(5,40)); w=a.base['yaw']*G; a.k(d,'l',x=x+math.sin(w)*d*.5,z=z+math.cos(w)*d*.5); a.paso=2; Z.append(a)
    P=ceniza(260,((6,76,236),(38,92,300)),2); q=Rn(9)
    for (x,y,z,k) in ((31,76,276,1.4),(13,76,290,1.1)): fuego(P,q,x,y,z,0,d,k,16,(.16,.10,.08))
    return Toma(d,Z,camara([(0,(22.9,81.2,243.0),(21.4,81.4,275),36,0),(d,(22.6,77.4,253.2),(21.3,79.6,280),36,0)],3,.02),amb(ALBA2,dens=.0095,sol=((-.045,.125,1),(1,.50,.20),7,.02)),lejos=astro((-.045,.125,1),(1,.62,.25),26,70),recorte=CIU(236,390,-22,72),part=P,luces=lambda t:[((31,77.4,276),(1,.4,.1),420*titila(t),.4),((13,77.4,290),(1,.4,.1),300*titila(t,2),.4)])
@toma
def t02():     # el grupo avanza a contraluz
    d=3.6; L=[]
    for n,x,z,w in (('copixts',21.5,267,'fusil'),('bombera',19.6,268.6,'hacha'),('soldado',23.7,268.3,'fusil'),('motera',17.8,270.4,'escopeta'),('exploradora',25.6,270.6,'machete'),('granjero',21.0,271.8,'escopeta'),('medico',23.2,272.6,'pistola'),('anne',18.9,273.6,'bate'),('soldadora',26.9,273.4,'llave')):
        a=Actor(n,'normal',d,x=x,y=76,z=z,yaw=180,hp=-2); a.k(d,'l',z=z-4.6)
        if w in('fusil','escopeta'): dosmanos(a,w,[(0,(-1.6,.0,5.4,-34,26,14))])
        else: a.base.update(bde=20); unamano(a,w,[(0,(-28,0,0))])
        L.append(a)
    L[0].k(1.5,hy=0).k(2.0,hy=26,ty=5).k(3.0,hy=22)
    P=ceniza(200,((14,76,254),(30,82,276)),5,v=(.8,-.3,-.5),tam=.03)
    return Toma(d,L,camara([(0,(21.1,76.42,259.6),(21.6,77.5,268),40,-1.5),(d,(20.4,76.55,257.2),(21.4,77.35,264),40,1)],7,.03,lambda t:(21.5,77.2,266.6-1.28*t),1.6),amb(ALBA2,sol=((-.01,.135,1),(1,.52,.22),9,.02),fuerza=.62),lejos=astro((-.01,.135,1),(1,.62,.25),28,70),recorte=CIU(255,390,-22,72),part=P,luces=lambda t:[((20,78.6,257),(.55,.62,.9),60,1.2)])
# ---------------- 2. LA OSCURIDAD ----------------
import pasillo
@toma
def t03():     # busca provisiones con la linterna; detrás se encienden los ojos, y al girarse los ilumina
    d=5.0; a=Actor('exploradora','normal',d,x=-.35,y=0,z=1.45,yaw=176,tp=24,hp=16,bis=62,bie=30,bda=8,pds=14,pdk=30,pis=20,pik=34)
    a.k(.5,bis=62).k(.8,bis=70,bie=20).k(1.2,bis=58).k(1.75,bis=66,hy=0).k(2.0,'o',bis=46,hp=4,tp=12).k(2.75,hp=0,tp=8,hy=0,yaw=176).k(3.2,'o',hy=-34,ty=-10).k(3.55,yaw=176,ty=-10,hy=-34,hp=0,tp=6,pds=14,pdk=30,pis=20,pik=34,bis=46).k(3.95,'o',yaw=12,hy=0,ty=0,tp=-4,pds=6,pdk=10,pis=-6,pik=8,bis=60,bie=60)
    a.skins+= [(3.9,'exploradora:b')]
    MA=[(0,(-.62,1.28,1.05)),(1.75,(-.58,1.30,1.05)),(3.5,(-.58,1.32,1.02)),(3.72,(-1.05,1.4,1.5)),(3.98,(-.62,1.46,2.0)),(5,(-.62,1.47,2.0))]; AI=[(0,(.0,.45,.25)),(1.0,(.12,.5,.35)),(1.8,(-.05,.5,.3)),(3.5,(.0,.5,.3)),(3.7,(-3.,1.2,2.2)),(3.95,(-.2,1.2,9)),(4.3,(.35,1.3,9)),(5,(-.1,1.25,9))]
    a.ik('bd',lambda t:claves(MA,t),[(0,1)],(-.6,-1,-.3))
    def LM(t):
        p=claves(MA,t); q=claves(AI,t)-p; q/=np.linalg.norm(q); return Mt(p,giro(math.degrees(math.atan2(q[0],q[2])),math.degrees(math.asin(q[1])))),q
    Z=[]; tz=(2.05,2.6,2.85,3.0,3.1,3.2,3.28,3.36,3.42,3.5,3.55,3.6); r=Rn(3)
    for i,(x,z,t0) in enumerate(zip((-.6,.85,-1.1,.3,-.35,1.1,-1.2,.2,.8,-.7,1.3,-.1),(6.4,7.4,8.0,5.9,8.9,9.3,10.2,10.6,11.4,12.0,12.4,13)
,tz)):
        n=PRO[i%6]; q=zombi(n,d,x=x,y=0,z=z,yaw=180+r.uniform(-12,12),bds=r.uniform(4,20),bis=r.uniform(4,20),hr=r.uniform(-16,16)); q.skins=[(-1,n+':o'),(t0,n+':z')]; q.k(3.95,z=z,bds=q.base['bds'],bis=q.base['bis'],hr=q.base['hr']).k(4.15,'o',bds=96,bis=86,hr=0).k(d,'i',z=z-2.6); Z.append(q)
    on=lambda t:1. if t<4.55 else (0. if int((t-4.55)*26)%2==0 or t>4.82 else .8)
    def fo(t): m,q=LM(t); return [(m[:3,3]+q*.3,q,(1,.90,.72),(70 if t<3.6 else 620)*on(t),74 if t<3.6 else 62,.03)]
    def hz(t): m,q=LM(t); return [(m[:3,3]+q*.26,q,1.0 if t<3.6 else 8,.05,.62 if t<3.6 else 2.2,(1,.92,.78),.10*on(t))]
    return Toma(d,[a]+Z,camara([(0,(1.0,1.75,-1.6),(.25,1.02,3.0),50,0),(3.3,(.85,1.72,-1.3),(.30,1.15,3.4),46,0),(d,(1.05,1.75,-.95),(.42,1.25,4.4),50,2)],11,.018,lambda t:claves([(0,(.15,1.4,1.3)),(2.0,(.15,1.4,1.4)),(2.7,(0,1.6,6.2))],t),2.6),dict(horizonte=(0,0,0),cenit=(0,0,0),luz=(.10,.17,.38),fuerza=.75,niebla=(.006,.011,.024),dens=.035,sol=None),escena=pasillo.pasillo,focos=fo,haces=hz,luces=lambda t:[((0,2.6,15.5),(.25,.45,1),160,.3),((-.05,.95,.55),(1,.80,.55),16 if t<3.6 else 3,.25),((1.9,2.5,-1),(.35,.5,1),14,.3)],part=ceniza(90,((-1.4,.2,-.5),(1.4,2.6,6)),4,(.5,.5,.52),(.03,-.02,.02),10,0,.007),cosas=lambda t:[('caja',Mt((-.2,0,.35),giro(8),.8)),('linterna',LM(t)[0],on(t))])
@toma
def t04():     # la calle a oscuras: se encienden decenas de ojos
    d=2.7; r=Rn(12); Z=[]; k=0
    for f in range(9):
        for c in range(-5-f//2,6+f//2):
            x,z=21.5+c*1.25+r.uniform(-.4,.4)+(f%2)*.6,263+f*2.3+r.uniform(-.6,.6)
            if not 5<x<38: continue
            n=zn(k,r); g=0 if r.random()<.12 and 0<f<5 else 1 if r.random()<.42 else 2; t0=(.25,.95,1.55)[g]+r.uniform(0,.10); a=zombi(n,d,x=x,y=76,z=z,yaw=180+r.uniform(-14,14),bds=r.uniform(3,24),bis=r.uniform(3,20),hr=r.uniform(-14,14),hp=r.uniform(0,14)); a.k(t0-.05,hp=a.base['hp']).k(t0+.25,'o',hp=-6); a.skins=[(-1,n+':o'),(t0,n+':z')]; a.paso=2; Z.append(a); k+=1
    return Toma(d,Z,camara([(0,(21.5,77.7,255.4),(21.5,78.0,266),36,0),(d,(21.5,77.75,256.6),(21.5,78.0,266),36,0)],2,.012),amb(NOCHE,horizonte=(.012,.02,.045),niebla=(.010,.017,.04),dens=.03,sol=((-.3,.5,1),(.4,.55,1),1.6,.02),luz=(.1,.16,.42),fuerza=.2),recorte=CIU(250,340,-20,64))
# ---------------- 3. SOBREVIVIR ----------------
def corre(n,x,z,z1,d,**k): a=Actor(n,'correr',d,x=x,y=76,z=z,yaw=180,**k); a.k(d,'l',z=z1); return a
@toma
def t05():     # huida: la horda viene detrás
    d=3.2; v=5.7; r=Rn(5); L=[corre('anne:b',20.4,278,278-v*d,d),corre('medico',22.5,279.0,279.0-v*d,d),corre('granjero:b',18.9,280.2,280.2-v*d,d),corre('copixts',21.6,281.0,281.0-v*d,d)]
    L[0].k(.9,hy=0).k(1.2,ty=20,hy=60).k(1.75,hy=0,ty=0); unamano(L[0],'bate',[(0,(-20,0,0))]); dosmanos(L[2],'escopeta',[(0,(-1,0,5.2,20,50,0))]); unamano(L[3],'pistola',[(0,(-60,0,0))]); L[3].k(1.5,yaw=180).k(1.9,ty=30,hy=50,bds=60).k(2.7,ty=0,hy=0)
    L[1].k(1.9,lean=0,hipy=0).k(2.12,'o',lean=24,hipy=-3).k(2.6,lean=0,hipy=0)
    Z=[]
    for i in range(46):
        f=i//7; x=14.2+(i%7)*2.25+r.uniform(-.7,.7)+(f%2)*.8; z=284.4+f*1.6+r.uniform(-.7,.7)+abs(i%7-3)*.35; q=zombi(zn(i,r),d,'zcorre',x=x,y=76,z=z,yaw=180+r.uniform(-8,8),bds=r.uniform(60,110),bis=r.uniform(50,100),tp=r.uniform(8,24)); q.k(d,'l',z=z-(v+r.uniform(-.1,.55))*d,x=x+(21-x)*.12); q.paso=1 if f<2 else 2; Z.append(q)
    P=ceniza(150,((12,76,250),(31,82,298)),5,(.4,.24,.12),(.4,.5,.2),10,0,.03); q=Rn(2)
    for x,z in ((15.2,272),(28.5,266),(27,284)): fuego(P,q,x,76,z,0,d,1.2,18)
    return Toma(d,L+Z,camara([(0,(21.6,76.75,272.4),(21,77.55,281),46,-2),(d,(20.7,76.95,272.4-v*d),(21,77.5,281-v*d),46,2)],21,.10,lambda t:(21,77.4,278-v*t),2.4),amb(NOCHE,dens=.016,horizonte=(.05,.05,.08),niebla=(.045,.042,.065),sol=((-.4,.6,1),(.45,.6,1),1.5,.02)),recorte=CIU(250,355,-20,64),part=P,luces=lambda t:[((15.2,77.4,272),(1,.42,.12),900*titila(t),.4),((28.5,77.4,266),(1,.42,.12),900*titila(t,1),.4),((27,77.4,284),(1,.38,.1),1100*titila(t,3),.4),((21,79.6,273-v*t),(1,.62,.35),130,.8)])
def tiros(a,T,P,sem,n0=.0):
    """fogonazo, casquillos, trazadora y retroceso en cada disparo"""
    r=Rn(sem); a.disp=T
    for t in T:
        B=a.boca(t); p=(B@R3(0,1.75*PX,14.4*PX,1))[:3]; v=B[:3,2]; e=(B@R3(-1*PX,2*PX,1*PX,1))[:3]
        P.echa(t,e,tuple(-B[:3,0]*r.uniform(1.6,2.6)+R3(0,r.uniform(1.4,2.2),0)),.9,.035,.035,(.75,.5,.14),(.7,.45,.12),1,0,8,.4,20)
        for _ in range(5): P.echa(t+.01,p,tuple(v*r.uniform(4,9)+R3(*(r.uniform(-1.6,1.6) for _ in range(3)))),r.uniform(.1,.22),.045,.012,(8,4,1),(5,1.5,.2),1,1,3)
        for _ in range(3): P.echa(t+.09,tuple(R3(*p)+v*.25),tuple(v*1.4+R3(r.uniform(-.5,.5),r.uniform(.2,1),r.uniform(-.5,.5))),r.uniform(.5,.9),.05,.22,(.16,.15,.145),(.12,.115,.11),.13,0,0,2,1)
def retro(a,T,k=1.):
    def f(t,p):
        for q in T:
            if 0<=t-q<.3: e=math.exp(-(t-q)*16); p['tp']-=4.5*k*e; p['ty']+=2.2*k*e; p['hp']+=2*k*e; p['z']-=math.cos(p['yaw']*G)*.03*k*e
    return a.capa(f)
def fogon(L,t,largo=22):
    """cubos del fogonazo + luz"""
    C=[];U=[]
    for a in L:
        for q in a.disp:
            e=t-q
            if 0<=e<.065:
                B=a.boca(t); p=(B@R3(0,1.75*PX,14.4*PX,1))[:3]; R=B[:3,:3]; r=Rn(int(q*1000)); k=r.uniform(.8,1.2)*(1 if e<.04 else .5)
                C.append(cub(p+R[:,2]*.16*k,(.12*k,.12*k,.42*k),(1,.78,.4),34,R@rig.rz(r.uniform(0,3))))
                for j in range(4): an=r.uniform(-.2,.2)+j*math.pi/2; w=R@rig.rz(an)@rig.rx(-.7); C.append(cub(p+w[:,2]*.13*k,(.05,.05,.26*k),(1,.6,.2),24,w))
                C.append(cub(p+R[:,2]*(largo/2+1),(.018,.018,largo),(1,.75,.35),9,R)); U.append((tuple(p+R[:,2]*.3),(1,.62,.28),950*k,.12))
    return C,U
def cae(z,t,yaw,fuerza=1.):
    """un infectado recibe el tiro y cae de espaldas"""
    w=(yaw+180)*G; q=z.base; x=q['x']; zz=q['z']; return z.k(t,**{}).k(t+.12,'o',tp=-14,hp=-20,bds=120,bis=130).k(t+.55,'i',lean=-88,hipy=-9,pds=8,pis=-4,ap=0).k(t+.62,lean=-86)
def barricada(cual):     # la barricada
    d=2.3; P=ceniza(120,((12,76,252),(32,82,280)),8,(.4,.24,.12),(.3,.6,-.2),10,0,.03); L=[]
    for i,(n,w,x,yw,T) in enumerate((('soldado','fusil',19.3,4,[.18,.29,.40,.51,.62,1.02,1.13,1.24,1.35,1.70,1.81,1.92,2.03]),('copixts','fusil',21.4,-3,[.08,.20,.32,.80,.92,1.04,1.16,1.52,1.64,1.76]),('motera','escopeta',23.6,-8,[.45,1.42]),('granjero','escopeta',17.0,10,[.92,1.95]))):
        a=Actor(n,'normal',d,x=x,y=76,z=262.6+.15*(i%2),yaw=yw,tp=9,hp=-7,pds=26,pdk=24,pis=-18,pik=14,vivo=1.4); dosmanos(a,w,[(0,AP)]); retro(a,T,1 if w=='fusil' else 2.4); a.T=T; L.append(a)
    r=Rn(6); Z=[]
    for i in range(34):
        f=i//7; x=12.6+(i%7)*2.6+r.uniform(-.8,.8); z=268.2+f*2.5+r.uniform(-.8,.8); q=zombi(zn(i+3,r),d,'zcorre' if i%3 else 'zombi',x=x,y=76,z=z,yaw=180+(x-21)*2.,bds=r.uniform(60,115),bis=r.uniform(50,100)); u=2.6 if i%3 else 1.3; q.k(d,'l',z=z-u*d)
        if cual and 20.8<x<25.5 and f<3: continue
        if i in(1,3,5,9,11): t=.3+.38*(1,3,5,9,11).index(i); q.kk['z']=[]; q.k(t,'l',z=z-u*t).k(t+.5,'o',z=z-u*t+.7); cae(q,t,180); sangre(P,r,t,(x,77.3,z-u*t),(0,1,1.8),30)
        Z.append(q)
    hornea(L); [tiros(a,a.T,P,i) for i,a in enumerate(L)]
    q=Rn(2); [fuego(P,q,x,76,z,0,d,1.3,18) for x,z in ((14,267.5),(29.5,270))]
    def lu(t): return ([((21.8,79.2,267),(1,.66,.4),150,.6)] if cual else [])+[((14,77.4,267.5),(1,.42,.12),900*titila(t),.4),((29.5,77.4,270),(1,.42,.12),900*titila(t,1),.4),((21,80.5,257.5),(.5,.62,1),420 if cual==0 else 160,1.)]+fogon(L,t)[1]
    C=camara([(0,(15.2,77.75,259.4),(22.2,77.3,267),50,-2),(d,(16.8,77.95,258.9),(22,77.25,267),48,2)],31,.05,golpes=[(q,.012) for a in L for q in a.T]) if cual==0 else camara([(0,(23.6,77.45,266.9),(20.0,77.5,262.6),50,3),(d,(22.6,77.35,266.5),(19.7,77.5,262.6),47,-2)],33,.05,lambda t:(20.6,77.5,262.7),2.,golpes=[(q,.012) for a in L for q in a.T])
    T=Toma(d,L+Z,C,amb(NOCHE,dens=.018,horizonte=(.06,.05,.075),niebla=(.05,.042,.06)),recorte=CIU(254,345,-20,64) if cual==0 else CIU(205,276,-20,64),part=P,luces=lu,cosas=lambda t:fogon(L,t)[0]+[('parapeto',Mt((20.4,76,264.2),None,1.0)),('barril',Mt((25.9,76,264.3))),('barril',Mt((14.6,76,264.0),giro(20)))]); T.hecho=L; return T
@toma
def t06a(): return barricada(0)
@toma
def t06b(): return barricada(1)
@toma
def t07():     # primer plano: Copixts dispara, el fogonazo lo ilumina
    d=1.35; P=Part(); T=[.10,.21,.32,.43,.74,.85,.96,1.07]; a=Actor('copixts!:b','normal',d,x=21.4,y=76,z=262.6,yaw=180,tp=8,hp=-5,hy=0,hr=6,vivo=1.6); dosmanos(a,'fusil',[(0,(-2.4,2.6,5.0,0,4,0))]); retro(a,T); hornea([a]); tiros(a,T,P,3); r=Rn(3); Z=[zombi(PRO[i%6],d,x=19+i*1.1,y=76,z=268+r.uniform(0,4),yaw=180) for i in range(6)]
    b=Actor('bombera:b','normal',d,x=23.0,y=76,z=264.3,yaw=185,bds=150,bis=140,bde=30,bie=30); b.k(.5,bds=150,bis=140).k(.85,'i',bds=30,bis=30,tp=30); unamano(b,'hacha',[(0,(40,0,0))])
    T_=Toma(d,[a,b]+Z,camara([(0,(20.55,77.95,259.5),(21.35,77.48,262.6),33,3),(d,(20.75,77.92,259.7),(21.35,77.5,262.6),31,-2)],41,.03,lambda t:(21.3,77.5,262.4),1.3,golpes=[(q,.02) for q in T]),amb(NOCHE,dens=.03,horizonte=(.08,.05,.05),niebla=(.07,.04,.045)),recorte=CIU(258,330,-10,50),part=P,luces=lambda t:[((18.6,77.6,264.5),(1,.4,.1),260*titila(t),.4),((24,78.4,261),(.4,.55,1),70,.6),((20.4,78.6,260),(1,.62,.4),22,.5)]+fogon([a],t)[1],cosas=lambda t:fogon([a],t,16)[0]); T_.hecho=[a]; return T_
@toma
def t08():     # hachazo de la bombera, a cámara lenta en el golpe
    d=2.0; P=Part(); a=Actor('bombera:b','correr',d,x=22.8,y=76,z=265.2,yaw=-60,bds=60,bis=60,bde=50,bie=50); z=zombi('z_obrero',d,x=20.3,y=76,z=266.3,yaw=118); z.k(.55,'l',x=20.75,z=266.15)
    a.k(.45,'l',x=22.1,z=265.6).k(.0,ty=0).k(.42,'o',ty=-34,tp=-14,bds=150,bis=140,bde=60,bie=60,bda=10).k(.62,'i',ty=30,tp=34,bds=52,bis=44,bde=14,bie=20).k(1.2,ty=33,tp=36)
    unamano(a,'hacha',[(0,(30,0,0)),(.42,(55,0,0)),(.62,(8,0,0))]); a.ik('bi',lambda t:a.A0[min(a.n-1,int(t*FPS))][1]['manod']+R3(.02,-.12,0),[(0,.0),(.2,.9),(1,.9)])
    z.k(.60,tp=8,hr=0).k(.70,'o',tp=30,hr=-28,hp=30,ty=20,bds=20,bis=100).k(1.0,'i',lean=40,roll=-26,hipy=-4).k(1.4,lean=78,hipy=-9,roll=-20,ap=0); sangre(P,Rn(2),.62,(20.95,77.65,266.0),(-1.6,-.4,.5),80,.8)
    Z=[zombi(zn(i),d,x=19-i*.9,y=76,z=268+(i%3)*1.6,yaw=140) for i in range(7)]; b=Actor('soldado','normal',d,x=24.9,y=76,z=268.2,yaw=-66,tp=8,hp=-6); dosmanos(b,'fusil',[(0,AP)]); hornea([b]); tb=[.2,.31,.42,.9,1.0]; retro(b,tb); tiros(b,tb,P,5)
    q=Rn(2); fuego(P,q,17.2,76,263.8,0,d,1.5,20); fuego(P,q,26,76,272,0,d,1.4,18)
    tp=lambda t:t if t<.50 else .50+(t-.50)*.22 if t<1.35 else .687+(t-1.35)*1.0
    T_=Toma(d,[a,z,b]+Z,camara([(0,(20.0,76.8,262.2),(21.9,77.4,265.8),44,4),(d,(20.5,76.85,262.5),(21.6,77.25,265.8),40,-3)],51,.03,golpes=[(1.02,.04)]),amb(NOCHE,dens=.02,horizonte=(.09,.05,.05),niebla=(.075,.042,.045)),recorte=lambda x,y,z:CIU(258,335,-14,60)(x,y,z)&~((x>38.5)&(x<47.5)&(z>273)&(z<283)&(y>77.2)),part=P,tiempo=tp,luces=lambda t:[((17.2,77.4,263.8),(1,.42,.12),700*titila(t),.4),((26,77.4,272),(1,.4,.1),800*titila(t,2),.4),((22.5,79.2,262),(.55,.65,1),170,.8)]+fogon([b],t)[1],cosas=lambda t:fogon([b],t)[0]); T_.hecho=[b]; return T_
@toma
def t09():     # el todoterreno atraviesa la horda
    d=3.0; r=Rn(8); P=Part(); v=11.; z0=287.; ZC=lambda t:z0-v*t; XC=lambda t:21.6+.5*math.sin(t*1.7)
    def M(t): return Mt((XC(t),76+.05*abs(math.sin(t*9))+.03*math.sin(t*23),ZC(t)),giro(180-6*math.cos(t*1.7),1.2*math.sin(t*11),2.2*math.sin(t*7)))
    Z=[]
    for i in range(40):
        x=12.5+(i%8)*2.4+r.uniform(-.8,.8); z=262+(i//8)*3.6+r.uniform(-1,1)
        if 14.4<x<20.2 and z<277 and i%9: continue
        q=zombi(zn(i,r),d,x=x,y=76,z=z,yaw=r.uniform(-25,25)+(x-21)*-3,bds=r.uniform(50,110),bis=r.uniform(40,100)); th=(z0-z-3.0)/v
        if abs(x-XC(th))<1.75 and th<d:                     # sale volando
            s=1 if x>=XC(th) else -1; q.k(th,x=x,z=z); q.base['ap']=1; q.piso=70; vx,vy,vz,ro=s*r.uniform(2.4,5),r.uniform(3.6,6.2),-r.uniform(4,7),r.uniform(200,420)*s
            q.res={'lean':(12,1),'roll':(12,1),'hipy':(12,1)}
            def f(t,p,th=th,vx=vx,vy=vy,vz=vz,ro=ro,q=q):
                e=t-th
                if e>0: p['x']+=vx*e; p['z']+=vz*e; y=vy*e-7.5*e*e; p['y']+=max(-.1,y); k=min(1,e*5); p['lean']+=(-ro*min(e,1.2)*.5); p['roll']+=ro*.35*min(e,1.2); p['bds']+=70*k*math.sin(e*13); p['bis']+=70*k*math.cos(e*11); p['pds']+=50*k*math.sin(e*9); p['pis']+=50*k*math.cos(e*10); p['andar']=0; p['ap']=1-k
            q.capa(f); sangre(P,r,th,(x,77.2,z),(vx*.5,2,-3),24)
        else: q.k(d,'l',x=x+(21-x)*.1,z=z+1.5)
        Z.append(q)
    a=Actor('soldadora','normal',d,x=0,y=0,z=0,ap=0,hipy=0,pds=84,pdk=70,pis=84,pik=70,bds=60,bis=60,bde=20,bie=20); b=Actor('soldado','normal',d,x=0,y=0,z=0,tp=6,hp=-4)
    def pega(q,off,yw=0):                                        # va montado: se calcula en el carro
        q.off=off; q.yw=yw; return q
    for k in range(int(d*50)):
        t=k/50; m=M(t)
        for s in(-1,1): p=(m@R3(s*1.05,.1,-1.9,1))[:3]; P.echa(t,p,(s*.8+r.uniform(-.5,.5),r.uniform(.5,1.6),r.uniform(1,3)),r.uniform(.6,1.1),.14,.75,(.16,.13,.11),(.10,.09,.085),.20,0,0,1.5,1)
    q=Rn(2); [fuego(P,q,x,76,z,0,d,1.4,18) for x,z in ((13.5,266),(30,274),(29,257))]
    def co(t): m=M(t); return [('carro',m),('faros',m),('pilotos',m)]+[('rueda',m@Mt(p,rig.rx(v*t/.5))) for p in props.RUEDAS]
    def fo(t): m=M(t); return [((m@R3(s*.72,1.2,2.65,1))[:3],m[:3,:3]@R3(s*.03,-.07,1),(1,.93,.78),2600,48,.06) for s in(-1,1)]
    def hz(t): m=M(t); return [((m@R3(s*.72,1.2,2.62,1))[:3],m[:3,:3]@R3(s*.05,-.03,1),9,.14,2.0,(1,.92,.76),.20) for s in(-1,1)]
    T=Toma(d,[a,b]+Z,camara([(0,(17.6,76.7,262),(21.5,77.3,284),48,-3),(1.5,(17.7,76.75,260.5),(21.6,77.4,272),50,-2),(2.3,(17.9,76.8,258),(21.4,77.3,263),54,4),(d,(18.2,76.9,254),(21.2,77.2,258),52,2)],61,.05,golpes=[(1.55,.03),(1.9,.05),(2.2,.06)]),amb(NOCHE,dens=.017,horizonte=(.05,.05,.075),niebla=(.045,.043,.062),sol=((-.4,.6,1),(.45,.6,1),1.5,.02)),recorte=CIU(246,350,-20,64),part=P,cosas=co,focos=fo,haces=hz,luces=lambda t:[((13.5,77.4,266),(1,.42,.12),900*titila(t),.4),((30,77.4,274),(1,.42,.12),900*titila(t,1),.4),((29,77.4,257),(1,.42,.12),800*titila(t,4),.4),(tuple((M(t)@R3(2.2,3.2,3.4,1))[:3]),(.55,.68,1),260,.6)])
    T.monta=[(a,lambda t:M(t)@Mt((-.47,.62,-.35))),(b,lambda t:M(t)@Mt((.1,1.35,-1.55),giro(-20)))]; dosmanos(b,'fusil',[(0,AP)]); return T

# ---------------- 4. LA AZOTEA ----------------
class Copia:
    """un infectado ya animado, repetido en otro sitio (para llenar calles enteras)"""
    def __init__(s,m,x,z,yaw,dt=0.,y=0.): s.m=m; s.M=Mt((x,y,z),giro(yaw)); s.dt=dt; s.skins=m.skins; s.brillo=0.; s.t0=0.; s.ver=m.ver; s.cosas=[]
def moldes(d,modo='quieto',avanza=0.,t0=0.):
    Z=[]; r=Rn(33)
    for i,n in enumerate(PRO+COM[:6]):
        a=zombi(n,d,'zcorre' if modo=='corre' else 'zombi',x=0,y=0,z=0,yaw=0,bds=r.uniform(20,100),bis=r.uniform(20,90),hp=r.uniform(-24,-8) if modo=='mira' else r.uniform(-8,6))
        if avanza: a.k(t0+r.uniform(0,.25),z=0).k(d,'i',z=avanza*r.uniform(.8,1.15),bds=100,bis=90)
        Z.append(a)
    return Z
def multitud(Z,n,zona,mira,sem=1,cerca=0.,sep=.85,y=76,cam=None):
    r=Rn(sem); P=[]; k=0; (x0,z0,x1,z1)=zona
    while len(P)<n and k<n*40:
        k+=1; x,z=r.uniform(x0,x1),r.uniform(z0,z1)
        if math.hypot(x-mira[0],z-mira[1])<cerca or (cam and abs(x-cam[0])<1.5 and cam[1]<z<cam[2]) or any((x-a)**2+(z-b)**2<sep for a,b,_ in P): continue
        P.append((x,z,math.degrees(math.atan2(mira[0]-x,mira[1]-z))+r.uniform(-14,14)))
    return [Copia(Z[i%len(Z)],x,z,w,0,y) for i,(x,z,w) in enumerate(P)]
AZO=98.
LUNA=((-.90,.150,-.06),(1,.055,.02),1.0,112)
def rec_azotea(x,y,z): return (x>-25)&(x<60)&(z>225)&(z<330)&~((x>40.5)&(x<46.9)&(z>256.5)&(z<270.5)&(y<97))
@toma
def t10():     # lo agarra de la mano cuando ya se caía
    d=3.0; bx,bz=39.52,259.0; G0=lambda t:R3(40.08,AZO+.04,bz+.28)
    c=Actor('cocinero:b','normal',d,x=bx,y=AZO-1.86,z=bz,yaw=90,ap=0,bds=165,bis=70,bde=6,bie=20,hp=-26,vivo=1.5); c.piso=60
    AG=lambda t:claves([(0,(39.5,AZO-1.05,bz-.65)),(.4,(39.58,AZO-.70,bz-.5)),(.72,(39.72,AZO-.30,bz-.34)),(1.2,(39.72,AZO-.30,bz-.34)),(1.6,(39.72,AZO-.27,bz-.34)),(2.4,(39.92,AZO+.30,bz-.32)),(3,(40.12,AZO+.62,bz-.30))],t)
    c.ik('bd',G0,[(0,1),(.86,1),(1.0,0),(1.9,0),(2.2,1)],(-.6,-1,-.5)); c.ik('bi',AG,[(0,1)],(.8,-.6,-.4))
    c.k(.2,y=AZO-1.86).k(.32,'i',y=AZO-1.95).k(.9,y=AZO-1.95,roll=0).k(1.15,'r',y=AZO-2.10,roll=-9,bds=40).k(1.6,y=AZO-2.06,roll=6).k(2.75,y=AZO-1.05,roll=0,x=bx+.10)
    def pata(t,p): e=1 if t<2 else .5; p['pds']+=e*(24+26*math.sin(t*9)); p['pis']+=e*(14+26*math.sin(t*9+2.4)); p['pdk']+=e*(34+24*math.sin(t*9+1)); p['pik']+=e*(30+24*math.sin(t*9+3.6))
    c.capa(pata)
    a=Actor('copixts!:b','normal',d,x=42.6,y=AZO,z=bz+.06,yaw=-90,tp=34,hp=-4,vivo=1.4,ap=0,hipy=-4,pds=60,pdk=95,pis=10,pik=80); a.piso=90; a.k(.52,'o',x=40.42,lean=76,tp=8,pds=4,pdk=6,pis=-8,pik=16,hipy=-8.6,hp=-34).k(1.2,x=40.36,lean=80,hp=-26).k(1.6,x=40.38,lean=78).k(2.45,x=40.72,lean=16,tp=34,pds=88,pdk=112,pis=14,pik=100,hipy=-4.6,hp=2).k(3,x=40.85,lean=6,tp=22)
    a.ik('bd',lambda t:AG(t)+R3(.03,.05,-.03),[(0,0),(.42,.3),(.72,1)],(-.6,-.5,-.6)); a.ik('bi',lambda t:AG(t)+R3(.04,.0,.12),[(0,0),(.9,0),(1.3,1)],(.6,-.5,-.6))
    Z=moldes(d,'mira'); H=multitud(Z,110,(9,244,38.6,284),(38,259),3)
    for q in Z: q.ver=lambda t:False
    H=[q for q in H]; [setattr(q,'ver',lambda t:True) for q in H]
    P=ceniza(120,((34,90,252),(44,102,266)),6,(.7,.16,.05),(.5,.7,.2),8,0,.022); r=Rn(3)
    for _ in range(26): P.echa(.95+r.uniform(0,.25),(40.0+r.uniform(-.1,.1),AZO,bz+r.uniform(-.5,.4)),(r.uniform(-.8,-.1),r.uniform(-.2,.6),r.uniform(-.4,.4)),1.6,r.uniform(.03,.08),.03,(.20,.19,.18),(.18,.17,.16),1,0,8,0,4)
    T=Toma(d,[a,c]+Z+H,camara([(0,(37.7,AZO+2.2,256.6),(39.8,AZO-.75,259.3),54,-5),(1.0,(37.7,AZO+1.7,256.8),(39.9,AZO-.35,259.3),46,-3),(d,(37.4,AZO+.75,257.2),(40.3,AZO+.35,259.35),42,3)],71,.03,golpes=[(1.0,.035)]),amb(ROJA,dens=.012,sol=((-.7,.42,-.55),(1,.30,.18),2.4,.03)),recorte=rec_azotea,part=P,luces=lambda t:[((38.6,AZO+2.4,257.2),(.55,.66,1),95,.6),((24,79,262),(1,.40,.12),2600*titila(t),.6),((33,79,276),(1,.40,.12),2200*titila(t,2),.6)])
    return T
@toma
def t11():     # espalda con espalda; la cámara gira y se eleva: la ciudad entera es de ellos
    d=5.4; cx,cz=43.4,261.0; N=(('copixts','fusil'),('bombera','hacha'),('soldado','fusil'),('anne','bate'),('granjero','escopeta'),('soldadora','llave'),('motera','escopeta'),('medico','pistola'),('exploradora','machete'),('cocinero','cuchilla')); L=[]
    for i,(n,w) in enumerate(N):
        g=-90+i*36; r0=1.75; a=Actor(n,'normal',d,x=cx+math.sin(g*G)*r0,y=AZO,z=cz+math.cos(g*G)*r0,yaw=g,pds=16,pdk=16,pis=-12,pik=10,tp=6,hp=-4,vivo=1.5); u=Rn(i)
        a.k(1.+u.random(),ty=0).k(1.6+u.random(),ty=u.choice((-22,20)),hy=u.choice((-14,16))).k(4.2,ty=-6,hy=0)
        if w in('fusil','escopeta'): dosmanos(a,w,[(0,BA),(.8+u.random()*.5,AP),(d,AP)])
        else: a.base.update(bds=52,bde=48,bis=34,bie=44); unamano(a,w,[(0,(28,0,0))])
        L.append(a)
    Z=moldes(d,'mira'); H=multitud(Z,250,(7,232,38.4,300),(43,261),5,0,.8)+multitud(Z,40,(48.5,254,59,300),(43,261),8)
    for q in Z: q.ver=lambda t:False
    [setattr(q,'ver',lambda t:True) for q in H]; r=Rn(9); S=[]
    for i,(x,z) in enumerate(((41,269.2),(42.6,270),(44.3,269),(45.7,269.8),(40.6,267.4),(46.3,267.6))): q=zombi(PRO[i],d,x=x,y=AZO,z=z,yaw=180+(x-43)*8); q.k(d,'l',z=z-3.2); S.append(q)
    P=ceniza(300,((28,90,248),(54,112,276)),6,(.75,.18,.05),(.5,.8,.2),9,0,.03)
    q=Rn(2); F=((14,250),(31,247),(26,266),(12,276),(33,284),(18,292),(52,280)); [fuego(P,q,x,76,z,0,d,1.7,12) for x,z in F]
    return Toma(d,L+S+Z+H,camara([(0,(47.6,AZO+2.0,258.4),(43.2,AZO+1.35,261.2),46,2),(2.4,(48.4,AZO+2.5,263.0),(42.9,AZO+1.2,261),46,0),(4.2,(50.2,AZO+5.4,266.0),(38.5,AZO-1.6,260.6),50,-1),(d,(52.6,AZO+9.8,267.4),(31,AZO-9.5,259.4),56,0)],81,.03),amb(ROJA,dens=.0072,sol=(LUNA[0][:1]+(.34,-.34),(1,.26,.15),3.2,.03),fuerza=.6),recorte=lambda x,y,z:(x>-80)&(x<62)&(z>200)&(z<335)&~((x>40.5)&(x<46.9)&(z>256.5)&(z<270.5)&(y<97)),part=P,luces=lambda t:[((x,79.4,z),(1,.40,.12),11000*titila(t,i),.6) for i,(x,z) in enumerate(F)]+[((46.6,AZO+3.4,257.6),(.62,.70,1),300,1.)],lejos=astro(LUNA[0],LUNA[1],LUNA[2],LUNA[3],700,(43,98,261)))
# ---------------- 5. LA BENGALA ----------------
FLA=(1,.10,.05)
def chispas(P,f,t0,t1,sem=1,n=90):
    r=Rn(sem); t=t0
    while t<t1: t+=1/n; p=f(t); P.echa(t,p,(r.uniform(-1.4,1.4),r.uniform(.2,2.6),r.uniform(-1.4,1.4)),r.uniform(.2,.7),.028,.012,(7,1.6,.7),(4,.3,.08),1,1,6)
    t=t0
    while t<t1: t+=.045; p=f(t); P.echa(t,p,(r.uniform(-.1,.3),r.uniform(.7,1.2),r.uniform(-.2,.2)),1.8,.05,.35,(.42,.05,.035),(.10,.03,.03),.07,0,0,.4,1)
@toma
def t12():     # oscuridad, respira, levanta la mirada y enciende la bengala
    d=3.3; a=Actor('copixts!','normal',d,x=21.5,y=76,z=262,yaw=180,hp=26,tp=9,hr=3,vivo=1.8,bds=58,bda=10,bde=62,bis=20,bie=30); a.skins=[(-1,'copixts!:c'),(.95,'copixts!'),(1.55,'copixts!:c'),(1.63,'copixts!')]
    a.k(.8,hp=26,tp=9).k(1.35,'o',hp=5,tp=4).k(2.2,hp=0,hr=0,bds=58,bde=62).k(2.9,'o',hp=-3,bds=66,bde=78,bda=14); TE=1.72
    MH=lambda t:claves([(0,(21.95,77.02,261.52)),(1.3,(21.95,77.06,261.50)),(1.72,(21.98,77.12,261.46)),(2.5,(22.05,77.22,261.42)),(d,(22.10,77.34,261.40))],t); GI=giro(-20,72)
    a.ik('bd',MH,[(0,1)],(-.6,-1,.2)); f=lambda t:tuple(MH(t)+GI[:,2]*.27); g=lambda t,W:Mt(MH(t)+GI[:,2]*.03,GI); hornea([a]); P=Part(); chispas(P,f,TE,d,4)
    k=lambda t:0. if t<TE else (min(1,(t-TE)*9)*(1.25*math.exp(-(t-TE)*6)+1)*titila(t))
    T=Toma(d,[a],camara([(0,(21.25,77.36,259.35),(21.47,77.42,262),30,1.5),(d,(21.3,77.44,259.95),(21.47,77.5,262),30,-1)],91,.012,lambda t:(21.5,77.55,261.75),1.6),amb(NOCHE,horizonte=(.004,.006,.012),cenit=(.001,.002,.005),niebla=(.004,.005,.010),dens=.09,luz=(.12,.2,.5),fuerza=.05,sol=None),recorte=CIU(258,300,0,45),part=P,luces=lambda t:[((23.6,78.7,261.2),(.45,.6,1),60,.35),((19.6,78.4,263.2),(.42,.58,1),60,.3),((20.6,77.9,259.6),(.5,.62,1),11,.4)]+([(tuple(R3(*f(t))+R3(-.02,.16,-.22)),FLA,62*k(t),.08)] if t>TE else []),cosas=lambda t:[('bengala' if t>TE else 'bengala_off',g(t,en(a,t)[1]),k(t))]); T.hecho=[a]; return T
@toma
def t13():     # la luz roja descubre que está rodeado
    d=3.7; c=(23.,265.); a=Actor('copixts!','normal',d,x=c[0],y=76,z=c[1],yaw=180,hp=-3,tp=2,bds=150,bda=8,bde=12,bis=14,bie=30,pds=8,pis=-8,vivo=1.6); a.k(.5,hy=0).k(.95,hy=-46,ty=-14).k(1.5,hy=44,ty=16).k(2.1,hy=0,ty=0)
    unamano(a,'bengala',[(0,(70,0,0))]); f=lambda t:tuple(a.punta(t,4.6)); hornea([a]); P=Part(); chispas(P,f,-.6,d,4); TR=1.95
    Z=moldes(d,'corre',9.5,TR); H=multitud(Z,230,(6,241,38.5,294),c,14,3.6,.75,cam=(23.6,253,262))
    for q in Z: q.ver=lambda t:False
    for q in H: q.ver=lambda t:True
    k=lambda t:(.35+.65*suave(t/.35))*titila(t)
    T=Toma(d,[a]+Z+H,camara([(0,(23.3,77.6,260.8),(23.0,77.7,265),44,0),(.7,(23.4,79.2,259.2),(23.0,77.4,265),46,0),(2.3,(23.9,88.5,254.6),(23.0,76.6,265.6),52,3),(d,(24.1,91.0,253.8),(23.0,76.4,265.7),50,6)],95,.03),amb(NOCHE,horizonte=(.010,.012,.022),niebla=(.012,.007,.010),dens=.02,luz=(.10,.14,.34),fuerza=.22,sol=((-.3,.6,.8),(.4,.5,1),.30,.03)),recorte=CIU(222,318,-14,58),part=P,luces=lambda t:[(tuple(R3(*f(t))+R3(0,.45,-.1)),FLA,7000*k(t),.15)]); T.hecho=[a]; return T
