# Esqueleto de 12 huesos con codos, rodillas y cintura que se doblan; malla con piel suave
import numpy as np, math
PX=.9375/16
B={'raiz':0,'pelvis':1,'torso':2,'cabeza':3,'bdS':4,'bdI':5,'biS':6,'biI':7,'pdS':8,'pdI':9,'piS':10,'piI':11}   # bd=brazo derecho, pi=pierna izquierda
def rx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def M(R=None,t=(0,0,0)):
    m=np.eye(4); 
    if R is not None: m[:3,:3]=R
    m[:3,3]=t; return m
# articulaciones en reposo (px, pies en y=0, mira a +z, derecha = -x)
J={'pelvis':(0,12,0),'torso':(0,17,0),'cabeza':(0,24,0),'bdS':(-5.4,22,0),'bdI':(-6,18,0),'biS':(5.4,22,0),'biI':(6,18,0),'pdS':(-2,12,0),'pdI':(-2,6,0),'piS':(2,12,0),'piI':(2,6,0)}
def caja(x0,y0,z0,w,h,d,u,v,inf,peso,n=1):
    """caja con uv de Minecraft; peso(y)->(hueso a, hueso b, w)"""
    V=[]; I=[]; X0,X1=x0-inf,x0+w+inf; Y0,Y1=y0-inf,y0+h+inf; Z0,Z1=z0-inf,z0+d+inf; e=.004
    def quad(ps,uv,nor):
        b=len(V)
        for p,t in zip(ps,uv):
            a=peso(min(max(p[1],y0),y0+h)); V.append([p[0]*PX,p[1]*PX,p[2]*PX,*nor,t[0]/64,t[1]/64,a[0],a[1],a[2]])
        I.extend([b,b+1,b+2,b,b+2,b+3])
    for k in range(n):
        a0,a1=k/n,(k+1)/n; ya,yb=Y1-(Y1-Y0)*a0,Y1-(Y1-Y0)*a1; va,vb=v+d+h*a0+e,v+d+h*a1-e
        quad([(X0,yb,Z1),(X1,yb,Z1),(X1,ya,Z1),(X0,ya,Z1)],[(u+d+e,vb),(u+d+w-e,vb),(u+d+w-e,va),(u+d+e,va)],(0,0,1))
        quad([(X1,yb,Z0),(X0,yb,Z0),(X0,ya,Z0),(X1,ya,Z0)],[(u+2*d+w+e,vb),(u+2*d+2*w-e,vb),(u+2*d+2*w-e,va),(u+2*d+w+e,va)],(0,0,-1))
        quad([(X0,yb,Z0),(X0,yb,Z1),(X0,ya,Z1),(X0,ya,Z0)],[(u+e,vb),(u+d-e,vb),(u+d-e,va),(u+e,va)],(-1,0,0))
        quad([(X1,yb,Z1),(X1,yb,Z0),(X1,ya,Z0),(X1,ya,Z1)],[(u+d+w+e,vb),(u+2*d+w-e,vb),(u+2*d+w-e,va),(u+d+w+e,va)],(1,0,0))
    quad([(X0,Y1,Z1),(X1,Y1,Z1),(X1,Y1,Z0),(X0,Y1,Z0)],[(u+d+e,v+d-e),(u+d+w-e,v+d-e),(u+d+w-e,v+e),(u+d+e,v+e)],(0,1,0))
    quad([(X0,Y0,Z0),(X1,Y0,Z0),(X1,Y0,Z1),(X0,Y0,Z1)],[(u+d+w+e,v+e),(u+d+2*w-e,v+e),(u+d+2*w-e,v+d-e),(u+d+w+e,v+d-e)],(0,-1,0))
    return V,I
