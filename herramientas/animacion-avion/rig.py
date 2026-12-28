# Esqueleto de 12 huesos con codos, rodillas y cintura que se doblan; malla con piel suave
import numpy as np, math
PX=.9375/16
B={'raiz':0,'pelvis':1,'torso':2,'cabeza':3,'bdS':4,'bdI':5,'biS':6,'biI':7,'pdS':8,'pdI':9,'piS':10,'piI':11,'cin':12,'cdo':13,'cio':14,'rdo':15,'rio':16}; NB=17   # bd=brazo derecho, pi=pierna izquierda
def rx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def M(R=None,t=(0,0,0)):
    m=np.eye(4); 
    if R is not None: m[:3,:3]=R
    m[:3,3]=t; return m
# articulaciones en reposo (px, pies en y=0, mira a +z, derecha = -x)
J={'pelvis':(0,12,0),'torso':(0,17,0),'cabeza':(0,24,0),'bdS':(-5.4,22,0),'bdI':(-6,18,0),'biS':(5.4,22,0),'biI':(6,18,0),'pdS':(-2,12,0),'pdI':(-2,6,0),'piS':(2,12,0),'piI':(2,6,0)}
def caja(x0,y0,z0,w,h,d,u,v,inf,peso,n=1,cortes=None):
    """caja con uv de Minecraft; peso(y)->(hueso a, hueso b, w)"""
    V=[]; I=[]; X0,X1=x0-inf,x0+w+inf; Y0,Y1=y0-inf,y0+h+inf; Z0,Z1=z0-inf,z0+d+inf; e=.004
    def quad(ps,uv,nor):
        b=len(V)
        for p,t in zip(ps,uv):
            a=peso(min(max(p[1],y0),y0+h)); V.append([p[0]*PX,p[1]*PX,p[2]*PX,*nor,t[0]/64,t[1]/64,a[0],a[1],a[2]])
        I.extend([b,b+1,b+2,b,b+2,b+3])
    fr=[k/n for k in range(n+1)] if cortes is None else [0.]+[(Y1-c)/(Y1-Y0) for c in cortes]+[1.]
    for a0,a1 in zip(fr,fr[1:]):
        ya,yb=Y1-(Y1-Y0)*a0,Y1-(Y1-Y0)*a1; va,vb=v+d+h*a0+e,v+d+h*a1-e
        quad([(X0,yb,Z1),(X1,yb,Z1),(X1,ya,Z1),(X0,ya,Z1)],[(u+d+e,vb),(u+d+w-e,vb),(u+d+w-e,va),(u+d+e,va)],(0,0,1))
        quad([(X1,yb,Z0),(X0,yb,Z0),(X0,ya,Z0),(X1,ya,Z0)],[(u+2*d+w+e,vb),(u+2*d+2*w-e,vb),(u+2*d+2*w-e,va),(u+2*d+w+e,va)],(0,0,-1))
        quad([(X0,yb,Z0),(X0,yb,Z1),(X0,ya,Z1),(X0,ya,Z0)],[(u+e,vb),(u+d-e,vb),(u+d-e,va),(u+e,va)],(-1,0,0))
        quad([(X1,yb,Z1),(X1,yb,Z0),(X1,ya,Z0),(X1,ya,Z1)],[(u+d+w+e,vb),(u+2*d+w-e,vb),(u+2*d+w-e,va),(u+d+w+e,va)],(1,0,0))
    quad([(X0,Y1,Z1),(X1,Y1,Z1),(X1,Y1,Z0),(X0,Y1,Z0)],[(u+d+e,v+d-e),(u+d+w-e,v+d-e),(u+d+w-e,v+e),(u+d+e,v+e)],(0,1,0))
    quad([(X0,Y0,Z0),(X1,Y0,Z0),(X1,Y0,Z1),(X0,Y0,Z1)],[(u+d+w+e,v+e),(u+d+2*w-e,v+e),(u+d+2*w-e,v+d-e),(u+d+w+e,v+d-e)],(0,-1,0))
    return V,I
