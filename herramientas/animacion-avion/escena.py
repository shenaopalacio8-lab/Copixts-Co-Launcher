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
    # ---- paisaje continental: pradera, bosque, colinas, lagos, montañas y un pueblo abandonado ----
    def ruido2(x,z,f,sem):
        """ruido suave en coordenadas del mundo (igual de cerca que de lejos)"""
        u,v=np.asarray(x,float)/f,np.asarray(z,float)/f; iu,iv=np.floor(u).astype(np.int64),np.floor(v).astype(np.int64); a,b=u-iu,v-iv; a,b=a*a*(3-2*a),b*b*(3-2*b)
        def g(p,q): k=(p*374761393+q*668265263+sem*1442695041)&0xffffffff; k=((k^(k>>13))*1274126177)&0xffffffff; return ((k^(k>>16))&0xffff)/65535.
        return (g(iu,iv)*(1-a)+g(iu+1,iv)*a)*(1-b)+(g(iu,iv+1)*(1-a)+g(iu+1,iv+1)*a)*b
    def altura(x,z):
        x,z=np.asarray(x,float),np.asarray(z,float); d=np.sqrt((np.maximum(0,np.abs(x)-62)/40)**2+(np.maximum(0,np.abs(z)-26)/24)**2); k=np.clip(d,0,1); k=k*k*(3-2*k); r=np.hypot(x,z)
        h=(ruido2(x,z,38,3)*9+ruido2(x,z,17,4)*3.6-3.2)+(ruido2(x,z,110,9)*26-9)*np.clip((r-110)/130,0,1)+np.clip((r-330)/330,0,1)**1.4*(ruido2(x,z,150,12)**1.6*150+ruido2(x,z,46,5)*22)
        pista=np.clip((x-55)/25,0,1)*np.clip((46-np.abs(z))/16,0,1)*np.clip((215-x)/60,0,1); k=k*(1-pista*.86)      # pradera por donde llega el avión
        return np.floor(np.maximum(h*k,-7)+.5).astype(int)
    n=260; X_,Z_=np.meshgrid(np.arange(n)-n/2,np.arange(n)-n/2,indexing='ij'); H=altura(X_,Z_); D['H']=H; NIV=-4
    I=Malla()
    def lado(M,H,c,XX,ZZ,x,z,prof,t):
        y=H[x,z]; X0,Z0=XX[x,z],ZZ[x,z]
        for (a,b,ps,nn) in ((1,0,lambda y0,y1:[(X0+c,y0,Z0+c),(X0+c,y0,Z0),(X0+c,y1,Z0),(X0+c,y1,Z0+c)],(1,0,0)),(-1,0,lambda y0,y1:[(X0,y0,Z0),(X0,y0,Z0+c),(X0,y1,Z0+c),(X0,y1,Z0)],(-1,0,0)),(0,1,lambda y0,y1:[(X0,y0,Z0+c),(X0+c,y0,Z0+c),(X0+c,y1,Z0+c),(X0,y1,Z0+c)],(0,0,1)),(0,-1,lambda y0,y1:[(X0+c,y0,Z0),(X0,y0,Z0),(X0,y1,Z0),(X0+c,y1,Z0)],(0,0,-1))):
            h2=H[x+a,z+b]
            if c==1:
                for yy in range(max(h2,y-prof),y): M.cara(ps(yy,yy+1),nn,[(0,1),(1,1),(1,0),(0,0)],('hierba_l' if t=='hierba' else t) if yy==y-1 else ('tierra' if t=='hierba' else t),(.72,.72,1,1) if yy==h2 else (1,)*4)
            elif h2<y: M.cara(ps(h2,y),nn,[(0,y-h2),(c,y-h2),(c,0),(0,0)],'tierra' if t=='hierba' else t,(.75,.75,1,1))
    for x in range(1,n-1):
        for z in range(1,n-1):
            y=H[x,z]; en=(6<=X_[x,z]+56<106) and (14<=Z_[x,z]+32<50); t='arena' if y<=NIV+1 else 'hierba'; X0,Z0=X_[x,z],Z_[x,z]; ao=[1.]*4
            for q,(a,b) in enumerate(((-1,1),(1,1),(1,-1),(-1,-1))):
                s_=int(H[x+a,z]>y)+int(H[x,z+b]>y)+int(H[x+a,z+b]>y); ao[q]=(1.,.8,.6,.42)[s_]
            if not en: I.cara([(X0,y,Z0+1),(X0+1,y,Z0+1),(X0+1,y,Z0),(X0,y,Z0)],(0,1,0),[(0,1),(1,1),(1,0),(0,0)],t,ao)
            lado(I,H,1,X_,Z_,x,z,9,t)
    r=random.Random(11); AR={}; arboles=[]
    for _ in range(1500):
        x,z=r.randrange(8,n-8),r.randrange(8,n-8); a,b=X_[x,z],Z_[x,z]; y=H[x,z]
        if y<=NIV+1 or (abs(a)<66 and abs(b)<23) or any((a-c)**2+(b-d)**2<18 for c,_,d,_ in arboles) or len(arboles)>330 or (-64<a<48 and 18<b<54): continue
        if a>40 and abs(b)<30: continue               # claro por donde entra el avión
        al=r.randint(5,9); arboles.append((a,y,b,al)); tt=r.choice(['hojas','hojas2'])
        for i in range(al): AR[(int(a),y+i,int(b))]=('tronco',{})
        for dy in range(-3,3):
            R=[2,3,3,2,2,1][dy+3]
            for dx in range(-R,R+1):
                for dz in range(-R,R+1):
                    if dx*dx+dz*dz<=R*R+1 and r.random()>.1: AR.setdefault((int(a)+dx,y+al+dy,int(b)+dz),(tt,{}))
    I.bloques(AR); D['isla']=I.arr()[0]; D['arboles']=arboles      # ('isla' es solo el nombre interno del terreno cercano)
    # lejos: celdas de 6 bloques hasta 780 m
    c=6; m2=270; XX,ZZ=np.meshgrid((np.arange(m2)-m2/2)*c-2,(np.arange(m2)-m2/2)*c-2,indexing='ij'); HF=altura(XX+c/2,ZZ+c/2); F2=Malla(); r=random.Random(5)
    cerca=lambda a,b:-129<=a and a+c<=129 and -129<=b and b+c<=129
    for x in range(1,m2-1):
        for z in range(1,m2-1):
            X0,Z0,y=XX[x,z],ZZ[x,z],HF[x,z]
            if cerca(X0,Z0): continue
            t='arena' if y<=NIV+1 else 'nieve' if y>78+(x*7+z*5)%9 else 'piedra' if y>50+(x*5+z*3)%9 else 'hierba'
            F2.cara([(X0,y,Z0+c),(X0+c,y,Z0+c),(X0+c,y,Z0),(X0,y,Z0)],(0,1,0),[(0,c),(c,c),(c,0),(0,0)],t); lado(F2,HF,c,XX,ZZ,x,z,0,t)
    bos=ruido2(XX,ZZ,70,31); pue=(np.hypot(XX-215,ZZ+150)<88)
    for x in range(2,m2-2):
        for z in range(2,m2-2):
            X0,Z0,y=XX[x,z],ZZ[x,z],HF[x,z]
            if cerca(X0-3,Z0-3) or y<=NIV+1 or y>56 or pue[x,z] or (50<X0<235 and abs(Z0)<34): continue
            if r.random()<(bos[x,z]-.42)*2.4:
                al=r.uniform(3,5); w=r.uniform(4.2,6.4); h=r.uniform(4,7); a,b=X0+r.uniform(-1,1),Z0+r.uniform(-1,1); tt=r.choice(['hojas','hojas2']); F2.caja(a+w/2-.5,y,b+w/2-.5,a+w/2+.5,y+al,b+w/2+.5,'tronco'); F2.caja(a,y+al,b,a+w,y+al+h*.62,b+w,tt); F2.caja(a+w*.2,y+al+h*.62,b+w*.2,a+w*.8,y+al+h,b+w*.8,tt)
    # pueblo abandonado con calles y pocas luces
    for i in range(-5,6):
        for k in range(-5,6):
            a,b=215+i*15+r.uniform(-1,1),-150+k*15+r.uniform(-1,1)
            if math.hypot(a-215,b+150)>78 or r.random()<.16: continue
            y=int(altura(a,b)); w,q=r.randint(7,10),r.randint(7,10); h=r.choice([4,5,6,8,10,14]) if math.hypot(i,k)<3.2 else r.randint(4,6); t=r.choice(['gray_concrete','light_gray_concrete','piedra','tierra','white_concrete'])
            F2.caja(a,y-3,b,a+w,y+h,b+q,t); 
            if h<8: F2.caja(a-.6,y+h,b-.6,a+w+.6,y+h+1,b+q+.6,'tronco'); F2.caja(a+1.4,y+h+1,b-.4,a+w-1.4,y+h+2.2,b+q+.4,'tronco')
            for yy in range(1,h-1,3):
                for e in range(1,w-1,3): F2.caja(a+e,y+yy,b-.06,a+e+1.2,y+yy+1.3,b+q+.06,'lampara' if r.random()<.07 else 'negro',1)
    D['lejos']=F2.arr()[0]; v=D['lejos']; q=(np.abs(v[:,0])<=130.1)&(np.abs(v[:,2])<=130.1); v[q,1]-=.06      # bajo el borde del terreno cercano, para que no parpadee
    # vista desde la altura de crucero: el mismo paisaje, con luces de pueblos
    V2=Malla()
    for _ in range(9):
        a,b=r.uniform(-650,650),r.uniform(-650,650)
        for _ in range(26): p,q=a+r.gauss(0,26),b+r.gauss(0,26); y=int(altura(p,q)); V2.caja(p,y,q,p+1.6,y+2.4,q+1.6,'faro',1)
    D['pueblos']=V2.arr()[0]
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
        q=rng.gauss; P.echa(t+rng.uniform(0,.12),p,(v[0]+q(0,.9)*f,v[1]+q(.7,.8)*f,v[2]+q(0,.9)*f),rng.uniform(.5,1.1),rng.uniform(.04,.085),.035,(.13,.004,.004),(.07,.002,.002),1,0,7)
