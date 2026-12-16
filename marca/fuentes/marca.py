import cairocffi as cairo, math
from PIL import Image, ImageFont, ImageDraw, ImageFilter
FONT='Montserrat.ttf'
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
def logo(height=600, with_glow=True, sub='CO.'):
    big=text_img('COPIXTS', int(height*0.46), 800, track=height*0.01)
    small=text_img(sub, int(height*0.46), 300, track=height*0.01)
    em=emblem(int(height*1.0))
    em=em.crop(em.getbbox())
    em=em.resize((int(em.width*height*0.92/em.height), int(height*0.92)), Image.LANCZOS)
    gap=int(height*0.14); lg=int(height*0.10)
    th=big.height+lg+small.height
    W=em.width+int(height*0.16)+max(big.width,small.width); H=max(em.height,th)
    im=Image.new('RGBA',(W,H),(0,0,0,0))
    im.alpha_composite(em,(0,(H-em.height)//2))
    x=em.width+int(height*0.16); y=(H-th)//2
    im.alpha_composite(big,(x,y)); im.alpha_composite(small,(x,y+big.height+lg))
    return glow(im, int(height*0.05)) if with_glow else im
if __name__=='__main__':
    e=emblem(1024); e.save('out/emblema.png')
    L=logo(600); L.save('out/logo.png')
    bg=Image.new('RGBA',L.size,(0,0,0,255)); bg.alpha_composite(L); bg.convert('RGB').save('out/_prev_logo.png')
