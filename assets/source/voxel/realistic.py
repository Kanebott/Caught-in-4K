"""The realistic city in the game: every building and street prop of assets/source/city as a kit model with the old name, footprint and markers.
One mesh per surface (Wall, Trim, Base, Bits, Glass, Lit, Leaf, Neon) + invisible boxes to bump into. Until the meshes are uploaded kit.py keeps the old model."""
import os, sys
import numpy as np
from kit import Model, I3, rot, IDS, REAL
import estate, homes
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'city'))
import blocks, props, landmarks, squares
YAW = dict(f=0, b=180, l=90, r=-90); TAKEN = {}                  # name -> Build, for export.py and pictures
READY = lambda name: any(k.startswith('Real_%s_' % name) for k in IDS)
def dress(M, B):
    TAKEN[B.name] = B
    for m, r in B.meshes().items():
        near = m == 'Leaf' and 0; M.tag = 'NightLight' if m in ('Neon', 'Red') else m; M._add(r['c'], np.maximum(r['s'], .05), I3, dict(Glass='1c232c', Neon='46d8ff', Red='ff3a24').get(m, 'ffffff'), None, 'N' if m in ('Neon', 'Red') else 'S', 'mesh', 0); M.tag = None
        M.parts[-1].update(mesh='Real_%s_%s' % (B.name, m), s=[max(float(v), .05) for v in r['s']], shine=.32 if m == 'Glass' else 0, pbr=None if m in ('Glass', 'Neon', 'Red') else (dict(Lit='Room', Leaf='Leaf', Needle='Needle', Bits='Pal').get(m) or B.tiles[m], B.colours.get(m, 'ffffff') if m in ('Wall', 'Trim', 'Base') else 'ffffff'))
        REAL['Real_%s_%s' % (B.name, m)] = dict(c=[round(float(v), 4) for v in r['c']], s=[round(float(v), 4) for v in r['s']], tris=len(r['idx']))
    for x, y, z, w, h, words, col, side in B.texts: M._add((x, y, z), (w, h, .05), rot(ry=YAW[side]), col, None, 'S', 'box', 1); M.parts[-1]['text'] = (words, 26)
    with M.fine(): [M.light(x, y, z, reach, 'ffc98a', .8) for x, y, z, reach in B.lights[:2]]
    for c, s, side in B.hull:
        s = np.array(s, float); s = s[[2, 1, 0]] if side in 'lr' else s; M.tag = 'Hull'; M._add(c, s, I3, 'ffffff', None, 'S', 'box', 1); M.tag = None; M.parts[-1].update(hull=1, spot=1)
    return M
def fresh(name, make, solid=()):
    def f():
        B = make(); B.name = name; M = Model(name, solid=True); M.whole = 0; M.real = B.size
        if not B.hull: r = min(B.size[0], B.size[2]) / 2 * (.35 if name.startswith(('Tree', 'Toon', 'Lolly', 'Lamp', 'Street', 'Ghost')) else .9); h = min(B.size[1], 8); B.hull.append(((0, h / 2, 0), (2 * r if r < 2 else B.size[0] * .9, h, 2 * r if r < 2 else B.size[2] * .9), 'f')) if name not in ('Bush',) else None
        return dress(M, B)
    f.__name__ = name; return f


# ---- the buildings people walk into: rooms, desks, screens and markers of the old model, a new face
def walk_in(make, name):
    def f():
        rec = dict(holes={}, bush=[]); keep = []; old = {k: getattr(homes, k) for k in ('wall', 'window', 'doorway', 'inside', 'garden', 'bed', 'bush', 'topiary')}
        def track(fn, want=lambda p: True):
            def g(M, *a, **k): n = len(M.parts); r = fn(M, *a, **k); keep.extend(p for p in M.parts[n:] if want(p)); return r
            return g
        def wall(M, side, col, inner, holes=(), **k): rec['holes'][side] = list(holes); return track(old['wall'], lambda p: p['s'][1] > 2 or p['col'] == inner or p['c'][1] > 1.6)(M, side, col, inner, holes, **k)
        def door(M, *a, **k): return track(old['doorway'], lambda p: p.get('spot') or p['c'][2] > M.zc - M.D - .3 or p['c'][1] < .6)(M, *a, **k)
        def nothing(*a, **k): pass
        def garden(M, *a, **k): k['fence'] = None; k['lawn'] = None; k['hedge'] = None; rec['yard'] = a; return track(old['garden'])(M, *a, **k)
        new = dict(wall=wall, window=track(old['window'], lambda p: p['mat'] == 'G' or p['c'][1] > 0 and p['name' if 0 else 'c'] is None), doorway=door, inside=track(old['inside']), garden=garden, bed=nothing, bush=nothing, topiary=nothing)
        for k, v in new.items(): setattr(homes, k, v)
        try: M = make()
        finally: [setattr(homes, k, v) for k, v in old.items()]
        ids = {id(p) for p in keep}; M.parts = [p for p in M.parts if id(p) in ids]; M.real = (69, landmarks.STYLE[name]['top'], 59); B = landmarks.shell(name, M.W, M.D, M.zc, M.H, M.y, rec['holes']); z = M.zc - M.D; top = M.real[1]; B.hull.append(((0, (M.H + 1 + top) / 2, M.zc), (2 * M.W, top - M.H - 1, 2 * M.D), 'f'))
        for x in (-33, 33): props.tuft(B, (x * .92, 1.4, z + 6), (1.4, 1.1, 5), 26, 2, 2.4)
        front, path, dx, dw, drive, cars = rec['yard'][:6]; gaps = sorted([(dx - dw / 2 - .3, dx + dw / 2 + .3)] + [(c - 4.5, c + 4.5) for c in cars]); x = -34.4; runs = []
        for a, b in gaps: runs.append((x, a)); x = max(x, b)
        F = landmarks.Face(B, 'f', 34.5, 27.6)                         # low stone wall with an iron rail along the street, brick garden walls join the house to its neighbours
        for a, b in runs + [(x, 34.4)]:
            if b - a > 1.6: F.box('Trim', a, b, 0, 1.1, -.35, .35, None, 'd'); F.railing(a + .2, b - .2, 1.1, 0, 0, 2.4, .62, False, False); [F.box('Trim', q - .42, q + .42, 0, 4.0, -.42, .42, None, 'd') or F.box('Trim', q - .55, q + .55, 4.0, 4.3, -.55, .55) for q in (a + .4, b - .4)]
        for s in (1, -1):
            a, b = sorted((s * (M.W + 1.1), s * 34.6))
            if b - a > 1: B.box('Wall', a, b, 0, 7.4, z + 1, z + 2, None, 'd'); B.box('Trim', a, b, 7.4, 7.9, z + .8, z + 2.2, None); B.hull.append((((a + b) / 2, 3.7, z + 1.5), (b - a, 7.4, 1), 'f'))
        return dress(M, B)
    f.__name__ = name; return f
