# Texturas de personajes: normal, ojos cerrados, boca abierta y zombi. alfa 250 = brilla (ojos)
import numpy as np
from PIL import Image
OJ={'copixts':(5,6),'anne':(5,6),'s1494':(4,5),'s1585':(4,5),'s1861':(4,4),'s1863':(4,4),'s1864':(4,4),'s1866':(3,4),'s1905':(3,3),'s1912':(5,5),'s1948':(4,5),'s1833':(5,5),'s1195':(4,5),'s161':(3,3),'s162':(5,6),'s1343':(4,4),'s1290':(5,6),'s1798':(2,2),'s1834':(4,4)}
for i in (1275,1282,1284,1286,1279,1278,1277): OJ['s%d'%i]=(5,6)
def cara(a):
    f=a[8:16,8:16].astype(float).copy(); h=a[8:16,40:48]; m=h[...,3]>127; f[m]=h[m]; return f
def piel(n,a):
    n=n[:-1] if n[-1] in 'vw' and n[0]=='s' else n
    f=cara(a); r=OJ[n][1]; c=[f[y,x,:3] for y in range(r,8) for x in (2,3,4,5)]
    c=sorted(c,key=lambda v:-v.sum()); 
    if n=='s1798': c=[a[8+4-1,8+4,:3].astype(float)]
    return np.array(c[len(c)//4]) if n!='anne' else f[6,3,:3]
def ponc(a,y,x,c):
    a[8+y,8+x]=(*[int(max(0,min(255,v))) for v in c],255 if len(c)<4 else c[3]); a[8+y,40+x]=0
def ponE(a,y,x,c,al=255):
    a[8+y,8+x,:3]=np.clip(c,0,255); a[8+y,8+x,3]=al; a[8+y,40+x]=0
def cerrados(n,a):
    a=a.copy(); p=piel(n,a); r0,r1=OJ[n]
    for x in (1,2,5,6):
        for y in range(r0,r1+1): ponE(a,y,x,p*.97 if y<r1 else p*.42)
    return a
def boca(n,a):
    a=a.copy(); r=OJ[n][1]
    for x in (3,4):
        for y in ((6,7) if r<=5 else (7,)): ponE(a,y,x,(58,14,16) if y<7 or r>5 else (128,42,44))
    r0=OJ[n][0]
    for x,c in ((1,(250,250,250)),(6,(250,250,250))):          # ojos más abiertos
        if r0-1>=0 and r0==OJ[n][1]: ponE(a,r0-1,x,c)
    return a
def zombi(n,a,sem=0,fuerte=1.):
    r=np.random.default_rng(sem+len(n)*7); b=a.astype(float).copy(); p=piel(n,a); rgb=b[...,:3]
    d=np.sqrt(((rgb-p)**2).sum(-1)); lum=rgb.mean(-1,keepdims=True); hue=(rgb[...,0]>rgb[...,2]+18)&(rgb[...,0]>=rgb[...,1]-4)
    esp=(d<70)&(hue|(n=='anne'))
    z=lum*np.array([.56,.74,.43])*r.uniform(.86,1.08,(64,64,1)); rgb[esp]=z[esp]
    q=~esp; g=rgb*.62+lum*.16; rgb[q]=g[q]
    # sangre: boca, pecho, cuello, manos + salpicaduras
    def mancha(y0,y1,x0,x1,pr):
        for y in range(y0,y1):
            for x in range(x0,x1):
                if a[y,x,3]>127 and r.random()<pr*fuerte: k=r.uniform(.55,1); rgb[y,x]=np.array([128,10,10])*k; b[y,x,3]=255
    mancha(14,16,10,14,.75); mancha(20,25,20,28,.42); mancha(25,30,20,28,.18); mancha(20,32,40,56,.08); mancha(28,32,40,56,.5); mancha(60,64,32,48,.5); mancha(52,64,32,48,.07); mancha(20,32,0,16,.05); mancha(20,32,32,40,.16); mancha(8,14,0,32,.05)
    c=np.dstack([np.clip(rgb,0,255),b[...,3]]).astype('uint8'); r0,r1=OJ[n]
    for x in (1,2,5,6):
        for y in range(r0,r1+1): ponE(c,y,x,(28,14,12))
    for x in (2,5): ponE(c,r1,x,(255,64,24),250)
    for x in (1,6): ponE(c,r1,x,(190,186,150))
    for x in (3,4): ponE(c,7 if r1>=5 else 6,x,(70,6,8))
    for x in (2,5): ponE(c,7,x,(118,10,10))
    return c
def uniforme(n,a,tipo):
    a=a.copy(); a[16:32,16:56]=0; a[16:32,0:16]=0; a[48:64,16:48]=0; a[32:48]=0; a[48:64,0:16]=0; a[48:64,48:]=0; p=piel(n,a); r=np.random.default_rng(3)
    def R(y0,y1,x0,x1,c,ru=4): a[y0:y1,x0:x1,:3]=np.clip(np.array(c)+r.normal(0,ru,(y1-y0,x1-x0,1)),0,255); a[y0:y1,x0:x1,3]=255
    if tipo!='azafata':
        cam=(232,234,238); pan=(26,30,46)
        R(16,32,16,40,cam); R(16,20,20,28,cam); R(30,32,16,40,(20,20,24)); a[30,23:25,:3]=(214,178,70)
        R(20,30,23,25,(22,26,44)); a[20,22,:3]=a[20,25,:3]=(200,204,212); a[23,26,:3]=(214,178,70); a[23,27,:3]=(214,178,70); a[21:30,20,:3]=(212,214,220)
        for x0,y0 in ((40,16),(32,48)):
            R(y0,y0+16,x0,x0+16,cam); R(y0+4,y0+6,x0,x0+16,(22,26,44)); a[y0+5,x0:x0+16,:3]=(214,178,70); R(y0+13,y0+16,x0,x0+16,p); R(y0,y0+4,x0+8,x0+12,p); R(y0,y0+4,x0+4,x0+8,(22,26,44))
        for x0,y0 in ((0,16),(16,48)): R(y0,y0+16,x0,x0+16,pan); R(y0+14,y0+16,x0,x0+16,(14,14,16))
        a[0:8,40:48]=0; R(0,8,40,48,(24,28,48)); R(8,11,32,64,(24,28,48)); a[10,32:64,:3]=(12,12,16); a[9,43:45,:3]=(224,186,74); a[10,42:46,:3]=(224,186,74); a[8:11,32:64,3]=255
    else:
        az=(30,42,92); R(16,32,16,40,az); R(20,22,22,26,(236,238,242)); R(20,21,20,28,(196,40,52)); a[21,23:25,:3]=(196,40,52); a[22,24,:3]=(170,30,42); a[23,26,:3]=(224,186,74); R(31,32,16,40,(18,24,58))
        for x0,y0 in ((40,16),(32,48)): R(y0,y0+16,x0,x0+16,az); R(y0+12,y0+13,x0,x0+16,(236,238,242)); R(y0+13,y0+16,x0,x0+16,p); R(y0,y0+4,x0+8,x0+12,p)
        for x0,y0 in ((0,16),(16,48)): R(y0,y0+9,x0,x0+16,(18,24,58)); R(y0+9,y0+13,x0,x0+16,p*.8); R(y0+13,y0+16,x0,x0+16,(16,16,20))
    return a
T={}   # nombre -> imagen
def carga(n): return np.array(Image.open(f'skins/{n}.png').convert('RGBA'))
base={n:carga(n) for n in OJ}
base['piloto']=uniforme('s1905',base['s1905'],'piloto'); base['copiloto']=uniforme('s1834',base['s1834'],'piloto'); base['azafata']=uniforme('s1282',base['s1282'],'azafata')
OJ.update(piloto=OJ['s1905'],copiloto=OJ['s1834'],azafata=OJ['s1282'])
import colorsys
def variante(n,a,h):
    b=a.copy(); p=piel(n,a); d=np.sqrt(((a[...,:3].astype(float)-p)**2).sum(-1)); f=a[...,:3].astype(float)/255; m=(d>75)&(a[...,3]>127); m[8:16,8:16]&=False; m[:16,32:]&=True
    r0,r1=OJ[n]
    for y,x in zip(*np.nonzero(m)):
        H,S,V=colorsys.rgb_to_hsv(*f[y,x]); 
        if y<16: S*=.8; H=(H+h*.35)%1
        else: H=(H+h)%1; S=min(1,S*.9+.08); V=V*.9+.03
        b[y,x,:3]=[int(255*q) for q in colorsys.hsv_to_rgb(H,S,V)]
    return b
for i,n in enumerate(['s1833','s1195','s1905','s1912','s1866','s1864','s1948','s1343','s1286','s1275','s1284','s1277','s162','s1863','s1861','s1282','s1278']):
    base[n+'v']=variante(n,base[n],.18+.13*(i%5)); OJ[n+'v']=OJ[n]
    base[n+'w']=variante(n,base[n],.55+.11*(i%4)); OJ[n+'w']=OJ[n]
for i,(n,a) in enumerate(base.items()):
    T[n]=a; T[n+':c']=cerrados(n,a); T[n+':b']=boca(n,a); T[n+':z']=zombi(n,a,i, 1.8 if n=='s1798' else 1.)
NOM=list(T); IDX={n:i for i,n in enumerate(NOM)}; ARR=np.stack([T[n] for n in NOM])
if __name__=='__main__':
    L=list(base); W=Image.new('RGB',(len(L)*66,4*140),(92,96,112))
    for i,n in enumerate(L):
        for j,s in enumerate(('',':c',':b',':z')):
            im=Image.fromarray(T[n+s]); o=Image.new('RGBA',(16,32))
            for (x,y,w,h),(X,Y) in (((8,8,8,8),(4,0)),((20,20,8,12),(4,8)),((44,20,4,12),(0,8)),((36,52,4,12),(12,8)),((4,20,4,12),(4,20)),((20,52,4,12),(8,20)),((40,8,8,8),(4,0)),((20,36,8,12),(4,8))): o.alpha_composite(im.crop((x,y,x+w,y+h)),(X,Y))
            o=o.resize((64,128),0); W.paste(o,(i*66,j*140),o)
    W.save('/tmp/sk.png')
