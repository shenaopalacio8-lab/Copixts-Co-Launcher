# Una toma = actores + cosas + cámara + luces en función del tiempo. Se dibuja a 24 cuadros/s con Blender
import todo,numpy as np,math,random,sys,os,time,subprocess
import rig,anim,props,bl
from anim import Actor,zombi,hornea,anda,separa,ruido,FPS
from escena import Part,sangre,fuego
from props import junta,PX
G=math.pi/180; R3=lambda *a:np.array(a,float)
def giro(yaw=0,pitch=0,roll=0): return rig.ry(yaw*G)@rig.rx(-pitch*G)@rig.rz(roll*G)      # pitch + = apunta hacia arriba
def Mt(p,R=None,k=1.): m=np.eye(4); m[:3,:3]=(np.eye(3) if R is None else R)*k; m[:3,3]=p; return m
def suave(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def mj(x): x=min(1,max(0,x)); return x*x*x*(x*(6*x-15)+10)
def claves(K,t):
    """[(t, vector)] con paso suave entre claves (Catmull-Rom)"""
    if t<=K[0][0]: return R3(*K[0][1])
    if t>=K[-1][0]: return R3(*K[-1][1])
    T=[k[0] for k in K]; V=np.array([k[1] for k in K],float); i=max(j for j in range(len(T)) if T[j]<=t); h=T[i+1]-T[i]; x=(t-T[i])/h
    d=lambda j:(V[min(j+1,len(V)-1)]-V[max(j-1,0)])/max(1e-6,T[min(j+1,len(T)-1)]-T[max(j-1,0)]); a,b,m,n=V[i],V[i+1],d(i)*h,d(i+1)*h
    if i==0: m=m*0
    if i+1==len(V)-1: n=n*0
    return a*(2*x**3-3*x*x+1)+m*(x**3-2*x*x+x)+b*(-2*x**3+3*x*x)+n*(x**3-x*x)
def mano_cam(sem,amp=.03,f=.35):
    q=[ruido(sem+i,f) for i in range(6)]; return lambda t:(R3(q[0](t),q[1](t),q[2](t))*amp,R3(q[3](t),q[4](t),q[5](t))*amp*1.6)
def camara(K,sem=1,amp=.03,foco=None,f=None,golpes=()):
    """K: [(t,(ox,oy,oz),(gx,gy,gz),fov,roll)]"""
    h=mano_cam(sem,amp)
    def c(t):
        v=claves([(k[0],(*k[1],*k[2],k[3],k[4])) for k in K],t); a,b=h(t); s=sum(g*math.exp(-(t-t0)*7)*math.sin((t-t0)*70) for t0,g in golpes if t>=t0); r=sum(g*math.exp(-(t-t0)*6)*math.cos((t-t0)*53) for t0,g in golpes if t>=t0)
        o,g=v[:3]+a+R3(0,s,0),v[3:6]+b+R3(r*.6,s*1.4,0); fo=foco(t) if callable(foco) else foco; return dict(o=o,g=g,fov=v[6],roll=v[7]+r*6,foco=np.linalg.norm(R3(*fo)-o) if fo is not None and not np.isscalar(fo) else fo,f=f)
    return c
# ---- armas y objetos en las manos ----
def en(a,t):
    x=min(a.n-1.001,max(0,t*FPS)); i=int(x); q=x-i; A0,W0=a.R[i]; A1,W1=a.R[i+1]; A0,A1=np.asarray(A0),np.asarray(A1); return A0*(1-q)+A1*q,(lambda h:W0[h]*(1-q)+W1[h]*q)
AP=(-2.7,4.6,5.2,0,0,0); BA=(-1.6,.2,5.4,-42,28,18)         # postura del arma: apuntando / baja, delante del pecho
def dosmanos(a,arma,K,del_=6.8,culata=True):
    """K: [(t,(x,y,z,pitch,yaw,roll))] en el torso; las dos manos la agarran de verdad"""
    def post(t,W): v=claves(K,t); return W@Mt(v[:3]*PX,giro(v[4],v[3],v[5]))
    def wt(t): return a.A0[min(a.n-1,max(0,int(round(t*FPS))))][1]['torso']
    a.ik('bd',lambda t:(post(t,wt(t))@R3(0,-.7*PX,-.2*PX,1))[:3],[(0,1)],(-.7,-1,-.2)); a.ik('bi',lambda t:(post(t,wt(t))@R3(0,.9*PX,del_*PX,1))[:3],[(0,1)],(.5,-1,.0))
    a.cosas.append((arma,lambda t,W:post(t,W('torso')))); a.boca=lambda t:post(t,en(a,t)[1]('torso')); return a
def unamano(a,arma,K=((0,(0,0,0)),),m='bdI',dy=-5.6):
    """arma corta en el puño: (pitch,yaw,roll) respecto al antebrazo; 0 = perpendicular hacia delante"""
    def f(t,W): v=claves(K,t); return W(m)@Mt((0,dy*PX,0),giro(v[1],v[0],v[2]))
    a.cosas.append((arma,f)); a.punta=lambda t,l=10:(f(t,en(a,t)[1])@R3(0,0,l*PX,1))[:3]; return a
def viste(a):
    n=a.skins[0][1].split(':')[0]
    for h,p in props.PUESTO.get(n,[]): a.cosas.append((p,(lambda h:lambda t,W:W(h))(h)))
    return a
_I=Actor.__init__
def _n(s,*a,**k): _I(s,*a,**k); s.cosas=[]; s.t0=0.; s.brillo=0.; viste(s)
Actor.__init__=_n
class Toma:
    def __init__(s,dur,act,cam,amb,luces=None,focos=None,haces=None,cosas=None,part=None,recorte=None,tiempo=None,lejos=None,escena='ciudad'):
        s.__dict__.update(dur=dur,act=act,cam=cam,amb=amb,luces=luces,focos=focos,haces=haces,cosas=cosas,part=part,recorte=recorte,tiempo=tiempo,lejos=lejos,escena=escena)
def cub(p,t,col,em=0.,R=None): m=np.zeros((3,4)); t=R3(*t) if np.ndim(t) else R3(t,t,t); m[:,:3]=(np.eye(3) if R is None else R)*t; m[:,3]=p; return m,col,em
class Rodaje:
    def __init__(s,W=1536,H=644,spp=5):
        s.B=bl.Blender(W,H,spp,todo.ARR); s.z=np.load('centro.npz'); s.pc=s.z['Q'].mean(1); s.W,s.H=W,H
    def decorado(s,T):
        B=s.B; n='mundo'
        for o in B.est.values(): o.hide_render=True
        if T.escena is None: return
        if callable(T.escena): Q,U,I=T.escena(); n=T.escena.__name__
        else:
            c=s.pc; k=T.recorte(c[:,0],c[:,1],c[:,2])&(c[:,1]>72.9); n='m%d'%(int(k.sum())); Q,U,I=s.z['Q'][k],s.z['U'][k],s.z['I']; print('caras',k.sum(),flush=True)
        if n not in B.est: B.escenario(n,Q,U,I)
        B.est[n].hide_render=False
    def cuadro(s,T,t,f):
        B=s.B; ta=T.tiempo(t) if T.tiempo else t; L=[];C=[]
        for a in T.act:
            q=ta-a.t0
            if not a.ver(q): continue
            if hasattr(a,'m'): A,_=en(a.m,q+a.dt); L.append((a.M@A,a.m.skin(q),a.m.skins[0][1] in todo.DELG,0.)); continue
            A,W=en(a,q); L.append((A,a.skin(q),a.skins[0][1] in todo.DELG,a.brillo)); C+=[(p,g(q,W)) for p,g in a.cosas]
        B.actores(L); M,K,E=junta(C); ex=T.cosas(ta) if T.cosas else []
        ob=[x for x in ex if isinstance(x[0],str)]; cu=[x for x in ex if not isinstance(x[0],str)]
        if ob: m,k,e=junta(ob); M,K,E=np.concatenate([M,m]),np.concatenate([K,k]),np.concatenate([E,e])
        if cu: M=np.concatenate([M,np.array([x[0] for x in cu])]); K=np.concatenate([K,np.array([x[1] for x in cu])]); E=np.concatenate([E,np.array([x[2] for x in cu],float)])
        hm=np.zeros((0,3,4)); hc=np.zeros((0,4)); he=np.zeros(0)
        if T.part is not None:
            p=T.part.en(ta).astype(float)
            if len(p):
                m=np.zeros((len(p),3,4)); c,s_=np.cos(p[:,8]),np.sin(p[:,8]); z=p[:,3:4]; m[:,0,0]=c;m[:,0,2]=s_;m[:,2,0]=-s_;m[:,2,2]=c;m[:,1,1]=1; m[:,:,:3]*=z[:,None]; m[:,:,3]=p[:,:3]; em=p[:,9]>.5; op=em|(p[:,7]>.99) if False else em|(p[:,7]>=.95); c0=p[:,4:7]; mx=np.maximum(c0.max(1),1.)
                M=np.concatenate([M,m[op]*1.]); K=np.concatenate([K,(c0/mx[:,None])[op]]); E=np.concatenate([E,(mx*em)[op]]); hm=m[~op]; hc=np.c_[c0,p[:,7]][~op]; he=np.ones(len(hc))
        B.cubos('Cubos',M,K,E); B.cubos('Humo',hm,hc,he,B.mhumo); l=T.lejos(ta) if T.lejos else []; B.cubos('Lejos',np.array([x[0] for x in l]),np.array([x[1] for x in l]) if l else None,np.array([x[2] for x in l],float),B.mlej) if l else B.dinamica('Lejos',None,0)
        c=T.cam(t); B.camara(c['o'],c['g'],c['fov'],c['roll'],c['foco'],c['f']); am=T.amb(ta) if callable(T.amb) else T.amb; B.ambiente(**am); B.pon_luces(T.luces(ta) if T.luces else []); B.pon_focos(T.focos(ta) if T.focos else []); B.haces(T.haces(ta) if T.haces else []); B.render(f)
NOCHE=dict(horizonte=(.03,.05,.11),cenit=(.004,.008,.03),luz=(.12,.2,.5),fuerza=.5,niebla=(.03,.05,.11),dens=.012,sol=((-.5,.8,-.6),(.45,.6,1),1.2,.02))
ALBA=dict(horizonte=(.95,.42,.16),cenit=(.10,.10,.20),luz=(.5,.42,.5),fuerza=.5,niebla=(.75,.36,.17),dens=.011,sol=((.25,.28,-1),(1,.55,.28),4.5,.02))
ROJA=dict(horizonte=(.105,.012,.017),cenit=(.006,.004,.012),luz=(.22,.17,.30),fuerza=.45,niebla=(.055,.011,.016),dens=.011,sol=((-.4,.5,-.8),(1,.38,.26),2.0,.03))
def amb(b,**k): return {**b,**k}
