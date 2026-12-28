# Personajes originales del teaser, pintados por código (nada bajado de internet). alfa 250 = brilla
import numpy as np
from PIL import Image
PT={'cab':(0,0,32,0,8,8,8),'tor':(16,16,16,32,8,12,4),'bd':(40,16,40,32,4,12,4),'bi':(32,48,48,48,4,12,4),'pd':(0,16,0,32,4,12,4),'pi':(16,48,0,48,4,12,4)}
class Sk:
    def __init__(s,sem): s.a=np.zeros((64,64,4),'f8'); s.r=np.random.default_rng(sem)
    def f(s,p,l,c=0):
        u,v,u2,v2,w,h,d=PT[p]; 
        if c: u,v=u2,v2
        x,y,W,H={'t':(u+d,v,w,d),'b':(u+d+w,v,w,d),'r':(u,v+d,d,h),'f':(u+d,v+d,w,h),'l':(u+d+w,v+d,d,h),'e':(u+2*d+w,v+d,w,h)}[l]; return s.a[y:y+H,x:x+W]
    def p(s,p,l,y,x,col,c=0,al=255):
        """pinta filas y, columnas x (números o rangos (a,b))"""
        y=slice(*y) if isinstance(y,tuple) else slice(y,y+1); x=slice(*x) if isinstance(x,tuple) else slice(x,x+1); q=s.f(p,l,c)[y,x]; q[...,:3]=col; q[...,3]=al
    def ani(s,p,y,col,c=0,lados='rfle'):
        for l in lados: s.p(p,l,y,(0,8),col,c)
    def lleno(s,p,col,c=0,lados='tbrfle'):
        for l in lados: s.p(p,l,(0,12),(0,8),col,c)
    def tela(s,ruido=7,gr=.16):
        """tejido: grano, tono por zonas y sombra hacia abajo y en los bordes"""
        a=s.a; m=a[...,3]>0; n=s.r.normal(0,1,(64,64))*.55+np.kron(s.r.normal(0,1,(32,32)),np.ones((2,2)))*.6; q=a[...,:3]*(1+n[...,None]*ruido/100)
        for p in PT:
            for c in(0,1):
                for l in'rfle':
                    g=s.f(p,l,c); h,w=g.shape[:2]; y0=(g.__array_interface__['data'][0]-a.__array_interface__['data'][0])//8//4; Y,X=y0//64,y0%64; k=np.ones((h,w)); k*=(1.06-gr*np.linspace(0,1,h))[:,None]; k[:,0]*=.93; k[:,-1]*=.9; q[Y:Y+h,X:X+w]*=k[...,None]
        br=a[...,3]==250; q[br]=a[...,:3][br]; a[...,:3]=np.where(m[...,None],np.clip(q,0,255),0); return s
    def mancha(s,partes,col,pr,lados='rfle',y=(0,12),capas=(0,1)):
        for p in partes:
            for l in lados:
                for c in capas:
                    g=s.f(p,l,c)[y[0]:y[1]]; h,w=g.shape[:2]; k=(s.r.random((h,w))<pr)&(g[...,3]==255); g[k,:3]=g[k,:3]*.35+np.array(col)*.65
    def ojos(s,iris,ceja,r=4,blanco=(238,238,236)):
        for x,y,b in((2,1,0),(5,6,1)): s.p('cab','f',r,x,iris); s.p('cab','f',r,y,blanco)
        for x in(1,2,5,6): s.p('cab','f',r-1,x,ceja)
    def out(s): return np.clip(np.round(s.a),0,255).astype('uint8')
