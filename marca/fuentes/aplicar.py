# Pone el logo en todos los sitios del proyecto. Uso: python3 marca.py && python3 aplicar.py
import os,sys,base64,io
from PIL import Image,ImageDraw,ImageFont
import marca as m
R=os.path.join(m.AQUI,'..','..'); P=lambda *a:os.path.join(R,*a)
H=m.horizontal(900); V=m.vertical(1100)
# launcher (inicio y registro)
m.glow(m.ajusta(H,930),16).save(P('src/assets/images/icon/logo.png'))
# pantalla de carga de Minecraft
m.glow(m.ajusta(H,1100),18).save(P('servidor-archivos/extras/biohazard/config/fancymenu/assets/copixtsco_logo.png'))
# logo de Mojang (paquete de recursos): mitad izquierda arriba, mitad derecha abajo, 1024x512 cada una (se ve a 2048x512)
q=Image.new('RGBA',(2048,512),(0,)*4); l=m.glow(m.ajusta(H,1180),20); q.alpha_composite(l,((2048-l.width)//2,(512-l.height)//2))
o=Image.new('RGBA',(1024,1024),(0,)*4); o.paste(q.crop((0,0,1024,512)),(0,0)); o.paste(q.crop((1024,0,2048,512)),(0,512)); o.save(P('marca/paquete-recursos-CopixtsCo/assets/minecraft/textures/gui/title/mojangstudios.png'))
v=Image.new('RGBA',(1280,720),(0,0,0,255)); l=m.glow(m.ajusta(H,560),10); v.alpha_composite(l,((1280-l.width)//2,(660-l.height)//2)); d=ImageDraw.Draw(v); d.rectangle((340,560,940,582),outline=(255,)*4,width=2); d.rectangle((345,565,760,577),fill=(255,)*4); v.save(P('marca/vista_previa_carga_minecraft.png'))
# sala de espera
f=Image.new('RGBA',(1792,768),(12,12,12,255)); l=m.glow(m.ajusta(H,1530),26); f.alpha_composite(l,((1792-l.width)//2,(768-l.height)//2)); f.save(P('marca/lobby_1792x768.png'))
# página web: portada para compartir y logos dentro del HTML
import re
B=lambda im:(lambda b:(im.save(b,'PNG'),base64.b64encode(b.getvalue()).decode())[1])(io.BytesIO())
T=open(P('web/plantilla.html'),encoding='utf-8').read(); I=open(P('web/index.html'),encoding='utf-8').read()
im=re.findall(r'data:image/\w+;base64,([A-Za-z0-9+/=]+)',I); ph=re.findall(r'base64,__(\w+)__',T); viejo=dict(zip(ph,im))
bg=Image.open(io.BytesIO(base64.b64decode(viejo['BG']))).convert('RGB')
grande=B(m.glow(m.ajusta(H,860),14)); mini=B(m.ajusta(m.horizontal(900,False),420))
partes=re.split(r'(data:image/\w+;base64,[A-Za-z0-9+/=]+)',I); n=0
for i,p in enumerate(partes):
    if p.startswith('data:image'):
        k=ph[n]; n+=1
        if k.startswith('LOGO'): partes[i]='data:image/png;base64,'+(mini if k=='LOGO_MINI' else grande)
open(P('web/index.html'),'w',encoding='utf-8',newline='').write(''.join(partes))
from PIL import ImageFilter,ImageEnhance
b=bg.resize((1900,1069),Image.LANCZOS).crop((0,230,1200,860)).filter(ImageFilter.GaussianBlur(2)); b=ImageEnhance.Brightness(b).enhance(.42).convert('RGBA')
l=m.glow(m.ajusta(H,800),14); b.alpha_composite(l,((1200-l.width)//2,250-l.height//2+10)); d=ImageDraw.Draw(b); f=ImageFont.truetype(m.OX7,34); m.pinta(d,'LAUNCHER DE MINECRAFT  ·  EVENTOS DE COPIXTS',f,600,505,3,'c'); b.convert('RGB').save(P('web/portada.jpg'),quality=90)
# iconos de la web (Google, pestaña del navegador, pantalla de inicio del celular): fondo oscuro a sangre,
# porque Google recorta en círculo y en modo claro el cubo blanco sobre transparente no se vería
def icono(n,oc=.66):
    G=m.centra(m.cubo(900),1024,1024,(10,11,14,255),oc); return G.convert('RGB').resize((n,n),Image.LANCZOS)
icono(192).save(P('web/icono-192.png')); icono(512).save(P('web/icono-512.png')); icono(180).save(P('web/apple-touch-icon.png'))
chico=[icono(n,.80 if n<48 else .72) for n in (16,32,48)]; chico[2].save(P('web/favicon.ico'),sizes=[(16,16),(32,32),(48,48)],append_images=chico[:2])