def suave(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def malla(delgado=False):
    """cuerpo de Minecraft con codos, rodillas y cintura que doblan en un corte limpio, y piezas internas que tapan cuello, hombros y cadera"""
    V=[];I=[]
    def add(r):
        b=len(V); V.extend(r[0]); I.extend(b+i for i in r[1])
    uno=lambda h:(lambda y:(h,h,1.)); aw=3 if delgado else 4
    def dos(s,i,m,j): return lambda y:(m,m,1.) if abs(y-j)<.02 else ((s,s,1.) if y>j else (i,i,1.))
    def tor(y): return (B['cin'],)*2+(1.,) if abs(y-17)<.02 else ((B['torso'],)*2+(1.,) if y>17 else (B['pelvis'],)*2+(1.,))
    for capa in (0,1):
        q=.27*capa
        add(caja(-4,24,-4,8,8,8,32*capa,0,.5*capa,uno(3)))
        add(caja(-4,12,-2,8,12,4,16,16+16*capa,q,tor,cortes=[17]))
        add(caja(-4-aw,12,-2,aw,12,4,40,16+16*capa,q,dos(4,5,13,18),cortes=[18]))
        add(caja(4,12,-2,aw,12,4,*((48,48) if capa else (32,48)),q,dos(6,7,14,18),cortes=[18]))
        add(caja(-4,0,-2,4,12,4,0,16+16*capa,q,dos(8,9,15,6),cortes=[6]))
        add(caja(0,0,-2,4,12,4,*((0,48) if capa else (16,48)),q,dos(10,11,16,6),cortes=[6]))
    # tapas internas: (caja, píxel de la skin, hueso arriba, hueso abajo, altura de cambio)
    def tapa(x0,y0,z0,x1,y1,z1,uv,p):
        b=len(V); r=caja(x0,y0,z0,x1-x0,y1-y0,z1-z0,0,0,0,p)
        for a in r[0]: a[6],a[7]=(uv[0]+.5)/64,(uv[1]+.5)/64
        V.extend(r[0]); I.extend(b+i for i in r[1])
    tapa(-2.2,22.3,-1.6,2.2,25.6,1.6,(20,3),lambda y:(3,3,1.) if y>24 else (2,2,1.))          # cuello
    tapa(-5.6,20.4,-1.7,-2.6,23.7,1.7,(42,21),uno(2)); tapa(2.6,20.4,-1.7,5.6,23.7,1.7,(34,53),uno(2))   # hombros
    tapa(-3.7,10.3,-1.75,-.2,12.6,1.75,(6,21),uno(1)); tapa(.2,10.3,-1.75,3.7,12.6,1.75,(22,53),uno(1)) # cadera
    return np.array(V,'f4'),np.array(I,'u4')
P0=dict(x=0,y=0,z=0,yaw=0,lean=0,roll=0,hipy=0,ap=1, tp=0,ty=0,tr=0, hp=0,hy=0,hr=0, bds=0,bda=4,bdg=0,bde=8, bis=0,bia=4,big=0,bie=8, pds=0,pda=1,pdk=2, pis=0,pia=1,pik=2, andar=1)
G=math.pi/180
def medio(Ra,Rb,k=1.6):
    """corte de la articulación: a mitad de giro y ensanchado para que el brazo no se adelgace"""
    H=Ra+Rb; u,_,v=np.linalg.svd(H); R=u@v
    ya,yb=Ra[:,1]/np.linalg.norm(Ra[:,1]),Rb[:,1]/np.linalg.norm(Rb[:,1]); c=math.sqrt(max(.0,(1+ya@yb)/2)); d=ya-yb; n=np.linalg.norm(d)
    if n>1e-4: d/=n; R=(np.eye(3)+(min(k,1/max(c,1e-3))-1)*np.outer(d,d))@R
    return R
def huesos(p,ik=None,esc=1.):
    """devuelve 12 matrices mundo (para vértices en reposo) y las uniones en mundo"""
    A=[np.eye(4) for _ in range(NB)]; g={k:v*G for k,v in p.items() if k not in('x','y','z','hipy','ap','andar')}
    # altura de cadera para que el pie más bajo toque el suelo
    def largo(s,k): return 6*math.cos(s)+6*math.cos(s-k)
    baja=max(largo(g['pds'],g['pdk']),largo(g['pis'],g['pik']))-12
    hy=12+baja*p['ap']+p['hipy']
    R=M(ry(g['yaw']),(p['x'],p['y'],p['z'])); S=np.diag([esc,esc,esc,1.])
    j={k:np.array(v,float)*PX for k,v in J.items()}
    pel=R@S@M(rx(g['lean'])@rz(g['roll']),(0,hy*PX,0)); W={'pelvis':pel}
    W['torso']=pel@M(ry(g['ty'])@rx(g['tp'])@rz(g['tr']),j['torso']-j['pelvis'])
    W['cabeza']=W['torso']@M(ry(g['hy'])@rx(g['hp'])@rz(g['hr']),j['cabeza']-j['torso']+np.array((0,-PX*(1.5*abs(math.sin(g['hp']))+1.9*abs(math.sin(g['hr']))),0)))
    for l,s in (('d',-1),('i',1)):
        W['b'+l+'S']=W['torso']@M(rx(-g['b'+l+'s'])@rz(s*g['b'+l+'a'])@ry(-s*g['b'+l+'g']),j['b'+l+'S']-j['torso'])
        W['b'+l+'I']=W['b'+l+'S']@M(rx(-g['b'+l+'e']),j['b'+l+'I']-j['b'+l+'S'])
        W['p'+l+'S']=pel@M(rx(-g['p'+l+'s'])@rz(s*g['p'+l+'a']),j['p'+l+'S']-j['pelvis'])
        W['p'+l+'I']=W['p'+l+'S']@M(rx(g['p'+l+'k']),j['p'+l+'I']-j['p'+l+'S'])
    if ik:
        for k,(T,w,polo) in ik.items():       # k: 'bd','bi','pd','pi'. Se mezcla el DESTINO (no los huesos): el antebrazo nunca se despega
            if w<=.001: continue
            b=k[0]=='b'; s,i=k+'S',k+'I'; a=W[s][:3,3]; L1=np.linalg.norm(j[i]-j[s])*esc; L2=(6.2 if b else 6)*PX*esc
            f0=(W[i]@np.array([0,-(6.2 if b else 6)*PX,0,1]))[:3]; e0=W[i][:3,3]; T=f0+(np.asarray(T,float)-f0)*w
            ref=W['torso' if b else 'pelvis'][:3,:3]/esc; lado=1. if k[1]=='i' else -1.
            d=T-a; l=ref.T@d
            if b:                               # el brazo no puede ir hacia atrás ni atravesar su propio pecho
                l[2]=max(l[2],-.16)
                if l[1]>-.62 and l[2]<.17 and abs(a@ref[:,0]-0)>=0:
                    x=l[0]*lado
                    if x<-.06: l[2]=min(.17,l[2]+(-.06-x)*1.6) if l[2]>.0 else .12
                d=ref@l
            D=np.linalg.norm(d); Dm=min(max(D,.17),(L1+L2)*.992); u=d/max(D,1e-6)
            po=ref@np.array(polo,float); po=po/np.linalg.norm(po); q0=e0-a; q0=q0-u*(q0@u); m=np.linalg.norm(q0)
            if m>1e-3: po=po*w+q0/m*(1-w)
            po=po-u*(po@u); n=np.linalg.norm(po); po=po/n if n>1e-3 else (-ref[:,2] if b else ref[:,2])
            ca=min(1,max(-1,(L1*L1+Dm*Dm-L2*L2)/(2*L1*Dm))); e=a+u*L1*ca+po*L1*math.sqrt(1-ca*ca); fin=a+u*Dm
            hint=(-po if b else po)
            def base(y,adel):
                y=y/np.linalg.norm(y); z=adel-y*(adel@y); m=np.linalg.norm(z); z=z/m if m>1e-4 else ref[:,2]; return np.stack([np.cross(y,z),y,z],1)*esc
            for q,(r,t) in ((s,(base(a-e,hint),a)),(i,(base(e-fin,hint),e))): o=np.eye(4); o[:3,:3]=r; o[:3,3]=t; W[q]=o
    for n,a,b in (('cin','pelvis','torso'),('cdo','bdS','bdI'),('cio','biS','biI'),('rdo','pdS','pdI'),('rio','piS','piI')):
        j[n]=j[b]; o=np.eye(4); o[:3,:3]=medio(W[a][:3,:3]/esc,W[b][:3,:3]/esc)*esc; o[:3,3]=W[b][:3,3]; W[n]=o
    for k,m in W.items():
        A[B[k]]=m@M(None,-j[k])
    W['manod']=(W['bdI']@np.array([0,-6.2*PX,0,1]))[:3]; W['manoi']=(W['biI']@np.array([0,-6.2*PX,0,1]))[:3]
    W['pied']=(W['pdI']@np.array([0,-6*PX,0,1]))[:3]; W['piei']=(W['piI']@np.array([0,-6*PX,0,1]))[:3]; W['cara']=(W['cabeza']@np.array([0,4*PX,4*PX,1]))[:3]; W['cuello']=(W['cabeza']@np.array([0,-1*PX,0,1]))[:3]; W['pecho']=(W['torso']@np.array([0,4*PX,2.2*PX,1]))[:3]
    return A,W