def bombera():
    s=Sk(1); piel=(222,168,134); az=(38,42,54); am=(226,206,60); pl=(206,212,214); pelo=(150,62,26); rj=(178,30,24)
    s.lleno('cab',piel); s.p('cab','e',(0,8),(0,8),pelo); s.p('cab','t',(0,8),(0,8),pelo); [s.p('cab',l,(0,8),x,pelo) for l,x in(('r',(0,5)),('l',(3,8)))]; s.p('cab','f',(0,2),(0,8),pelo); s.p('cab','f',2,0,pelo); s.p('cab','f',(2,4),7,pelo); s.p('cab','f',2,5,pelo)
    s.ojos((64,142,96),(110,44,20)); s.p('cab','f',6,(3,5),(176,96,84)); s.p('cab','f',5,1,(120,92,80)); s.p('cab','f',6,1,(110,86,76)); s.p('cab','f',5,6,(150,112,96)); s.p('cab','f',3,3,(130,100,88))
    s.lleno('cab',rj,1,'t'); s.ani('cab',(0,2),rj,1); s.ani('cab',2,(120,18,16),1); s.p('cab','f',(0,2),(3,5),am,1); s.p('cab','f',1,(3,5),(150,120,30),1); s.p('cab','t',(0,8),(3,5),(140,22,18),1); s.p('cab','r',(1,2),(3,6),(30,30,34),1); s.p('cab','r',1,5,(255,246,200),1); s.p('cab','e',(3,5),(1,7),(120,18,16),1)
    for x in(3,4): s.p('cab','e',(5,8),x,(176,80,34),1)
    s.lleno('tor',az); s.ani('tor',(4,6),am); s.ani('tor',5,pl); s.ani('tor',(9,11),am); s.ani('tor',10,pl); s.p('tor','f',(0,12),4,(22,24,32)); s.p('tor','f',(1,3),(1,3),(56,62,78)); s.p('tor','f',(0,2),(3,5),(20,20,24)); s.p('tor','e',(1,3),(1,7),am); s.p('tor','f',(0,12),1,(150,40,28),1); s.p('tor','f',(0,12),6,(150,40,28),1); s.p('tor','e',(0,9),(2,6),(196,162,30),1); s.p('tor','e',(0,1),(2,6),(80,80,86),1); s.p('tor','e',(4,5),(2,6),(120,96,20),1)
    for b in('bd','bi'): s.lleno(b,az); s.ani(b,(5,7),am); s.ani(b,6,pl); s.ani(b,(9,12),(60,52,40)); s.lleno(b,(60,52,40),0,'b'); s.ani(b,(9,10),(96,80,56),1)
    for b in('pd','pi'): s.lleno(b,az); s.ani(b,(6,8),am); s.ani(b,7,pl); s.ani(b,(9,12),(24,24,26)); s.ani(b,9,(196,160,40)); s.p(b,'f',(3,5),(0,4),(56,62,78),1)
    s.mancha(['tor','bd','bi','pd','pi'],(60,48,40),.12); return s.tela().out(),(3,4)
def medico():
    s=Sk(2); piel=(124,82,58); te=(38,134,140); bl=(214,214,206); pelo=(30,22,20)
    s.lleno('cab',piel); s.lleno('cab',pelo,0,'t'); s.ani('cab',(0,2),pelo); s.p('cab','e',(0,5),(0,8),pelo); s.p('cab','r',(0,4),(0,6),pelo); s.p('cab','l',(0,4),(2,8),pelo); s.p('cab','f',2,(0,1),pelo); s.p('cab','f',2,7,pelo)
    s.ojos((60,36,22),(26,18,16)); s.p('cab','f',(6,8),(1,7),(38,28,24)); s.p('cab','f',6,(3,5),(120,66,56)); s.p('cab','r',(5,8),(5,8),(38,28,24)); s.p('cab','l',(5,8),(0,3),(38,28,24)); s.p('cab','f',3,6,(190,60,50))
    s.ani('cab',1,(26,26,30),1); s.p('cab','f',(0,2),(3,5),(60,62,68),1); s.p('cab','f',1,(3,5),(255,240,190),1,250); s.p('cab','f',7,(1,7),(150,204,212),1); s.p('cab','r',(6,8),(6,8),(150,204,212),1); s.p('cab','l',(6,8),(0,2),(150,204,212),1)
    s.lleno('tor',te); s.p('tor','f',0,(3,5),piel); s.p('tor','f',1,(3,5),(26,96,102)); s.p('tor','f',(1,6),2,(30,30,34)); s.p('tor','f',(1,5),5,(30,30,34)); s.p('tor','f',6,(2,5),(30,30,34)); s.p('tor','f',7,3,(206,210,214))
    s.lleno('tor',bl,1,'rle'); s.p('tor','f',(0,12),(0,2),bl,1); s.p('tor','f',(0,12),(6,8),bl,1); s.p('tor','f',(2,4),(6,8),(40,150,120),1); s.p('tor','f',3,(6,8),bl,1); s.p('tor','f',(8,10),(0,2),(180,180,172),1); s.p('tor','e',(3,8),(3,5),(40,150,120),1); s.p('tor','e',(5,6),(2,6),(40,150,120),1)
    for b in('bd','bi'): s.lleno(b,bl); s.ani(b,(8,10),(186,186,178)); s.ani(b,(9,12),(66,148,196)); s.lleno(b,(66,148,196),0,'b')
    s.ani('bi',(3,5),(230,120,30)); s.ani('bi',4,(240,240,236))
    for b in('pd','pi'): s.lleno(b,(32,112,118)); s.ani(b,(10,12),(214,214,210)); s.ani(b,(0,4),bl,1,'rle'); s.p(b,'f',(5,7),(1,3),(26,92,98))
    s.p('pd','r',(2,6),(0,3),(70,60,44),1); s.mancha(['tor','bd','bi','pd','pi'],(112,18,16),.13); s.mancha(['bd','bi'],(120,14,12),.4,y=(8,12)); return s.tela().out(),(3,4)
