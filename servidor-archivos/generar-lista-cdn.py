"""Genera lista-cdn-<evento>.json desde el minecraftinstance.json de una instancia de CurseForge.
Uso:  python generar-lista-cdn.py "ruta\\minecraftinstance.json" biohazard
Los mods/resource packs listados aquí los baja el launcher directo de CurseForge."""
import json, sys, urllib.parse
QUITAR = ('BHMenu', 'e4mc')  # mods que no queremos para los jugadores
EXTRA = [{'path': 'mods/CustomSkinLoader_Universal-15.1.jar', 'size': 222917,
          'hash': '324e6921ecd576e44875981466e7f22170b6541a',
          'url': 'https://cdn.modrinth.com/data/idMHQ4n2/versions/yyYvYfZI/CustomSkinLoader_Universal-15.1.jar'}]
src, evento = sys.argv[1], sys.argv[2]
d = json.load(open(src, encoding='utf-8'))
out, quitados = [], []
for x in d['installedAddons']:
    f = x['installedFile']; sec = x['categorySection']['path']; n = f['fileNameOnDisk']
    if sec == 'mods' and n.startswith(QUITAR): quitados.append(n); continue
    base, name = f['downloadUrl'].rsplit('/', 1)
    sha = [h['value'] for h in f['hashes'] if h['type'] == 1][0]
    out.append({'path': f'{sec}/{n}', 'size': f['fileLength'], 'hash': sha,
                'url': base + '/' + urllib.parse.quote(urllib.parse.unquote(name), safe='')})
json.dump({'quitados': quitados, 'archivos': out + EXTRA}, open(f'lista-cdn-{evento}.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print(len(out) + len(EXTRA), 'archivos; quitados:', quitados)
