"""python ids.py saved.rbxmx [more.rbxmx ...] [--csv pictures.csv] : reads the asset numbers of the imported meshes and pictures into ids.json.
Meshes: the imported models, saved from Studio and turned into .rbxmx with rojo. Pictures: any table with a name and a number per line (C4K_Tex_<name>)."""
import csv, json, os, re, sys, xml.etree.ElementTree as ET
import numpy as np
from glb import place, HERE
F = os.path.join(HERE, 'ids.json'); IDS = json.load(open(F)) if os.path.exists(F) else {}; SIZE = IDS.setdefault('_size', {}); args = sys.argv[1:]; pics = args[args.index('--csv') + 1:] if '--csv' in args else []; files = args[:args.index('--csv')] if '--csv' in args else args
MESH = json.load(open(os.path.join(HERE, 'meshes.json'))); CITY = json.load(open(os.path.join(HERE, '..', 'city', 'meshes.json'))); MESH.update(CITY)      # city and pet meshes know their file
PETS = os.path.join(HERE, '..', 'pets'); MESH.update(json.load(open(os.path.join(PETS, 'meshes.json')))); PIC = json.load(open(os.path.join(PETS, 'pictures.json')))
vec = lambda e, k: np.array([float(e.find(t).text) for t in k])
for f in files:
    found = {}
    for it in ET.parse(f).iter('Item'):
        if it.get('class') != 'MeshPart': continue
        pr = {e.get('name'): e for e in it.find('Properties')}; name = re.sub(r'\.\d+$', '', pr['Name'].text)
        link = next((pr[k] for k in ('MeshId', 'MeshContent') if k in pr), None); num = re.search(r'\d{6,}', ''.join(link.itertext()) if link is not None else '')
        if name not in MESH or not num: print('skipped', pr['Name'].text, 'no id' if name in MESH else 'unknown'); continue
        cf = pr['CFrame']; ini = pr.get('InitialSize', pr.get('size', pr.get('Size'))); found[name] = (int(num.group()), vec(cf, 'XYZ'), vec(cf, ['R%d%d' % (a, b) for a in range(3) for b in range(3)]).reshape(3, 3), vec(ini, 'XYZ'))
    assert found, f; one = next(iter(found)); kind = [n for n in sorted(MESH) if (MESH[n].get('file'), n.startswith('Av_')) == (MESH[one].get('file'), one.startswith('Av_'))]; miss = [n for n in kind if n not in found]
    A = np.array([place(kind.index(n)) for n in found]); B = np.array([found[n][1] for n in found]); A = A - A.mean(0); B = B - B.mean(0); k = np.linalg.norm(B) / np.linalg.norm(A); best = {}
    for d in ((1, 1, 1), (-1, 1, -1)): best[d] = np.abs(A * d * k - B).max()      # did the importer turn everything half round?
    W = min(best, key=best.get); P = next(iter(found.values()))[2]; turn = (np.diag(W) @ P); assert best[W] < .5 * k and np.allclose(turn, np.diag(np.diag(turn)), atol=.01), (best, P)
    turn = [int(round(v)) for v in np.diag(turn)]; assert IDS.get('_turn', turn) == turn; IDS['_turn'] = turn
    for n, q in found.items():
        r = q[3] / np.maximum(MESH[n]['s'], 1e-3); big = np.array(MESH[n]['s']) > .05
        if np.ptp(r[big]) > .03 * r[big].mean(): print('odd size', n, q[3], MESH[n]['s'])
        IDS[n] = q[0]; SIZE[n] = [round(float(v), 5) for v in q[3]]
    print(os.path.basename(f), len(found), 'meshes, scale', round(float(k), 4), 'turn', turn, 'missing', miss)
want = {t[:-4] for t in os.listdir(os.path.join(HERE, 'out', 'tex'))} | {'City_' + n for n in json.load(open(os.path.join(HERE, '..', 'city', 'pictures.json')))} | {'%s_%s' % (k, n) for k in PIC for n in PIC[k]}
for f in pics:
    for row in csv.reader(open(f, encoding='utf-8-sig')):
        t = ' '.join(row); n = re.search(r'C4K_(?:Tex_)?(\w+?)(?:\.png)?(?=\W|$)', t); i = re.search(r'(?<!\d)\d{9,}(?!\d)', t)
        if n and i and n.group(1) in want: IDS[n.group(1)] = int(i.group())
print('pictures', len(want & set(IDS)), 'of', len(want), 'missing', sorted(want - set(IDS)))
T = os.path.join(HERE, '..', 'textures', 'ids.json'); tex = json.load(open(T)); tex.update({n: IDS['Fx_' + n] for n in PIC['Fx'] if 'Fx_' + n in IDS}); json.dump(tex, open(T, 'w'), indent=0, sort_keys=True)      # effect pictures: vfx.py reads them there
json.dump(IDS, open(F, 'w'), indent=0, sort_keys=True)
