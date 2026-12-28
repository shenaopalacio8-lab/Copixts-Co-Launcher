# Decorados, objetos, luces y partículas
import numpy as np,math,random
import mundo as m,rig,nbtlib
from mundo import Malla,capa,BASE,LUZ
E4=np.eye(4)
def T(x=0,y=0,z=0,R=None): return rig.M(R,(x,y,z))
def giro(yaw=0,pitch=0,roll=0): g=rig.G; return rig.ry(yaw*g)@rig.rx(pitch*g)@rig.rz(roll*g)
OBJ={}
def obj(n,cajas):
    k=Malla()
    for c in cajas: k.caja(*c[:6],c[6],1)
    OBJ[n]=k.arr()[0]
obj('puerta',[(0,0,-.09,1,2,.09,'light_gray_concrete'),(.12,1.15,-.1,.88,1.8,.1,'metal'),(.8,.86,-.17,.9,.95,.17,'negro'),(.1,.1,-.1,.9,.95,.1,'white_concrete')])
obj('puertap',[(0,0,-.5,.14,2,.5,'gray_concrete'),(-.02,1.25,-.3,.16,1.65,.3,'metal'),(-.05,.85,.3,.19,.95,.42,'amarillo')])
obj('libro',[(-.17,0,-.13,0,.02,.13,'rojo'),(-.16,.02,-.12,0,.045,.12,'papel'),(0,0,-.13,.17,.02,.13,'rojo'),(0,.02,-.12,.16,.045,.12,'papel')])
obj('hoja',[(0,0,-.12,.155,.006,.12,'papel')])
obj('consola',[(-.17,-.07,-.02,.17,.07,.02,'negro'),(-.1,-.055,.02,.1,.055,.025,'pantalla'),(-.16,-.04,.02,-.115,.0,.035,'rojo'),(.115,-.04,.02,.16,.0,.035,'boton4')])
obj('movil',[(-.05,-.1,-.01,.05,.1,.01,'negro'),(-.043,-.09,.01,.043,.09,.014,'pantalla')])
obj('vaso',[(-.045,-.06,-.045,.045,.07,.045,'blanco'),(-.04,.05,-.04,.04,.072,.04,'cafe')])
obj('carrito',[(-.4,.1,-.26,.4,1.0,.26,'metal'),(-.42,1.0,-.28,.42,1.05,.28,'blanco'),(-.3,1.05,-.15,-.18,1.3,-.03,'verde'),(-.1,1.05,.02,.02,1.28,.14,'naranja'),(.1,1.05,-.12,.2,1.17,-.02,'blanco'),(.22,1.05,-.1,.32,1.17,0,'blanco'),(.38,.95,-.26,.5,1.0,.26,'negro'),(-.35,0,-.2,-.25,.1,-.1,'negro'),(.25,0,-.2,.35,.1,-.1,'negro'),(-.35,0,.1,-.25,.1,.2,'negro'),(.25,0,.1,.35,.1,.2,'negro')])
obj('maleta',[(-.3,-.22,-.1,.3,.22,.1,'cafe'),(-.31,-.05,-.11,.31,.05,.11,'amarillo'),(-.1,.22,-.03,.1,.28,.03,'negro')])
obj('mascara',[(-.05,-.06,-.05,.05,.05,.05,'amarillo'),(-.008,.05,-.008,.008,1.6,.008,'blanco')])
obj('mando',[(-.03,-.45,-.03,.03,0,.03,'negro'),(-.2,0,-.03,.2,.05,.03,'negro'),(-.2,0,-.035,-.14,.2,.035,'negro'),(.14,0,-.035,.2,.2,.035,'negro')])
obj('astilla',[(-.1,-.06,-.04,.1,.06,.04,'gray_concrete')])
obj('luzr',[(-.2,-.1,-.2,.2,.1,.2,'luzroja')]); obj('luzg',[(-.2,-.1,-.2,.2,.1,.2,'luzverde')]); obj('luzb',[(-.2,-.2,-.2,.2,.2,.2,'faro')])
obj('letrero',[(-.02,-.15,-.4,.02,.15,.4,'luzroja')])
def arma():
    D={}
    B,a=m.peli(); I=m.interior(B,a); D['cab'],D['cab_v']=I.arr(); D['asientos']=a
    # exterior centrado
    c=(44,0,.5); X=Malla(); fus={k:v for k,v in B.items() if k in m.casco or v[0] in('iron_block','light_gray_stained_glass')}; fus.update(m.ALAS); fus.update(m.COLA); X.bloques(fus,c); D['ext'],D['ext_v']=X.arr()
    Y=Malla(); Y.bloques(m.MOT,c); D['mot']=Y.arr()[0]; Y=Malla(); Y.bloques(m.TREN,c); D['tren']=Y.arr()[0]
    F=Malla()
    for i in range(3): 
        ang=i*60
        F.caja(-.15,-1.9,-.22,.15,1.9,.22,'gray_concrete',1) if i==0 else F.caja(-.12,-.22,-1.9,.12,.22,1.9,'gray_concrete',1) if i==1 else F.caja(-.3,-.35,-.35,.2,.35,.35,'white_concrete',1)
    D['fan']=F.arr()[0]
    # nubes de Minecraft
    BASE['nube']=(214,222,236); r=np.random.default_rng(5); n=44
    def suav(n,f,s): 
        g=np.random.default_rng(s).random((f,f)); u=np.arange(n)/n*f; i=u.astype(int); q=u-i; q=q*q*(3-2*q); a=g[i%f][:,i%f]; b=g[(i+1)%f][:,i%f]; c_=g[i%f][:,(i+1)%f]; d=g[(i+1)%f][:,(i+1)%f]; return (a*(1-q[:,None])+b*q[:,None])*(1-q)+(c_*(1-q[:,None])+d*q[:,None])*q
    h=suav(n,8,1)*.6+suav(n,18,2)*.4; N=Malla(); S=14
    for i in range(n):
        for j in range(n):
            if h[i,j]>.53: al=5+9*(h[i,j]-.53)/.3; x,z=(i-n/2)*S,(j-n/2)*S; N.caja(x,-al*.4,z,x+S,al,z+S,'nube',1)
    D['nubes']=N.arr()[0]; D['nubesL']=n*S
    W=Malla(); W.caja(-900,-.1,-900,900,0,900,'negro'); D['agua']=W.arr()[0]
    # ---- isla ----
    n=260; hh=suav(n,7,3)*9+suav(n,16,4)*3.4+suav(n,40,8)*1.2; X_,Z_=np.meshgrid(np.arange(n)-n/2,np.arange(n)-n/2,indexing='ij')
    dist=np.sqrt((np.maximum(0,np.abs(X_)-62)/40)**2+(np.maximum(0,np.abs(Z_)-26)/22)**2); k=np.clip(dist,0,1); k=k*k*(3-2*k)
    rad=np.sqrt((X_/118)**2+((Z_+6)/104)**2); isla=np.clip((1.02-rad)*7,0,1); H=(hh-2)*k*1.25; mar=np.clip((-Z_-58)/22,0,1); H=H*(1-mar)-mar*3.2; H=np.floor(H*isla-(1-isla)*8+.5).astype(int); D['H']=H
    I=Malla(); NIV=-2
    def tipo(y,x,z): return 'arena' if y<=NIV+1 or (Z_[x,z]<-50 and y<1) else 'hierba'
    for x in range(1,n-1):
        for z in range(1,n-1):
            y=H[x,z]; 
            if y<NIV-4: continue
            en=(6<=X_[x,z]+56<106) and (14<=Z_[x,z]+32<50); 
            t=tipo(y,x,z); X0,Z0=X_[x,z],Z_[x,z]
            ao=[1.]*4
            for q,(a,b) in enumerate(((-1,1),(1,1),(1,-1),(-1,-1))):
                s=int(H[x+a,z]>y)+int(H[x,z+b]>y)+int(H[x+a,z+b]>y); ao[q]=(1.,.8,.6,.42)[s]
            if not en: I.cara([(X0,y,Z0+1),(X0+1,y,Z0+1),(X0+1,y,Z0),(X0,y,Z0)],(0,1,0),[(0,1),(1,1),(1,0),(0,0)],t,ao)
            for (a,b,ps,nn) in ((1,0,lambda yy:[(X0+1,yy,Z0+1),(X0+1,yy,Z0),(X0+1,yy+1,Z0),(X0+1,yy+1,Z0+1)],(1,0,0)),(-1,0,lambda yy:[(X0,yy,Z0),(X0,yy,Z0+1),(X0,yy+1,Z0+1),(X0,yy+1,Z0)],(-1,0,0)),(0,1,lambda yy:[(X0,yy,Z0+1),(X0+1,yy,Z0+1),(X0+1,yy+1,Z0+1),(X0,yy+1,Z0+1)],(0,0,1)),(0,-1,lambda yy:[(X0+1,yy,Z0),(X0,yy,Z0),(X0,yy+1,Z0),(X0+1,yy+1,Z0)],(0,0,-1))):
                for yy in range(max(H[x+a,z+b],y-9),y): I.cara(ps(yy),nn,[(0,1),(1,1),(1,0),(0,0)],('hierba_l' if t=='hierba' else 'arena') if yy==y-1 else ('tierra' if t=='hierba' else 'arena'),(.72,.72,1,1) if yy==H[x+a,z+b] else (1,)*4)
    r=random.Random(11); AR={}; arboles=[]
    for _ in range(900):
        x,z=r.randrange(8,n-8),r.randrange(8,n-8); a,b=X_[x,z],Z_[x,z]; y=H[x,z]
        if y<=NIV+1 or (abs(a)<66 and abs(b)<23) or any((a-c)**2+(b-d)**2<18 for c,_,d,_ in arboles) or len(arboles)>230 or (b<-40) or (-64<a<48 and 18<b<54): continue
        if a>40 and abs(b)<30: continue               # claro por donde entra el avión
        al=r.randint(5,9); arboles.append((a,y,b,al)); tt=r.choice(['hojas','hojas2'])
        for i in range(al): AR[(int(a),y+i,int(b))]=('tronco',{})
        for dy in range(-3,3):
            R=[2,3,3,2,2,1][dy+3]
            for dx in range(-R,R+1):
                for dz in range(-R,R+1):
                    if dx*dx+dz*dz<=R*R+1 and r.random()>.1: AR.setdefault((int(a)+dx,y+al+dy,int(b)+dz),(tt,{}))
    I.bloques(AR); D['isla']=I.arr()[0]; D['arboles']=arboles
    # ---- avión roto del evento ----
    f=nbtlib.load('/home/claude/copixts-co-launcher/servidor-minecraft/datapacks/copixts-evento/data/copixts/structures/avion.nbt')
    pal=[(str(q['Name']).split(':')[1],{k:str(v) for k,v in q.get('Properties',{}).items()}) for q in f['palette']]; cam={'coarse_dirt':'tierra','gravel':'piedra','sand':'arena','rooted_dirt':'tierra','tuff':'piedra','black_concrete_powder':'quemado','magma_block':'brasa','hay_block':'quemado','coal_block':'quemado','redstone_lamp':'gray_concrete','shroomlight':'lampara'}
    RT={}; fg=[]
    for b in f['blocks']:
        nn,pp=pal[int(b['state'])]; p=tuple(int(c) for c in b['pos'])
        if nn in('air','cobweb'): continue
        if nn=='campfire': fg.append((p[0]-56+.5,p[1]-4,p[2]-32+.5)); continue
        RT[p]=(cam.get(nn,nn),pp)
    # suelo bajo la zona del avión
    for x in range(6,106):
        for z in range(14,50): 
            if (x,3,z) not in RT and (x,2,z) not in RT: RT[(x,3,z)]=('hierba',{})
            elif (x,3,z) not in RT: pass
            RT.setdefault((x,1,z),('tierra',{}))
    for sx,sz in ((-7,11),(14,15),(-22,10.5)):                 # sitio despejado para los supervivientes
        for x in range(int(sx)-7,int(sx)+7):
            for z in range(int(sz)-3,int(sz)+8):
                X,Z=x+56,z+32
                if (x+.5-sx)**2+(z+.5-sz)**2>(34 if sx==14 else 13): continue
                for y in range(4,8): RT.pop((X,y,Z),None)
                RT[(X,3,Z)]=(('tierra' if (x*7+z*3)%5==0 else 'hierba'),{})
    Q=Malla(); Q.bloques(RT,(56,4,32)); D['roto'],D['roto_v']=Q.arr(); D['fuegos']=fg; D['RT']=RT
    # suelo plano para el choque (sin restos)
    Q=Malla(); 
    for x in range(-50,50):
        for z in range(-18,18): Q.cara([(x,0,z+1),(x+1,0,z+1),(x+1,0,z),(x,0,z)],(0,1,0),[(0,1),(1,1),(1,0),(0,0)],'hierba')
    D['llano']=Q.arr()[0]
    return D
