# Montaje: color, títulos grandes, contador de vivos y efectos de corte. comp.py h|v carpeta_escenas carpeta_final salida.mp4 [audio] [desde hasta paso]
import sys,os,cv2,numpy as np,subprocess,math,random; from PIL import Image,ImageDraw,ImageFont; sys.path.insert(0,'/home/claude/t2'); from plan import *
V=sys.argv[1]=='v'; CE,CF,OUT=sys.argv[2:5]; AU=sys.argv[5] if len(sys.argv)>5 and sys.argv[5]!='-' else None; R0,R1,RP=[int(x) for x in sys.argv[6:9]] if len(sys.argv)>8 else (0,1440,1)
W,H=(1080,1920) if V else (1920,1080); M9='/home/claude/teaser/mont900.ttf'; M6='/home/claude/teaser/mont600.ttf'
BL,RJ,NA=(255,255,255),(255,52,30),(255,176,92)
GAM={'h1':1.16,'r1':1.06,'c1':1.10,'k1':1.10,'v1':1.34,'a1':1.36,'d2a':1.22,'d2b':1.14,'d2c':1.10,'d2d':1.20,'d3a':1.06,'d3b':1.18,'d3c':1.20,'d3d':1.08,'d3e':1.16,'z1':1.1}
_c={}
def letra(tx,tam,col,peso=9,sep=0,sombra=True):
    """texto con sombra suave -> imagen RGBA premultiplicada"""
    k=(tx,tam,col,peso,sep)
    if k in _c: return _c[k]
    f=ImageFont.truetype(M9 if peso==9 else M6,tam); L=tx.split('\n'); w=max(sum(f.getlength(c)+sep for c in l)-sep for l in L); al=int(tam*1.08); p=int(tam*.7); im=Image.new('L',(int(w)+2*p,al*len(L)+2*p),0); d=ImageDraw.Draw(im)
    for i,l in enumerate(L):
        x=p+(w-(sum(f.getlength(c)+sep for c in l)-sep))/2
        for c in l: d.text((x,p+i*al-tam*.12),c,font=f,fill=255); x+=f.getlength(c)+sep
    a=np.asarray(im).astype('f4')/255; s=np.clip(cv2.GaussianBlur(a,(0,0),tam*.16)*.95+cv2.GaussianBlur(a,(0,0),tam*.045)*.7,0,.86) if sombra else a*0; al_=a+s*(1-a); o=np.dstack([a*c/255 for c in col[::-1]]+[al_]); _c[k]=o.astype('f4'); return _c[k]
def pega(F,o,cx,cy,k=1.,al=1.,dx=0):
    """pone la imagen centrada en (cx,cy) con escala k"""
    if al<=.004: return
    h,w=o.shape[:2]; X=np.array([[k,0,cx-w*k/2],[0,k,cy-h*k/2]],'f4'); w2,h2=int(w*k)+4,int(h*k)+4; x0,y0=int(cx-w2/2),int(cy-h2/2); X[0,2]-=x0; X[1,2]-=y0; q=cv2.warpAffine(o,X,(w2,h2),flags=cv2.INTER_LINEAR if k<=1.6 else cv2.INTER_CUBIC)*al
    a,b=max(0,x0),max(0,y0); c,d=min(W,x0+w2),min(H,y0+h2)
    if c<=a or d<=b: return
    q=q[b-y0:d-y0,a-x0:c-x0]; R=F[b:d,a:c]; R*=1-q[...,3:]; R+=q[...,:3]
S=lambda h,v:v if V else h
# (texto, cuadro inicial, final, tamaño h, tamaño v, color, y h, y v, texto en vertical)
TX=[('TIENES 2 VIDAS',2,60,118,128,BL,.875,.235,'TIENES\n2 VIDAS'),('YA PERDISTE UNA',68,96,132,132,RJ,.56,.50,'YA PERDISTE\nUNA'),
 ('DÍA 1',99,138,190,210,BL,.80,.235,None),('50 JUGADORES',146,179,118,122,BL,.80,.235,'50\nJUGADORES'),('SAQUEA',192,238,150,170,BL,.82,.80 if False else .22,None),('CONDUCE',244,309,150,164,BL,.83,.205,None),
 ('SI HABLAS…',322,383,108,120,BL,.84,.235,None),('TE OYEN',386,420,168,176,RJ,.84,.235,None),
 ('DÍA 2',483,512,190,210,BL,.50,.40,None),('UNA HORDA CADA HORA Y MEDIA',516,551,84,112,BL,.83,.20,'UNA HORDA\nCADA HORA\nY MEDIA'),('DEFIENDE',555,611,150,158,BL,.84,.205,None),('CORRE',615,634,170,190,BL,.82,.215,None),
 ('Y CADA DÍA SON PEORES',728,767,104,118,RJ,.86,.215,'Y CADA DÍA\nSON PEORES'),('DÍA 3',782,834,190,210,BL,.26,.235,None),('¿QUIÉN QUEDARÁ EN PIE?',858,916,100,118,BL,.87,.205,'¿QUIÉN\nQUEDARÁ\nEN PIE?'),('FALTAS TÚ',950,1012,170,176,BL,.85,.205,None)]
