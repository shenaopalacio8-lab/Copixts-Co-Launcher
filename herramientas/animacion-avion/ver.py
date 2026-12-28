# hoja de revisión: python3 ver.py s04:0.5,1.2,2 s05:...   -> /tmp/h.jpg (tiempos exactos)
import sys; ar=sys.argv[1:]; sys.argv=['x']; import filma,cv2,numpy as np,time
col=2; W,H=960,540
if ar[0].startswith('-'): col=int(ar[0][1:]); ar=ar[1:]; W,H=(1280,720) if col==1 else (960,540) if col==2 else (640,360)
C=filma.Cine(W,H); L=[]; t0=time.time()
for a in ar:
    n,ts=a.split(':'); d=C.corte(n)['dur']
    ts=[float(x) for x in ts.split(',')] if ',' in ts or '.' in ts else [d*(k+.5)/int(ts) for k in range(int(ts))]
    for t in ts: f=C.cuadro(n,t)[...,::-1].copy()[int(H*.1):int(H*.9)]; cv2.putText(f,f'{n} {t:.2f}',(8,20),0,.6,(80,255,255),2); L.append(f)
    C.cor.clear()
while len(L)%col: L.append(np.zeros_like(L[0]))
cv2.imwrite('/tmp/h.jpg',np.vstack([np.hstack(L[k:k+col]) for k in range(0,len(L),col)]),[1,90]); print(round(time.time()-t0,1),'s')