# ----- partículas (cuadradas, como en el juego) -----
class Part:
    """nace(t)->lista de (t0,x,y,z,vx,vy,vz,vida,tam0,tam1,(rgb0),(rgb1),alfa,emision,grav,freno)"""
    def __init__(s): s.l=[]
    def echa(s,t0,p,v,vida,ta,tb,c0,c1,al=1.,em=0.,g=0.,fr=0.,rot=0.): s.l.append((t0,*p,*v,vida,ta,tb,*c0,*c1,al,em,g,fr,rot))
    def en(s,t):
        if not s.l: return np.zeros((0,10),'f4')
        if not hasattr(s,'a') or len(s.a)!=len(s.l): s.a=np.array(s.l,'f8')
        a=s.a; e=t-a[:,0]; k=(e>=0)&(e<a[:,7]); a,e=a[k],e[k]; q=e/a[:,7]; fr=a[:,19]; d=np.where(fr>1e-6,(1-np.exp(-fr*e))/np.maximum(fr,1e-6),e); o=np.zeros((len(a),10),'f4')
        o[:,:3]=a[:,1:4]+a[:,4:7]*d[:,None]; o[:,1]-=a[:,18]*e*e*.5; o[:,3]=a[:,8]+(a[:,9]-a[:,8])*q**.6; o[:,4:7]=a[:,10:13]+(a[:,13:16]-a[:,10:13])*q[:,None]; o[:,7]=a[:,16]*np.minimum(1,(1-q)*2.5)*np.minimum(1,e*14+.2); o[:,8]=a[:,20]*e; o[:,9]=a[:,17]; return o