def town_gate(name):
    def f():                                                       # one arch for all towns, stone colour and name differ
        B = squares.gate(); wall, trim, words = squares.GATES[name]; B.colours = dict(Wall=wall, Trim=trim, Base=trim); B.texts = [(0, 30.75, s * 3.3, 31, 4.2, words, 'ffe9b8', 'f' if s < 0 else 'b') for s in (-1, 1)]; M = Model(name, solid=True); M.whole = 0; M.real = B.size; return dress(M, B)
    f.__name__ = name; return f
def studio():
    B = blocks.masonry('Property_Studio', 40.9, 32., 80, 61, 'Brick', 'Rock', '8a4f3c', 'd9c8a8', 'b5a288', cols=5, fh=9.4, gf=15, free=True, arcade=True, hood='flat', step=(.8, 5), tank=True, frame='black', lit=.55, set_=2.); M = Model('Property_Studio', solid=True); M.whole = 0; M.real = (40.9, 80.1, 40.1)

    B.box('Trim', 5, 13, .02, .3, -20, -14, None, 'd'); F = landmarks.Face(B, 'f', 18.4, 14.); F.box('Bits', 5.9, 12.1, .3, 10.4, .9, 1.3, 'walnut'); F.box('Lit', 6.6, 11.4, 4., 9.6, 1.28, 1.34, 'lamp', 'b'); F.box('Bits', 8.9, 9.1, .3, 10.4, 1.3, 1.45, 'iron'); F.awning(4.6, 13.4, 12.8, 3., 1.4, 'bluedoor'); B.texts.append((9, 14., -15.6, 8.5, 1.5, 'STUDIO LOFTS', 'ffffff', 'f')); dress(M, B)
    M.spot('HomeDoor', 9, 5.1, -15.4, 0, (6, 10, 1)); return M
studio.__name__ = 'Property_Studio'
def newsroom():
    M = estate.newsroom(); keep = [p for p in M.parts if p.get('spot') or 'light' in p or (p['c'][1] < 22.2 and abs(p['c'][0]) < 30.2 and p['c'][2] > -20.3 and 'text' not in p) or ('text' in p and p['c'][2] > -5) or p['c'][1] < .7]
    M.parts = [p for p in keep if not (p['c'][2] < -18.5 and p['col'] == 'd3202a')]; B = landmarks.shell('Newsroom', 29, 19, 0, 20, 0, dict(F=[(-26, -8, 1, 16), (-6.4, 6.4, 0, 12), (8, 26, 1, 16)]))
    B.texts.append((0, 25.6, -21.6, 43, 4.6, 'THE 4K NEWSROOM', 'ffe9b8', 'f')); [M.b(-30, 30, y0, y1, z0, z1, 'ffffff', tr=1) or M.parts[-1].update(hull=1, spot=1, name='Hull', d=0) for y0, y1, z0, z1 in ((22, 99, -20, 20),)]; M.real = (66, 128, 58); return dress(M, B)
newsroom.__name__ = 'Newsroom'
ALL = [fresh(n, f) for n, f in {**blocks.BLOCKS, **props.PROPS, **squares.TOWN}.items()] + [walk_in(f, n) for f, n in ((homes.house_room, 'House_Room'), (homes.house_apartment, 'House_Apartment'), (homes.house_loft, 'House_Loft'), (homes.house_mansion, 'House_Mansion'), (homes.house_sky, 'House_SkyMansion'))] + [newsroom, studio] + [town_gate(n) for n in squares.GATES]
