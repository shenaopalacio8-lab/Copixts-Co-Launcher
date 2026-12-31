# Orquesta de muestras reales de dominio público (VSCO 2 CE y VCSL, CC0). Todo lo que suena se toca nota a nota desde aquí.
import numpy as np,glob,re,os,soundfile as sf,random
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
SR=48000; VS='/home/claude/t2/inst/VSCO-2-CE/'; VC='/home/claude/t2/inst/VCSL/'
PC=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
def midi(n): m=re.match(r'([A-G])(#|b)?(-?\d)',n); return 12*(int(m[3])+2)+PC[m[1]]+(1 if m[2]=='#' else -1 if m[2]=='b' else 0)
def N(n): return midi(n)-12          # notación normal: C4=60
_w={}
def wav(f):
    if f not in _w:
        a,r=sf.read(f,always_2d=True,dtype='float32'); a=a[:,:2] if a.shape[1]>1 else np.repeat(a,2,1)
        if r!=SR: g=np.gcd(r,SR); a=resample_poly(a,SR//g,r//g,axis=0).astype('f4')
        m=np.abs(a).max(1); k=np.nonzero(m>m.max()*.02)[0]; a=a[max(0,k[0]-int(.004*SR)):] if len(k) else a; _w[f]=a/max(1e-6,np.abs(a).max())
    return _w[f]
def filt(a,lo=None,hi=None,o=2):
    if lo: a=sosfilt(butter(o,lo,'hp',fs=SR,output='sos'),a,axis=0)
    if hi: a=sosfilt(butter(o,min(hi,SR*.49),'lp',fs=SR,output='sos'),a,axis=0)
    return a
def vel(a,v):
    if abs(v-1)<1e-4: return a
    n=int(len(a)/v); x=np.arange(n)*v; i=x.astype(int); f=(x-i)[:,None].astype('f4'); b=np.vstack([a,a[-1:]*0,a[-1:]*0]); return b[i]*(1-f)+b[i+1]*f
class Inst:
    def __init__(s,pat,pref=''):
        s.d={}; s.r=random.Random(3)
        for f in glob.glob(pat):
            m=re.search(r'_([A-G]#?-?\d)_v(\d)',os.path.basename(f)); 
            if m: s.d.setdefault(midi(m[1]),{}).setdefault(int(m[2]),[]).append(f)
        assert s.d,pat; s.k=sorted(s.d); s.u={}
    def nota(s,m,d,g=1.,v=1.,at=.0,re_=.12,fijo=None):
        """m: nota MIDI, d: duración, v: fuerza 0..1"""
        k=min(s.k,key=lambda q:abs(q-m)); L=s.d[k]; q=sorted(L); c=q[min(len(q)-1,int(v*len(q)*.999))]; F=L[c]; i=s.u.get((k,c),0); s.u[(k,c)]=i+1; a=vel(wav(F[i%len(F)]),2**((m-k)/12)); n=int((d+re_)*SR); a=a[:n].copy(); e=np.ones(len(a),'f4'); j=int(at*SR)
        if j: e[:min(j,len(e))]*=np.linspace(0,1,j)[:len(e)]**1.4
        r=int(re_*SR); r=min(r,len(e)); e[-r:]*=np.linspace(1,0,r)**1.5; return a*e[:,None]*g
S_=VS+'Strings/'; B_=VS+'Brass/'
CEs,CEl,VAs,VAl,VIs,VIl,VIt,CBs,CBl,CBt=[Inst(S_+p+'/*.wav') for p in('Cello Section/spic','Cello Section/susvib','Viola Section/spic','Viola Section/susvib','Violin Section/Spic','Violin Section/susVib','Violin Section/Trem','Solo Contrabass/Spic','Solo Contrabass/SusVib','Solo Contrabass/Trem')]
CEt=Inst(S_+'Cello Section/trem/*.wav'); VAt=Inst(S_+'Viola Section/trem/*.wav')
TUl,TUs,TBl,TBs,HOl,HOs,TRl,TRs=[Inst(B_+p+'/*.wav') for p in('Tuba/sus','Tuba/stac','Tenor Trombone/sus','Tenor Trombone/stac','F Horn/sus','F Horn/stac','Trumpet/sus','Trumpet/stac')]
def tono_de(f,lo,hi):
    a=wav(f).mean(1)[int(.08*SR):int(.9*SR)]; a=a*np.hanning(len(a)); S=np.abs(np.fft.rfft(a,1<<18)); q=np.fft.rfftfreq(1<<18,1/SR); k=(q>lo)&(q<hi); return q[k][np.argmax(S[k])]
TI={}
for i in range(1,6):
    f=f'{VS}Percussion/Timpani/Timpani{i}_Hit_v3_rr1_Sum.wav'; TI[69+12*np.log2(tono_de(f,55,260)/440)]=i
def timbal(m,g=1.,v=3,rr=1):
    k=min(TI,key=lambda q:abs(q-m)); i=TI[k]; f=f'{VS}Percussion/Timpani/Timpani{i}_Hit_v{v}_rr{rr}_Sum.wav'; f=f if os.path.exists(f) else f.replace('_v4','_v3'); return vel(wav(f),2**((m-k)/12))*g
if __name__=='__main__':
    print('timbales',{round(k,2):v for k,v in TI.items()})
    for n,I,m in(('cello',CEl,N('D3')),('cellospic',CEs,N('D3')),('violin',VIl,N('D5')),('viola',VAl,N('D4')),('bajo',CBl,N('D2')),('tuba',TUl,N('D2')),('tromb',TBl,N('D3')),('trompa',HOl,N('A3')),('tromp',TRl,N('D5')),('tromS',TBs,N('D3')),('trompetaS',TRs,N('D5'))):
        a=I.nota(m,1.2,1,.9).mean(1)[int(.25*SR):int(1.1*SR)]
        if len(a)<4000: a=I.nota(m,1.2,1,.9).mean(1)
        f0=440*2**((m-69)/12); z=a*np.hanning(len(a)); S=np.abs(np.fft.rfft(z,1<<18)); q=np.fft.rfftfreq(1<<18,1/SR); best=max(np.arange(-14,14.01,.05),key=lambda c:sum(S[int(round(h*f0*2**(c/12)*(1<<18)/SR))]/h**.3 for h in(1,2,3,4,5))); print(n,m,'desafinación (semitonos)',round(float(best),2),I.k[:3],I.k[-1])
