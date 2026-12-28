import numpy as np,math,random
import rig; from skins1 import IDX
FPS=30; PI=math.pi
def mj(x): return x*x*x*(x*(6*x-15)+10)
EA={'j':mj,'l':lambda x:x,'o':lambda x:1-(1-x)**2.4,'i':lambda x:x**2.4,'s':lambda x:0.,'r':lambda x:1-math.cos(x*PI*2.5)*(1-x)**2*(1 if x>0 else 1)}
def pista(ks,t):
    """ks: [(t,v,e)] ordenadas; v número o vector"""
    if t<=ks[0][0]: return ks[0][1]
    for a,b in zip(ks,ks[1:]):
        if t<b[0]:
            x=EA[b[2]]((t-a[0])/max(1e-6,b[0]-a[0])); return a[1]+(b[1]-a[1])*x
    return ks[-1][1]
def ruido(sem,f=1.):
    r=random.Random(sem); q=[(r.uniform(.6,1.4)*f*m,r.uniform(0,6.28),1/m) for m in(1,1.9,3.1)]
    return lambda t:sum(math.sin(t*w*6.283+p)*a for w,p,a in q)/1.85
RES={**{k:(3.1,.52) for k in('hp','hy','hr')},**{k:(2.9,.62) for k in('tp','ty','tr')},**{k:(3.0,.62) for k in('lean','roll')},'yaw':(3.4,.85),'hipy':(4.5,.75),'ap':(6,1)}
for l in 'di':
    RES.update({f'b{l}s':(3.5,.55),f'b{l}a':(3.3,.6),f'b{l}g':(3.6,.6),f'b{l}e':(3.9,.55),f'p{l}s':(5,.8),f'p{l}a':(5,.8),f'p{l}k':(5,.8)})
class Actor:
    def __init__(s,skin,estilo='normal',dur=5,vivo=1.,**base):
        s.base={**rig.P0,**base}; s.kk={}; s.skins=[(-1,skin)]; s.est=estilo; s.capas=[]; s.iks={}; s.gl=lambda t:0.; s.dur=dur; s.vivo=vivo; s.sem=hash((skin,round(base.get('x',0),2),round(base.get('z',0),2)))%10007 if False else (sum(map(ord,skin))*31+int(base.get('x',0)*13+base.get('z',0)*7))%10007; s.res={}; s.ver=lambda t:True; s.esc=1.
    def k(s,t,e='j',**v):
        for n,x in v.items(): s.kk.setdefault(n,[(-.001 if t>0 else t,s.base[n],'j')] if t>0 else []).append((t,x,e))
        return s
    def cara(s,t,n): s.skins.append((t,n)); return s
    def ik(s,m,fn,w,polo=None):
        s.iks[m]=(fn,[(a,b,'j') for a,b in w],polo or {'bd':(-.6,-1,-.5),'bi':(.6,-1,-.5),'pd':(-.15,0,1),'pi':(.15,0,1)}[m]); return s
    def capa(s,f): s.capas.append(f); return s
    def hornea(s):
        n=int(round(s.dur*FPS))+1; s.n=n; T=np.arange(n)/FPS; C={}
        for k in s.base:
            ks=sorted(s.kk.get(k,[]),key=lambda a:a[0]); C[k]=np.array([pista(ks,t) for t in T],float) if ks else np.full(n,float(s.base[k]))
        for k,(f,z) in RES.items():
            f,z=s.res.get(k,(f,z)); 
            if np.ptp(C[k])<1e-6: continue
            w=2*PI*f; x=C[k][0]; v=0.; o=np.empty(n); h=1/FPS/4
            for i in range(n):
                g=C[k][i]
                if i: 
                    for _ in range(4): v+=(w*w*(g-x)-2*z*w*v)*h; x+=v*h
                o[i]=x
            C[k]=o
        for k in 'xz':
            if any(q[2]=='l' for q in s.kk.get(k,[])): w=np.hanning(13); w/=w.sum(); C[k]=np.convolve(np.pad(C[k],6,mode='edge'),w,'valid')[:n]
        # pasos según lo que se mueve
        x,z=C['x'],C['z']; dx=np.gradient(x),np.gradient(z); vel=np.hypot(*dx)*FPS; ker=np.hanning(9); ker/=ker.sum(); vs=np.convolve(np.pad(vel,4,mode='edge'),ker,'valid')[:n]
        fw=np.sin(C['yaw']*rig.G)*dx[0]+np.cos(C['yaw']*rig.G)*dx[1]; sg=np.where(fw>=-1e-4,1,-1)
        E={'normal':(1.35,30,46,1.0),'correr':(2.3,52,85,3.2),'zombi':(1.0,24,14,.9),'zcorre':(1.9,46,60,2.6),'cojo':(1.0,24,26,.8)}[s.est]
        fa=np.cumsum(vs*sg)/FPS/E[0]*2*PI+(s.sem%7); am=np.clip(vs/E[3],0,1)**.8; r=[ruido(s.sem+i,.23) for i in range(6)]; P=[]
        for i,t in enumerate(T):
            p={k:C[k][i] for k in C}; a=am[i]*p['andar']; f=fa[i]; A=E[1]*a; sn,cs=math.sin(f),math.cos(f)
            if a>.002:
                if s.est in('zombi','cojo'):
                    q=.45 if s.est=='zombi' else .3; p['pds']+=A*sn; p['pdk']+=E[2]*a*max(0,cs)+4*a; p['pis']+=A*q*-sn+3*a; p['pik']+=E[2]*.4*a*max(0,-cs)+6*a; p['tr']+=(9 if s.est=='zombi' else 7)*a*cs; p['ty']+=7*a*sn; p['tp']+=(6+4*abs(sn))*a; p['hr']-=6*a*math.cos(f-.6); p['hp']+=5*a*math.sin(f-1); p['roll']+=4*a*cs
                    p['bds']+=6*a*math.sin(f+1); p['bis']-=7*a*math.sin(f+.4)
                else:
                    c=s.est in('correr','zcorre'); p['pds']+=A*sn; p['pis']-=A*sn; p['pdk']+=E[2]*a*max(0,cs)**1.2+(10 if c else 4)*a; p['pik']+=E[2]*a*max(0,-cs)**1.2+(10 if c else 4)*a
                    p['bds']-=A*(.95 if c else .75)*sn; p['bis']+=A*(.95 if c else .75)*sn; p['bde']+=(62 if c else 14)*a+8*a*max(0,-sn); p['bie']+=(62 if c else 14)*a+8*a*max(0,sn)
                    p['ty']+=(9 if c else 5)*a*sn; p['hy']-=(7 if c else 4)*a*sn; p['tp']+=(13 if c else 3)*a+2*a*math.cos(2*f); p['tr']+=2.5*a*cs; p['roll']+=1.5*a*cs
                    if c: p['hipy']+=1.1*a*abs(cs)
            b=s.vivo; p['tp']+=.9*b*math.sin(t*1.9+s.sem); p['bda']+=.8*b*math.sin(t*1.9+s.sem); p['bia']+=.8*b*math.sin(t*1.9+s.sem); p['hy']+=2.2*b*r[0](t); p['hp']+=1.3*b*r[1](t); p['bds']+=1.3*b*r[2](t); p['bis']+=1.3*b*r[3](t); p['ty']+=.8*b*r[4](t)
            for g in s.capas: g(t,p)
            P.append(p)
        s.P=P; s.A0=[rig.huesos(p,None,s.esc) for p in P]
        piso=getattr(s,'piso',None)
        if piso is None: piso=-1. if s.base['y']<-.5 else float(s.base['y'])
        baj=[]                                  # nada atraviesa el piso: se levanta el cuerpo lo justo
        for p,(_,W) in zip(P,s.A0):
            ys=[W[h][1] if W[h].ndim==1 else W[h][1,3] for h in('pied','piei','manod','manoi','pdI','piI','bdI','biI')]+[W['cara'][1]-.10,W['cabeza'][1,3]-.05,W['pelvis'][1,3]-.05]; baj.append(max(0.,piso+.03-min(ys)))
        baj=np.array(baj)
        if baj.max()>.005:
            w=np.hanning(9); w/=w.sum(); m=np.array([baj[max(0,i-3):i+4].max() for i in range(n)]); m=np.convolve(np.pad(m,4,mode='edge'),w,'valid')[:n]
            for i,p in enumerate(P): 
                if m[i]>.002: p['y']+=m[i]; s.A0[i]=rig.huesos(p,None,s.esc)
        return s
    def cierra(s,esc):
        if s.iks: s.R=[rig.huesos(s.P[i],{m:(f(i/FPS),pista(w,i/FPS),po) for m,(f,w,po) in s.iks.items() if pista(w,i/FPS)>.001},s.esc) for i in range(s.n)]
        else: s.R=s.A0
    def w(s,t,h='pecho',fin=False):
        i=min(s.n-1,max(0,int(round(t*FPS)))); q=(s.R if fin and hasattr(s,'R') else s.A0)[i][1][h]; return q if q.ndim==1 else q[:3,3]
    def skin(s,t):
        r=s.skins[0][1]
        for a,n in s.skins:
            if t>=a: r=n
        return IDX[r]
