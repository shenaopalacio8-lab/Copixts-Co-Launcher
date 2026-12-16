# Skin temporal original (hasta tener la skin real de Copixts)
from PIL import Image
import random
rnd=random.Random(4)
im=Image.new('RGBA',(64,64),(0,0,0,0)); px=im.load()
def noisy(c,a=10):
    d=rnd.randint(-a,a); return tuple(max(0,min(255,v+d)) for v in c)+(255,)
def rect(x,y,w,h,c,a=10):
    for j in range(y,y+h):
        for i in range(x,x+w): px[i,j]=noisy(c,a)
def box(u,v,w,h,d,fn):
    faces={'top':(u+d,v,w,d),'bottom':(u+d+w,v,w,d),'right':(u,v+d,d,h),'front':(u+d,v+d,w,h),'left':(u+d+w,v+d,d,h),'back':(u+2*d+w,v+d,w,h)}
    for name,(x,y,fw,fh) in faces.items():
        for j in range(fh):
            for i in range(fw):
                c=fn(name,i,j,fw,fh)
                if c: px[x+i,y+j]=noisy(c,8)
SKIN=(214,165,128); HAIR=(46,32,26); RED=(196,28,38); RED_D=(140,18,26); WHITE=(235,235,235); PANTS=(34,36,44); SHOE=(20,20,22); BLUE=(47,107,255)
def head(f,i,j,w,h):
    if f=='top': return HAIR
    if f=='bottom': return SKIN
    if f=='back': return HAIR if j<7 else SKIN
    if f in('right','left'): return HAIR if j<3 or (f=='right' and i>5 and j<5) or (f=='left' and i<2 and j<5) else SKIN
    # frente
    if j<2: return HAIR
    if j==2 and i in(0,7): return HAIR
    if j==4 and i in(1,2): return WHITE if i==1 else (40,60,120)
    if j==4 and i in(5,6): return (40,60,120) if i==5 else WHITE
    if j==6 and 2<i<5: return (150,90,70)
    return SKIN
def body(f,i,j,w,h):
    if f=='front':
        if 3<=i<=4 and j<5: return WHITE if j<1 else RED_D  # cordones
        if 2<=j<=4 and i in(3,4): return WHITE
        if j>=11: return RED_D
        if 6<=j<=8 and 2<=i<=5: return RED_D
        return RED
    if f=='back' and 2<=j<=5 and 2<=i<=5: return RED_D
    return RED
def arm(f,i,j,w,h):
    if f=='top': return RED
    if f=='bottom': return SKIN
    if j>=10: return SKIN
    if j==9: return WHITE
    return RED
def leg(f,i,j,w,h):
    if f=='top': return PANTS
    if f=='bottom' or j>=10: return SHOE if j>=11 or f=='bottom' else WHITE
    return PANTS
box(0,0,8,8,8,head); box(16,16,8,12,4,body)
box(40,16,4,12,4,arm); box(32,48,4,12,4,arm)
box(0,16,4,12,4,leg); box(16,48,4,12,4,leg)
# capucha en la capa exterior (sombrero): solo la parte de atrás y lados
def hood(f,i,j,w,h):
    if f=='back': return RED_D
    if f in ('right','left') and j<6: return RED_D
    if f=='top': return RED_D
    return None
box(32,0,8,8,8,hood)
im.save('skin_temporal.png')
im.resize((256,256),Image.NEAREST).save('_skin_grande.png')
