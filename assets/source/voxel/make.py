"""python make.py : writes every model to assets/models/*.rbxmx and out/models.json (read by render.py in Blender)."""
import json, os, sys
import dress
import extras, close, land
import people, critters, stage1_props, vehicles, town
from kit import HERE, IDS, calm
mods = [people, critters, stage1_props, vehicles, town]
for extra in ('lite', 'cars', 'homes', 'downtown', 'universe', 'harbor', 'cast', 'walkers', 'actors', 'gear', 'ride', 'smoothcars', 'estate', 'wild', 'furniture', 'kitbag', 'garagecars', 'insane', 'roles', 'realistic'):
    if os.path.exists(os.path.join(HERE, extra + '.py')): mods.append(__import__(extra))
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
# colour guide (docs/ALIVE_AND_COLOR.md): city models step back, actors, stalls and Wi-Fi spots keep full colour
LOUD = {'WifiSpot', 'CreatorCamera', 'StallLenses', 'StallSkins', 'StallRare'}
def level(mod, name):
    if mod not in ('town', 'downtown', 'universe', 'harbor', 'lite', 'cars') or name in LOUD or name.startswith('Gate'): return 1
    low = name.lower()
    return .9 if any(w in low for w in ('toon', 'cupcake', 'lolly', 'icecream')) else .72 if any(w in low for w in ('cape', 'mansion', 'crooked', 'clock', 'tomb', 'dead')) else .78
OLD = {a + b for a in ('Parked', 'Drive') for b in ('Sedan', 'Van', 'Pickup', 'Hatch')} if '_turn' in IDS else set()      # the smooth cars took over
from moments import load
ROLES = {a for k, m in load().items() for a in m['actors'] if not (k == 'MammothIce' and a == 'Mammoth') and not a.startswith('Skeleton')}
def build(mod, f):
    if mod == 'insane' and f.__name__ not in ROLES: return None              # only a pattern for roles.py
    M = f()
    if M.name in OLD: return None
    extras.apply(M) if mod not in ('smoothcars', 'realistic') else None; M.calm = level(mod, M.name)
    for p in M.parts:
        if p['mat'] == 'P': p['col'] = calm(p['col'], M.calm)
    if mod in ('town', 'downtown', 'universe', 'harbor', 'lite', 'cars') and not M.whole and not M.bones and not any(k in M.name for k in ('Sails', 'Rotor', 'Cabin')):      # what nobody can see from across the street moves to the detail layer
        big = max(max(abs(p['c'][i]) + p['s'][i] / 2 for i in range(3)) for p in M.parts); limit = 7 if big > 14 else 1.5 if M.name.startswith('Parked') else 0
        for p in M.parts:
            a, b = sorted(p['s'])[1:]
            if limit and a * b < limit and 'text' not in p and p['mat'] != 'N': p['d'] = 1
    dress.dress(M, 'homes' if mod == 'realistic' and M.name.startswith(('House_', 'News')) else mod); return M.write()
out = [o for m in mods for f in m.ALL if (o := build(m.__name__, f))]
json.dump(out, open(os.path.join(HERE, 'out', 'models.json'), 'w'), default=lambda v: v.tolist())
import kit
if kit.WAIT: print(len(kit.WAIT), 'models wait for uploads, pictures only:', *kit.WAIT)
for o in out: print('%-16s %3d parts  %s' % (o['name'], len(o['parts']), ' x '.join('%.1f' % v for v in o['size'])))
