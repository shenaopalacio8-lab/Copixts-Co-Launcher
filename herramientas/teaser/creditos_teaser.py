import json,re,os
u=json.load(open('/home/claude/teaser/usados.json')); L=open('src/ESC-50/LICENSE').read().split('\n'); by={}; cc0={}
for n,f in u.items():
    if n.startswith('e:'):
        m=re.search(r'derived from (.*?)\s*\((http.*?/)\) by (.*?) \[(.*?)\]',[l for l in L if n[2:]+'.' in l][0]); t,url,a,li=m.groups(); li={'CC-BY':'CC BY 3.0','CC0':'CC0'}[li]; url=url.replace('http://www.','https://')
    elif n.startswith('c:'):
        p=os.path.dirname(f); r=[l for l in open(p+'/credits.md') if os.path.basename(f) in l][0].split('|'); a,li,url=r[2].strip(),r[3].strip(' *').replace('CC-BY','CC BY').replace(' 1.0',''),r[4].strip(); t=os.path.basename(f)
    else: continue
    if not url.startswith('http'): url='grabaciones propias, en CDDA-Soundpacks'
    (by if 'BY' in li else cc0).setdefault((a,url),li)
o=['CREDITOS DEL TEASER DEL EVENTO BIOHAZARD','='*66,'','Copia el bloque "PARA LA DESCRIPCION" en la descripcion del video cuando lo','subas a YouTube o TikTok: esas licencias (CC BY) dejan usar y monetizar, pero','piden nombrar al autor.','','---------------- PARA LA DESCRIPCION ----------------','','Skins de la comunidad de Minecraft (skinsdb), con cambios:','- Rin0002 (CC BY 3.0)','- IFRFSX (CC BY 4.0)','- jdcnsi (CC BY 3.0)','- lordphoenixmh (CC BY 4.0)','','Sonidos (freesound.org), con cambios:']
o+=[f'- {a}: {url} ({li})' for (a,url),li in sorted(by.items(),key=lambda x:x[0][0].lower())]
o+=['','Paquete de sonidos: CDDA-Soundpacks CC-Sounds (CC BY-SA 4.0)','Licencias: https://creativecommons.org/licenses/by/3.0/ y https://creativecommons.org/licenses/by/4.0/','Minecraft es de Mojang/Microsoft. Video hecho por fans, no oficial.','','---------------- FIN DE LA DESCRIPCION ----------------','','No piden credito (CC0), solo para tenerlo anotado:','Skins: Glory!, Belen1, Sires, duckduck, Ment97, Gejmrovec, Wedry, Baxtrix,','Gogomantv, Jawocraft, yotuderconnect, nelson, Dacjo.','Sonidos:']+[f'- {a}: {url}' for (a,url) in sorted(cc0,key=lambda x:x[0].lower())]
o+=['','Otros sonidos: los del propio Minecraft (pasos, golpes, zombies, latido).','La musica no es de nadie mas: esta hecha con esas mismas grabaciones (campanas, viento, sirena y truenos).','Tipografia: Montserrat (SIL Open Font License).','Skins tuyas: Copixts (tu skin oficial) y Anne (subida en el launcher).','Personajes originales (bombera, medico, soldado, motera, granjero, soldadora, exploradora, cocinero y los infectados nuevos), armas, todoterreno y animacion: hechos para Copixts Co.','La ciudad es la del mapa del evento (mod The Lost Cities y piezas de los mods del servidor), convertida a 3D con texturas propias.','Hecho con Blender 5.1.']
open('/mnt/user-data/outputs/teaser/CREDITOS DEL TEASER.txt','w',encoding='utf-8-sig',newline='\r\n').write('\n'.join(o)+'\n'); print('\n'.join(o))
