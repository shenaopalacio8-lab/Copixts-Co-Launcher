from g2 import *
import g2
def gente(d,modo,v,n0=0,est='zcorre',**k):
    """moldes que avanzan en línea recta a v m/s (para repetirlos por cientos)"""
    Z=[]; r=Rn(33+n0)
    for i in range(16):
        a=zombi(TODOS[i],d,est,x=0,y=0,z=0,yaw=0,bds=r.uniform(60,112),bis=r.uniform(50,100),hp=r.uniform(-14,4),tp=r.uniform(6,20),**k); w=v*r.uniform(.94,1.06)
        if v: a.k(d,'l',z=w*d)
        a.ver=lambda t:False; Z.append(a)
    return Z
def copias(Z,P,yaw,r,ab=6): 
    L=[Copia(Z[(i*7)%len(Z)],x,z,yaw+r.uniform(-ab,ab),0,76) for i,(x,z) in enumerate(P)]
    for q in L: q.ver=lambda t:True
    return L
def bola(P,r,t0,p,k=1.):
    """explosión: bola de fuego, humo, chispas y escombros"""
    q=r.uniform
    for _ in range(int(230*k)):
        a,b=q(0,6.283),q(-.15,1.35); v=q(3,13)*k; P.echa(t0+q(0,.06),p,(math.cos(a)*math.cos(b)*v,math.sin(b)*v*1.05,math.sin(a)*math.cos(b)*v),q(.45,1.15),q(.25,.55)*k,q(.5,1.2)*k,(1.5,.46,.03),(.75,.12,.006),1,1,-1.2,2.6,q(-4,4))
    for _ in range(int(90*k)):
        a,b=q(0,6.283),q(.1,1.4); v=q(2,8)*k; P.echa(t0+q(.12,.4),(p[0]+q(-1,1),p[1]+q(.3,1.6),p[2]+q(-1,1)),(math.cos(a)*math.cos(b)*v,math.sin(b)*v+1.6,math.sin(a)*math.cos(b)*v),q(2.,3.6),.7*k,q(2.0,3.4)*k,(.30,.12,.05),(.055,.045,.045),.30,0,-.4,1.8,q(-1,1))
    for _ in range(int(200*k)):
        a,b=q(0,6.283),q(0,1.4); v=q(8,26)*k; P.echa(t0,p,(math.cos(a)*math.cos(b)*v,math.sin(b)*v,math.sin(a)*math.cos(b)*v),q(.6,2.0),.07,.02,(8,3.2,.7),(4,.6,.1),1,1,9,.8)
    for _ in range(int(70*k)):
        a,b=q(0,6.283),q(.2,1.3); v=q(6,17)*k; c=q(.03,.10); P.echa(t0,p,(math.cos(a)*math.cos(b)*v,math.sin(b)*v,math.sin(a)*math.cos(b)*v),q(1.2,2.6),q(.10,.32),.12,(c,c*.9,c*.8),(c,c*.9,c*.8),1,0,12,.2,q(-14,14))
