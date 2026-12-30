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
# página web: logo de la barra (la portada para compartir, web/portada.jpg, sale del teaser y no se toca)
m.ajusta(m.horizontal(900,False),420).save(P('web/img/logo.webp'),quality=92)
# iconos de la web (Google, pestaña del navegador, pantalla de inicio del celular): fondo oscuro a sangre,
# porque Google recorta en círculo y en modo claro el cubo blanco sobre transparente no se vería
def icono(n,oc=.66):
    G=m.centra(m.cubo(900),1024,1024,(10,11,14,255),oc); return G.convert('RGB').resize((n,n),Image.LANCZOS)
icono(192).save(P('web/icono-192.png')); icono(512).save(P('web/icono-512.png')); icono(180).save(P('web/apple-touch-icon.png'))
chico=[icono(n,.80 if n<48 else .72) for n in (16,32,48)]; chico[2].save(P('web/favicon.ico'),sizes=[(16,16),(32,32),(48,48)],append_images=chico[:2])
