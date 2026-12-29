# Imágenes listas para celular y redes: SIEMPRE con fondo (nada transparente), más una versión con contorno que se ve en cualquier fondo
from marca import *
import numpy as np
NEG=(12,13,17); BLA=(255,255,255); S=os.path.join(AQUI,'..','listos'); os.makedirs(S,exist_ok=True)
def fondo(W,H,osc=True):
    """negro con una luz muy suave detrás, o blanco limpio"""
    if not osc: return Image.new('RGB',(W,H),(255,255,255))
    y,x=np.mgrid[0:H,0:W]; d=np.hypot((x-W/2)/(W*.62),(y-H/2)/(H*.80)); k=np.clip(1-d,0,1)[...,None]**1.6; a=np.array(NEG)*(1-k*.0)+k*np.array((22,24,31)); a+=np.random.default_rng(1).uniform(-.8,.8,(H,W,1)); return Image.fromarray(a.clip(0,255).astype('uint8'))
def pon(im,W,H,w,h,osc=True):
    """logo centrado; w,h = parte del ancho y del alto que puede ocupar"""
    f=fondo(W,H,osc).convert('RGBA'); q=color(ajusta(im,W*w,H*h),BLA if osc else NEG); f.alpha_composite(q,((W-q.width)//2,(H-q.height)//2)); return f.convert('RGB')
def contorno(im,g):
    """logo blanco con borde oscuro (como una calcomanía): se ve igual sobre blanco, negro o una foto"""
    p=int(g*2.2); o=Image.new('RGBA',(im.width+2*p,im.height+2*p),(0,)*4); o.alpha_composite(im,(p,p)); a=o.getchannel('A')
    from scipy.ndimage import distance_transform_edt as D
    d=D(np.asarray(a)<128); m=Image.fromarray((np.clip(g-d+.5,0,1)*255).astype('uint8')); b=Image.new('RGBA',a.size,NEG+(0,)); b.putalpha(m); b.alpha_composite(o); return b.crop(b.getbbox())
if __name__=='__main__':
    H=horizontal(1100); V=vertical(1400); HM=horizontal(1100,False); VM=vertical(1400,False); C=cubo(1400); g=lambda i,n:i.save(os.path.join(S,n+'.png'),optimize=True)
    g(pon(H,2400,1000,.80,.62),'Logo - fondo oscuro'); g(pon(H,2400,1000,.80,.62,False),'Logo - fondo claro')
    g(pon(V,1600,1600,.72,.72),'Cuadrado - fondo oscuro'); g(pon(V,1600,1600,.72,.72,False),'Cuadrado - fondo claro')
    g(pon(C,1080,1080,.60,.56),'Foto de perfil - icono'); g(pon(VM,1080,1080,.66,.60),'Foto de perfil - con nombre')
    g(pon(H,2560,1440,.50,.24),'Portada YouTube 2560x1440'); g(pon(H,1500,500,.60,.58),'Portada X y Twitch 1500x500'); g(pon(V,1080,1920,.74,.5),'Historia y estado 1080x1920'); g(pon(H,1920,1080,.66,.5),'Pantalla 1920x1080')
    g(ajusta(contorno(ajusta(H,2400),30),2400),'Logo con contorno - cualquier fondo'); g(ajusta(contorno(ajusta(V,1500),30),1500),'Vertical con contorno - cualquier fondo'); g(ajusta(contorno(ajusta(C,None,1000),30),1000),'Icono con contorno - cualquier fondo')

    # los blancos transparentes de siempre, ahora con contorno (los originales quedan para editar)
    P=os.path.join(AQUI,'..','con-contorno'); os.makedirs(P,exist_ok=True); k=lambda i,n,w:ajusta(contorno(ajusta(i,w*1.0),max(5,int(w*(.028 if i is C else .0125)))),w).save(os.path.join(P,n+'.png'),optimize=True)
    for n,i,w in(('logo_brillo',H,1026),('logo_brillo_grande',H,2052),('logo_sin_brillo',H,1600),('logo_grande_blanco',H,2000),('logo_mini_blanco',HM,1600),('vertical_blanco',V,1200),('vertical_brillo',V,1008),('vertical_mini_blanco',VM,800),('emblema_blanco',C,512),('emblema_brillo',C,620)): k(i,n,w)