def fuego(P,rng,x,y,z,t0,t1,k=1.,ritmo=16,ambiente=(.12,.11,.12)):
    t=t0-1.5
    while t<t1:
        t+=rng.expovariate(ritmo); q=rng.uniform
        P.echa(t,(x+q(-.35,.35)*k,y+q(0,.2),z+q(-.35,.35)*k),(q(-.2,.2),q(1.2,2.4)*k**.5,q(-.2,.2)),q(.4,.8),.34*k,.06*k,(7,3.2,.7),(3.5,.5,.05),1,1)
        if rng.random()<.45: P.echa(t+.3,(x+q(-.3,.3)*k,y+1.1*k,z+q(-.3,.3)*k),(q(.2,.7),q(1.4,2.4),q(-.3,.3)),q(4,7),.5*k,2.6*k,(.03,.027,.026),ambiente,.42,0,0,.1,q(-.5,.5))
        if rng.random()<.12: P.echa(t,(x,y+.6*k,z),(q(-.8,.8),q(2,4),q(-.8,.8)),q(1,2),.06,.02,(9,4,1),(5,1,.1),1,1,.6,.3)
def sangre(P,rng,t,p,v=(0,0,0),n=26,f=1.):
    for _ in range(n):
        q=rng.gauss; P.echa(t+rng.uniform(0,.12),p,(v[0]+q(0,.9)*f,v[1]+q(.7,.8)*f,v[2]+q(0,.9)*f),rng.uniform(.5,1.1),rng.uniform(.04,.085),.035,(.30,.006,.006),(.16,.004,.004),1,0,7)