def hornea(L):
    for a in L: a.hornea()
    for a in L: a.cierra(L)
# ----- poses -----
SIT=dict(ap=0,hipy=0,pds=82,pdk=76,pis=80,pik=78,bds=34,bde=34,bis=32,bie=38,bda=2,bia=2,bdg=8,big=8)
def asiento(u,w): return dict(x=u+.33,y=-1.09,z=w+.5,yaw=-90)
def sentado(skin,u,w,dur,est='normal',**k): return Actor(skin,est,dur,**{**SIT,**asiento(u,w),**k})
def dormido(skin,u,w,dur,modo=0,**k):
    p=[dict(hp=34,hr=8,tp=6),dict(hp=12,hr=26,hy=10,tr=5),dict(hp=-24,hr=-6,tp=-6),dict(hp=18,hr=-26,hy=-12,tr=-5),dict(hp=40,hr=-6,tp=14)][modo%5]
    a=sentado(skin+(':c'),u,w,dur,vivo=.35,**{**p,**k}); q=random.Random(u*7+w).uniform(0,6); a.capa(lambda t,p:p.update(tp=p['tp']+1.8*math.sin(t*1.5+q),hp=p['hp']+1.2*math.sin(t*1.5+q-.5))); return a
ZB=dict(bds=78,bde=16,bis=70,bie=26,bda=6,bia=8,tp=10,hp=-6,hr=9)
def zombi(skin,dur,est='zombi',**k):
    a=Actor(skin+':z',est,dur,vivo=1.6,**{**ZB,**k}); r=[ruido(a.sem+i*5,.9) for i in range(5)]
    def f(t,p): p['hr']+=6*r[0](t); p['hy']+=7*r[1](t); p['bds']+=6*r[2](t); p['bis']+=6*r[3](t); p['tr']+=2.5*r[4](t)
    return a.capa(f)
def anda(a,ps,yaw=True):
    """ps: [(t,x,z)] camino; gira solo hacia donde va"""
    for t,x,z in ps: a.k(t,'j' if len(ps)<3 else 'l',x=x,z=z)
    return a
