import sys,os,time,pickle,math,numpy as np,cv2,importlib
os.chdir('/home/claude/peli'); sys.path.insert(0,'.')
D,TX,OBJ=pickle.load(open('deco.pkl','rb')); import mundo; mundo.TEX.update(TX); mundo.BASE['nube']=(214,222,236)
import motor,anim,guion1 as G
try: import guion2
except ImportError as e: 
    if 'guion2' not in str(e): raise
E4=np.eye(4)
class Cine:
    def __init__(s,W=1920,H=1080):
        s.R=motor.Motor(W,H); s.R.texturas(); s.m={k:s.R.malla(v) for k,v in D.items() if hasattr(v,'shape') and v.ndim==2 and v.shape[1]==11}; s.o={k:s.R.malla(v) for k,v in OBJ.items()}; s.cor={}
    def corte(s,n):
        if n not in s.cor: q=G.TO[n](D); anim.hornea(q['act']); s.cor[n]=q
        return s.cor[n]
    def cuadro(s,n,t):
        q=s.corte(n); treal=t; t=q['tw'](t) if 'tw' in q else t; e=q['env'](t); o,g,fov,roll=q['cam'](t); i=int(round(t*anim.FPS)); ob=e.pop('obj',[]); vid=e.pop('vid',[]); pr=list(e.pop('pr',[])); ay=e.pop('agua_y',None); x=q.get('pr'); pr+=x(t) if callable(x) else (x or [])
        if q['deco']=='cab': ob=[('cab',E4)]+ob; vid=[('cab_v',E4)]+vid
        M=[(s.m.get(k) or s.o[k],m) for k,m in ob]; M=[((*a,1) if k in('nubes',) else a,m) for (a,m),(k,_) in zip(M,ob)]
        pt=q['part'].en(t) if 'part' in q else None
        ix=t*anim.FPS; i0=int(ix+1e-6); fr=ix-i0 if 'tw' in q else 0.
        def AA(a):
            if fr<.02: return a.R[min(i0 if 'tw' in q else i,a.n-1)][0]
            p,u=a.R[min(i0,a.n-1)][0],a.R[min(i0+1,a.n-1)][0]; return np.asarray(p)*(1-fr)+np.asarray(u)*fr
        act=[(AA(a),a.skin(t),a.skins[0][1].startswith('anne'),float(a.gl(t))) for a in q['act'] if a.ver(t)]
        e.update(t=treal+q.get('t0',0),cam=(tuple(o),tuple(g),fov,roll),actores=act[:160],mundos=M,vidrios=[(s.m[k],m) for k,m in vid],props=[(s.o[k],m) for k,m in pr],part=pt)
        if ay is not None: e['agua']=(s.m['agua'],anim.rig.M(None,(0,ay,0)))
        return s.R.cuadro(e)
def hoja(names,nf=6,W=640,H=360,out='/tmp/hoja.png',col=4):
    C=Cine(W,H); filas=[]
    for n in names:
        d=C.corte(n)['dur']; ims=[]
        for k in range(nf):
            t=d*(k+.5)/nf; f=C.cuadro(n,t)[...,::-1].copy(); f=f[int(H*.1):int(H*.9)]; cv2.putText(f,f'{n} {t:.1f}',(6,16),0,.5,(80,255,255),1); ims.append(f)
        for a in range(0,nf,col): filas.append(np.hstack(ims[a:a+col]))
    cv2.imwrite(out,np.vstack(filas))
if __name__=='__main__': t=time.time(); hoja(sys.argv[1].split(','),int(sys.argv[2]) if len(sys.argv)>2 else 6,out=sys.argv[3] if len(sys.argv)>3 else '/tmp/hoja.png'); print(time.time()-t)