def soldado():
    s=Sk(3); ol=(78,84,56); os=(52,56,40); ng=(28,29,31); ar=(134,120,84)
    s.lleno('cab',ng); s.p('cab','f',(3,5),(1,3),(255,150,40),0,250); s.p('cab','f',(3,5),(5,7),(255,150,40),0,250); s.p('cab','f',3,1,(255,206,120),0,250); s.p('cab','f',3,5,(255,206,120),0,250); s.p('cab','f',(5,8),(2,6),(44,46,48)); s.p('cab','f',(5,8),(3,5),(70,72,74)); s.p('cab','f',6,(3,5),(20,20,20))
    s.lleno('cab',ol,1,'t'); s.ani('cab',(0,2),ol,1); s.ani('cab',2,os,1); s.p('cab','r',(2,4),(2,6),os,1); s.p('cab','l',(2,4),(2,6),os,1); s.p('cab','f',(0,2),(3,5),ng,1); s.p('cab','f',0,(3,5),(60,120,70),1); s.p('cab','r',(5,8),(6,8),(60,62,58),1); s.p('cab','l',(5,8),(0,2),(60,62,58),1); s.p('cab','f',(6,8),0,(90,92,84),1); s.p('cab','f',(6,8),7,(90,92,84),1); s.p('cab','e',(2,5),(0,8),os,1); s.p('cab','f',(5,7),(3,5),(84,86,88),1)
    s.lleno('tor',ol); s.lleno('tor',os,1,'rfle'); s.p('tor','f',(0,1),(2,6),ol,1); s.p('tor','f',(5,8),(0,8),ar,1); 
    for x in(0,3,6): s.p('tor','f',(5,8),(x,x+2),(98,92,62),1); s.p('tor','f',5,(x,x+2),(70,66,46),1)
    s.p('tor','f',(1,3),(1,3),(110,24,22),1); s.p('tor','f',2,(5,7),(190,190,180),1); s.p('tor','f',9,(0,8),ng,1); s.p('tor','f',9,(3,5),(150,140,96),1); s.p('tor','e',(0,10),(1,7),(92,84,56),1); s.p('tor','e',(0,2),(0,8),(120,108,74),1); s.p('tor','e',(4,8),(2,6),(66,62,44),1); s.p('tor','e',3,(1,7),ng,1)
    for b in('bd','bi'): s.lleno(b,ol); s.ani(b,(0,3),os,1); s.ani(b,(9,12),ng); s.lleno(b,ng,0,'b'); s.ani(b,(6,8),(60,62,50),1,'re')
    s.p('bi','l',(3,5),(1,3),(170,150,60)); 
    for b in('pd','pi'): s.lleno(b,ol); s.p(b,'f',(4,7),(0,4),ng,1); s.p(b,'f',5,(1,3),(60,62,62),1); s.ani(b,(9,12),(40,34,28)); s.ani(b,0,ng)
    s.p('pd','r',(1,6),(1,4),ng,1); s.p('pd','r',(2,3),(1,4),(90,92,92),1)
    s.mancha(['tor','bd','bi','pd','pi'],(46,60,34),.2); s.mancha(['tor','bd','bi','pd','pi'],(130,116,82),.1); s.mancha(['tor','bd'],(96,14,12),.06); return s.tela(9).out(),(3,4)
