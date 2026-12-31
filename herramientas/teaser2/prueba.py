# prueba.py ANCHO spp h|v toma@t,t,...
from g2 import *
try: from g3 import *
except ImportError as e: print('sin g3',e)
import time
def monta(n,vert=False):
    import g2; g2.VERT[0]=vert; T,cv=TT[n]()
    if vert: T.cam=cv
    prepara(T)
    if hasattr(T,'despues'): T.despues()
    return T
if __name__=='__main__':
    W=int(sys.argv[1]); v=sys.argv[3]=='v'; D=Rodaje(*((W*9//16//2*2,W) if v else (W,W*9//16//2*2)),int(sys.argv[2]))
    for s in sys.argv[4:]:
        n,ts=s.split('@'); t0=time.time(); T=monta(n,v); print(n,'hecha',round(time.time()-t0,1),flush=True); D.decorado(T)
        for t in ts.split(','): t0=time.time(); D.cuadro(T,float(t),f'/home/claude/t2/p/{n}_{sys.argv[3]}_{float(t):05.2f}.png'); print(n,t,round(time.time()-t0,1),flush=True)
