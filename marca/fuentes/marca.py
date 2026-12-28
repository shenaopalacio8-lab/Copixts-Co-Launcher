import cairocffi as cairo, math
from PIL import Image, ImageFont, ImageDraw, ImageFilter
import os,sys
AQUI=os.path.dirname(os.path.abspath(__file__)); FONT=os.path.join(AQUI,'Montserrat.ttf'); OX8=os.path.join(AQUI,'oxanium-800.ttf'); OX7=os.path.join(AQUI,'oxanium-700.ttf')
def emblem(size, color=(1,1,1), gap_ratio=0.045):
    """Cubo isométrico con un corte que forma una C. Devuelve PIL RGBA."""
    surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,size,size); cr=cairo.Context(surf)
    s=size*0.47; cx=size/2; cy=size/2+size*0.0; c=s*math.cos(math.pi/6)
    g=size*gap_ratio
    def poly(pts):
        cr.move_to(*pts[0]); [cr.line_to(*p) for p in pts[1:]]; cr.close_path()
    top=[(cx,cy-s),(cx+c,cy-s/2),(cx,cy),(cx-c,cy-s/2)]
    left=[(cx-c,cy-s/2),(cx,cy),(cx,cy+s),(cx-c,cy+s/2)]
    right=[(cx,cy),(cx+c,cy-s/2),(cx+c,cy+s/2),(cx,cy+s)]
    cr.set_source_rgb(*color)
    for f in (top,left,right): poly(f); cr.fill()
    # separaciones entre caras
    cr.set_operator(cairo.OPERATOR_CLEAR); cr.set_line_width(g); cr.set_line_join(cairo.LINE_JOIN_MITER)
    cr.move_to(cx-c,cy-s/2); cr.line_to(cx,cy); cr.line_to(cx+c,cy-s/2); cr.stroke()
    cr.move_to(cx,cy); cr.line_to(cx,cy+s); cr.stroke()
    # corte en C en la cara derecha: ranura desde el borde derecho hacia el centro
    t=0.36  # alto de la ranura (fracción de la arista)
    u0=0.42 # profundidad (desde el borde derecho)
    # cara derecha param: P(a,b)= (cx,cy) + a*(c,-s/2) + b*(0,s)
    P=lambda a,b:(cx+a*c, cy-a*s/2+b*s)
    b0=(1-t)/2; b1=b0+t
    poly([P(u0,b0),P(1.02,b0),P(1.02,b1),P(u0,b1)]); cr.fill()
    surf.flush()
    im=Image.frombuffer('RGBA',(size,size),bytes(surf.get_data()),'raw','BGRA',0,1)
    return im.copy()
def text_img(txt, px, wght, color=(255,255,255), track=0):
    f=ImageFont.truetype(FONT,px); f.set_variation_by_axes([wght])
    # tracking manual
    widths=[f.getlength(ch) for ch in txt]
    W=int(sum(widths)+track*(len(txt)-1))+px; H=int(px*1.3)
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); x=0
    for ch,w in zip(txt,widths):
        d.text((x,0),ch,font=f,fill=color+(255,)); x+=w+track
    return im.crop(im.getbbox())
def glow(im, radius, strength=0.55, pad=None):
    pad=pad or radius*3
    W,H=im.width+pad*2, im.height+pad*2
    base=Image.new('RGBA',(W,H),(0,0,0,0)); base.alpha_composite(im,(pad,pad))
    a=base.split()[3].filter(ImageFilter.GaussianBlur(radius))
    a=a.point(lambda v:int(min(255,v*strength*1.6)))
    g=Image.new('RGBA',(W,H),(255,255,255,0)); g.putalpha(a)
    out=Image.new('RGBA',(W,H),(0,0,0,0)); out.alpha_composite(g); out.alpha_composite(base)
    return out
# ---------- MARCA 2 (28/12/2026): el icono es la "C" de COPIXTS ----------
def linea(t,f,e): return sum(f.getlength(c) for c in t)+e*(len(t)-1)
def pinta(d,t,f,x,y,e,al='i'):
    """texto con separación; y = línea base; devuelve (x inicial, x final)"""
    w=linea(t,f,e); x={'i':x,'d':x-w,'c':x-w/2}[al]; x0=x
    for c in t: d.text((x,y),c,font=f,fill=(255,)*4,anchor='ls'); x+=f.getlength(c)+e
    return x0,x0+w
