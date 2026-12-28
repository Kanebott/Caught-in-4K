"""Townhouses, all from one recipe: townhouse(name, w, d, floors, style...). w, d = full width and depth in studs."""
import math
import numpy as np
from arch import Build, Face, PAL
CORNICE = [(0, 0), (.25, .1), (.25, .7), (.55, .9), (.55, 1.3), (1.5, 1.75), (1.7, 1.9), (1.7, 2.35), (1.95, 2.6), (1.95, 2.8), (0, 3.0)]
BAND = [(0, 0), (.3, .12), (.3, .55), (.5, .7), (.5, .9), (0, 1.0)]
def lite(F, h, frame, lit, deep=.6, sill=True, bar=True):
    """window for upper floors far away from the eye: reveal, pane, cross bar, sill"""
    u, y, w, H = h['u'], h['y'], h['w'], h['h']; A = [(u - w / 2, y), (u - w / 2, y + H), (u + w / 2, y + H), (u + w / 2, y)]; F.strip('Wall', A, 0, A, -deep, face=lambda c: (u - c[0], 0, 0) if abs(abs(c[0] - u) - w / 2) < .02 else (0, -1, 0)); F.B.cell = int(F.B.R.integers(7)) if lit else 7
    F.quad('Lit' if lit else 'Glass', [(p, q, -deep) for p, q in A], (0, 0, 1), 'lamp'); F.B.cell = 7
    if bar: F.box('Bits', u - w / 2, u + w / 2, y + H * .5 - .13, y + H * .5 + .13, -deep, -deep + .2, frame, 'blr'); [F.box('Bits', u + s * w / 2 - .11 - .11 * s, u + s * w / 2 + .11 - .11 * s, y, y + H, -deep, -deep + .16, frame, 'bdu' + ('l' if s < 0 else 'r')) for s in (1, -1)]
    if sill: F.box('Trim', u - w / 2 - .25, u + w / 2 + .25, y - .4, y, -.05, .4, None, 'b')
def backside(B, W, D, Z, gf, top, frame, door, ups, us, ww, brackets=True, k=1.25, cornice=True, seed=0):
    """the back of a row house also looks at a square or a lawn: stone foot with a door and lit windows, band, lintels, cornice, a few air conditioners"""
    R = np.random.default_rng(seed + 77); F = Face(B, 'b', W, D, 0, Z); back = [(-W, Z + D), (W, Z + D)]; mid = len(us) // 2; H = min(gf - 3.2, 9.5)
    dr = dict(u=us[mid], y=.1, w=min(4.2, ww + .8), h=H); low = [dict(u=u, y=2.8, w=ww, h=H - 2.7) for i, u in enumerate(us) if i != mid]; F.holes += ups + low + [dr]; F.wall('Base', 0, gf - .4); F.wall('Wall', gf - .4, top)
    F.door(dr, door, False, .8); F.shelf('Trim', dr['u'] - 2.8, dr['u'] + 2.8, .1 + H + .3, 1.5, .5); F.lantern(dr['u'] + dr['w'] / 2 + .9, 6.4, light=False)
    for h in ups + low: lite(F, h, frame, R.random() < .45, .5); F.box('Trim', h['u'] - h['w'] / 2 - .3, h['u'] + h['w'] / 2 + .3, h['y'] + h['h'], h['y'] + h['h'] + .6, 0, .3, None, 'b')
    [F.ac(h['u'], h['y'] + .1, min(2.3, h['w'] - .5)) for h in ups if R.random() < .14]
    B.sweep('Trim', back, [(o * 1.15, gf - .9 + v * 1.15) for o, v in BAND])
    if cornice: B.sweep('Trim', back, [(o * k, top - 3.8 + v * k) for o, v in CORNICE]); n = int(W * 2 / 2.6); [F.box('Trim', -W + .6 + (2 * W - 1.2) * i / n - .28, -W + .6 + (2 * W - 1.2) * i / n + .28, top - 3.9, top - 2.0, 0, 1.1, None, 'bu') for i in range(n + 1)] if brackets else None