def suave(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def malla(delgado=False):
    V=[];I=[]
    def add(r):
        b=len(V); V.extend(r[0]); I.extend(b+i for i in r[1])
    uno=lambda h:(lambda y:(h,h,1.)); aw=3 if delgado else 4
    tor=lambda y:(B['torso'],B['pelvis'],suave(14.5,19.5,y))
    def dos(s,i,j): return lambda y:(s,i,suave(j-1.9,j+1.9,y))
    for capa in (0,1):
        q=.27*capa
        add(caja(-4,24,-4,8,8,8,32*capa,0,.5*capa,uno(3)))
        add(caja(-4,12,-2,8,12,4,16,16+16*capa,q,tor,12))
        add(caja(-4-aw,12,-2,aw,12,4,40,16+16*capa,q,dos(4,5,18),12))
        add(caja(4,12,-2,aw,12,4,*((48,48) if capa else (32,48)),q,dos(6,7,18),12))
        add(caja(-4,0,-2,4,12,4,0,16+16*capa,q,dos(8,9,6),12))
        add(caja(0,0,-2,4,12,4,*((0,48) if capa else (16,48)),q,dos(10,11,6),12))
    return np.array(V,'f4'),np.array(I,'u4')
P0=dict(x=0,y=0,z=0,yaw=0,lean=0,roll=0,hipy=0,ap=1, tp=0,ty=0,tr=0, hp=0,hy=0,hr=0, bds=0,bda=4,bdg=0,bde=8, bis=0,bia=4,big=0,bie=8, pds=0,pda=1,pdk=2, pis=0,pia=1,pik=2, andar=1)
G=math.pi/180
def huesos(p,ik=None,esc=1.):
    """devuelve 12 matrices mundo (para vértices en reposo) y las uniones en mundo"""
    A=[np.eye(4) for _ in range(12)]; g={k:v*G for k,v in p.items() if k not in('x','y','z','hipy','ap','andar')}
    # altura de cadera para que el pie más bajo toque el suelo
    def largo(s,k): return 6*math.cos(s)+6*math.cos(s-k)
    baja=max(largo(g['pds'],g['pdk']),largo(g['pis'],g['pik']))-12
    hy=12+baja*p['ap']+p['hipy']
    R=M(ry(g['yaw']),(p['x'],p['y'],p['z'])); S=np.diag([esc,esc,esc,1.])
    j={k:np.array(v,float)*PX for k,v in J.items()}
    pel=R@S@M(rx(g['lean'])@rz(g['roll']),(0,hy*PX,0)); W={'pelvis':pel}
    W['torso']=pel@M(ry(g['ty'])@rx(g['tp'])@rz(g['tr']),j['torso']-j['pelvis'])
    W['cabeza']=W['torso']@M(ry(g['hy'])@rx(g['hp'])@rz(g['hr']),j['cabeza']-j['torso'])
    for l,s in (('d',-1),('i',1)):
        W['b'+l+'S']=W['torso']@M(rx(-g['b'+l+'s'])@rz(s*g['b'+l+'a'])@ry(-s*g['b'+l+'g']),j['b'+l+'S']-j['torso'])
        W['b'+l+'I']=W['b'+l+'S']@M(rx(-g['b'+l+'e']),j['b'+l+'I']-j['b'+l+'S'])
        W['p'+l+'S']=pel@M(rx(-g['p'+l+'s'])@rz(s*g['p'+l+'a']),j['p'+l+'S']-j['pelvis'])
        W['p'+l+'I']=W['p'+l+'S']@M(rx(g['p'+l+'k']),j['p'+l+'I']-j['p'+l+'S'])
    if ik:
        for k,(T,w,polo) in ik.items():       # k: 'bd','bi','pd','pi'
            if w<=.001: continue
            s,i=k+'S',k+'I'; a=W[s][:3,3]; L1=np.linalg.norm(j[i]-j[s])*esc; L2=(6.2 if k[0]=='b' else 6)*PX*esc
            T=np.asarray(T,float); d=T-a; D=np.linalg.norm(d); Dm=min(max(D,.15),(L1+L2)*.995); u=d/max(D,1e-6)
            ref=W['torso' if k[0]=='b' else 'pelvis'][:3,:3]; po=ref@np.array(polo,float); po=po-u*(po@u); n=np.linalg.norm(po); po=po/n if n>1e-4 else ref[:,0]
            ca=(L1*L1+Dm*Dm-L2*L2)/(2*L1*Dm); ca=min(1,max(-1,ca)); e=a+u*L1*ca+po*L1*math.sqrt(1-ca*ca); fin=a+u*Dm
            def base(y,adel):
                y=y/np.linalg.norm(y); z=adel-y*(adel@y); m=np.linalg.norm(z); z=z/m if m>1e-4 else ref[:,2]; return np.stack([np.cross(y,z),y,z],1)*esc
            hint=(-po if k[0]=='b' else po); r1=base(a-e,hint); r2=base(e-fin,hint)
            def mez(m0,r,t):
                q=(1-w)*m0[:3,:3]+w*r; uu,_,vv=np.linalg.svd(q); o=np.eye(4); o[:3,:3]=uu@vv*esc; o[:3,3]=t; return o
            W[s]=mez(W[s],r1,a); W[i]=mez(W[i],r2,(1-w)*(W[s]@np.append(j[i]-j[s],1))[:3]+w*e)
    for k,m in W.items():
        A[B[k]]=m@M(None,-j[k])
    W['manod']=(W['bdI']@np.array([0,-6.2*PX,0,1]))[:3]; W['manoi']=(W['biI']@np.array([0,-6.2*PX,0,1]))[:3]
    W['pied']=(W['pdI']@np.array([0,-6*PX,0,1]))[:3]; W['piei']=(W['piI']@np.array([0,-6*PX,0,1]))[:3]; W['cara']=(W['cabeza']@np.array([0,4*PX,4*PX,1]))[:3]; W['cuello']=(W['cabeza']@np.array([0,-1*PX,0,1]))[:3]; W['pecho']=(W['torso']@np.array([0,4*PX,2.2*PX,1]))[:3]
    return A,W
