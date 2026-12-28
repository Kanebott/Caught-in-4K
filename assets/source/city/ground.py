"""python ground.py : asphalt and pavement as materials of the whole game and the sunset sky, from the asset numbers in ../mesh/ids.json. Without numbers the built-in materials and sky stay."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); IDS = json.load(open(os.path.join(HERE, '..', 'mesh', 'ids.json'))); A = os.environ.get('C4K_ASSETS') or os.path.join(HERE, '..', '..')
if os.environ.get('C4K_FAKE'): IDS = {'City_' + n: 1234567 for n in json.load(open(os.path.join(HERE, 'pictures.json')))}
url = lambda n: 'rbxassetid://%s' % IDS['City_' + n]; M = os.path.join(A, 'materials'); os.makedirs(M, exist_ok=True); names = {}
for real, pic, token, studs, organic in (('Asphalt', 'Asphalt', 1376, 40, 1), ('Pavement', 'Walk', 836, 16, 0)):
    if not all('City_%s_%s' % (pic, k) in IDS for k in 'CNR'): continue
    names[real + 'Name'] = 'City' + real; maps = ''.join('<Content name="%s"><url>%s</url></Content>' % (n, url('%s_%s' % (pic, k))) for n, k in (('ColorMap', 'C'), ('NormalMap', 'N'), ('RoughnessMap', 'R')))
    open(os.path.join(M, 'City%s.rbxmx' % real), 'w', newline='\n').write('<roblox version="4"><Item class="MaterialVariant" referent="A"><Properties><string name="Name">City%s</string><token name="BaseMaterial">%d</token><token name="MaterialPattern">%d</token><float name="StudsPerTile">%d</float>%s</Properties></Item></roblox>\n' % (real, token, organic, studs, maps))
json.dump(dict(className='MaterialService', properties=names), open(os.path.join(M, 'init.meta.json'), 'w', newline='\n'), indent=1)
S = ['Bk', 'Dn', 'Ft', 'Lf', 'Rt', 'Up']; ok = all('City_Sky' + s in IDS for s in S)
open(os.path.join(A, 'Sky.luau'), 'w', newline='\n').write('-- the sunset sky, written by assets/source/city/ground.py (empty until the pictures are uploaded: the normal sky stays)\nreturn {\n%s}\n' % ''.join('\tSkybox%s = "%s",\n' % (s, url('Sky' + s)) for s in S if ok)); print('materials', names, 'sky', ok)