def motera():
    s=Sk(4); piel=(236,190,160); ng=(26,25,29); cr=(210,34,60); ac=(172,176,184)
    s.lleno('cab',piel); rap=(70,44,46); s.p('cab','r',(0,4),(0,6),rap); s.p('cab','l',(0,4),(2,8),rap); s.p('cab','e',(0,6),(0,8),rap); s.lleno('cab',rap,0,'t'); s.p('cab','t',(0,8),(2,6),cr); s.p('cab','f',(0,2),(2,6),cr); s.p('cab','f',2,(4,6),cr); s.p('cab','e',(0,8),(2,6),cr); s.p('cab','t',(0,8),(2,6),(236,60,84),1); s.p('cab','f',0,(2,7),(236,60,84),1); s.p('cab','f',(1,4),6,(236,60,84),1); s.p('cab','f',1,5,(200,30,52),1); s.p('cab','e',(0,8),(2,6),(188,26,48),1)
    s.ojos((92,120,190),(90,30,34)); s.p('cab','f',6,(3,5),(150,40,54)); s.p('cab','f',(4,7),1,(196,120,104)); s.p('cab','f',3,1,(196,120,104)); s.p('cab','f',4,1,(238,238,236)); s.p('cab','r',(4,6),(5,6),ac); s.p('cab','f',5,(3,5),(222,172,142))
    s.lleno('tor',ng); s.p('tor','f',(0,12),(3,5),(186,186,180)); s.p('tor','f',(3,6),(3,5),(120,20,26)); s.p('tor','f',0,(3,5),piel); s.lleno('tor',ng,1,'rle'); s.p('tor','f',(0,12),(0,3),ng,1); s.p('tor','f',(0,12),(5,8),ng,1); s.p('tor','f',(0,12),2,ac,1); s.p('tor','f',(0,3),1,(48,46,52),1); s.p('tor','f',(0,3),6,(48,46,52),1); s.p('tor','f',(5,7),(6,7),ac,1); s.ani('tor',10,(60,42,30),1); s.p('tor','f',10,(3,5),(206,180,90),1)
    # calavera sencilla en la espalda
    s.p('tor','e',(2,6),(2,6),(214,210,198),1); s.p('tor','e',(3,5),2,ng,1); s.p('tor','e',4,(2,6),(214,210,198),1); s.p('tor','e',3,3,ng,1); s.p('tor','e',3,2,(214,210,198),1); s.p('tor','e',3,5,ng,1); s.p('tor','e',3,3,ng,1); s.p('tor','e',(6,7),(3,5),(214,210,198),1); s.p('tor','e',(8,9),(1,7),cr,1)
    for b in('bd','bi'): s.lleno(b,ng); s.ani(b,(8,9),(52,50,56)); s.ani(b,(9,12),piel); s.lleno(b,piel,0,'b'); s.ani(b,(9,11),(40,38,42)); s.ani(b,(0,2),(44,42,48),1); s.p(b,'f',0,(0,4),ac,1); s.p(b,'e',0,(0,4),ac,1); s.p(b,'r',0,(0,4),ac,1); s.p(b,'l',0,(0,4),ac,1)
    s.ani('bd',(4,6),(190,30,46),1)
    for b in('pd','pi'): s.lleno(b,(58,64,82)); s.ani(b,(8,12),(30,28,30)); s.ani(b,9,ac); s.p(b,'f',(3,5),(1,3),piel); s.p(b,'f',4,(1,3),(44,48,64))
    s.mancha(['tor','bd','bi','pd','pi'],(90,74,60),.07); return s.tela().out(),(3,4)
def granjero():
    s=Sk(5); piel=(214,160,124); pj=(214,178,92); ba=(178,176,172); ro=(150,38,34); je=(62,86,124)
    s.lleno('cab',piel); s.p('cab','e',(0,6),(0,8),ba); s.lleno('cab',ba,0,'t'); s.p('cab','r',(0,5),(0,5),ba); s.p('cab','l',(0,5),(3,8),ba); s.ojos((70,96,120),ba); s.p('cab','f',(5,8),(0,8),ba); s.p('cab','f',5,(1,7),(196,194,190)); s.p('cab','f',6,(3,5),(150,84,76)); s.p('cab','f',5,(3,5),(204,146,112)); s.p('cab','r',(5,8),(4,8),ba); s.p('cab','l',(5,8),(0,4),ba)
    s.lleno('cab',pj,1,'t'); s.ani('cab',(0,2),pj,1); s.ani('cab',1,(96,40,28),1); s.ani('cab',2,(232,200,116),1); s.p('cab','t',(2,6),(2,6),(188,150,70),1); s.p('cab','f',(7,8),(1,7),(200,198,194),1); s.p('cab','f',7,(2,6),(160,158,154),1)
    s.lleno('tor',ro)
    for l in 'rfle':
        for p in('tor','bd','bi'):
            g=s.f(p,l) ; g[...]=(*ro,255); g[::3,:,:3]=(94,22,22); g[:,::3,:3]*=.72; g[1::3,1::3,:3]=(196,120,96)
    s.p('tor','f',(3,12),(1,7),je,1); s.p('tor','f',(0,3),1,je,1); s.p('tor','f',(0,3),6,je,1); s.p('tor','f',(4,7),(3,5),(46,66,98),1); s.p('tor','f',3,1,(220,190,90),1); s.p('tor','f',3,6,(220,190,90),1); s.p('tor','e',(6,12),(0,8),je,1); s.p('tor','e',(0,6),2,je,1); s.p('tor','e',(0,6),5,je,1); s.ani('tor',(8,12),je,1,'rl'); s.p('tor','f',9,(1,3),(230,150,40),1)
    for b in('bd','bi'): s.lleno(b,(94,22,22),0,'t'); s.ani(b,(7,12),piel); s.ani(b,7,(120,30,28)); s.lleno(b,piel,0,'b')
    for b in('pd','pi'): s.lleno(b,je); s.ani(b,(8,12),(88,58,36)); s.ani(b,8,(120,84,54)); s.p(b,'f',(3,6),(1,3),(88,112,150))
    s.mancha(['tor','bd','bi','pd','pi'],(84,62,42),.1); return s.tela().out(),(3,4)