def cubo(h):
    """icono recortado, de alto h"""
    e=emblem(int(h*2.4)); e=e.crop(e.getbbox()); return e.resize((round(e.width*h/e.height),round(h)),Image.LANCZOS)
def horizontal(h=600,sub=True,capas=False):
    """logo principal. h = alto del cubo en píxeles. capas=True devuelve (cubo, letras) con el mismo tamaño, para animar"""
    u=h/196; im=Image.new('RGBA',(int(1100*u),int(420*u)),(0,)*4); d=ImageDraw.Draw(im); y=250*u; q=cubo(h); ic=im.copy(); ic.alpha_composite(q,(int(40*u),int(y-156*u))); x=40*u+q.width+16*u; f=ImageFont.truetype(OX8,int(150*u)); a,b=pinta(d,'OPIXTS',f,x,y,6*u)
    if sub: g=ImageFont.truetype(OX7,int(40*u)); a2,_=pinta(d,'CO.',g,b,y+58*u,10*u,'d'); d.rectangle((40*u+q.width/2+2*u,y+42.5*u,a2-22*u,y+45.5*u),fill=(255,)*4)
    t=im.copy(); t.alpha_composite(ic); c=t.getbbox()
    return (ic.crop(c),im.crop(c)) if capas else t.crop(c)
def vertical(h=600,sub=True):
    """versión para redes y espacios cuadrados: icono arriba, misma letra"""
    u=h/270; im=Image.new('RGBA',(int(900*u),int(620*u)),(0,)*4); d=ImageDraw.Draw(im); q=cubo(h); im.alpha_composite(q,(int(450*u-q.width/2),int(20*u))); f=ImageFont.truetype(OX8,int(122*u)); a,b=pinta(d,'COPIXTS',f,450*u,402*u,13*u,'c')
    if sub: g=ImageFont.truetype(OX7,int(42*u)); a2,b2=pinta(d,'CO.',g,452*u,462*u,14*u,'c'); yy=448*u; d.rectangle((a+3*u,yy-1.7*u,a2-24*u,yy+1.7*u),fill=(255,)*4); d.rectangle((b2+20*u,yy-1.7*u,b-3*u,yy+1.7*u),fill=(255,)*4)
    return im.crop(im.getbbox())
def color(im,c): o=Image.new('RGBA',im.size,c+(255,)); o.putalpha(im.getchannel('A')); return o
def ajusta(im,w=None,h=None): e=min((w or 1e9)/im.width,(h or 1e9)/im.height); return im.resize((round(im.width*e),round(im.height*e)),Image.LANCZOS)
def centra(im,W,H,fondo,ocupa=.7):
    o=Image.new('RGBA',(W,H),fondo); q=ajusta(im,W*ocupa,H*ocupa); o.alpha_composite(q,((W-q.width)//2,(H-q.height)//2)); return o
if __name__=='__main__':
    S=os.path.join(AQUI,'..'); g=lambda im,n: im.save(os.path.join(S,n),optimize=False)
    H=horizontal(900); V=vertical(1100)
    g(ajusta(H,1600),'logo_sin_brillo.png'); g(ajusta(H,2000),'logo_grande_blanco.png'); g(color(ajusta(H,2000),(12,14,20)),'logo_grande_negro.png')
    g(glow(ajusta(H,930),16),'logo_brillo.png'); g(glow(ajusta(H,1860),32),'logo_brillo_grande.png')
    g(ajusta(horizontal(900,False),1600),'logo_mini_blanco.png'); a,b=horizontal(900,capas=True); g(ajusta(a,1600),'capa_cubo.png'); g(ajusta(b,1600),'capa_letras.png')
    g(ajusta(V,1200),'vertical_blanco.png'); g(color(ajusta(V,1200),(12,14,20)),'vertical_negro.png'); g(glow(ajusta(V,900),18),'vertical_brillo.png'); g(ajusta(vertical(900,False),800),'vertical_mini_blanco.png')
    N=(10,11,14,255); g(centra(glow(ajusta(V,900),16),1080,1080,N,.80),'redes_perfil_vertical_1080.png'); e=Image.open(os.path.join(S,'emblema_brillo.png')).convert('RGBA'); g(centra(e,1080,1080,N,.74),'redes_perfil_icono_1080.png'); g(centra(glow(ajusta(H,1500),24),1500,500,N,.62),'redes_portada_1500x500.png')
