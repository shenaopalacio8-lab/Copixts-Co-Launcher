import sys,os,subprocess,numpy as np,math,time
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sel=sys.argv[1].split(',') if len(sys.argv)>1 else None; W,H=(1920,1080)
sys.argv=['x']; import filma; G=filma.G
F='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def fu(t,w): f=ImageFont.truetype(F,t); f.set_variation_by_axes([w]); return f
def esp(d,xy,tx,f,col,tr): 
    x,y=xy
    for c in tx: d.text((x,y),c,font=f,fill=col); x+=d.textlength(c,font=f)+tr
    return x
def ancho(tx,f,tr): d=ImageDraw.Draw(Image.new('L',(4,4))); return sum(d.textlength(c,font=f)+tr for c in tx)-tr
def mezcla(f,cap,al=1.,sombra=True):
    a=np.asarray(cap,dtype=np.float32); k=a[...,3:4]/255*al; return (f*(1-k)+a[...,:3]*k).astype('uint8')
def vuelo(f,t,t0,t1):
    q=t-t0; al=min(1,q*2)*min(1,(t1-t)*1.6)
    if al<=0: return f
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im); x0,y0=150,700
    d.rectangle((x0-28,y0+8,x0-23,y0+int(176*min(1,q*2.2))),fill=(226,46,40,255))
    L=[('VUELO CX-427',fu(60,800),(255,255,255,255),6,0.15,26),('02:17 A. M.',fu(46,500),(214,224,240,255),5,.95,20),('SOBRE EL OCÉANO  ·  84 PASAJEROS A BORDO',fu(27,500),(168,184,212,255),3,1.7,34)]; y=y0
    for tx,fo,c,tr,s,v in L:
        n=int(max(0,q-s)*v); cur=(n<len(tx) and q>s); esp(d,(x0,y),tx[:n]+('_' if cur and int(t*8)%2 else ''),fo,c,tr); y+=fo.size+16
    so=im.filter(ImageFilter.GaussianBlur(9)); s=np.asarray(so).copy(); s[...,:3]=0; f=mezcla(f,s,al*.9); return mezcla(f,im,al)
LOGO=Image.open('/home/claude/copixts-co-launcher/src/assets/images/icon/logo.png').convert('RGBA'); LOGO=LOGO.resize((430,int(430*LOGO.height/LOGO.width)),Image.LANCZOS)
def titulo_capa(sem):
    r=np.random.default_rng(sem); tx='BIOHAZARD'; fo=fu(196,900); tr=16; w=ancho(tx,fo,tr); im=Image.new('L',(W,H)); d=ImageDraw.Draw(im); esp(d,((W-w)/2,430),tx,fo,255,tr); m=np.asarray(im).astype(np.float32)/255
    g=np.random.default_rng(3).random((H//6,W//6)); g=np.asarray(Image.fromarray((g*255).astype('uint8')).resize((W,H),0)).astype(np.float32)/255; m*=np.where(g>.93,.25,1.)*np.where(g<.10,.72,1.)
    y=np.linspace(0,1,H)[:,None]; k=np.clip((y-.40)/.2,0,1); return m,np.dstack([(238-120*k)*np.ones((1,W)),(38-26*k)*np.ones((1,W)),(32-22*k)*np.ones((1,W))])
TM=None
def titulo(f,t):
    global TM
    if TM is None: m,c=titulo_capa(1); gl=np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.GaussianBlur(34))).astype(np.float32)/255; TM=(m,c,gl)
    m,c,gl=TM; f=np.zeros((H,W,3),np.float32); fin=min(1,max(0,(6.-t)/.8)); q=t-1.0
    if t>.15: al=min(1,(t-.15)*1.6)*fin; x,y=(W-LOGO.width)//2,215; a=np.asarray(LOGO).astype(np.float32); k=a[...,3:]/255*al; f[y:y+a.shape[0],x:x+a.shape[1]]=a[...,:3]*k
    if q>0:
        al=min(1,q*7)*fin; fl=(.55 if (int(q*30) in(3,4,7,8,13)) else 1.); r=np.random.default_rng(int(t*15)); mm=m
        if q<.7 or 2.6<q<2.8:
            mm=m.copy()
            for _ in range(9): y=r.integers(420,650); h=r.integers(4,26); mm[y:y+h]=np.roll(mm[y:y+h],int(r.integers(-60,60)),1)
        f+=(c*mm[...,None]+np.array((255,26,16))*(gl[...,None]*(.75+.18*math.sin(t*5))))*al*fl
    f=np.clip(f,0,255).astype('uint8')
    if q>1.1:
        im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im); tx='SOBREVIVE 3 DÍAS'; fo=fu(44,600); w=ancho(tx,fo,18); n=int((q-1.1)*20); esp(d,((W-w)/2,690),tx[:n],fo,(232,232,236,255),18); f=mezcla(f,im,fin)
    return f
def graba(C,n,carp='segs'):
    q=C.corte(n); N=int(round(q['dur']*30)); os.makedirs(carp,exist_ok=True); tmp=f'{carp}/_{n}.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709',tmp],stdin=subprocess.PIPE)
    for i in range(N):
        t=i/30; f=titulo(None,t) if n=='s38' else C.cuadro(n,t)
        for a,b,k in q.get('txt') or []:
            if k=='vuelo' and a<=t<b: f=vuelo(f,t,a,b)
        p.stdin.write(np.ascontiguousarray(f).tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(tmp,f'{carp}/{n}.mp4')
if __name__=='__main__':
    C=filma.Cine(W,H)
    for n in sel or G.ORD:
        if os.path.exists(f'segs/{n}.mp4'): continue
        t=time.time(); graba(C,n); C.cor.clear(); print(n,round(time.time()-t,1),flush=True)
