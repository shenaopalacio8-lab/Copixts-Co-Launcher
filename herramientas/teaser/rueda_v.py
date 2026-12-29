import sys; A=sys.argv[1:]; sys.argv=['x']
from rueda import CORTE; import os,time
def hace(n,N,f):
    os.makedirs(f'cuadros_v/{n}',exist_ok=True); t0=time.time(); j=0
    for i in range(N):
        q=f'cuadros_v/{n}/{i+1:04d}'
        if os.path.exists(q+'.png'): continue
        f(i/24,q+'.tmp.png'); os.replace(q+'.tmp.png',q+'.png'); j+=1
        if j%12==1: print(n,i,N,round((time.time()-t0)/j,1),flush=True)
    print('LISTA',n,flush=True)
if A[0]=='titulos':
    from titulos_v import *; from montaje import DC
    c=CartelV(); [hace(n,int(round(DC[n]*24)),lambda t,f:c.cuadro(n,t,f)) for n in CV]; c=FinalV(); hace('fin',int(round(DC['fin']*24)),lambda t,f:c.cuadro(t,f))
else:
    from vertical import *; D=Rodaje(720,1280,4)
    for n in A:
        a,b=CORTE[n]; T=monta(n); D.decorado(T); hace(n,int(round((b-a)*24)),lambda t,f:D.cuadro(T,a+t,f))
