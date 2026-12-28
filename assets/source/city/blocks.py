"""City buildings from two recipes: masonry(...) = brick or stone with shops, offices, theatres; glass(...) = curtain wall towers. Same names and footprints as the old box models."""
import math
import numpy as np
from arch import Build, Face
from houses import townhouse, backside, roof, lite, CORNICE, BAND, escape
def loop(W, D, z=0): return [(0, z - D), (-W, z - D), (-W, z + D), (W, z + D), (W, z - D), (0, z - D)]
def at(y, P, k=1.): return [(o * k, y + v * k) for o, v in P]
def shopfront(F, u0, u1, y, h, col, door=None, lit=True, sign=None, awning=None, words=None, wcol='fff2d0'):
    """timber shop front between two piers: stall riser, big panes, glazed door, name board, roller awning"""
    B = F.B; o = -.5; door = (u0 + u1) / 2 if door is None else door; F.box('Bits', u0, u1, y, y + 1.5, -1, o + .15, col, 'blr'); top = y + h - 2.6; F.quad('Lit' if lit else 'Glass', [(u0, y, -1), (u1, y, -1), (u1, y + h, -1), (u0, y + h, -1)], (0, 0, 1), 'lamp')
    F.box('Bits', u0, u1, top, y + h, -1, .25, col, 'blr'); F.box('Bits', u0 + .3, u1 - .3, top + .4, y + h - .4, .25, .34, sign or 'black', 'b'); F.shelf('Bits', u0 - .1, u1 + .1, y + h, .8, .35, col); n = max(2, int((u1 - u0) / 3.4))
    for i in range(n + 1): u = u0 + (u1 - u0) * i / n; F.box('Bits', u - .16, u + .16, y + 1.5, top, -1, o + .2, col, 'bdu')
    F.box('Bits', u0, u1, top - 1.9, top - 1.7, -1, o + .1, col, 'blr'); dh = min(8.2, top - y - .3); F.box('Bits', door - 2., door + 2., y, y + dh + .4, -1, o + .5, col, 'bd'); F.box('Lit' if lit else 'Glass', door - 1.3, door + 1.3, y + 2, y + dh - .4, o + .5, o + .54, 'lamp', 'b'); F.box('Bits', door + 1.45, door + 1.6, y + 3.2, y + 5, o + .5, o + .8, 'brass', 'b')
    if words: B.texts.append((*F.T((u0 + u1) / 2, (top + y + h) / 2, .4), u1 - u0 - 1, 1.8, words, wcol, F.side))
    if awning: F.awning(u0, u1, top - .1, 3.0, 1.6, awning, 'flat')
