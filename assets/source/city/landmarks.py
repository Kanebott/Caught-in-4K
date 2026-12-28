"""The buildings you can walk into: facades with real openings round the rooms the game already has. shell(name, W, D, zc, H, holes, style) -> Build.
holes: {side: [(u0, u1, v0, v1)]} in the own space of the old walls (F B L R), v counted from the floor (y = floor)."""
import math
import numpy as np
from arch import Build, Face
from houses import roof, CORNICE, BAND
from blocks import at, loop, lite
SIDE = dict(F='f', B='b', L='r', R='l')                         # old wall letter -> side of the building
STYLE = dict(
    House_Room=dict(wall='Brick', base='Rock', colour='a8553c', trim='d2c4aa', basecol='b7a48a', top=28, cols=4, hood='key', door='bluedoor', balcony=(1,), ivy=(0, 3), ac=(2,)),
    House_Apartment=dict(wall='Stucco', base='Stone', colour='d9b98c', trim='ecdcbc', basecol='c9ab80', top=38, cols=5, hood='pediment', door='greendoor', balcony=(1, 2, 3), ivy=(1, 3), ac=(4,)),
    House_Loft=dict(wall='Brick', base='Rock', colour='7d4435', trim='b5a892', basecol='9c8c78', top=42, cols=6, hood='flat', door='walnut', frame='black', ivy=(0, 5), ac=(1, 4), tank=True),
    House_Mansion=dict(wall='Stone', base='Rock', colour='e0d2b8', trim='f0e6d0', basecol='cdbb9a', top=46, cols=7, hood='pediment', door='walnut', balcony=(3,), ivy=(1, 5), quoin=True),
    House_SkyMansion=dict(wall='Stone', base='Stone', colour='efe7d8', trim='faf4e6', basecol='ddd0b8', top=54, cols=9, hood='pediment', door='bluedoor', balcony=(3, 4, 5), ivy=(1, 7), quoin=True, crown=True),
    Newsroom=dict(wall='Stone', base='Rock', colour='d8c7a6', trim='ece0c6', basecol='bfa988', top=96, cols=8, hood='none', door='walnut'))
