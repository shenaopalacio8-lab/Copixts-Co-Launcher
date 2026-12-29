import librosa,numpy as np,warnings,sys; warnings.filterwarnings('ignore'); sys.path.insert(0,'/home/claude/teaser'); from montaje import s,T0
H=256; sr=22050
def on(f):
    y,_=librosa.load(f't/{f}.ogg',sr=sr); o=librosa.onset.onset_strength(y=y,sr=sr,hop_length=H,aggregate=np.median); o/=np.percentile(o,99); e=librosa.feature.rms(y=y,frame_length=2048,hop_length=H)[0]; e=20*np.log10(e+1e-5); return y,o,e
def mejor(f,ini,marcas,dur,rango,pesos=None,n=6,emin=None):
    """dónde empezar la pista para que sus golpes caigan en los cortes"""
    y,o,e=on(f); a=np.array(marcas)-ini; w=np.array(pesos or[1]*len(a)); R=[]; p=np.array([max(o[max(0,i-1):i+2]) if i<len(o) else 0 for i in range(len(o))])
    for i in range(int(rango[0]*sr/H),min(int(rango[1]*sr/H),len(o)-int(dur*sr/H))):
        v=(w*np.minimum(1.2,p[i+np.round(a*sr/H).astype(int)])).sum()/w.sum(); m=e[i:i+int(dur*sr/H)].mean()
        if emin and m<emin: continue
        R.append((v,i*H/sr,m))
    R.sort(reverse=True); L=[]
    for r in R:
        if all(abs(r[1]-q[1])>.25 for q in L): L.append(r)
        if len(L)>=n: break
    print(f,'dB',[tuple(round(float(x),2) for x in q) for q in L]); return L
if __name__=='__main__':
    A=s('t05',.15); M=[A,T0['t06a'],T0['t06b'],T0['t07'],T0['t08'],s('t08',1.04),T0['t09'],T0['t10'],s('t10',1.02),T0['c3']]; W=[2,1,1,1,1,3,1.5,1.5,1,3]
    for f,r in(('volatile-reaction',(20,150)),('clash-defiant',(0,350)),('black-vortex',(38,160)),('all-this',(45,215)),('full-on',(50,150)),('wretched-destroyer',(0,190)),('five-armies',(75,148)),('unlight',(10,180))): mejor(f,A,M,T0['c3']-A,r,W)
    print('azotea'); B=T0['t11']; 
    for f,r in(('for-the-fallen',(44,88)),('death-of-kings',(20,115)),('reign',(110,146)),('hero-down',(0,60)),('hero-down',(136,186)),('dark-times',(5,180)),('the-descent',(90,165))): mejor(f,B,[B,s('t11',2.9),T0['n1']-.02],T0['n1']-B,r,[3,1,.5],4)
    print('inicio'); 
    for f,r in(('for-the-fallen',(0,40)),('death-of-kings',(0,110)),('dark-times',(3,170)),('anguish',(0,80)),('lightless-dawn',(0,170))): mejor(f,T0['t01'],[T0['t01'],T0['t02'],T0['c1']],T0['t03']-T0['t01'],r,[1,2,3],4)
