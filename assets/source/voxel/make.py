"""python make.py : writes every model to assets/models/*.rbxmx and out/models.json (read by render.py in Blender)."""
import json, os, sys
import people, critters, stage1_props, vehicles, town
from kit import HERE, calm
mods = [people, critters, stage1_props, vehicles, town]
for extra in ('lite', 'downtown', 'universe', 'harbor', 'cast', 'actors', 'gear'):
    if os.path.exists(os.path.join(HERE, extra + '.py')): mods.append(__import__(extra))
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
# colour guide (docs/ALIVE_AND_COLOR.md): city models step back, actors, stalls and Wi-Fi spots keep full colour
LOUD = {'WifiSpot', 'CreatorCamera', 'StallLenses', 'StallSkins', 'StallRare'}
def level(mod, name):
    if mod not in ('town', 'downtown', 'universe', 'harbor', 'lite') or name in LOUD or name.startswith('Gate'): return 1
    low = name.lower()
    return .9 if any(w in low for w in ('toon', 'cupcake', 'lolly', 'icecream')) else .72 if any(w in low for w in ('cape', 'mansion', 'crooked', 'clock', 'tomb', 'dead')) else .78
def build(mod, f):
    M = f(); M.calm = level(mod, M.name)
    for p in M.parts:
        if p['mat'] == 'P': p['col'] = calm(p['col'], M.calm)
    return M.write()
out = [build(m.__name__, f) for m in mods for f in m.ALL]
json.dump(out, open(os.path.join(HERE, 'out', 'models.json'), 'w'))
for o in out: print('%-16s %3d parts  %s' % (o['name'], len(o['parts']), ' x '.join('%.1f' % v for v in o['size'])))