def textos(F,f):
    for tx,a,b,th,tv,col,yh,yv,tv2 in TX:
        if not a<=f<b: continue
        e=f-a; r=b-f; o=letra(tv2 if V and tv2 else tx,S(th,tv),col,9,S(th,tv)*.012); k=1+.42*math.exp(-e*1.05)+.0011*e; al=min(1,(e+1)/2)*min(1,r/3); j=5*math.exp(-e*.55); rn=random.Random(f*7+a); cx,cy=W/2+rn.uniform(-j,j),H*S(yh,yv)+rn.uniform(-j,j)
        if e<4 or (col==RJ and rn.random()<.10):      # golpe: separa los colores un instante
            q=S(9,9)*(1-e/5) if e<4 else 4
            for dx,c in((-q,(255,40,40)),(q,(40,180,255))): pega(F,letra(tv2 if V and tv2 else tx,S(th,tv),c,9,S(th,tv)*.012,False)*np.array([1,1,1,0],'f4'),cx+dx,cy,k,al*.55)
        pega(F,o,cx,cy,k,al)
# corazones hechos a mano con cuadritos
CO=['.XX.XX.','XXXXXXX','XXXXXXX','.XXXXX.','..XXX..','...X...']
def corazon(t,estado,g=1.):
    k=('co',t,estado,round(g,2))
    if k in _c: return _c[k]
    p=t//9; o=np.zeros((9*p,9*p,4),'f4')
    for y in range(-1,7):
        for x in range(-1,8):
            v=lambda a,b:0<=b<6 and 0<=a<7 and CO[b][a]=='X'; Y,X=(y+1)*p+p//2,(x+1)*p
            if v(x,y): c=(.10,.09,.09) if estado==0 else (.12,.16,.94) if y>1 else (.20,.27,1.); c=(.75,.78,1.) if estado and (x,y)==(1,1) else c; o[Y:Y+p,X:X+p]=(*[min(1,q*g) for q in c],1)
            elif any(v(x+a,y+b) for a,b in((1,0),(-1,0),(0,1),(0,-1))): o[Y:Y+p,X:X+p]=(0,0,0,.92)
    if estado==2:
        for x,y in((3,1),(3,2),(4,2),(3,3),(2,3),(3,4)): Y,X=(y+1)*p+p//2,(x+1)*p; o[Y:Y+p,X:X+p]=(0,0,0,1)
    _c[k]=o; return o
def vidas(F,f):
    if f<66:
        t=S(100,112); al=min(1,(f+1)/2); y=H*S(.755,.125); lat=1+.07*max(0,math.sin(f*.62)); r=random.Random(f); j=4 if 34<f else 0
        for i,x in enumerate((-.56,.56)): pega(F,corazon(t,1),W/2+x*t+r.uniform(-j,j)*(i==1),y+r.uniform(-j,j)*(i==1),lat,al)
    elif f<96:
        e=f-66; t=S(180,200); y=H*S(.36,.355); al=min(1,(96-f)/3); pega(F,corazon(t,1),W/2-.56*t,y,1,al); r=random.Random(f)
        if e<3: pega(F,corazon(t,1,1.),W/2+.56*t,y,1.25-.08*e,al)
        elif e<9: o=corazon(t,2); j=9*math.exp(-(e-3)*.4); pega(F,o,W/2+.56*t+r.uniform(-j,j),y+r.uniform(-j,j),1,al)
        else:
            pega(F,corazon(t,0),W/2+.56*t,y,1,al); q=random.Random(3); d=(e-9)
            for _ in range(16): vx,vy,s=q.uniform(-13,13),q.uniform(-20,-4),t//9; x,y2=int(W/2+.56*t+q.uniform(-40,40)+vx*d),int(y+q.uniform(-30,30)+vy*d+1.5*d*d); (0<=x<W-s and 0<=y2<H-s) and F.__setitem__((slice(y2,y2+s),slice(x,x+s)),np.array((.12,.16,.94),'f4')*al)