def soldadora():
    s=Sk(6); piel=(92,58,42); gr=(92,98,104); cu=(128,84,48); am=(236,176,36)
    s.lleno('cab',piel); pelo=(24,18,20); s.lleno('cab',pelo,0,'t'); s.ani('cab',(0,2),pelo); s.p('cab','e',(0,8),(0,8),pelo); s.p('cab','r',(0,8),(0,4),pelo); s.p('cab','l',(0,8),(4,8),pelo)
    for y in(2,4,6): s.p('cab','r',y,(0,3),(200,150,50)); s.p('cab','l',y,(5,8),(200,150,50)); s.p('cab','e',y,(1,7),(48,38,40))
    s.ojos((40,26,20),(20,14,14)); s.p('cab','f',6,(3,5),(128,56,52)); s.p('cab','f',5,6,(58,40,34)); s.p('cab','f',6,5,(58,40,34))
    # careta de soldar levantada
    s.lleno('cab',(48,52,58),1,'t'); s.p('cab','t',(2,6),(1,7),(24,40,34),1); s.p('cab','t',(3,5),(2,6),(60,220,150),1); s.p('cab','f',0,(0,8),(70,76,84),1); s.p('cab','f',1,(0,8),am,1); s.p('cab','r',(0,2),(3,8),(48,52,58),1); s.p('cab','l',(0,2),(0,5),(48,52,58),1); s.p('cab','r',1,4,am,1); s.p('cab','l',1,3,am,1)
    s.lleno('tor',gr); s.p('tor','f',(0,2),(3,5),piel); s.p('tor','f',(2,12),4,(56,60,66)); s.p('tor','f',(2,12),(1,7),cu,1); s.p('tor','f',(0,2),1,cu,1); s.p('tor','f',(0,2),6,cu,1); s.p('tor','f',(4,6),(2,5),(98,62,34),1); s.p('tor','f',4,3,(230,60,40),1); s.p('tor','f',4,4,(200,200,204),1); s.ani('tor',9,(52,34,24),1); s.p('tor','f',9,(3,5),(200,176,90),1); s.p('tor','r',(9,12),(1,3),(180,184,190),1); s.p('tor','l',(9,12),(1,3),(200,60,40),1); s.p('tor','e',(1,2),(0,8),am); s.p('tor','e',(3,6),(2,6),(70,76,82))
    for b in('bd','bi'): s.lleno(b,gr); s.ani(b,2,am); s.ani(b,(8,12),(150,96,46)); s.ani(b,8,(186,126,64)); s.lleno(b,(150,96,46),0,'b')
    for b in('pd','pi'): s.lleno(b,(70,76,84)); s.ani(b,(9,12),(40,34,32)); s.p(b,'f',11,(0,4),(150,154,160)); s.p(b,'f',(3,6),(0,4),(50,54,60),1)
    s.mancha(['tor','bd','bi','pd','pi'],(24,22,22),.13); return s.tela().out(),(3,4)
