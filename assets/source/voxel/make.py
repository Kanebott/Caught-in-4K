"""python make.py : writes every model to assets/models/*.rbxmx and out/models.json (read by render.py in Blender)."""
import json, os, sys
import people, critters, stage1_props, vehicles, town
from kit import HERE
mods = [people, critters, stage1_props, vehicles, town]
for extra in ('lite', 'downtown', 'universe', 'harbor', 'cast', 'actors', 'gear'):
    if os.path.exists(os.path.join(HERE, extra + '.py')): mods.append(__import__(extra))
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
out = [f().write() for m in mods for f in m.ALL]
json.dump(out, open(os.path.join(HERE, 'out', 'models.json'), 'w'))
for o in out: print('%-16s %3d parts  %s' % (o['name'], len(o['parts']), ' x '.join('%.1f' % v for v in o['size'])))