def townhouse(name, w, d, floors, seed=1, wall='Brick', base='Rock', cols=3, fh=10.5, gf=12., stoop=4.2, door='walnut', arch_door=True, arch_top=False, hood='flat', frame='white', quoin=True, balcony=(), ac=(), ivy=(), lit=.45, awning=None, colour='a5573f', trim='cdbfa6', basecol=None, fire=False, parapet=True):
    B = Build(name, seed, dict(Wall=wall, Trim='Stone', Base=base)); R = B.R; W, D = w / 2, d / 2; G = stoop; n = max(2, int(round(G / .85))); back = 1.6 + n * 1.05 + .72; YARD = D; D = (d - back) / 2; Z0 = back / 2; B.zc = Z0; F = Face(B, 'f', W, D, 0, Z0); top = G + gf + fh * (floors - 1) + 2.4
    B.colours = dict(Wall=colour, Trim=trim, Base=basecol or trim)
    cw = w / cols; us = [-W + cw * (i + .5) for i in range(cols)]; ww = min(3.7, cw * .56); du = us[0] if cols > 2 else us[-1]
    dh = dict(u=du, y=G, w=4.8, h=10.0, arch=arch_door); F.holes.append(dh); W0 = []
    for u in us:
        if u != du: h = dict(u=u, y=G + 2.6, w=ww + .3, h=7.2, arch=arch_door and hood == 'arch'); F.holes.append(h); W0.append(h)
        if u != du and G > 3: b = dict(u=u, y=.9, w=ww, h=2.4); F.holes.append(b); F_b = b; W0.append(b)
    ups = []
    for k in range(1, floors):
        y = G + gf + fh * (k - 1)
        for i, u in enumerate(us): h = dict(u=u, y=y + 2.0, w=ww, h=6.7 if k < floors - 1 or floors < 4 else 6.0, arch=arch_top and k == floors - 1, k=k, i=i); F.holes.append(h); ups.append(h)
    F.wall('Base', 0, G + gf - 1.2); F.wall('Wall', G + gf - 1.2, top)
    # the other three sides are plain party walls, the back has simple windows
    for s in 'lrb':
        if s == 'b': backside(B, W, D, Z0, 11., top, frame, door, [dict(u=u, y=G + gf + fh * (k - 1) + 2.4, w=3., h=5.2) for k in range(1, floors) for u in us], us, 3., seed=seed); continue
        S = Face(B, s, W, D, 0, Z0)
        S.wall('Wall', 0, top)
        for h in S.holes: lite(S, h, frame, R.random() < lit * .8, .5)
    # floors on the front
    F.quad('Trim', [(-W, G + gf - 1.2, 0), (W, G + gf - 1.2, 0), (W, G + gf - 1.2, .02), (-W, G + gf - 1.2, .02)], (0, 1, 0))
    fr = [(W, Z0 - D), (-W, Z0 - D)]; B.box('Trim', -W, W, 0, .1, -YARD, Z0 - D, None, 'db')
    at = lambda y, P, k=1.: [(o * k, y + v * k) for o, v in P]
    B.sweep('Trim', fr, at(G + gf - 1.7, BAND, 1.15)); B.sweep('Trim', fr, [(0, G - .5), (.35, G - .4), (.35, G + .1), (0, G + .35)])
    for k in range(2, floors): B.sweep('Trim', fr, at(G + gf + fh * (k - 1) - .1, BAND, .6))
    for h in W0: big = h['h'] > 4; F.window(h, frame, R.random() < lit + .2, .8 if big else .5, 2 if big else 3, None, 'Base'); F.surround('Trim', h, .45, .3) if not h.get('arch') else F.archstones(h, 'Trim', 1.0, 9, .25); big and F.sill(h)
    for h in ups:
        on = R.random() < lit; F.window(h, frame, on, .8, 2 if ww > 3 else 1, R.choice([None, .3, .55]) if R.random() < .6 else None); F.sill(h)
        if h.get('arch'): F.archstones(h, 'Trim', .9, 9, .25)
        else: F.hood(h, hood if hood != 'arch' else 'key')
    # door, stoop, lamps
    F.door(dh, door, True, 1.2)
    if arch_door: F.archstones(dh, 'Trim', 1.1, 11, .4)
    [F.box('Trim', du + s * 2.95 - .5, du + s * 2.95 + .5, G, G + (7.6 if arch_door else 10), 0, .45) for s in (1, -1)]; [F.box('Trim', du + s * 2.95 - .62, du + s * 2.95 + .62, G + (7.6 if arch_door else 10), G + (8.2 if arch_door else 10.7), 0, .62, None, 'b') for s in (1, -1)]; [F.box('Trim', du + s * 2.95 - .62, du + s * 2.95 + .62, G, G + .8, 0, .6) for s in (1, -1)]
    if not arch_door: F.shelf('Trim', du - 4, du + 4, G + 10.9, 1.5, .6)
    run = F.stoop(du, G, 5.4) if G > 1 else 0; [F.lantern(du + s * 4.25, G + 6.2, light=s > 0) for s in (1, -1) if abs(du + s * 4.25) < W - .3]
    if quoin: F.quoins(G + gf + .1, top - .4)
    # low wall and rail in front of the basement windows
    a, b = (du + 3.6, W) if du < 0 else (-W, du - 3.6)
    if G > 3 and b - a > 4: F.box('Trim', a, b, 0, 1.1, 4.2, 4.8, None, 'd'); F.railing(a + .3, b - .3, 1.1, 0, 4.5, 2.6, .7, False, False)
    # extras
    for k, i in balcony: h = next(q for q in ups if q['k'] == k and q['i'] == i); F.railing(h['u'] - ww / 2 - 1.1, h['u'] + ww / 2 + 1.1, h['y'] - .5, .1, 2.5, 2.7)
    for k, i in ac: h = next(q for q in ups if q['k'] == k and q['i'] == i); F.ac(h['u'], h['y'] + .1, ww - .7)
    for k, i, L, c in ivy:
        h = next(q for q in ups if q['k'] == k and q['i'] == i); has = (k, i) in balcony; F.pot(h['u'] - ww / 2 - .2, h['u'] + ww / 2 + .2, h['y'] + (.0 if not has else -.4), 1.3 if not has else 2.2, 'terracotta', .35 if not has else 1.2); F.ivy(h['u'] - ww / 2 - .5, h['u'] + ww / 2 + .5, h['y'] + .9 - (.4 if has else 0), L, c, 1.6 if not has else 2.7)
    if fire: escape(F, us[-1], ups, ww, G + gf, fh, floors)
    if awning: a = [u for u in us if u != du]; F.awning(a[0] - ww / 2 - .8, a[-1] + ww / 2 + .8, G + 10.6, 3.2, 1.9, awning)
    # cornice with brackets, parapet and roof
    B.sweep('Trim', fr, at(top - .4, CORNICE, 1.25)); n = int(w / 2.1)
    for i in range(n + 1): u = -W + .6 + (w - 1.2) * i / n; F.box('Trim', u - .28, u + .28, top - .5, top + 1.45, 0, 1.15, None, 'bu'); F.box('Trim', u - .28, u + .28, top - 1.5, top - .5, 0, .5, None, 'bu')
    y = top + 3.2
    for s in 'lrb': Face(B, s, W, D, 0, Z0).wall('Wall', top, y)
    roof(B, W, D, Z0, y, R)
    B.hull.append(((0, y / 2, Z0), (w, y, 2 * D), 'f')); B.size = (w, y, d); return B
