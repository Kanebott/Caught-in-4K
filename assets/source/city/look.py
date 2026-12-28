"""python look.py out.pkl Name [Name ...] | --city x z radius : pictures of kit models (boxes and realistic meshes) for view.py"""
import json, os, pickle, sys, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); real = pickle.load(open(os.path.join(HERE, 'out', 'real.pkl'), 'rb')); REC = {r['name']: r for r in json.load(open(os.path.join(HERE, '..', 'voxel', 'out', 'models.json')))}; pk = {}
for f in ('cars', 'people'):
    q = os.path.join(HERE, '..', 'mesh', 'out', f + '.pkl'); pk.update(pickle.load(open(q, 'rb'))['mesh'] if os.path.exists(q) else {})
C = np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)], 'f4'); FC = [((0, 1, 3, 2), (-1, 0, 0)), ((4, 6, 7, 5), (1, 0, 0)), ((0, 4, 5, 1), (0, -1, 0)), ((2, 3, 7, 6), (0, 1, 0)), ((0, 2, 6, 4), (0, 0, -1)), ((1, 5, 7, 3), (0, 0, 1))]
BOX = dict(name='box', pos=np.concatenate([C[list(f)] for f, n in FC]), nrm=np.repeat(np.array([n for f, n in FC], 'f4'), 4, 0), uv=np.zeros((24, 2), 'f4'), idx=np.array([(i * 4 + a, i * 4 + b, i * 4 + c) for i in range(6) for a, b, c in ((0, 1, 2), (0, 2, 3))], 'u4'), c=[0, 0, 0])
def unit(m): return dict(m, c=[0, 0, 0])
def add(I, L, name, x, y, z, yaw=0, s=1, tint=None):
    a = math.radians(yaw); Y = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); at = np.array((x, y, z), float); rec = REC[name]; far = tint == 'far'
    for p in rec['parts']:
        R = Y @ np.array(p['R']); c = Y @ (np.array(p['c']) * s) + at; col = (tint or {}).get(p['col'], p['col']) if not far else p['col']
        if p.get('light'): L.append((*c, 20)); continue
        if p.get('spot') or p.get('hull') or p.get('text') or p['tr'] > .8 or far and p.get('d'): continue
        if 'mesh' in p:
            m = real.get(p['mesh']) or pk.get(p['mesh'])
            if m is None: continue
            t = p.get('pbr'); tile, col = (t[0] if t else 'Neon' if p['mat'] == 'N' else 'Glass' if p.get('name') == 'Glass' else 'Flat'), ((tint or {}).get(t[1], t[1]) if t and not far else t[1] if t else col); k = np.array(p['s']) * s / np.maximum(np.array(m['s']), 1e-4); I.append((unit(m), 'Lit' if tile == 'Room' else tile, col if not (t and t[0] in ('Room',)) else 'ffc779', (R @ np.diag(k)).tolist(), c.tolist())); continue
        I.append((BOX, 'Neon' if p['mat'] == 'N' else 'Glass' if p['mat'] == 'G' else 'Flat', col, (R @ np.diag(np.array(p['s']) * s)).tolist(), c.tolist()))
if __name__ == '__main__':
    from street import palette; palette(); I, L = [], []; A = sys.argv[2:]
    if A[0] == '--city':
        x0, z0, r = map(float, A[1:4]); D = json.load(open(os.path.join(HERE, '..', 'voxel', 'out', 'city.json')))
        for n, x, y, z, yaw, s, t in D['put']:
            d = math.hypot(x - x0, z - z0); big = max(REC[n]['size']) > 30
            if d < r or big and d < r * 2.4: add(I, L, n, x, y, z, yaw, s, (t or {}) if d < r else 'far')
        for i, (a, b, c, d, e, f, col, m, so, tr) in enumerate(D['raw']):
            if tr or a > x0 + 3 * r or b < x0 - 3 * r or e > z0 + 3 * r or f < z0 - 3 * r: continue
            t = dict(Asphalt=('Asphalt', 40), Pavement=('Walk', 16), Cobblestone=('Walk', 16), Concrete=('Stucco', 16)).get(m); k = t[1] if t else 1; q = dict(name='g%d' % i, pos=np.array([(a, 0, e), (b, 0, e), (b, 0, f), (a, 0, f)], 'f4'), nrm=np.array([(0, 1, 0)] * 4, 'f4'), uv=np.array([(a, e), (b, e), (b, f), (a, f)], 'f4') / k, idx=np.array([(0, 2, 1), (0, 3, 2)], 'u4'), c=[0, 0, 0]); I.append((q, t[0] if t else 'Flat', 'b9b6b8' if m == 'Asphalt' else col, np.eye(3).tolist(), [0, d, 0]))
        L = sorted(L, key=lambda l: math.hypot(l[0] - x0, l[2] - z0))[:60]
    else:
        x = 0.
        for n in A: w = REC[n]['size'][0]; add(I, L, n, x + w / 2, 0, 0); x += w + 4
        I.append((dict(BOX), 'Flat', '5a5c60', np.diag((x + 200., .2, 260.)).tolist(), [x / 2, -.11, 0]))
    pickle.dump(dict(items=I, lights=L), open(sys.argv[1], 'wb')); print(len(I), 'pieces', len(L), 'lights')