def masonry(name, w, d, h, seed=1, wall='Brick', base='Stone', colour='a5573f', trim='cdbfa6', basecol=None, cols=4, fh=9.6, gf=13., shop=(), shopcol='greendoor', awning=None, set_=2.4, free=False, frame='white', hood='flat', lit=.42, step=None, piers=False, fire=False, tank=False, crown=False, arcade=False, ivy=(), quoin=False, roofed=True, wide=.56, clock=False):
    """free: seen from all sides (towers), cornice all round. step = (height fraction, inset) for set-back towers"""
    B = Build(name, seed, dict(Wall=wall, Trim='Stone', Base=base)); R = B.R; B.colours = dict(Wall=colour, Trim=trim, Base=basecol or trim); s2 = set_ if free else 0; W = w / 2 - s2; D = d / 2 - set_ if free else (d - set_) / 2; Z = 0 if free else set_ / 2; B.size = (w, h, d); body = [(W, D, 0., h)]
    B.box('Trim', -w / 2, w / 2, 0, .1, -d / 2, d / 2 if free else Z - D, None, 'db')
    if step: H1 = h * step[0]; body = [(W, D, 0., H1), (W - step[1], D - step[1], H1, h)]
    for t, (W, D, y0, y1) in enumerate(body):
        top = y1 - (3.4 if roofed else 0); g = gf if t == 0 else 1.5; nf = max(1, int((top - y0 - g - 1.2) / fh)); f = (top - y0 - g - 1.2) / nf; P = loop(W, D, Z) if free or t else [(W, Z - D), (-W, Z - D)]
        for side in 'flrb':
            F = Face(B, side, W, D, 0, Z); hf = F.half; full = side == 'f' or free or t; c = max(2, int(round(cols * hf / W))); cw = 2 * hf / c; us = [-hf + cw * (i + .5) for i in range(c)]; ww = cw * wide; ups = []
            if full or side == 'b':
                for k in range(nf):
                    for i, u in enumerate(us):
                        q = dict(u=u, y=y0 + g + f * k + f * .2, w=ww, h=f * .62, arch=hood == 'arch' and k == nf - 1 and side == 'f', k=k + 1, i=i); ups.append(q); F.holes.append(q)
            if side == 'b' and not full and h < 100: backside(B, W, D, Z, gf, y1, frame, 'walnut', ups, us, ww, h < 60, 1.25 if h < 80 else 1., roofed, seed); continue
            if t == 0 and side == 'f' and arcade:
                for i, u in enumerate(us): F.holes.append(dict(u=u, y=.1, w=min(cw * .72, 6.4), h=gf - 2.4, arch=True, base=1, door=i == len(us) // 2))
            shops = t == 0 and shop and (side == 'f'); 
            if shops: F.holes.append(dict(u=0, y=0., w=2 * hf - 2.2, h=gf - 1.6, base=1))
            if t == 0: F.wall('Base', 0, gf - .4); F.wall('Wall', gf - .4, y1)
            else: F.wall('Wall', y0, y1)
            near = side == 'f' and h < 60
            for q in ups:
                on = R.random() < lit
                if near: F.window(q, frame, on, .7, 2 if q['w'] > 3 else 1, .4 if R.random() < .3 else None); F.sill(q)
                else: lite(F, q, frame, on, .7 if side == 'f' else .5)
                if q.get('arch'): F.archstones(q, 'Trim', .85, 7, .25)
                elif near: F.hood(q, hood if hood != 'arch' else 'key')
                elif side == 'f' and hood == 'flat': F.box('Trim', q['u'] - ww / 2 - .3, q['u'] + ww / 2 + .3, q['y'] + q['h'], q['y'] + q['h'] + .6, 0, .3, None, 'b')
            if piers and full: [F.box('Wall' if piers == 1 else 'Trim', max(-hf, -hf + cw * i - cw * .13), min(hf, -hf + cw * i + cw * .13), y0 + g - 1, top + .6, 0, .7, None, 'bd') for i in range(c + 1)]
            if near and ups and quoin: F.quoins(gf + .4, top - .4)
            for k, i, L, cc in (ivy if side == 'f' and t == 0 else ()):
                q = next((q for q in ups if q['k'] == k and q['i'] == i), None)
                if q: F.pot(q['u'] - ww / 2 - .2, q['u'] + ww / 2 + .2, q['y'], 1.3, 'terracotta', .35); F.ivy(q['u'] - ww / 2 - .5, q['u'] + ww / 2 + .5, q['y'] + .9, L, cc, 1.6)
            if t == 0 and side == 'f' and near: [F.ac(q['u'], q['y'] + .1, min(2.4, ww - .5)) for q in ups if R.random() < .16 and (q['k'], q['i']) not in {(a, b) for a, b, *_ in ivy}]
            if t == 0 and side == 'f' and fire: escape(F, us[-1], ups, ww, gf + .3, f, nf + 1)
            if shops:
                n = len(shop); a = -hf + 1.1; ws = (2 * hf - 2.2 - .8 * (n - 1)) / n
                for i, wd in enumerate(shop): u0 = a + i * (ws + .8); shopfront(F, u0, u0 + ws, .1, gf - 1.7, shopcol if isinstance(shopcol, str) else shopcol[i % len(shopcol)], u0 + ws * (.25 if i % 2 else .75), True, None, awning if isinstance(awning, (str, type(None))) else awning[i % len(awning)], wd); i and F.box('Base', u0 - .8, u0, 0, gf - 1.6, -1, .1, None, 'bud')
            if t == 0 and side == 'f' and arcade:
                for q in F.holes:
                    if q.get('base'): (F.door(q, 'walnut', True, 1.3) if q['door'] else F.window(q, frame, True, 1.2, 3, None, 'Base')); F.archstones(q, 'Trim', 1.2, 11, .45)
                    if q.get('base') and q['door']: [F.lantern(q['u'] + s * (q['w'] / 2 + 1.5), 6.6) for s in (1, -1)]
            if t == 0 and side != 'f' and free:
                for i, u in enumerate(us): q = dict(u=u, y=2.4, w=ww, h=gf - 6); F.quad('Lit' if R.random() < .6 else 'Glass', [(u - ww / 2, 2.4, .06), (u + ww / 2, 2.4, .06), (u + ww / 2, gf - 3.4, .06), (u - ww / 2, gf - 3.4, .06)], (0, 0, 1), 'lamp'); F.surround('Trim', q, .5, .4)
        if t == 0: B.sweep('Trim', P, at(gf - .9, BAND, 1.3), ends=not free)
        k = 1.25 if h < 80 else 1.0
        if roofed: B.sweep('Trim', P, at(top - .4, CORNICE, k), ends=not (free or t)); F = Face(B, 'f', W, D, 0, Z); n = int(W * 2 / 2.3); [(F.box('Trim', -W + .6 + (2 * W - 1.2) * i / n - .28, -W + .6 + (2 * W - 1.2) * i / n + .28, top - .5, top + 1.4, 0, 1.1, None, 'bu')) for i in range(n + 1)] if h < 100 else None
        roof(B, W, D, Z, y1, R, tank and t == len(body) - 1, h < 60 and roofed); B.hull.append(((0, (y0 + y1) / 2, Z), (2 * W, y1 - y0, 2 * D), 'f'))
    if crown: W, D, y0, y1 = body[-1]; [B.lathe('Trim' if i % 2 else 'Wall', [(r, y), (r, y + 4)], (0, h, Z), 8, None) for i, (r, y) in enumerate(((W * .62, -.5), (W * .46, 3.4), (W * .28, 7.3)))]; [B.lathe('Trim', [(r + .5, y), (r + .5, y + .5), (0, y + .6)], (0, h, Z), 8, None) for r, y in ((W * .62, 3.4), (W * .46, 7.3), (W * .28, 11.2))]; B.lathe('Bits', [(1.4, 11.6), (.2, 22)], (0, h, Z), 8, 'copper')
    return B
def glass(name, w, d, h, seed=1, colour='8d9aa8', trim='c9ced4', basecol='6d7076', fh=9., fin=3.2, lit=.22, inset=1., cap=0, taper=None, tint='black', shop=None, neon=None, bands=True):
    """curtain wall: panes in thin frames, floor bands, a stone lobby with a canopy"""
    B = Build(name, seed, dict(Wall='Stucco', Trim='Stone', Base='Stone')); R = B.R; B.colours = dict(Wall=colour, Trim=trim, Base=basecol); B.size = (w, h, d); parts = [(w / 2 - inset, d / 2 - inset, 0., h * (taper[0] if taper else 1))]; gf = 14.
    if taper: parts.append((parts[0][0] - taper[1], parts[0][1] - taper[1], parts[0][3], h))
    B.box('Trim', -w / 2, w / 2, 0, .1, -d / 2, d / 2, None, 'd')
    for t, (W, D, y0, y1) in enumerate(parts):
        g = gf if t == 0 else 1.; top = y1 - 2.2; nf = int((top - y0 - g) / fh); f = (top - y0 - g) / nf
        for side in 'flrb':
            F = Face(B, side, W, D); hf = F.half; n = max(3, int(round(2 * hf / fin))); cw = 2 * hf / n
            for k in range(nf):
                y = y0 + g + f * k; run = None                                      # dark panes are drawn as one long strip, lit ones apart
                L = R.random(n) < lit; i = 0
                while i < n:
                    j = i + 1
                    if not L[i]:
                        while j < n and not L[j]: j += 1
                    B.cell = int(R.integers(7)); F.quad('Lit' if L[i] else 'Glass', [(-hf + cw * i, y + .9, 0), (-hf + cw * j, y + .9, 0), (-hf + cw * j, y + f, 0), (-hf + cw * i, y + f, 0)], (0, 0, 1), 'lamp'); i = j
                F.box('Wall', -hf - (.12 if bands else 0), hf + (.12 if bands else 0), y - .1, y + .9, -.1, .22 if bands else .05, None, 'blr'); F.box('Bits', -hf, hf, y + f * .52, y + f * .52 + .1, -.02, .08, 'darkgrey', 'blr')
            for i in range(n + 1): u = -hf + cw * i; e = .28 if i in (0, n) else .09; F.box('Bits', u - e, u + e, y0 + g, top, -.05, .42 if i in (0, n) or i % 3 == 0 else .18, 'zinc' if i % 3 else 'darkgrey', 'bdu')
            if t == 0:
                F.quad('Base', [(-hf, 0, 0), (hf, 0, 0), (hf, gf, 0), (-hf, gf, 0)], (0, 0, 1)); m = max(2, int(hf / 4)); q = 2 * hf / m
                for i in range(m): u = -hf + q * (i + .5); B.cell = int(R.integers(7)); F.quad('Lit' if R.random() < .75 else 'Glass', [(u - q * .4, .8, .06), (u + q * .4, .8, .06), (u + q * .4, gf - 3, .06), (u - q * .4, gf - 3, .06)], (0, 0, 1), 'lamp'); F.box('Bits', u - .08, u + .08, .8, gf - 3, 0, .3, 'charcoal', 'bdu'); F.box('Bits', u - q * .4, u + q * .4, gf - 5.6, gf - 5.4, 0, .25, 'charcoal', 'blr'); F.surround('Trim', dict(u=u, y=.8, w=q * .8, h=gf - 3.8), .45, .4)
                F.box('Trim', -hf - .3, hf + .3, gf - 1.6, gf, -.1, .5, None, 'b')
            F.quad('Wall', [(-hf, top, 0), (hf, top, 0), (hf, y1, 0), (-hf, y1, 0)], (0, 0, 1)); F.box('Trim', -hf - .35, hf + .35, top + .1, top + .7, -.1, .45, None, 'b')
            if neon: [F.box('Neon', -hf - .4, hf + .4, yy, yy + .35, .3, .5, 'lamp', 'b') for yy in ((gf + .1, top + .8) if t == 0 else (top + .8,))]; side == 'f' and t == 0 and [F.box('Neon', s * (hf - .6) - .16, s * (hf - .6) + .16, gf + 1, top, .4, .6, 'lamp', 'b') for s in (1, -1)]
        if t == 0: F = Face(B, 'f', W, D); F.box('Bits', -6, 6, gf - 3.2, gf - 2.6, 0, min(.9 + inset, 3.4), 'charcoal', 'b'); F.box('Lit', -5.6, 5.6, gf - 3.24, gf - 3.2, .2, min(.6 + inset, 3), 'lamp', 'blrfu'); (F.box('Bits', -7, 7, gf - 1.5, gf + .7, .5, .8, 'black', 'b'), B.texts.append((*F.T(0, gf - .4, .9), 13, 1.9, shop, 'fff2d0', 'f'))) if shop else None
        roof(B, W, D, 0, y1, R, False, False); B.hull.append(((0, (y0 + y1) / 2, 0), (2 * W, y1 - y0, 2 * D), 'f'))
    [B.box('Bits', x - 2.4, x + 2.4, h - 1.6, h + 2.2, z - 1.6, z + 1.6, 'galv', 'd') for x, z in ((-W * .4, D * .4), (W * .35, D * .3))]
    if cap: B.rod('Bits', (0, h - 1, 0), (0, h + cap, 0), .35, 'zinc', 6, .08)
    return B
BLOCKS = dict(
    HauntedMansion=lambda: masonry('HauntedMansion', 67, 38, 52, 71, 'Stone', 'Rock', '5c5862', '4a464f', '3f3c44', cols=9, fh=10, gf=15, free=True, arcade=True, hood='arch', step=(.72, 7), frame='black', lit=.3, ivy=((1, 0, 8, 0), (1, 3, 7, 0), (1, 8, 8, 0), (2, 6, 7, 0))),
    CapeHQ=lambda: masonry('CapeHQ', 52, 60, 52, 72, 'Stone', 'Stone', 'cfd3d6', 'e6e8e8', 'aab0b6', cols=7, fh=10.5, gf=18, free=True, arcade=True, piers=2, hood='none', lit=.5),
    ClockSpire=lambda: masonry('ClockSpire', 16.8, 16.8, 58, 73, 'Stone', 'Rock', '6a6570', '56515c', '47434d', cols=3, fh=11, gf=13, free=True, arcade=True, hood='flat', crown=True, frame='black', lit=.4, set_=1.6),
    DesertHouse=lambda: masonry('DesertHouse', 27, 22.8, 20, 74, 'Stucco', 'Stucco', 'd9a878', 'ecd3a8', 'c9935f', cols=4, fh=5, gf=11, arcade=True, hood='flat', lit=.5),
    BuildingB=lambda: townhouse('BuildingB', 20, 23, 2, 31, 'Brick', 'Rock', 3, fh=10.4, gf=11, stoop=2.55, colour='a8553c', trim='cfc1a8', basecol='b7a48a', door='greendoor', hood='key', arch_top=True, balcony=[(1, 1)], ivy=[(1, 1, 5, 1), (1, 0, 4.5, 0)], ac=[(1, 2)], lit=.55),
    BuildingC=lambda: townhouse('BuildingC', 21, 23, 4, 5, 'Brick', 'Stone', 3, fh=10.4, gf=12, stoop=2.55, colour='4a484b', trim='8b8377', basecol='625c55', door='reddoor', hood='flat', frame='black', quoin=False, fire=True, ac=[(2, 0), (3, 1)], ivy=[(1, 0, 4.5, 0)], lit=.55),
    Flats=lambda: townhouse('Flats', 28, 27, 4, 3, 'Stucco', 'Rock', 4, fh=10.4, gf=12, stoop=3.4, colour='cfae82', trim='e6d5b3', basecol='b99467', door='walnut', hood='pediment', balcony=[(1, 1), (1, 2), (2, 0), (3, 3)], ivy=[(1, 1, 5, 0), (2, 0, 6, 1), (3, 3, 5, 0)], ac=[(2, 2), (1, 3)], lit=.55),
    Building=lambda: masonry('Building', 24, 23, 39, 8, colour='96503c', trim='d8cab0', cols=4, fh=10, shop=('BAKERY', 'BOOKS'), shopcol=('greendoor', 'bluedoor'), awning=('awning', 'awningblue'), hood='arch', ivy=((1, 1, 4.5, 0), (2, 3, 5, 1))),
    FlatsTall=lambda: masonry('FlatsTall', 26, 29, 74, 12, 'Brick', 'Rock', 'b8876a', 'e0d2ba', 'b7a48a', cols=4, fh=10, shop=('CORNER DELI',), shopcol='awningred', awning='awningred', fire=True, tank=True),
    Cottage=lambda: townhouse('Cottage', 23, 24, 2, 15, 'Stone', 'Rock', 3, fh=8.6, gf=9.6, stoop=1.7, colour='96634a', trim='85553f', basecol='7a4f3b', door='bluedoor', hood='pediment', ivy=[(1, 2, 5, 0)], ac=[(1, 0)], lit=.6),
    ToonHouseA=lambda: townhouse('ToonHouseA', 22, 19, 2, 21, 'Stucco', 'Stucco', 3, fh=8.4, gf=9.6, stoop=1.7, colour='e8a0a8', trim='f6ece0', basecol='e2959e', door='bluedoor', hood='step', balcony=[(1, 1)], ivy=[(1, 0, 5, 1), (1, 1, 4, 3)], lit=.6),
    ToonHouseB=lambda: townhouse('ToonHouseB', 22, 19, 2, 22, 'Brick', 'Stone', 3, fh=9.4, gf=10.6, stoop=2.55, colour='8fb8b4', trim='f3ead8', basecol='d6cbb6', door='orangedoor', hood='key', arch_top=True, ivy=[(1, 2, 5, 3)], ac=[(1, 0)], lit=.6),
    ToonHouseC=lambda: townhouse('ToonHouseC', 22, 19, 2, 23, 'Stucco', 'Rock', 3, fh=10.4, gf=11.4, stoop=2.55, colour='ecd08a', trim='faf2de', basecol='d8b878', door='reddoor', hood='pediment', balcony=[(1, 0), (1, 2)], ivy=[(1, 0, 6, 0), (1, 2, 6, 1)], lit=.6),
    ToonHouseD=lambda: townhouse('ToonHouseD', 22, 19, 2, 24, 'Brick', 'Rock', 3, fh=8.4, gf=9.6, stoop=1.7, colour='c98ab0', trim='f2e4ea', basecol='c2a4b2', door='greendoor', hood='flat', ivy=[(1, 1, 5, 3)], ac=[(1, 2)], lit=.6),
    CrookedHouse=lambda: townhouse('CrookedHouse', 20, 17, 3, 27, 'Stone', 'Rock', 3, fh=9.6, gf=10.4, stoop=1.7, colour='5d5a63', trim='4b474f', basecol='413e46', door='black', hood='pediment', arch_top=True, frame='black', balcony=[(1, 1)], ivy=[(2, 0, 7, 0), (1, 2, 7, 0), (2, 2, 6, 0)], lit=.3),
    LoftHome=lambda: masonry('LoftHome', 33, 24, 39, 33, 'Brick', 'Rock', '8a4534', 'b9ad99', cols=5, fh=11.5, gf=13, arcade=True, frame='black', hood='key', tank=True, wide=.68, ivy=((1, 0, 5, 0), (2, 4, 6, 1))),
    ApartmentHome=lambda: townhouse('ApartmentHome', 32, 30, 3, 41, 'Brick', 'Stone', 5, fh=10.4, gf=12, stoop=3.4, colour='b56a4c', trim='e4d6bc', door='bluedoor', hood='key', balcony=[(1, 1), (1, 2), (1, 3)], ivy=[(1, 1, 5, 0), (1, 3, 5, 1), (2, 0, 5, 0)], ac=[(2, 4)], lit=.6),
    NewsHouse=lambda: masonry('NewsHouse', 34, 29, 63, 44, 'Stone', 'Rock', 'cdb795', 'e6d8bd', cols=5, fh=10, arcade=True, hood='arch', tank=True, quoin=True, ivy=((1, 0, 5, 0), (1, 4, 5, 0))),
    FishMarket=lambda: masonry('FishMarket', 30, 25, 27, 51, colour='7f8f98', trim='dcd8cc', cols=5, fh=10, shop=('FISH MARKET',), shopcol='bluedoor', awning='awningblue', hood='key'),
    NoodleBar=lambda: masonry('NoodleBar', 22, 15, 18, 52, colour='4f4a58', trim='8d8794', cols=4, fh=4, gf=12.4, shop=('NOODLE BAR',), shopcol='awningred', awning='awningred', set_=1.8, hood='none'),
    Diner=lambda: masonry('Diner', 32, 22, 19, 53, colour='b04a3c', trim='e6dcc8', cols=6, fh=4, gf=13, shop=('DINER',), shopcol='awningred', awning='awningcream', hood='none'),
    Arcade=lambda: masonry('Arcade', 27, 25, 28, 54, colour='6a4a6e', trim='cfc2cf', cols=4, fh=9, shop=('ARCADE',), shopcol='charcoal', hood='key'),
    Bank=lambda: masonry('Bank', 35, 29, 27, 55, 'Stone', 'Rock', 'd9cdb6', 'e8dfcc', cols=5, fh=8, gf=15, arcade=True, hood='flat', quoin=False),
    Cinema=lambda: masonry('Cinema', 36, 44, 45, 56, 'Brick', 'Stone', '8a3f34', 'e4d3ae', cols=5, fh=13, shop=('CINEMA',), shopcol='awningred', hood='arch', quoin=True),
    TownHall=lambda: masonry('TownHall', 54, 44, 52, 57, 'Stone', 'Rock', 'ddd0b8', 'ece3d0', cols=7, fh=11, gf=16, free=True, arcade=True, hood='flat', crown=True),
    CupcakeShop=lambda: masonry('CupcakeShop', 27, 28, 32, 58, 'Stucco', 'Stone', 'eab4bd', 'f8eee2', cols=4, fh=10, shop=('CUPCAKES',), shopcol='pink', awning='awningcream', hood='key', ivy=((1, 0, 5, 3), (1, 3, 5, 3))),
    ToonTheater=lambda: masonry('ToonTheater', 38, 30, 38, 59, 'Brick', 'Stone', 'a8574c', 'f0e2c4', cols=5, fh=11, shop=('THEATER',), shopcol='awningred', hood='arch', quoin=True),
    Warehouse=lambda: masonry('Warehouse', 38, 29, 27, 60, colour='8c5a44', trim='a59a88', cols=6, fh=8, gf=13, shop=('DOCK 4',), shopcol='charcoal', hood='key', frame='black', lit=.2),
    OfficeTower=lambda: masonry('OfficeTower', 30, 31, 117, 61, 'Stone', 'Rock', 'c9b08a', 'e2d2b2', cols=5, fh=9.4, gf=15, shop=('CITY OFFICES',), shopcol='charcoal', free=True, piers=1, step=(.72, 3), tank=True, wide=.5, hood='none'),
    DecoTower=lambda: masonry('DecoTower', 34, 34, 124, 62, 'Brick', 'Rock', 'a86a4c', 'e6d3ac', cols=5, fh=9.6, gf=16, arcade=True, free=True, piers=2, step=(.66, 4), crown=True, wide=.5, hood='none'),
    GlassTower=lambda: glass('GlassTower', 28, 29, 137, 63, shop='SKYLINE'),
    CapeBlock=lambda: glass('CapeBlock', 28, 31, 90, 64, colour='c3a27c', trim='e2d0b4', basecol='b49a78', fin=4., shop='CAPE PLAZA', lit=.3),
    CapeBlockB=lambda: masonry('CapeBlockB', 31, 29, 60, 65, 'Brick', 'Rock', '9c4f3c', 'dccdb2', cols=5, fh=9.6, shop=('COFFEE', 'RECORDS'), shopcol=('charcoal', 'orangedoor'), awning=('awning', 'awningcream'), tank=True, hood='flat'),
    CapeTower=lambda: glass('CapeTower', 42, 45, 172, 66, colour='a7b2bd', fin=3.8, taper=(.7, 4), cap=12, shop='CAPE TOWER'),
    NeonTowerA=lambda: glass('NeonTowerA', 34, 24, 100, 67, colour='4a5064', trim='7d8496', basecol='3c4152', neon=1, lit=.3, shop='HOTEL NOVA'),
    NeonTowerB=lambda: masonry('NeonTowerB', 38, 26, 67, 68, 'Brick', 'Stone', '5a4a56', '94899a', cols=6, fh=9.4, shop=('KARAOKE', 'GAMES', 'RAMEN'), shopcol=('charcoal', 'awningred', 'bluedoor'), fire=True, tank=True, hood='flat', frame='black', lit=.6),
    NeonTowerC=lambda: glass('NeonTowerC', 32, 24, 142, 69, colour='565d78', trim='868fa8', basecol='3f4660', neon=1, taper=(.6, 3), lit=.3, shop='ORBIT'))
