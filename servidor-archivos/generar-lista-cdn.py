"""Genera lista-cdn-<evento>.json desde el minecraftinstance.json de una instancia de CurseForge.
Uso:  python generar-lista-cdn.py "ruta\\minecraftinstance.json" biohazard
Los mods/resource packs listados aquí los baja el launcher directo de CurseForge."""
import json, sys, urllib.parse
QUITAR = ('BHMenu', 'e4mc')  # además: lista 'quitados' del json
# OJO: watermedia solo se puede quitar junto con watervision (en el modo ligero se quitan los dos).
# Nota: CustomSkinLoader debe ser la versión ForgeV2 (la Universal crashea con este modpack)  # mods que no queremos para los jugadores
# Mods añadidos por Copixts Co. que no vienen en el modpack (los baja el launcher de Modrinth):
#  CustomSkinLoader ForgeV2 (skins no premium), TrueUUID (premium verificado), dReconnect (reconectar solo; el 'Reconnect' 3.0 pide Forge 47.4.28 y no sirve),
#  ezac / Trusted Clients (anti-trampas: el servidor revisa los mods y texturas del jugador)
EXTRA = [
 {
  "path": "mods/trueuuid-1.3.0-forge-1.20.1.jar",
  "size": 296603,
  "hash": "2afe019a3b772da9c613f6145a4b7321b3daac50",
  "url": "https://cdn.modrinth.com/data/fMgRLYNA/versions/DBcYjyan/trueuuid-1.3.0-forge-1.20.1.jar"
 },
 {
  "path": "mods/dreconnect-forge-1.0-ALPHA.jar",
  "size": 14375,
  "hash": "9db886afbdfb41eeb99a80cc7578032f180f99cc",
  "url": "https://cdn.modrinth.com/data/m4rRg6tN/versions/bvhmSOr4/dreconnect-forge-1.0-ALPHA.jar"
 },
 {
  "path": "mods/CustomSkinLoader_ForgeV2-14.28.jar",
  "size": 153877,
  "hash": "c7e87169bd8b59a9414620dd0fd63ca5a17c235d",
  "url": "https://cdn.modrinth.com/data/idMHQ4n2/versions/Rcbx2QhV/CustomSkinLoader_ForgeV2-14.28.jar"
 },
 {
  "path": "mods/ezac-0.3.2.jar",
  "size": 18851,
  "hash": "e3b44efcba514823fd685024e99aaa15758b6fea",
  "url": "https://cdn.modrinth.com/data/G2Z02IvF/versions/dYyKLvaf/ezac-0.3.2.jar"
 }
]
import os
src, evento = sys.argv[1], sys.argv[2]
d = json.load(open(src, encoding='utf-8'))
mc = str(d.get('gameVersion') or '1.20.1')
out, quitados = [], []
for x in d['installedAddons']:
    f = x['installedFile']; sec = x['categorySection']['path']; n = f['fileNameOnDisk']
    if sec == 'mods' and n.startswith(QUITAR): quitados.append(n); continue
    base, name = f['downloadUrl'].rsplit('/', 1)
    sha = [h['value'] for h in f['hashes'] if h['type'] == 1][0]
    out.append({'path': f'{sec}/{n}', 'size': f['fileLength'], 'hash': sha,
                'url': base + '/' + urllib.parse.quote(urllib.parse.unquote(name), safe='')})
if mc == '1.20.1':
    out += EXTRA
else:
    print(f'OJO: el modpack es de Minecraft {mc}. Los mods propios (TrueUUID, CustomSkinLoader, anti-trampas, '
          'dReconnect) son de 1.20.1 y NO se añadieron: búscalos para esa versión y agrégalos a la lista.')
# Conserva los quitados/motivos que ya tuviera la lista anterior
dest = f'lista-cdn-{evento}.json'
completa = f'lista-cdn-{evento}.completa.json'
doc = {'quitados': quitados, 'archivos': out}
viejo = completa if os.path.exists(completa) else dest
if os.path.exists(viejo):
    v = json.load(open(viejo, encoding='utf-8'))
    for q in v.get('quitados', []):
        if q not in doc['quitados']: doc['quitados'].append(q)
    if v.get('motivos'): doc['motivos'] = v['motivos']
if os.path.exists(completa):
    # El MODO LIGERO está aplicado: se guarda la lista completa y se vuelve a filtrar con ligero-<evento>.json
    json.dump(doc, open(completa, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    lig = json.load(open(f'ligero-{evento}.json', encoding='utf-8'))
    fuera = {m for g in lig['grupos'] if g['activo'] for m in g['mods']}
    nec = lig.get('necesitan', {})
    cambio = True
    while cambio:
        cambio = False
        for m in list(fuera):
            if any(x not in fuera for x in nec.get(m, [])): fuera.discard(m); cambio = True
    doc = dict(doc)
    doc['archivos'] = [a for a in out if a['path'].split('/', 1)[1] not in fuera]
    doc['quitados'] = doc['quitados'] + sorted(m for m in fuera if m not in doc['quitados'])
    print(f'Modo ligero aplicado: {len(out) - len(doc["archivos"])} mods fuera de la lista.')
json.dump(doc, open(dest, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(doc['archivos']), 'archivos en', dest)