def exploradora():
    s=Sk(7); piel=(240,200,168); ve=(28,108,104); na=(232,110,34); pe=(206,190,160); pelo=(208,176,104)
    s.lleno('cab',piel); s.lleno('cab',pelo,0,'t'); s.ani('cab',(0,2),pelo); s.p('cab','e',(0,8),(0,8),pelo); s.p('cab','f',2,(0,2),pelo); s.p('cab','f',2,(4,8),pelo); s.p('cab','f',3,0,pelo); s.p('cab','f',(3,7),7,pelo); s.p('cab','r',(0,8),(0,6),pelo); s.p('cab','l',(0,8),(2,8),pelo)
    s.ojos((40,120,160),(150,116,60)); s.p('cab','f',6,(3,5),(200,110,100)); s.p('cab','f',5,1,(244,170,146)); s.p('cab','f',5,6,(244,170,146)); s.p('cab','f',5,3,(214,160,130))
    s.lleno('cab',ve,1,'t'); s.p('cab','e',(0,8),(0,8),ve,1); s.p('cab','r',(0,8),(0,6),ve,1); s.p('cab','l',(0,8),(2,8),ve,1); s.p('cab','r',(0,8),(6,8),pe,1); s.p('cab','l',(0,8),(0,2),pe,1); s.p('cab','f',0,(0,8),pe,1); s.p('cab','f',(0,8),0,pe,1); s.p('cab','f',(0,8),7,pe,1); s.p('cab','t',(7,8),(0,8),pe,1)
    s.lleno('tor',ve); s.p('tor','f',(0,12),(3,5),(20,80,78)); s.p('tor','f',(0,12),3,(226,196,90)); s.p('tor','f',(5,8),(0,3),(22,88,86)); s.p('tor','f',(5,8),(5,8),(22,88,86)); s.ani('tor',(11,12),pe); s.p('tor','f',(0,11),1,(70,50,36),1); s.p('tor','f',(0,11),6,(70,50,36),1); s.p('tor','f',4,(1,7),(90,66,46),1); s.p('tor','e',(0,11),(0,8),na,1); s.p('tor','e',(1,3),(0,8),(178,78,22),1); s.p('tor','e',(5,10),(2,6),(250,146,60),1); s.p('tor','e',5,(2,6),(60,46,40),1); s.p('tor','r',(1,10),(0,2),na,1); s.p('tor','l',(1,10),(2,4),na,1); s.lleno('tor',(180,190,120),1,'t'); s.p('tor','t',(0,4),(0,8),(150,160,96),1)
    for b in('bd','bi'): s.lleno(b,ve); s.ani(b,(3,4),na); s.ani(b,(8,9),pe); s.ani(b,(9,12),(60,44,36)); s.lleno(b,(60,44,36),0,'b')
    for b in('pd','pi'): s.lleno(b,(66,58,54)); s.ani(b,(8,12),(112,74,44)); s.ani(b,8,pe); s.p(b,'r',(2,5),(0,4),(86,76,70),1)
    s.mancha(['tor','bd','bi','pd','pi'],(70,58,46),.08); return s.tela().out(),(3,4)
def cocinero():
    s=Sk(8); piel=(206,150,112); bl=(222,218,208); ng=(34,34,40)
    s.lleno('cab',piel); s.ojos((70,46,30),(40,26,20)); s.p('cab','f',(5,6),(1,7),(48,32,26)); s.p('cab','f',6,(3,5),(150,80,70)); s.p('cab','f',6,1,(48,32,26)); s.p('cab','f',6,6,(48,32,26)); s.p('cab','f',5,(3,5),(196,138,102)); s.p('cab','e',(0,5),(0,8),(48,32,26)); s.p('cab','r',(0,6),(2,4),(48,32,26)); s.p('cab','l',(0,6),(4,6),(48,32,26))
    rj=(170,34,38); s.lleno('cab',rj,1,'t'); s.ani('cab',(0,2),rj,1); s.ani('cab',2,(120,22,26),1,'rle'); s.p('cab','e',(2,6),(3,5),rj,1); s.p('cab','f',1,(1,2),bl,1); s.p('cab','f',0,4,bl,1); s.p('cab','f',1,6,bl,1); s.p('cab','r',0,2,bl,1); s.p('cab','l',0,5,bl,1)
    s.lleno('tor',bl); 
    for y in(2,4,6): s.p('tor','f',y,2,ng); s.p('tor','f',y,5,ng)
    s.p('tor','f',0,(3,5),rj); s.p('tor','f',(5,12),(0,8),(196,190,176),1); s.p('tor','f',5,(0,8),(150,144,130),1); s.p('tor','f',(8,10),(2,6),(170,164,150),1); s.p('tor','e',5,(0,8),(150,144,130),1)
    for b in('bd','bi'): s.lleno(b,bl); s.ani(b,(5,12),piel); s.ani(b,5,(190,186,176)); s.lleno(b,piel,0,'b')
    s.p('bd','r',(6,9),(1,3),(40,90,110)); s.p('bi','l',(6,8),(1,3),(40,90,110))
    for b in('pd','pi'): s.lleno(b,(52,54,62)); s.ani(b,(10,12),(26,24,24)); s.p(b,'f',(0,5),(0,4),(196,190,176),1); [s.p(b,l,(0,10),x,(92,94,102)) for l in'rfle' for x in(1,3)]
    s.mancha(['tor','pd','pi'],(124,16,14),.22,'f'); s.mancha(['bd','bi'],(124,16,14),.18); return s.tela().out(),(3,4)
