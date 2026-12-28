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
    L=[('VUELO CX-427',fu(60,800),(255,255,255,255),6,0.15,26),('02:17 A. M.',fu(46,500),(214,224,240,255),5,.95,20),('VUELO NOCTURNO  ·  128 PASAJEROS A BORDO',fu(27,500),(168,184,212,255),3,1.7,34)]; y=y0
    for tx,fo,c,tr,s,v in L:
        n=int(max(0,q-s)*v); cur=(n<len(tx) and q>s); esp(d,(x0,y),tx[:n]+('_' if cur and int(t*8)%2 else ''),fo,c,tr); y+=fo.size+16
    so=im.filter(ImageFilter.GaussianBlur(9)); s=np.asarray(so).copy(); s[...,:3]=0; f=mezcla(f,s,al*.9); return mezcla(f,im,al)
def titulo_capa(sem):
    r=np.random.default_rng(sem); tx='BIOHAZARD'; fo=fu(196,900); tr=16; w=ancho(tx,fo,tr); im=Image.new('L',(W,H)); d=ImageDraw.Draw(im); esp(d,((W-w)/2,430),tx,fo,255,tr); m=np.asarray(im).astype(np.float32)/255
    g=np.random.default_rng(3).random((H//6,W//6)); g=np.asarray(Image.fromarray((g*255).astype('uint8')).resize((W,H),0)).astype(np.float32)/255; m*=np.where(g>.93,.25,1.)*np.where(g<.10,.72,1.)
    y=np.linspace(0,1,H)[:,None]; k=np.clip((y-.40)/.2,0,1); return m,np.dstack([(238-120*k)*np.ones((1,W)),(38-26*k)*np.ones((1,W)),(32-22*k)*np.ones((1,W))])
import cv2
# ---------- final: el icono se arma cara por cara, entra el nombre, y BIOHAZARD cae con un golpe sordo ----------
def sua(a,b,t): x=min(1,max(0,(t-a)/(b-a))); return x*x*(3-2*x)
def sal(a,b,t): x=min(1,max(0,(t-a)/(b-a))); return 1-(1-x)**4
TB,TD=5.35,6.55                                    # golpes: BIOHAZARD y la descripción
class Final:
    def __init__(s):
        # logo por capas (marca/fuentes/marca.py): el cubo y las letras vienen separados para poder animarlos
        A=lambda n:np.asarray(Image.open('/home/claude/copixts-co-launcher/marca/'+n).convert('RGBA'))[...,3].astype(np.float32)/255
        cu=A('capa_cubo.png'); le=A('capa_letras.png'); im=np.maximum(cu,le); n,l,st,c=cv2.connectedComponentsWithStats((cu>.35).astype('uint8'))
        P=[]
        for i in range(1,n):
            m=cv2.dilate((l==i).astype('uint8'),np.ones((3,3)))*cu
            if st[i][4]>300: P.append((st[i],m))
        x1=max(q[0][0]+q[0][2] for q in P); ico=sorted(P,key=lambda q:-q[0][4])[:3]; s.ico=sorted(ico,key=lambda q:q[0][1]); arr=s.ico[0]; ot=sorted(s.ico[1:],key=lambda q:q[0][0]); s.caras=[arr]+ot
        s.ix=(min(q[0][0] for q in s.caras),max(q[0][0]+q[0][2] for q in s.caras)); s.iy=(min(q[0][1] for q in s.caras),max(q[0][1]+q[0][3] for q in s.caras)); s.im=im; s.txt=le; s.x0=int(np.argmax(le.max(0)>.3)); s.lh,s.lw=im.shape
        m,_=titulo_capa(1); s.tm=m; y=np.linspace(0,1,H)[:,None]; k=np.clip((y-.40)/.2,0,1); s.tc=np.dstack([(242-110*k),(40-28*k),(34-24*k)]).astype(np.float32)*1.
        s.gl=cv2.GaussianBlur(cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),11); s.gl2=cv2.GaussianBlur(s.gl,(0,0),34)
        r=np.random.default_rng(4); z=sum(cv2.resize(r.random((max(2,9*2**i),max(2,16*2**i))).astype(np.float32),(W//4*2,H//4),interpolation=cv2.INTER_CUBIC)/2**i for i in range(4)); s.hu=np.clip((z-z.mean())/z.std()*.5+.35,0,1); 
        s.br=r.random((170,6)); s.ch=r.normal(0,1,(150,5)); im2=Image.new('L',(W,H)); d=ImageDraw.Draw(im2); tx='SOBREVIVE 3 DÍAS'; fo=fu(46,600); w=ancho(tx,fo,20); esp(d,((W-w)/2,694),tx,fo,255,20); s.de=np.asarray(im2).astype(np.float32)/255; s.dg=cv2.GaussianBlur(s.de,(0,0),9)
    def pon(s,f,m,esc,cx,cy,al,col=(255,255,255)):
        """dibuja una capa del logo: esc, posición del centro del logo en pantalla"""
        A=np.float32([[esc,0,cx-s.lw/2*esc],[0,esc,cy-s.lh/2*esc]]); q=cv2.warpAffine(m,A,(W,H),flags=cv2.INTER_AREA if esc<1 else cv2.INTER_CUBIC); f+=q[...,None]*np.float32(col)*al; return q
    def cuadro(s,t):
        f=np.zeros((H,W,3),np.float32); fin=1-sua(9.5,10.5,t); E0=430/(s.iy[1]-s.iy[0]); icx=(s.ix[0]+s.ix[1])/2-s.lw/2; g=np.zeros((H,W),np.float32)
        # humo muy tenue
        hu=.05+.05*sua(0,3,t)+.16*sal(TB,TB+.4,t)-.04*sua(TB+.5,TB+3,t); o=int(t*16)%(W//4); q=cv2.resize(s.hu[:,o:o+W//4],(W,H),interpolation=cv2.INTER_LINEAR); yy=np.linspace(1.,.25,H)[:,None]; tin=sal(TB,TB+.3,t); f+=(q*yy*hu)[...,None]*np.float32((150+70*tin,150-128*tin,160-142*tin))
        # logo
        mv=sua(2.35,3.15,t); fu_=sua(4.35,5.1,t); esc=(E0*(1-mv)+(980/s.lw)*mv)*(1+.012*max(0,t-.4))*(1-.52*fu_); cx=W/2-icx*esc*(1-mv); cy=H/2-26-(H/2-26-262)*fu_
        for i,(st,m) in enumerate(s.caras):
            a0=.55+.52*i; a=sua(a0,a0+.75,t)
            if a<=0: continue
            d=(1-sal(a0,a0+.85,t))*95; vx,vy=((0,-1),(-.87,.5),(.87,.5))[i]; br=1+1.6*math.exp(-max(0,t-a0-.62)*5)*(t>a0+.62)
            if a<1:                             # una línea de luz recorre la cara mientras aparece
                yy2=np.linspace(0,1,s.lh)[:,None]*1.; k0=(st[1]+st[3]*(1-a*1.15))/s.lh; m=m*np.clip((yy2-k0)*9,0,1)+m*np.exp(-((yy2-k0)*26)**2)*1.2
            z=s.pon(f,m,esc,cx+vx*d,cy+vy*d,a**1.4*(1-.12*fu_)*min(br,1.8)); g+=z*a*(.55+.9*(br-1))
        if mv>0:
            xs=np.arange(s.lw)[None,:]; fr=s.x0+(s.lw-s.x0)*(sua(2.5,3.45,t)*1.12); k=np.clip((fr-xs)/100,0,1); m=s.txt*k; z=s.pon(f,m,esc,cx-(1-sal(2.4,3.5,t))*30,cy,1-.12*fu_); g+=z*.45; z=s.pon(f,s.txt*np.exp(-((xs-fr)/44.)**2)*(fr<s.lw),esc,cx,cy,1.4); g+=z*2
        if 3.6<t<4.5: xs=np.arange(s.lw)[None,:]+np.arange(s.lh)[:,None]*.5; z=s.pon(f,s.im*np.exp(-((xs-(t-3.6)/.8*(s.lw+500))/100.)**2),esc,cx,cy,.9); g+=z
        if g.max()>.01: b=cv2.GaussianBlur(cv2.resize(g,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),9); f+=cv2.resize(b,(W,H))[...,None]*np.float32((92,108,140))*(1-.5*fu_)
        # BIOHAZARD
        q=t-TB
        if q>-.13:
            x=min(1,max(0,(q+.13)/.13)); es=1+1.7*(1-x)**1.6 if q<0 else 1+.035*math.exp(-q*7)*math.cos(q*42)+.004*q; al=x**2; m=s.tm
            if q<0: acc=np.zeros_like(m); 
            if q<0:
                for j in range(6): e=es*(1+.10*j*(1-x)); acc+=cv2.warpAffine(m,np.float32([[e,0,W/2*(1-e)],[0,e,540*(1-e)]]),(W,H)); mm=acc/6
            else: mm=cv2.warpAffine(m,np.float32([[es,0,W/2*(1-es)],[0,es,540*(1-es)]]),(W,H)) if abs(es-1)>5e-4 else m.copy()
            r=np.random.default_rng(int(t*30))
            if .05<q<.30 or 2.7<q<2.82 or 3.3<q<3.38:
                mm=mm.copy()
                for _ in range(8): y=r.integers(425,640); h=r.integers(4,22); mm[y:y+h]=np.roll(mm[y:y+h],int(r.integers(-46,46)),1)
            pu=1.15*math.exp(-max(0,q)*2.2)+.42+.16*math.exp(-((q*1.15)%1)*5)*(q>1.6)
            f+=(s.tc*mm[...,None]*(1+.9*math.exp(-max(0,q)*6))+cv2.resize(s.gl,(W,H))[...,None]*np.float32((225,22,12))*pu+cv2.resize(s.gl2,(W,H))[...,None]*np.float32((210,16,8))*pu*1.1)*al
            if q>=0:
                f+=np.float32((255,120,90))*.32*math.exp(-q*16); X,Y=np.meshgrid(np.arange(0,W,4,dtype=np.float32),np.arange(0,H,4,dtype=np.float32)); R=np.hypot((X-W/2)/1.9,(Y-540)); ro=q*1500; f+=cv2.resize(np.exp(-((R-ro)/(16+q*60))**2)*math.exp(-q*4.5),(W,H))[...,None]*np.float32((150,40,26))
                for a,b,c_,d_,e_ in s.ch:         # chispas del golpe
                    l=.5+abs(d_)*.6
                    if q<l:
                        k=(1-math.exp(-q*3))/3; x=W/2+a*430+(a*420+b*260)*k*3; y=560+c_*50+(-520*abs(b)-120)*k*2.2+520*q*q; v=(1-q/l); cv2.line(f,(int(x),int(y)),(int(x-(a*420+b*260)*.012*v*3),int(y-(-520*abs(b)+900*q)*.012*3*v)),(255*v,150*v,60*v),2 if e_>0 else 3,cv2.LINE_AA)
        # descripción
        q=t-TD
        if q>=0:
            es=1+.10*math.exp(-q*12); m=cv2.warpAffine(s.de,np.float32([[es,0,W/2*(1-es)],[0,es,717*(1-es)]]),(W,H)) if es>1.002 else s.de; al=min(1,q*14); f+=(m[...,None]*np.float32((236,236,240))+s.dg[...,None]*np.float32((200,190,190))*(.18+1.5*math.exp(-q*7)))*al
        # brasas
        k=.35*sua(.3,2,t)+.65*sal(TB,TB+.6,t)
        for a,b,c_,d_,e_,h_ in s.br:
            v=30+90*c_; y=H*1.05-((b*H*1.1+t*v)%(H*1.1)); x=a*W+math.sin(t*(.4+d_)+e_*6.28)*34; l=k*(.35+.65*abs(math.sin(t*(2+3*h_)+a*9)))*(.3+.7*y/H); sz=1+int(h_*3); iy,ix=int(y),int(x)
            if iy<0 or ix<0: continue
            f[iy:iy+sz,ix:ix+sz]+=np.float32((255,118,42))*l*(.9 if t>TB else .4)
        sk=9*math.exp(-max(0,t-TB)*6)*(t>=TB)+4.5*math.exp(-max(0,t-TD)*8)*(t>=TD)
        if sk>.3: r=np.random.default_rng(int(t*30)+7); f=cv2.warpAffine(f,np.float32([[1,0,r.normal(0,sk)],[0,1,r.normal(0,sk)]]),(W,H))
        yv,xv=np.ogrid[-1:1:H*1j,-1:1:W*1j]; f*=(1-.42*np.clip(np.hypot(xv,yv)-.45,0,1))[...,None].astype(np.float32)
        r=np.random.default_rng(int(t*30)); f+=cv2.resize(r.normal(0,2.2,(H//2,W//2)).astype(np.float32),(W,H),interpolation=cv2.INTER_NEAREST)[...,None]
        return np.clip(f*fin*min(1,t*3),0,255).astype('uint8')
FI=None
def titulo(f,t):
    global FI
    if FI is None: FI=Final()
    return FI.cuadro(t)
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