# contador de vivos: baja durante todo el video y vuelve a subir cuando se une gente
KV=[(100,50),(214,49),(292,48),(406,48),(432,47),(500,45),(518,43),(536,41),(566,39),(590,37),(604,36),(640,33),(660,31),(712,30),(740,27),(752,24),(768,21),(771,17),(774,13),(777,9),(780,6),(784,4),(790,3),(800,2),(812,1),(978,2),(1024,5),(1027,9),(1030,14),(1033,19),(1036,24),(1040,30),(1044,36),(1049,42),(1055,47),(1061,50)]
def vivos(F,f):
    if not 100<=f<1128: return
    n,t0,ant=50,100,50
    for a,b in KV:
        if f>=a: ant,n,t0=n,b,a
    e=f-t0; al=min(1,(f-99)/6)*min(1,(1128-f)/4); g=math.exp(-e*.30) if t0>100 else 0; sube=n>ant; col=tuple(int(255*(1-g)+c*g) for c in((90,255,140) if sube else (255,48,28))) if g>.05 else BL
    x,y=S(150,150),S(92,262); o=letra('VIVOS',S(30,36),(222,222,222),9,3); pega(F,o,x,y-S(34,42),1,al*.92); pega(F,letra(str(n),S(84,100),col,9,0),x,y+S(26,30),1+.28*g,al)
r_=np.random.default_rng(1); GR=[cv2.resize(r_.normal(0,1,(H//2,W//2)).astype('f4'),(W,H),interpolation=cv2.INTER_LINEAR) for _ in range(7)]
yy,xx=np.mgrid[0:H,0:W].astype('f4'); VI=1-.30*np.clip(((xx/W-.5)**2+(yy/H-.5)**2)*2.1-.15,0,1)[...,None]
if V: GD=(1-.20*np.clip(1-yy/(H*.33),0,1))[...,None]
CORTES={INI[n] for n in INI if n not in('n0','n1','n2')}
def lee(n,i):
    d=(CF if n=='fin' else f'{CE}/{n}'); p=f'{d}/{i+1:04d}.png'
    while not os.path.exists(p) and i>0: i-=1; p=f'{d}/{i+1:04d}.png'
    a=cv2.imread(p); return cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4 if a.shape[1]<W else cv2.INTER_AREA).astype('f4')/255
def cuadro(f):
    n=max((a,m) for m,a in INI.items() if a<=f)[1]; i=f-INI[n]; F=np.zeros((H,W,3),'f4')
    if n[0]!='n':
        F=lee(n,i)
        if n!='fin':
            g=GAM[n]; F=np.clip(F,0,1)**(1/g); m=F.mean(2,keepdims=True); F=np.clip(m+(F-m)*1.08,0,1); F=np.clip((F-.5)*1.06+.5-.006,0,1); F=np.clip(F+(F-cv2.GaussianBlur(F,(0,0),1.6))*.42,0,1)*VI
            if V: F*=GD
    if n=='n0': e=i; F[:]=np.array((.03,.02,.62*math.exp(-e*.33)+.03),'f4')*VI
    if n=='h1' and i>=58: F=F*(1-.09*(i-57))+np.array((.02,.02,.55),'f4')*.09*(i-57)
    if n=='r1' and i<16: k=1-i/16; F=cv2.GaussianBlur(F,(0,0),1+26*k)*(1-k*k)
    if n=='d3a' and i<14: F*=(i/14)**1.4
    if n=='a1' and i>=42: F*=max(0,1-(i-41)/6)
    # latigazo de luz y separación de color en los cortes de acción
    if f in CORTES or f-1 in CORTES or f-2 in CORTES:
        e=min(f-c for c in CORTES if f>=c)
        if n not in('r1','d3a','d3b','v1','h1','z1'): F=np.clip(F+.20*(1-e/3)*(.4+F),0,1); q=int(S(10,8)*(1-e/3)); q and F.__setitem__((slice(None),slice(None),2),np.roll(F[...,2],q,1)); q and F.__setitem__((slice(None),slice(None),0),np.roll(F[...,0],-q,1))
    if n in('n0','n1','n2'): pass
    F=np.clip(F+GR[f%7][...,None]*.011*(1-.6*F),0,1); textos(F,f); vidas(F,f); vivos(F,f); return (np.clip(F,0,1)*255+.5).astype('u1')
if __name__=='__main__':
    if OUT.endswith('.png'): o=[cuadro(f) for f in range(R0,R1,RP)]; [cv2.imwrite(OUT.replace('.png',f'_{f:04d}.png'),q) for f,q in zip(range(R0,R1,RP),o)]; sys.exit()
    c=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-']+(['-ss',str(R0/24),'-i',AU] if AU else [])+['-c:v','libx264','-preset',os.environ.get('PRE','slow'),'-crf',os.environ.get('CRF','15'),'-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv']+(['-c:a','aac','-b:a','320k','-shortest'] if AU else [])+['-movflags','+faststart',OUT]
    p=subprocess.Popen(c,stdin=subprocess.PIPE)
    for f in range(R0,R1): p.stdin.write(cuadro(f).tobytes())
    p.stdin.close(); print('fin',p.wait())