def shell(name, W, D, zc, H, y, holes, seed=1):
    q = STYLE[name]; B = Build(name, seed, dict(Wall=q['wall'], Trim='Stone', Base=q['base'])); R = B.R; B.colours = dict(Wall=q['colour'], Trim=q['trim'], Base=q['basecol']); fr = q.get('frame', 'white'); news = name == 'Newsroom'; low = H + 1.4; top = q['top']; e = 1.12
    for old, s in SIDE.items():
        F = Face(B, s, W + e, D + e, 0, zc); hf = F.half; m = -1 if old in 'LR' else 1; g = []
        for a, b, c, d in holes.get(old, ()): a, b = sorted((a * m, b * m)); g.append(dict(u=(a + b) / 2, y=(y if c > .3 else 0) + c, w=b - a, h=d - c + (0 if c > .3 else y), door=c < .3))
        F.holes += g; cols = q['cols'] if s in 'fb' else max(2, round(q['cols'] * hf / (W + e))); cw = 2 * hf / cols; us = [-hf + cw * (i + .5) for i in range(cols)]; ww = min(4.4, cw * .56); fh = 9.6 if not news else 9.; n = max(1, int((top - low - 3.2) / fh)); f = (top - low - 3.2) / n; ups = []
        if news and s == 'f': pass
        for k in range(n):
            for i, u in enumerate(us):
                if s == 'b' and i % 2 or news and s == 'f' and abs(u) < 21.5 and 32.4 < low + 1 + f * (k + 1) and low + 1 + f * k < 61.6: continue      # the front page screen hangs here
                h = dict(u=u, y=low + 1.2 + f * k + f * .14, w=ww, h=f * .64, k=k, i=i, arch=q['hood'] == 'arch'); ups.append(h); F.holes.append(h)
        F.wall('Base', 0, low - .3); F.wall('Wall', low - .3, top)
        for h in g:                                                 # openings of the rooms: moulded frame, thin sash bars, glass stays with the room
            F.surround('Trim', h, .7, .42); F.strip('Trim', F.ring(h), 0, F.ring(h), -.7, face=lambda c, h=h: (h['u'] - c[0], 0, 0) if abs(abs(c[0] - h['u']) - h['w'] / 2) < .02 else (0, -1, 0))
            u0, u1, y0, y1 = h['u'] - h['w'] / 2, h['u'] + h['w'] / 2, h['y'], h['y'] + h['h']
            if h['door']: F.hood(dict(h, h=h['h'] + .7), 'pediment'); [F.lantern(u, y + 7, light=False) for u in (u0 - 1.8, u1 + 1.8)]; continue
            F.sill(h); F.hood(dict(h, h=h['h'] + .7), 'flat'); nx = max(2, round(h['w'] / 3)); [F.box('Bits', u0 + (u1 - u0) * i / nx - .1, u0 + (u1 - u0) * i / nx + .1, y0, y1, -.7, -.45, fr, 'du') for i in range(nx + 1)]; [F.box('Bits', u0, u1, v - .12, v + .12, -.7, -.42, fr, 'lr') for v in (y0 + .12, (y0 + y1) / 2, y1 - .12)]
        for h in ups:
            on = R.random() < .5
            if news or s == 'b': lite(F, h, fr, on, .7)
            else: F.window(h, fr, on, .8, 2 if ww > 3 else 1, .4 if R.random() < .3 else None); F.sill(h); F.hood(h, q['hood'])
            if s == 'f' and not news and h['k'] == 0:
                if h['i'] in q.get('balcony', ()): F.railing(h['u'] - ww / 2 - 1, h['u'] + ww / 2 + 1, h['y'] - .5, .1, 2.6, 2.7)
                if h['i'] in q.get('ivy', ()): F.pot(h['u'] - ww / 2 - .2, h['u'] + ww / 2 + .2, h['y'], 1.3, 'terracotta', .35); F.ivy(h['u'] - ww / 2 - .5, h['u'] + ww / 2 + .5, h['y'] + .9, 5.5, h['i'] % 2, 1.6)
                if h['i'] in q.get('ac', ()): F.ac(h['u'], h['y'] + .1, ww - .7)
        if s == 'f' and news:
            for i in range(cols + 1): u = -hf + cw * i; F.box('Trim', max(-hf, u - .8), min(hf, u + .8), low, 32, 0, .8, None, 'b') if 0 < i < cols else None; F.box('Trim', max(-hf, u - .8), min(hf, u + .8), 62, top + .4, 0, .8, None, 'b') if 0 < i < cols else F.box('Trim', max(-hf, u - .8), min(hf, u + .8), low, top + .4, 0, .8, None, 'b')
            F.box('Trim', -22.6, 22.6, 31.4, 33.2, 0, 1.3, None, 'b'); F.box('Trim', -22.6, 22.6, 60.8, 62.6, 0, 1.3, None, 'b'); [F.box('Trim', *sorted((s_ * 20.6, s_ * 22.2)), 33.2, 60.8, 0, 1.2, None, 'b') for s_ in (1, -1)]; F.box('Bits', -20.6, 20.6, 33.2, 60.8, 0, .5, 'black', 'b'); F.box('Bits', -23, 23, low + 1.5, low + 7, .8, 1.3, 'black', 'b'); F.box('Trim', -23.6, 23.6, low + .9, low + 1.5, 0, 1.6, None, 'b'); F.shelf('Trim', -23.6, 23.6, low + 7.2, 1.7, .5)
            [F.lantern(u, 8.4, light=True) for u in (-7.2, 7.2)]
        if q.get('quoin') and s in 'fb': F.quoins(low + .6, top - .6)
    P = loop(W + e, D + e, zc); B.sweep('Trim', P, at(low - .8, BAND, 1.35), ends=False); B.sweep('Trim', P, [(0, 1.4), (.35, 1.5), (.35, 1.8), (0, 2.05)], ends=False) if 0 else None; B.sweep('Trim', P, at(top - .4, CORNICE, 1.3), ends=False); F = Face(B, 'f', W + e, D + e, 0, zc); n = int(W); [F.box('Trim', -W + 2 * W * i / n - .3, -W + 2 * W * i / n + .3, top - .5, top + 1.5, 0, 1.2, None, 'bu') for i in range(n + 1)]
    [Face(B, s, W + e, D + e, 0, zc).wall('Wall', top, top + 3.4) for s in 'flrb']; roof(B, W + e, D + e, zc, top + 3.4, R, q.get('tank') or news, not news)
    if q.get('crown'): [B.lathe('Trim', [(r, y_), (r, y_ + 3), (r + .6, y_ + 3.1), (r + .6, y_ + 3.6), (r - 1, y_ + 3.7)], (0, top + 1.8, zc), 16, None) for r, y_ in ((8, 0), (6.6, 3.6))]; B.lathe('Bits', [(6.4 * math.cos(a), 7.2 + 6 * math.sin(a)) for a in np.linspace(0, 1.45, 8)] + [(.5, 14.4), (.1, 19)], (0, top + 1.8, zc), 16, 'copper')
    if news:
        for i, r in enumerate((13, 9.5, 6)): B.box('Wall', -r, r, top + 1 + i * 6, top + 7 + i * 6, zc + 4 - r * .8, zc + 4 + r * .8, None, 'd'); B.box('Trim', -r - .5, r + .5, top + 6.6 + i * 6, top + 7.4 + i * 6, zc + 3.5 - r * .8, zc + 4.5 + r * .8, None)
        B.rod('Bits', (0, top + 19, zc + 4), (0, 127, zc + 4), .5, 'zinc', 6, .1); [B.box('Neon', -7, 7, top + y_, top + y_ + .5, zc + 3.6 - 9.5 * .8, zc + 3.7 - 9.5 * .8, 'lamp', 'b') for y_ in (9, 12.4)]
    # iron fence and hedges stay with the garden; a stoop slab in front of the door
    d = next((h for h in Face(B, 'f', W + e, D + e, 0, zc).holes), None); return B