def roof(B, W, D, z, y, R, tank=False, chimney=True):
    """coping stones, tar roof behind the parapet, chimney, skylight, sometimes a water tank"""
    a, b = z - D, z + D; r = y - 1.6; B.box('Trim', -W, W, y - .1, y + .25, a, a + .9, None, 'd'); [B.box('Trim', s * W, s * (W - .8), y - .1, y + .25, a + .9, b, None, 'd') for s in (1, -1)]; B.box('Trim', -W + .8, W - .8, y - .1, y + .25, b - .8, b, None, 'd'); B.poly('Bits', [(-W, r, a), (W, r, a), (W, r, b), (-W, r, b)], (0, 1, 0), 'tar')
    for P, n in (([(-W, r, a + .9), (W, r, a + .9), (W, y, a + .9), (-W, y, a + .9)], (0, 0, 1)), ([(-W + .8, r, a), (-W + .8, r, b), (-W + .8, y, b), (-W + .8, y, a)], (1, 0, 0)), ([(W - .8, r, a), (W - .8, r, b), (W - .8, y, b), (W - .8, y, a)], (-1, 0, 0)), ([(-W, r, b - .8), (W, r, b - .8), (W, y, b - .8), (-W, y, b - .8)], (0, 0, -1))): B.poly('Bits', P, n, 'charcoal')
    s = R.choice((-1, 1)); cx, cz = W * .55 * s, z + D * .35
    if chimney: B.box('Wall', cx - 1.4, cx + 1.4, r, y + 3.6, cz - 1., cz + 1., None, 'd'); B.box('Trim', cx - 1.65, cx + 1.65, y + 3.6, y + 4., cz - 1.25, cz + 1.25); [B.lathe('Bits', [(.42, 0), (.36, 1.2), (.45, 1.3), (.3, 1.3)], (cx + q, y + 4, cz), 8, 'terracotta') for q in (-.7, .7)]
    B.box('Bits', -cx - 1.6, -cx + 1.6, r, r + 2.2, z - .5, z + 2.5, 'zinc', 'd')
    if tank: t = (-cx * .9, z + D * .1); [B.rod('Bits', (t[0] + a_ * 1.9, r, t[1] + b_ * 1.9), (t[0] + a_ * 1.7, r + 6, t[1] + b_ * 1.7), .16, 'iron') for a_ in (1, -1) for b_ in (1, -1)]; [B.rod('Bits', (t[0] - 1.9 * a_, r + .5, t[1] + b_ * 1.9), (t[0] + 1.8 * a_, r + 5.5, t[1] + b_ * 1.8), .06, 'iron') for a_ in (1, -1) for b_ in (1, -1)]; B.lathe('Bits', [(0, 6), (2.9, 6), (2.7, 11.6)], (t[0], r, t[1]), 14, 'oak'); [B.lathe('Bits', [(2.95 - .03 * h, h), (2.95 - .03 * h, h + .18)], (t[0], r, t[1]), 14, 'iron') for h in (6.8, 8.4, 10)]; B.lathe('Bits', [(3.1, 11.5), (0, 13.8)], (t[0], r, t[1]), 14, 'walnut')
def escape(F, u, ups, ww, y0, fh, floors):
    """iron fire escape over one column of windows"""
    a, b = u - ww / 2 - 1.6, u + ww / 2 + 1.0
    for k in range(1, floors):
        y = y0 + fh * (k - 1) + 1.2; F.railing(a, b, y, .1, 3.4, 2.9, .75, False)
        if k < floors - 1:
            p, q = (a + .5, y, 2.7), (b - .7, y + fh, 2.7); [F.rod('Bits', (p[0], p[1], o), (q[0], q[1], o), .09) for o in (1.7, 3.0)]; n = 9; [F.box('Bits', p[0] + (q[0] - p[0]) * i / n - .25, p[0] + (q[0] - p[0]) * i / n + .25, y + fh * i / n - .05, y + fh * i / n + .03, 1.7, 3.0, 'iron', '') for i in range(1, n)]
    y = y0 + 1.2; [F.rod('Bits', (a + .5 + s, y, 3.1), (a + .5 + s, y - 6.5, 3.1), .08) for s in (0, 1.1)]; [F.rod('Bits', (a + .5, y - v, 3.1), (a + 1.6, y - v, 3.1), .05) for v in np.arange(.5, 6.4, .9)]
