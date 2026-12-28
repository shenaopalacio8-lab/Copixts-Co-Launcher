import sys; from guion import *
def prepara(T):
    hornea([a for a in T.act if a not in getattr(T,'hecho',[]) and not hasattr(a,'m')])
    for a,m in getattr(T,'monta',[]):
        base=a.R; a.R=[]
        for i,(A,W) in enumerate(base):
            g=m(i/FPS); a.R.append((np.array([g@x for x in np.asarray(A)]),{k:(g@w if w.ndim==2 else (g@np.r_[w,1])[:3]) for k,w in W.items()}))
        a.A0=a.R
    return T
if __name__=='__main__':
    W=int(sys.argv[1]); spp=int(sys.argv[2]); D=Rodaje(W,int(W*644/1536)//2*2,spp)
    for s in sys.argv[3:]:
        n,ts=s.split('@'); t0=time.time(); T=prepara(TT[n]()); print(n,'hecha',round(time.time()-t0,1),flush=True); D.decorado(T)
        for t in ts.split(','): t0=time.time(); D.cuadro(T,float(t),f'/tmp/p_{n}_{t}.png'); print(n,t,round(time.time()-t0,1),flush=True)