# ---- infectados propios ----
CAR=(128,146,96); HUE=(206,196,166); SAN=(110,12,10)
def cabz(s,pelo=None,q=1):
    s.lleno('cab',CAR); 
    if pelo: s.lleno('cab',pelo,0,'t'); s.p('cab','e',(0,5),(0,8),pelo); s.p('cab','r',(0,3),(0,6),pelo); s.p('cab','l',(0,4),(2,8),pelo); s.p('cab','f',0,(0,8),pelo); s.p('cab','f',1,(0,3),pelo); s.p('cab','f',1,6,pelo)
    for x in(1,2,5,6):
        for y in(3,4): s.p('cab','f',y,x,(34,18,14))
    for x in(2,5): s.p('cab','f',4,x,(255,64,24),0,250)
    s.p('cab','f',(6,8),(2,6),(44,6,6)); s.p('cab','f',6,(2,6),(196,186,150)); s.p('cab','f',6,3,(90,20,16)); s.p('cab','f',7,(1,7),(60,8,8)); s.p('cab','f',7,3,(188,178,140)); s.p('cab','f',7,5,(188,178,140)); s.p('cab','r',(5,8),(5,8),(116,24,20)); s.p('cab','r',6,(5,8),HUE); s.p('cab','f',5,(3,5),(60,40,30))
def costillas(s):
    s.p('tor','f',(3,10),(0,4),(70,10,10)); 
    for y in(3,5,7,9): s.p('tor','f',y,(0,4),HUE)
    s.p('tor','f',(3,10),3,(150,136,110)); s.p('tor','f',(4,5),(1,3),(96,16,14))
def z_obrero():
    s=Sk(11); cabz(s); na=(236,112,24); pl=(214,218,206); am=(240,190,40); s.lleno('cab',am,1,'t'); s.ani('cab',(0,2),am,1); s.ani('cab',2,(190,140,24),1,'f'); s.p('cab','t',(0,8),(3,5),(250,212,90),1); s.p('cab','l',(0,2),(3,6),(80,50,20),1)
    s.lleno('tor',(74,80,92)); costillas(s); s.lleno('tor',na,1,'rle'); s.p('tor','f',(0,12),(5,8),na,1); s.p('tor','f',(0,3),(0,3),na,1); s.p('tor','f',(10,12),(0,3),na,1); s.ani('tor',(7,9),pl,1,'rle'); s.p('tor','f',(7,9),(5,8),pl,1); s.p('tor','f',(0,12),5,pl,1); s.p('tor','e',(0,8),2,pl,1); s.p('tor','e',(0,8),5,pl,1)
    for b in('bd','bi'): s.lleno(b,(74,80,92)); s.ani(b,(6,12),CAR); s.lleno(b,CAR,0,'b')
    s.p('bi','f',(6,10),(0,2),SAN); s.p('bi','f',(7,9),1,HUE)
    for b in('pd','pi'): s.lleno(b,(56,64,86)); s.ani(b,(9,12),(120,88,50)); s.p(b,'f',(4,6),(1,4),CAR)
    s.mancha(PT,SAN,.16); s.mancha(['bd','bi'],SAN,.45,y=(9,12)); return s.tela(9,.22).out()
def z_traje():
    s=Sk(12); am=(206,186,52); s.lleno('cab',am); cabz(s); s.lleno('cab',am,1,'trle'); s.p('cab','f',(0,2),(0,8),am,1); s.p('cab','f',(0,8),0,am,1); s.p('cab','f',(0,8),7,am,1); s.p('cab','f',2,(1,7),(40,42,44),1); s.p('cab','f',(3,5),1,(120,170,180),1); s.p('cab','f',7,(5,7),am,1); s.p('cab','f',3,6,(150,196,204),1)
    s.lleno('tor',am); costillas(s); s.p('tor','f',(0,12),4,(120,106,30)); s.p('tor','f',(3,6),(5,7),(30,28,20)); s.p('tor','f',4,(5,7),(226,96,30)); s.p('tor','e',(1,9),(1,7),(70,74,78),1); s.p('tor','e',(2,8),(2,3),(150,40,34),1); s.p('tor','e',(2,8),(5,6),(150,40,34),1); s.ani('tor',10,(60,60,60),1)
    for b in('bd','bi'): s.lleno(b,am); s.ani(b,(9,12),(40,96,60)); s.lleno(b,(40,96,60),0,'b'); s.ani(b,8,(150,154,158))
    s.ani('bd',(4,8),CAR); s.p('bd','f',(5,7),(1,3),SAN)
    for b in('pd','pi'): s.lleno(b,am); s.ani(b,(8,12),(34,34,36)); s.ani(b,7,(150,154,158))
    s.p('pi','f',(2,6),(0,4),CAR); s.mancha(PT,SAN,.18); s.mancha(PT,(90,80,30),.12); return s.tela(9,.22).out()
