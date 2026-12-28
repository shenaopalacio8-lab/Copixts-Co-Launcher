# Sonido: SOLO grabaciones reales (Minecraft de tu instalación + freesound CC0/CC-BY). Aquí se cortan, afinan, filtran y mezclan.
import subprocess,numpy as np,json,os,sys,re
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
SR=48000; E='src/ESC-50/audio/'; C='src/CDDA-Soundpacks/sound/CC-Sounds/'; MC=dict(json.load(open('mc.json'))); USO={}
import glob
_c={}
def lee(n):
    if n in _c: return _c[n]
    if n.startswith('e:'): f=glob.glob(E+n[2:]+'-*.wav')[0]
    elif n.startswith('c:'): f=C+n[2:]+'.ogg'
    elif n=='latido': f='/mnt/user-data/uploads/Downloads/low_health_heartbeat_original.wav'
    else: h=MC[n]; f=f'/mnt/user-data/uploads/assets/objects/{h[:2]}/{h}'
    USO[n]=f; r=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout; a=np.frombuffer(r,'<f4').astype(np.float64).copy()
    if n.startswith('e:'):                       # quita silencios de relleno
        nz=np.nonzero(np.abs(a)>1e-4)[0]; a=a[nz[0]:nz[-1]+1] if len(nz) else a
    _c[n]=a/max(1e-6,np.abs(a).max()); return _c[n]
def tono(a,v):               # velocidad (baja el tono al frenar, como una cinta)
    if abs(v-1)<.01: return a
    n=int(len(a)/v); return np.interp(np.arange(n)*v,np.arange(len(a)),a)
def filt(a,lo=None,hi=None,o=2):
    if lo: a=sosfilt(butter(o,lo,'hp',fs=SR,output='sos'),a)
    if hi: a=sosfilt(butter(o,hi,'lp',fs=SR,output='sos'),a)
    return a
def bucle(a,n,x=.6):
    x=int(min(x*SR,len(a)*.4)); f=np.sqrt(np.linspace(0,1,x)); p=len(a)-x; o=np.zeros(n+len(a)*2); i=0
    while i<n:
        s=a.copy(); s[:x]*=f if i else 1; s[-x:]*=f[::-1]; o[i:i+len(a)]+=s; i+=p
    return o[:n]
class Pista:
    def __init__(s,d): s.n=int(d*SR); s.b={k:np.zeros((s.n,2)) for k in('amb','fx','voz')}
    def pon(s,n,t,g=1.,v=1.,pan=0.,lo=None,hi=None,bus='fx',ini=0.,dur=None,fi=0.,fo=.02,rev=0.):
        a=lee(n) if isinstance(n,str) else n; a=tono(a,v); a=a[int(ini*SR):]; a=a[:int(dur*SR)] if dur else a; a=filt(a,lo,hi) if lo or hi else a.copy()
        if fi: k=min(len(a),int(fi*SR)); a[:k]*=np.linspace(0,1,k)
        k=min(len(a),int(fo*SR)); a[-k:]*=np.linspace(1,0,k)
        s.mete(a*g,t,pan,bus,rev)
    def mete(s,a,t,pan,bus,rev=0.):
        i=int(t*SR); L=np.cos((pan+1)*np.pi/4)*1.2; R=np.sin((pan+1)*np.pi/4)*1.2; e=min(s.n,i+len(a)); 
        if e<=i or i<0: return
        s.b[bus][i:e,0]+=a[:e-i]*L; s.b[bus][i:e,1]+=a[:e-i]*R
        if rev: s.rv=getattr(s,'rv',np.zeros(s.n)); s.rv[i:e]+=a[:e-i]*rev
    def cama(s,n,t0,t1,g=1.,v=1.,lo=None,hi=None,fi=.4,fo=.4,pan=0.,env=None,ini=0.):
        a=filt(tono(lee(n)[int(ini*SR):],v),lo,hi); m=int((t1-t0)*SR); a=bucle(a,m); a/=max(1e-6,np.sqrt((a**2).mean()))*6; f=np.ones(m); k=int(fi*SR); f[:k]*=np.sin(np.linspace(0,np.pi/2,k)); k=int(fo*SR); f[-k:]*=np.cos(np.linspace(0,np.pi/2,k))
        if env: x=np.linspace(t0,t1,m); f*=np.interp(x,[q[0] for q in env],[q[1] for q in env])
        b=np.roll(a,int(.031*SR)); i=int(t0*SR); e=min(s.n,i+m); s.b['amb'][i:e,0]+=(a*f*g*(1-max(0,pan)))[:e-i]; s.b['amb'][i:e,1]+=((a*.35+b*.65)*f*g*(1+min(0,pan)))[:e-i]