# ============ 6. DÍA 2: la horda ============
@toma
def d2a():
    d=3.0; r=Rn(21); Z=gente(d,'',4.6); H=copias(Z,sale(None,330,81.4,146,Z1a,Z1b,r,.62),-90,r); P=Part(); q=Rn(2)
    L=[]
    for i,z in enumerate((275.,277.4,279.8,282.2,284.6,287.)):
        a=Actor(('soldado','motera','copixts','granjero','bombera','soldadora')[i],'normal',d,x=64.6,y=76,z=z,yaw=90,tp=9,hp=-6,pds=26,pdk=24,pis=-18,pik=14); w='escopeta' if i in(1,3) else 'fusil'; dosmanos(a,w,[(0,AP)]); T=[.15+.11*k+.05*i+.35*(k//5) for k in range(18) if .15+.11*k+.05*i+.35*(k//5)<d] if w=='fusil' else [.3+.2*i%.5+k*.8 for k in range(4) if .3+k*.8<d]; retro(a,T,1 if w=='fusil' else 2.4); a.T=T; L.append(a)
    hornea(L); [tiros(a,a.T,P,i) for i,a in enumerate(L)]
    F=[(88,76,274.2,1.7),(103,76,288,1.9),(77,76,288.4,1.4),(119,76,275,2.)]; [fuego(P,q,x,y,z,0,d,k,15) for x,y,z,k in F]
    PO=[(63.2,272.8),(63.2,289.6)]
    K=[(0,(124,99,280.4),(98,79,281),50,5),(1.3,(104,90.5,281.6),(80,77.4,281),50,-3),(d,(80.5,81.6,281),(62,77.0,280.6),52,0)]
    cam=camara(K,81,.05); camv=camara([(t,o,g,f+18,ro) for t,o,g,f,ro in K],81,.05)
    fo=lambda t:[((x,82.2,z),(1,-.20,(281-z)*.028),(.80,.90,1),9500,64,.12) for x,z in PO]; hz=lambda t:[((x+.3,82.2,z),(1,-.20,(281-z)*.028),26,.25,8.,(.80,.90,1),.05) for x,z in PO]
    co=lambda t:[('parapeto',Mt((66.2,76,276.4),giro(90))),('parapeto',Mt((66.2,76,285.4),giro(90)))]+[('poste',Mt((x,76,z),giro(90))) for x,z in PO]+fogon(L,t,30)[0]
    T=Toma(d,L+Z+H,cam,amb(TARDE,dens=.0085,fuerza=.75,horizonte=(.05,.075,.14),niebla=(.045,.06,.11)),recorte=CALLE(50,150,250,312),part=P,cosas=co,focos=fo,haces=hz,luces=lambda t:FUE(t,F,3200)+[((x,78.5,281),(1,.62,.30),300,1.) for x in(63.,)]+fogon(L,t)[1]); T.hecho=L; return T,camv
Z1a,Z1b=272.4,289.6
prop('poste',[(-.10,0,-.10,.10,6.4,.10,'#3a3d42'),(-.7,5.9,-.12,.7,6.5,.10,'#23262a'),(-.62,5.98,.10,-.06,6.42,.13,'#eaf2ff',38),(.06,5.98,.10,.62,6.42,.13,'#eaf2ff',38),(-.5,0,-.5,.5,.18,.5,'#23262a')],1.)
@toma
def d2b():     # detrás del muro: la cámara pasa por la espalda de los que aguantan
    d=2.5; r=Rn(6); P=Part(); L=[]
    for i,(n,w,z,T) in enumerate((('bombera','escopeta',274.6,[.12,1.0]),('soldado','fusil',276.9,[.08,.19,.30,.41,.52,.95,1.06,1.17,1.28,1.39]),('copixts','fusil',279.3,[.30,.41,.52,.63,.95,1.06,1.17,1.60,1.71,1.82,1.93,2.04]),('motera','escopeta',281.7,[.75,1.55]),('soldadora','fusil',284.1,[.9,1.01,1.12,1.23,1.65,1.76,1.87,1.98,2.09,2.2]),('granjero','escopeta',286.5,[1.35,2.12]))):
        a=Actor(n,'normal',d,x=64.75,y=76,z=z,yaw=90+(r.uniform(-7,7)),tp=9,hp=-6,pds=26,pdk=24,pis=-18,pik=14,vivo=1.5); dosmanos(a,w,[(0,AP)]); retro(a,T,1 if w=='fusil' else 2.6); a.T=T; L.append(a)
    Z=[]
    for i in range(44):
        f=i//9; x=69.2+f*1.7+r.uniform(-.5,.5); z=273.4+(i%9)*1.75+r.uniform(-.5,.5); q=zombi(TODOS[(i*7+4)%16],d,'zcorre',x=x,y=76,z=z,yaw=-90+r.uniform(-10,10),bds=r.uniform(70,115),bis=r.uniform(60,104)); q.k(d,'l',x=max(67.9+f*.75,x-3.6*d)); q.paso=1 if f<2 else 2; Z.append(q)
    for i,(z,t0,n) in enumerate(((275.8,.42,'z_policia'),(278.1,.98,'z_paciente2'),(280.5,1.17,'z_obrero2'),(282.9,1.56,'z_corredor2'),(285.3,2.13,'z_traje'))):      # trepan y los tumban
        q=zombi(n,d,x=67.5,y=76.0,z=z,yaw=-90,bds=128,bis=116,tp=30,hp=-26); q.piso=70; q.k(max(.05,t0-.75),y=76.0).k(t0-.05,'o',y=76.75,x=67.05,tp=44); vuela(q,t0,(4.2,3.4,r.uniform(-.8,.8)),300); chorro(P,r,t0,(67.0,77.9,z),(3.2,1.6,0),40,tam=.06,ab=1.7); Z.append(q)
    hornea(L); [tiros(a,a.T,P,i) for i,a in enumerate(L)]; q=Rn(2); F=[(73,76,273.6,1.4),(76,76,286.6,1.6)]; [fuego(P,q,x,y,z,0,d,k,17) for x,y,z,k in F]
    G=[(q_,.010) for a in L for q_ in a.T]
    cam=camara([(0,(62.35,78.35,272.6),(68.2,77.25,276.6),52,-4),(d,(62.2,78.30,283.0),(68.4,77.2,284.6),52,3)],33,.04,golpes=G); camv=camara([(0,(61.6,78.7,273.4),(68.2,77.35,276.0),66,-4),(d,(61.5,78.6,283.6),(68.4,77.3,284.2),66,3)],33,.04,golpes=G)
    co=lambda t:[('parapeto',Mt((66.2,76,276.4),giro(90))),('parapeto',Mt((66.2,76,285.4),giro(90)))]+fogon(L,t,24)[0]
    T=Toma(d,L+Z,cam,amb(TARDE,dens=.02,horizonte=(.07,.075,.12),niebla=(.06,.06,.095)),recorte=CALLE(56,120),part=P,cosas=co,luces=lambda t:FUE(t,F,1300)+[((62.4,81.5,276),(.62,.76,1),700,.6),((62.4,81.5,286),(.62,.76,1),700,.6)]+fogon(L,t)[1]); T.hecho=L; return T,camv
@toma
def d2c():     # corren hacia ti y todo explota detrás
    d=3.0; r=Rn(9); P=Part(); X0=86.; v=5.8; TB=.96; B=(93.5,76.6,281.2)
    tp=lambda t:t if t<TB+.06 else TB+.06+(t-TB-.06)*.30 if t<2.35 else TB+.06+1.33*.0+(2.35-TB-.06)*.30+(t-2.35)*.85
    L=[]
    for n,x,z,w in (('motera',X0,281.3,'escopeta'),('medico',X0+.9,283.1,'pistola'),('soldadora',X0+.6,279.4,'llave')):
        a=Actor(n,'correr',d,x=x,y=76,z=z,yaw=-90); a.k(TB,'l',x=x-v*TB).k(d,'l',x=x-v*TB-(v+.8)*(d-TB)); a.k(TB,lean=0,tp=0,hp=0).k(TB+.10,'o',lean=16,hp=-16,tp=8).k(TB+.45,'o',lean=8,hp=-6); unamano(a,w,[(0,(-30,0,0))]) if w!='escopeta' else dosmanos(a,w,[(0,(-1,0,5.2,20,50,0))]); L.append(a)
    L[0].k(.35,hy=0).k(.62,ty=26,hy=54).k(.90,ty=0,hy=0)
    Z=[]
    for i,(x,z) in enumerate(sale(None,40,88.6,104,274,288.4,r,1.0,evita=((86,281,2.2),))):
        q=zombi(TODOS[(i*5+2)%16],d,'zcorre',x=x,y=76,z=z,yaw=-90+(z-281)*2,bds=r.uniform(70,112),bis=r.uniform(60,104)); x1=x-3.8*TB; dx,dz=x1-B[0],z-B[2]; m=math.hypot(dx,dz); q.k(TB,'l',x=x1); 
        if m<7.5: k=(8.2-m)/8; q.k(d,'l',x=x1); vuela(q,TB+.012*m,(dx/m*11*k-2.4*k,r.uniform(5.5,9)*k+1.2,dz/m*10*k),r.uniform(200,460)*(1 if dz>0 else -1),13)
        else: q.k(d,'l',x=x1-3.4*(d-TB))
        q.paso=1; Z.append(q)
    bola(P,r,TB,(B[0],78.0,B[2]),2.0); mas(P,ceniza(90,((70,76,275),(92,82,287)),5,(.4,.24,.12),(-.6,.5,.2),10,0,.026)); q=Rn(2); F=[(90.5,76,275,1.1),(97,76,287.2,1.4)]; [fuego(P,q,x,y,z,0,d,k,16) for x,y,z,k in F]
    fl=lambda t:0 if t<TB else 90000*math.exp(-(t-TB)*3.6)*min(1,(t-TB)*30)+9000*math.exp(-(t-TB)*.8)
    cam=camara([(0,(X0-5.8,76.75,281.0),(X0+3,77.5,281.2),46,-3),(TB,(X0-9.6,76.8,281.0),(X0,77.6,281.2),46,1),(2.35,(X0-11.0,76.75,280.8),(X0-2,78.2,281.2),50,3),(d,(X0-14.5,76.8,280.8),(X0-4,78.2,281.1),50,4)],44,.05,golpes=[(TB+.02,.12),(TB+.2,.06)]); camv=camara([(0,(X0-6.2,76.8,281.2),(X0+3,77.9,281.2),60,-3),(TB,(X0-10,76.85,281.2),(X0,78.1,281.2),60,1),(2.35,(X0-11.4,76.8,281.0),(X0-2,79.2,281.2),66,3),(d,(X0-15,76.8,281),(X0-4,79.0,281.1),66,4)],44,.05,golpes=[(TB+.02,.12),(TB+.2,.06)])
    return Toma(d,L+Z,cam,amb(TARDE,dens=.014,horizonte=(.07,.075,.13),niebla=(.06,.06,.10)),recorte=CALLE(60,140),part=P,tiempo=tp,cosas=lambda t:[('barril',Mt((B[0]+dx,76,B[2]+dz),giro(a))) for dx,dz,a in((0,0,0),(.9,.3,30),(.3,-.95,60))] if t<TB+.03 else [],luces=lambda t:FUE(t,F,1100)+[((B[0]-5.5,82.,B[2]-3.5),(1,.50,.16),fl(t)*.24,.9),((B[0]-5.5,82.,B[2]+3.5),(1,.50,.16),fl(t)*.24,.9),((X0-8-3*t,79.5,279),(.55,.70,1),190,.8),((X0-7-3*t,78.6,283),(1,.7,.45),60,.6)]),camv
# ============ 7. EL MUTANTE ============
CR,CO,HU,LV='#5d6b3c','#4a5530','#d8ceb0','#ff3a12'
prop('m_tor',[(-7.5,3,-6.5,7.5,8.6,3.6,CR),(-6.2,8,-7.6,6.2,11.4,1.2,CO),(-8.6,4,-5.4,-5.2,10.2,3,CO),(5.2,3.4,-5.6,9.4,11.2,3.2,CR),(-3.4,-.6,2,3.4,3.4,3.4,'#7a2018'),(-2.8,.2,3.3,2.8,.9,3.6,HU),(-2.8,1.5,3.3,2.8,2.2,3.6,HU),(-2.6,.95,3.2,2.6,1.45,3.45,LV,9),(5.8,9.8,-3,8.2,13.6,-1,HU),(3.2,10.8,-6,4.6,15,-4.6,HU),(-7.6,9.4,-3.4,-6,13,-1.8,HU),(-3.2,11,-6.4,-2,14.2,-5.2,HU),(6.2,6,3,8,8,3.5,LV,7),(-7.6,6.4,2.8,-6.6,8.8,3.3,LV,7),(-1,5,3.4,.6,7.6,3.9,LV,6)],k=PX)
prop('m_bs',[(-3.4,-5,-3.4,3.4,2.4,3.4,CR),(-3.7,-1.6,-1,3.7,-.6,1.4,'#7a2018')],k=PX)
prop('m_bi',[(-3.6,-6.4,-3.6,3.6,.6,3.6,CO),(-4.6,-11.6,-4.4,4.6,-5.6,4.6,CR),(-4.2,-12.6,3.2,-2.6,-10.6,5.8,HU),(-1.2,-12.8,3.2,.6,-10.8,6.2,HU),(2.2,-12.6,3.2,3.8,-10.6,5.8,HU),(-4.8,-8.6,-1,4.8,-7.8,1.8,LV,5)],k=PX)
prop('m_ps',[(-3,-5.4,-3,3,.8,3,CO)],k=PX); prop('m_pi',[(-3.2,-6,-3.2,3.2,.6,3.4,CR),(-3.4,-6.2,-2.4,3.4,-4.4,5.4,CO)],k=PX)
def mutante(d,**k):
    a=zombi('z_corredor',d,'zombi',**k)
    for h,p in(('torso','m_tor'),('bdS','m_bs'),('biS','m_bs'),('bdI','m_bi'),('biI','m_bi'),('pdS','m_ps'),('piS','m_ps'),('pdI','m_pi'),('piI','m_pi')): a.cosas.append((p,(lambda h:lambda t,W:W(h))(h)))
    return a
@toma
def d2d():     # el que sale del humo
    d=3.5; r=Rn(4); P=Part(); X=75.; b=mutante(d,x=X+17.5,y=76,z=282.1,yaw=-90,tp=26,hp=-8,bds=24,bis=20,bda=26,bia=26,bde=34,bie=34); b.esc=2.75
    b.k(1.75,'l',x=X+9.8).k(2.05,x=X+9.4).k(d,'l',x=X+8.8); b.k(1.2,tp=26,hp=-8,hy=0).k(1.62,'o',tp=-10,hp=-30,bds=70,bis=70,bda=62,bia=62).k(1.95,tp=-8,hp=-30).k(2.18,'i',tp=44,bds=26,bda=6,hp=0,ty=26).k(2.42,'o',tp=-6,ty=-30,bds=132,hp=-16).k(3.1,tp=16,ty=0,bds=60,bis=60,hp=-14)
    L=[]
    for i,(n,w,x,z,T) in enumerate((('soldado','fusil',X+1.9,278.5,[1.0,1.11,1.22,1.33,1.44,1.9,2.01,2.12]),('copixts','fusil',X+1.5,284.1,[1.12,1.23,1.34,1.45,1.56,1.98,2.09]),('bombera','escopeta',X+2.6,286.0,[1.25,2.05]),('exploradora','pistola',X+3.4,276.6,[]))):
        a=Actor(n,'normal',d,x=x,y=76,z=z,yaw=90,tp=8,hp=-10,pds=22,pdk=20,pis=-16,pik=12,vivo=1.6)
        if w=='pistola': a.base.update(bds=88,bde=6); unamano(a,w,[(0,(-90,0,0))]); a.disp=[]; a.T=[]
        else: dosmanos(a,w,[(0,BA),(.35,BA),(.75,(-2.7,4.6,5.2,-14,0,0))]); retro(a,T,1 if w=='fusil' else 2.4); a.T=T
        a.k(2.35,z=z,tp=8,lean=0).k(2.8,'o',z=z+(-2.2 if z<282 else 2.0),tp=44,hipy=-3,hp=6,pds=60,pdk=90).k(d,tp=48); a.k(2.3,x=x).k(2.8,x=x-.7); L.append(a)
    hornea(L); [tiros(a,a.T,P,i) for i,a in enumerate(L) if a.T]
    # el todoterreno sale volando hacia la cámara
    C0=R3(X+6.6,76,278.7)
    def carro(t):
        e=t-2.30
        if e<=0: return Mt(C0,giro(-60,0,0))
        q=min(e,1.4); return Mt(C0+R3(-9.6*q,6.1*q-4.4*q*q+.3,.9*q),giro(-60+150*q,190*q,120*q))
    pas=(.38,.92,1.46); [polvo(P,r,t,(X+15.5-5.*t,76.2,282.1+(-1)**i*.7),24,(0,1.0,0),1.6,(.2,1.3),(.9,1.6),(.30,.20,.14),.20) for i,t in enumerate(pas)]
    polvo(P,r,2.28,tuple(C0+R3(0,.4,0)),30,(-2,1.8,0),2.2,(.15,1.2),(.8,1.5),(.30,.20,.14),.22)
    for _ in range(90): P.echa(2.29+r.uniform(0,.1),tuple(C0+R3(0,1,0)),(r.uniform(-9,1),r.uniform(0,7),r.uniform(-4,4)),r.uniform(.5,1.2),.06,.02,(8,3,.6),(4,.6,.1),1,1,9,.5)
    F=[(X+22,76,277.5,2.6),(X+23,76,285.6,2.4),(X+13,76,275.0,1.3)]; q=Rn(2); [fuego(P,q,x,y,z,0,d,k,14,(.17,.075,.035)) for x,y,z,k in F]
    for _ in range(110): P.echa(r.uniform(-4,2),(X+r.uniform(13,20),76+r.uniform(0,1),281+r.uniform(-6,6)),(r.uniform(-.9,-.2),r.uniform(.3,.9),r.uniform(-.4,.4)),r.uniform(3,6),1.0,r.uniform(2.4,4),(.32,.13,.05),(.20,.09,.045),.12,0,0,.1,r.uniform(-.3,.3))
    G=[(t,.05) for t in pas]+[(1.62,.03),(2.30,.10),(2.9,.05)]
    K=[(0,(X-2.4,76.55,280.4),(X+8,78.6,281.2),44,-2),(1.5,(X-1.6,76.55,280.3),(X+8,79.4,281.2),48,2),(2.3,(X-1.7,76.55,280.3),(X+8,79.0,281.4),50,-2),(d,(X-2.6,76.6,280.2),(X+7,79.4,281.2),56,-6)]
    cam=camara(K,71,.04,golpes=G); camv=camara([(t,o,(g[0],g[1]+.5,g[2]),f+16,ro) for t,o,g,f,ro in K],71,.04,golpes=G)
    T=Toma(d,[b]+L,cam,amb(TARDE,dens=.024,horizonte=(.16,.085,.06),niebla=(.14,.070,.045),cenit=(.02,.018,.035)),recorte=CALLE(60,140),part=P,cosas=lambda t:[('carro',carro(t))]+[('rueda',carro(t)@Mt(p,rig.rx(t*4))) for p in props.RUEDAS]+fogon(L,t,14)[0],luces=lambda t:FUE(t,F,5200,(1,.46,.16))+[((X+20,83,281.4),(1,.50,.20),9000,1.),((X-1,80,278),(.55,.70,1),150,.8),((X+3.,83,281),(.82,.86,1),3600*suave((t-.5)/.6),.6)]+fogon(L,t)[1]); T.hecho=L; return T,camv
# ============ 8. DÍA 3: queda uno ============
SOL3=lambda X:astro((1,.115,-.012),(1,.075,.012),.70,150,700,(X,77,281))
def tirados(d,L):
    Z=[]
    for i,(x,z,w) in enumerate(L): q=zombi(TODOS[(i*7+1)%16],d,x=x,y=76,z=z,yaw=w,lean=-87,ap=0,hipy=-9.4,bds=(20,110,60)[i%3],bis=(100,30,150)[i%3],bda=30,bia=24,pds=6,pis=-6,hp=0,hr=20); q.vivo=0; q.piso=70; q.capas=[]; q.skins=[(-1,q.skins[0][1].replace(':z',':o'))]; Z.append(q)
    return Z
MUE=[(87,278.4,20),(89.5,284.2,140),(92.5,279.6,250),(84.6,285.4,80),(95,283,10),(98,277.8,190),(83.2,276.8,300),(100,284.6,60),(103,280.4,120),(90.6,287,220)]
@toma
def d3a():
    d=3.5; r=Rn(5); X=86.; a=Actor('copixts!','cojo',d,x=X,y=76,z=281.1,yaw=-90,tp=12,hp=8,vivo=1.4,bds=6,bis=4,bda=8); a.k(d,'l',x=X-1.35*d); a.k(1.6,hp=8).k(2.5,hp=-2); unamano(a,'fusil',[(0,(38,6,0))],dy=-5.8)
    P=ceniza(320,((70,76,274),(112,90,288)),6,(.9,.20,.06),(-.6,.55,.15),12,.8,.028); q=Rn(2); F=[(93,76,275.6,1.7),(101,76,287.2,2.1),(84,76,288.2,1.1),(112,76,276,2.4)]; [fuego(P,q,x,y,z,0,d,k,14,(.10,.016,.014)) for x,y,z,k in F]
    cam=camara([(0,(70.6,76.85,281.0),(90,78.3,281),25,0),(d,(71.4,76.8,280.9),(90,78.2,281),23.5,0)],5,.016,lambda t:(X-1.35*t,77.3,281.1),2.2); camv=camara([(0,(70.6,76.85,281.05),(90,78.9,281.05),36,0),(d,(71.4,76.8,280.95),(90,78.8,281),33,0)],5,.016,lambda t:(X-1.35*t,77.3,281.1),2.2)
    return Toma(d,[a]+tirados(d,MUE),cam,ROJA3|dict(sol=((1,.16,-.03),(1,.20,.10),5,.03)),lejos=SOL3(71),recorte=CALLE(66,190),part=P,luces=lambda t:FUE(t,F,1500,(1,.32,.10))+[((74-.5*t,79,279.6),(.70,.60,.85),120,.9)]),camv
def despiertan(d,TT0,n=46,x0=85.5,x1=112,sem=12,vel=0.,t1=9.):
    r=Rn(sem); Z=[]
    for i,(x,z) in enumerate(sorted(sale(None,n,x0,x1,273.6,288.4,r,1.1))):
        s=TODOS[(i*7+3)%16]; t0=TT0[min(len(TT0)-1,int(r.random()*len(TT0)))]+r.uniform(0,.12); q=zombi(s,d,x=x,y=76,z=z,yaw=-90+r.uniform(-12,12),bds=r.uniform(4,26),bis=r.uniform(4,22),hp=r.uniform(4,18),hr=r.uniform(-14,14)); q.k(t0,hp=q.base['hp']).k(t0+.25,'o',hp=-6); q.skins=[(-1,s+':o'),(t0,s+':z')]
        if vel: q.k(t1,x=x).k(d,'l',x=x-vel*(d-t1))
        q.paso=2; Z.append(q)
    return Z
ESC3=lambda X:[(X+13,76,275.2,1.6),(X+19,76,287.4,2.0),(X+29,76,276,2.4)]
@toma
def d3b():     # sin balas; detrás se encienden los ojos
    d=3.0; X=80.; a=Actor('copixts!','normal',d,x=X,y=76,z=281.05,yaw=-93,tp=8,hp=16,vivo=1.8,bda=10); a.skins=[(-1,'copixts!'),(1.02,'copixts!:c'),(1.10,'copixts!')]
    a.k(.75,hp=16,hy=0).k(1.05,hp=4).k(1.5,hp=0).k(1.78,'o',hy=30,ty=8,hp=2).k(2.25,hy=30).k(2.6,'o',hy=0,ty=0,hp=-4)
    POS=(-2.2,-.8,4.6,-18,20,30); W0={}
    a.ik('bd',lambda t:claves([(0,(X-.36,77.02,280.86)),(.72,(X-.36,77.02,280.86)),(1.0,(X-.30,76.80,280.62)),(1.9,(X-.22,76.86,280.56)),(2.25,(X+.10,77.52,280.52)),(2.5,(X-.40,77.12,280.62)),(d,(X-.40,77.08,280.64))],t),[(0,1)],(-.7,-.8,-.2)); a.ik('bi',lambda t:claves([(0,(X-.52,77.05,281.24)),(.66,(X-.52,77.05,281.24)),(.95,(X-.2,76.72,281.5))],t),[(0,1),(.9,1),(1.3,0)],(.6,-1,-.2))
    FU=lambda t:Mt((X-.46-.25*max(0,t-.72),77.02-max(0,t-.72)**2*4.9-.0,281.0),giro(-20-60*max(0,min(.45,t-.72)),-16-120*max(0,min(.45,t-.72)),20))
    MT=lambda t:claves([(1.9,(X-.22,76.86,280.56)),(2.25,(X+.10,77.52,280.52)),(2.5,(X-.40,77.12,280.62)),(d,(X-.40,77.08,280.64))],t)
    P=ceniza(240,((74,76,276),(100,84,287)),6,(.9,.20,.06),(-.5,.5,.12),10,.8,.018); q=Rn(2); F=ESC3(X); [fuego(P,q,x,y,z,0,d,k,14,(.10,.016,.014)) for x,y,z,k in F]
    fo=lambda t:claves([(0,(X-.3,77.4,281)),(1.35,(X-.3,77.4,281)),(1.65,(X+10,77.4,281)),(2.2,(X+10,77.4,281)),(2.5,(X-.3,77.4,281))],t)
    cam=camara([(0,(X-2.55,77.30,280.72),(X,77.36,281.12),40,1),(d,(X-2.15,77.34,280.82),(X,77.42,281.10),40,-1)],9,.018,fo,2.0); camv=camara([(0,(X-2.55,77.30,280.86),(X,77.44,281.08),54,1),(d,(X-2.15,77.34,280.90),(X,77.48,281.08),54,-1)],9,.018,fo,2.0)
    return Toma(d,[a]+despiertan(d,(1.42,1.62,1.95)),cam,ROJA3|dict(sol=((1,.16,-.03),(1,.20,.10),4,.03),dens=.022),lejos=SOL3(X),recorte=CALLE(70,190),part=P,luces=lambda t:FUE(t,F,1300,(1,.32,.10))+[((X-2.4,78.6,279.9),(1,.74,.60),55,.5),((X-1.6,77.6,282.6),(.66,.62,1),26,.4)],cosas=lambda t:([('fusil',FU(t))] if t<1.18 else [])+([('machete',Mt(MT(t),giro(150-242*suave((t-2.12)/.4),-28,0)))] if t>2.02 else [])),camv
@toma
def d3c():     # te mira y te ofrece un arma
    d=4.0; X=80.; r=Rn(3)
    K=[(0,(X-2.25,77.60,280.9),(X,77.42,281.05),48,0),(2.2,(X-1.95,77.60,280.95),(X,77.42,281.05),46,-1),(2.75,(X-1.90,77.60,280.95),(X,77.45,281.1),46,1),(3.3,(X-1.6,77.62,280.9),(X+4,77.5,281.2),50,0),(d,(X-1.2,77.62,280.8),(X+8,77.45,281.1),54,-2)]
    cam=camara(K,13,.02); camv=camara([(t,o,g,f+15,ro) for t,o,g,f,ro in K],13,.02); cam=camv if VERT[0] else cam
    a=Actor('copixts!','normal',d,x=X,y=76,z=281.1,yaw=-92,tp=4,hp=0,vivo=1.5,bda=10); a.k(.35,hp=6,hy=8).k(.8,'o',hp=0,hy=0).k(1.5,tp=8).k(2.45,hp=-2).k(2.62,hp=12).k(2.8,hp=0).k(2.85,yaw=-92,z=281.1).k(3.45,'j',yaw=84,z=281.75,x=X+.35).k(d,x=X+.9)
    BT=lambda t:claves([(0,(X-.1,76.75,281.45)),(.55,(X-.15,76.80,281.45)),(1.25,(X-.72,77.14,281.14)),(2.15,(X-.74,77.14,281.14)),(2.5,(X-.74,77.16,281.14))],t)
    a.ik('bi',BT,[(0,1),(2.35,1),(2.75,0)],(.6,-1,-.1)); a.ik('bd',lambda t:claves([(0,(X-.40,77.10,280.72)),(2.7,(X-.40,77.02,280.70))],t),[(0,1),(2.7,1),(3.1,0)],(-.7,-1,-.1)); a.cosas.append(('machete',lambda t,W:Mt(W('manod'),giro(-92,-28,0))))
    m=primera(cam,d,abajo=1.45,atras=.20); TM=2.25; MH=lambda t:claves([(0,rel(cam,(.40,-.85,.25))(0)),(1.45,rel(cam,(.40,-.80,.3))(1.45)),(TM,BT(TM)+R3(-.16,-.03,-.12)),(2.6,rel(cam,(.24,-.26,.66))(2.6)),(3.3,rel(cam,(.34,-.26,.62))(3.3)),(d,rel(cam,(.34,-.20,.62))(d))],t)
    m.ik('bd',MH,[(0,1)],(-.6,-1,.1)); m.ik('bi',rel(cam,(-.5,-.95,.2)),[(0,1)],(.6,-1,.1))
    def bate(t):
        if t<TM: return Mt(BT(t)+R3(0,0,0),giro(-14+20*suave((t-.6)/.6),-60+62*suave((t-.5)/.8),0)@giro(0,0,0))
        c=cam(t); y=math.degrees(math.atan2(*(c['g']-c['o'])[[0,2]])); k=suave((t-TM)/.5); return Mt(MH(t),giro(6*(1-k)+(y+4)*k if False else (6+(y-6)*k),2+58*k,0))
    P=ceniza(260,((74,76,276),(104,84,287)),6,(.9,.20,.06),(-.5,.5,.12),10,.8,.018); q=Rn(2); F=ESC3(X); [fuego(P,q,x,y,z,0,d,k,14,(.10,.016,.014)) for x,y,z,k in F]
    return Toma(d,[a,m]+despiertan(d,(-1.,),60,86,116,12,3.6,2.6),cam,ROJA3|dict(sol=((1,.16,-.03),(1,.20,.10),4,.03),dens=.020),lejos=SOL3(X),recorte=CALLE(70,190),part=P,luces=lambda t:FUE(t,F,1300,(1,.32,.10))+[((X-2.6,78.8,279.9),(1,.76,.62),75,.5),((X-1.8,77.9,282.7),(.66,.62,1),30,.4),(tuple(cam(t)['o']+R3(.1,.45,.25)),(1,.80,.66),9,.25)],cosas=lambda t:[('bate',bate(t))]),camv
# ============ 9. LA CARGA ============
HER=(('copixts!','machete'),('bombera','hacha'),('anne','bate'),('soldado','fusil'),('granjero','escopeta'),('motera','escopeta'),('exploradora','machete'),('medico','bate'),('soldadora','llave'),('cocinero','cuchilla'))
@toma
def d3d():     # no estaba solo: todos corren con él
    d=2.0; v=6.2; X=74.; L=[]; r=Rn(7)
    for i,(z,dx,t0,dz) in enumerate(((281.,0,0,0),(279.4,-.9,.25,-2.6),(282.8,-1.0,.40,2.8),(277.9,-1.9,.55,-3.0),(284.3,-2.0,.65,3.0),(280.2,-2.8,.0,0),(281.9,-3.2,.0,0),(276.6,-3.0,.75,-3),(285.7,-3.1,.85,3),(279.0,-4.6,0,0),(283.2,-4.9,0,0),(281.1,-5.8,0,0),(277.6,-6.0,0,0),(284.9,-6.3,0,0),(280.0,-7.6,0,0),(282.6,-7.9,0,0),(278.6,-9,0,0),(284,-9.3,0,0),(281.4,-10.4,0,0),(276.8,-10.8,0,0))):
        n,w=HER[i%10]; b=':b' if n not in('soldado',) else ''; a=Actor((n+b) if i else 'copixts!:b','correr',d,x=X+dx,y=76,z=z+dz,yaw=90,tp=4); a.k(d,'l',x=X+dx+v*d)
        if dz: a.k(t0,z=z+dz).k(t0+.55,'o',z=z)
        if w in('fusil','escopeta'): dosmanos(a,w,[(0,(-1.4,2.2,5.2,-8,22,8))])
        else: a.base.update(bds=54 if i%3 else 110); unamano(a,w,[(0,(26,0,0))])
        a.paso=1 if i<10 else 2; L.append(a)
    P=ceniza(200,((72,76,275),(98,83,287)),6,(.9,.20,.06),(-.9,.5,.12),10,.8,.022); q=Rn(2); F=[(78,76,274.4,1.6),(87,76,288,1.7),(70,76,288,1.6)]; [fuego(P,q,x,y,z,0,d,k,16,(.10,.016,.014)) for x,y,z,k in F]
    for k in range(60): polvo(P,r,k*d/60,(X-1+v*k*d/60-r.uniform(0,6),76.1,281+r.uniform(-4,4)),1,(-1,.7,0),.6,(.12,.8),(.6,1.1),(.40,.10,.07),.13)
    cam=camara([(0,(X+3.4,76.75,281.5),(X-1.4,77.45,281.05),48,-3),(d,(X+3.9+v*d,76.65,280.7),(X-1.2+v*d,77.5,281.0),52,3)],27,.07,lambda t:(X+v*t,77.4,281),3.2); camv=camara([(0,(X+3.4,76.75,281.4),(X-1.4,77.75,281.05),62,-3),(d,(X+3.9+v*d,76.65,280.8),(X-1.2+v*d,77.9,281.0),66,3)],27,.07,lambda t:(X+v*t,77.4,281),3.2)
    return Toma(d,L,cam,ROJA3|dict(sol=((1,.30,-.10),(1,.34,.18),7,.03),dens=.014),recorte=CALLE(40,100),part=P,luces=lambda t:FUE(t,F,1200,(1,.32,.10))+[((X+4.2+v*t,79.2,280.),(1,.70,.5),130,.7)]),camv
@toma
def d3e():     # choque
    d=2.5; r=Rn(17); XC=84.; v=5.6; tc=2.42; H=[]; M=[]
    for i,(n,w) in enumerate(HER):
        a=Actor(n+(':b' if n!='soldado' else ''),'correr',d,x=0,y=0,z=0,yaw=0,tp=4); a.k(d,'l',z=v*d); a.ver=lambda t:False
        if w in('fusil','escopeta'): dosmanos(a,w,[(0,(-1.4,2.2,5.2,-8,22,8))])
        else: a.base.update(bds=54 if i%3 else 110); unamano(a,w,[(0,(26,0,0))])
        M.append(a)
    for i,(x,z) in enumerate(sorted(sale(None,48,XC-v*tc-17,XC-v*tc-.6,275.2,287.6,r,1.0),reverse=True)): c=CopiaA(M[i%10],x,z,90+r.uniform(-3,3)); H.append(c)
    a0=Actor('copixts!:b','correr',d,x=XC-v*tc+1.2,y=76,z=281.2,yaw=90,bds=120); a0.k(d,'l',x=XC-v*tc+1.2+v*d); unamano(a0,'machete',[(0,(26,0,0))])
    Z=gente(d,'',v); HZ=copias(Z,sale(None,300,XC+v*tc+.8,XC+v*tc+42,273,289.2,r,.62),-90,r)
    P=ceniza(260,((66,76,274),(112,90,288)),6,(.9,.20,.06),(-.2,.55,.12),10,.8,.03); q=Rn(2); F=[(78,76,274.2,1.7),(92,76,288.2,1.9),(104,76,274.4,2.2),(66,76,288,1.8),(118,76,287,2.4)]; [fuego(P,q,x,y,z,0,d,k,14,(.10,.016,.014)) for x,y,z,k in F]
    for k in range(130): t=r.uniform(-.6,d); s=r.choice((-1,1)); polvo(P,r,t,(XC-s*(v*(tc-t)+r.uniform(1,12)),76.1,281+r.uniform(-6,6)),1,(s*2,.7,0),.6,(.2,1.2),(.7,1.4),(.40,.11,.08),.13)
    K=[(0,(XC-2.,95.5,290.0),(XC,76.6,280.6),64,4),(1.4,(XC-1.2,87.0,289.8),(XC,76.9,280.8),62,0),(d,(XC-.2,78.4,288.6),(XC+.1,77.3,281),50,-3)]
    cam=camara([(0,(XC-25,84.8,284.6),(XC-4,77.2,281),50,3),(1.4,(XC-16,82.0,283.6),(XC+1,77.6,281),50,0),(d,(XC-7.8,79.1,282.7),(XC+3,77.7,281.1),50,-3)],29,.05); camv=camara([(0,(XC-25,85.5,281.4),(XC-4,77.2,281),62,3),(1.4,(XC-15.5,82.4,281.2),(XC+1,77.6,281),62,0),(d,(XC-7.6,79.2,281.),(XC+3,77.7,281.1),60,-3)],29,.05)
    return Toma(d,[a0]+M+H+Z+HZ,cam,ROJA3|dict(sol=((.7,.55,.45),(1,.30,.16),5,.03),dens=.010,fuerza=.8),recorte=CALLE(46,140),part=P,luces=lambda t:FUE(t,F,3000,(1,.34,.10))),camv
class CopiaA(Copia):
    """héroe repetido, con su arma"""
    def __init__(s,m,x,z,yaw): super().__init__(m,x,z,yaw,0,76); s.ver=lambda t:True

@toma
def z1():     # último golpe: salta de la oscuridad (termina donde empieza el video, para que se repita solo)
    d=.6; X,Z0=84.,281.; a=zombi('z_paciente',d,'zcorre',x=X+3.4,y=76,z=Z0+.05,yaw=-90,bds=110,bis=104,bde=20,bie=24,tp=14,hp=-14,hr=8); a.k(.40,'i',x=X+1.12,bds=98,bis=90,tp=16,hp=-10,hr=-10).k(.5,x=X+1.06)
    K=[(0,(X,77.60,Z0),(X+4,77.55,Z0+.1),62,2),(d,(X,77.60,Z0),(X+4,77.55,Z0+.1),62,-4)]; cam=camara(K,5,.05); camv=camara([(t,o,g,f+14,r) for t,o,g,f,r in K],5,.05)
    return Toma(d,[a],cam,dict(horizonte=(.004,.006,.012),cenit=(.002,.003,.006),luz=(.1,.14,.3),fuerza=.15,niebla=(.004,.006,.012),dens=.03,sol=None),escena=None,focos=lambda t:[((X-.25,78.0,Z0),(1,-.12,0),(1,.93,.82),(40+130*t/.5)*(0 if t<.04 or .12<t<.16 else 1),70,.05)],luces=lambda t:[((X+5,79.5,Z0+2),(1,.16,.08),260,.4)]),camv
g2.TT=TT