def z_policia():
    s=Sk(13); az=(40,50,84); cabz(s,(40,30,26)); s.lleno('cab',(28,34,58),1,'t'); s.ani('cab',0,(28,34,58),1); s.ani('cab',1,(14,14,18),1); s.p('cab','f',0,(3,5),(220,184,70),1)
    s.lleno('tor',az); costillas(s); s.p('tor','f',(0,12),(4,5),(24,30,54)); s.p('tor','f',(2,4),(5,7),(220,184,70)); s.ani('tor',(10,12),(20,18,18)); s.p('tor','f',10,(3,5),(200,176,90)); s.p('tor','e',(2,4),(1,7),(190,194,200))
    for b in('bd','bi'): s.lleno(b,az); s.ani(b,(5,12),CAR); s.lleno(b,CAR,0,'b'); s.ani(b,1,(220,184,70),0,'rl')
    for b in('pd','pi'): s.lleno(b,(26,32,54)); s.ani(b,(10,12),(16,16,18))
    s.p('pd','f',(3,8),(1,4),SAN); s.p('pd','f',(4,7),2,HUE); s.mancha(PT,SAN,.18); s.mancha(['bd','bi'],SAN,.4,y=(8,12)); return s.tela(9,.22).out()
def z_paciente():
    s=Sk(14); ba=(150,184,176); cabz(s,(96,84,70)); s.p('cab','f',(1,3),(4,8),(206,200,186),1); s.ani('cab',2,(206,200,186),1,'l'); s.p('cab','f',2,6,SAN,1)
    s.lleno('tor',ba); s.p('tor','f',(3,9),(2,6),(150,20,18)); s.p('tor','f',(4,8),(3,5),(60,8,8)); s.p('tor','f',5,(3,5),HUE); s.p('tor','e',(0,12),(3,5),CAR)
    for b in('bd','bi'): s.lleno(b,CAR); s.ani(b,(0,4),ba); s.ani(b,(9,12),SAN)
    s.ani('bi',(6,8),(206,200,186)); 
    for b in('pd','pi'): s.lleno(b,CAR); s.ani(b,(0,5),ba); s.p(b,'f',(7,9),(1,3),SAN)
    s.mancha(PT,SAN,.2); return s.tela(9,.22).out()
def z_enfermero():
    s=Sk(15); ve=(60,110,96); cabz(s,(60,46,36)); s.p('cab','f',(5,8),(0,3),(170,196,190),1)
    s.lleno('tor',ve); costillas(s); s.p('tor','f',(0,2),(3,5),CAR); s.p('tor','f',(2,4),(5,7),(220,220,214))
    for b in('bd','bi'): s.lleno(b,CAR); s.ani(b,(0,5),ve); s.ani(b,(10,12),SAN)
    for b in('pd','pi'): s.lleno(b,ve); s.ani(b,(10,12),(200,200,196))
    s.mancha(PT,SAN,.24); return s.tela(9,.22).out()
def z_corredor():
    s=Sk(16); cabz(s); ro=(40,38,44); s.p('cab','f',(0,2),(0,4),SAN); s.p('cab','f',0,(1,3),HUE); s.p('cab','t',(3,8),(1,5),(130,40,34))
    s.lleno('tor',CAR); s.p('tor','f',(2,11),(0,8),(96,14,12)); 
    for y in(2,4,6,8): s.p('tor','f',y,(0,8),HUE)
    s.p('tor','f',(2,10),(3,5),(150,136,110)); s.p('tor','f',(0,2),(5,8),ro); s.p('tor','e',(0,12),(4,8),ro); s.p('tor','e',(1,11),3,HUE)
    for b in('bd','bi'): s.lleno(b,CAR); s.p(b,'f',(5,9),(1,3),SAN); s.p(b,'f',(6,8),1,HUE); s.ani(b,(10,12),(60,50,34))
    for b in('pd','pi'): s.lleno(b,ro); s.ani(b,(7,12),CAR)
    s.mancha(PT,SAN,.22); return s.tela(10,.22).out()
VIVOS=dict(bombera=bombera,medico=medico,soldado=soldado,motera=motera,granjero=granjero,soldadora=soldadora,exploradora=exploradora,cocinero=cocinero)
ZOM=dict(z_obrero=z_obrero,z_traje=z_traje,z_policia=z_policia,z_paciente=z_paciente,z_enfermero=z_enfermero,z_corredor=z_corredor)
if __name__=='__main__':
    from verskin import hoja
    hoja([(n,Image.fromarray(f()[0])) for n,f in VIVOS.items()],'/tmp/w1.png',7); hoja([(n,Image.fromarray(f())) for n,f in ZOM.items()],'/tmp/w2.png',8)
