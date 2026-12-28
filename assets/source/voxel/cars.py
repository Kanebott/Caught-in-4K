"""Street cars. One recipe, five bodies: Parked<Kind> (light, with a _Detail model) and Drive<Kind> (everything in one model, clear glass, someone at the wheel)."""
from kit import Model, shade
from lite import WHITE, INK, GLS, LIT, GOLD
BLK, TYRE, CHR, RUB = '1b1d23', '22252d', 'cfd6e0', '3a3f4a'
KIND = dict(  # cabin layers (y0, y1, z0, z1, half width), roof (y, z0, z1), bonnet end, tail deck
    Sedan=dict(cab=((2.9, 3.5, -1.6, 2.9, 2.35), (3.5, 4.1, -1.1, 2.45, 2.2)), roof=(4.1, -.75, 2.1), hood=-1.6, deck=2.9, doors=(-1.35, .55, 2.3)),
    Taxi=dict(cab=((2.9, 3.5, -1.6, 2.9, 2.35), (3.5, 4.15, -1.1, 2.5, 2.25)), roof=(4.15, -.75, 2.2), hood=-1.6, deck=2.9, doors=(-1.35, .55, 2.3)),
    Hatch=dict(cab=((2.9, 3.55, -1.9, 4.5, 2.35), (3.55, 4.2, -1.4, 4.1, 2.2)), roof=(4.2, -1, 3.9), hood=-1.9, deck=4.5, doors=(-1.6, .6, 2.2)),
    Van=dict(cab=((2.9, 3.7, -3.0, 4.75, 2.55), (3.7, 4.8, -2.5, 4.75, 2.5)), roof=(4.8, -2.2, 4.75), hood=-3.0, deck=4.75, doors=(-2.6, -.5, 2.0)),
    Pickup=dict(cab=((2.9, 3.6, -1.9, .8, 2.4), (3.6, 4.25, -1.4, .6, 2.25)), roof=(4.25, -1.05, .5), hood=-1.9, deck=.8, doors=(-1.65, .55)))


def car(name, col, kind, drive=False, col2=None):
    M = Model(name, 'fine' if drive else 'big', solid=not drive); K = KIND[kind]; D, L = shade(col, .74), shade(col, 1.16); G = dict(mat='G', tr=.45) if drive else dict(mat='S'); M.whole = .0004 if drive else False; fine = M.fine
    # ---- body with open wheel arches
    M.b(-2.25, 2.25, .7, 2.3, -4.7, 4.7, BLK)
    for a, b in ((-5, -4.35), (-2.05, 2.05), (4.35, 5)): M.b(-2.7, 2.7, .8, 2.12, a, b, col)
    M.b(-2.7, 2.7, 2.1, 2.75, -5, 5, col); M.b(-2.55, 2.55, 2.75, 2.98, -4.85, 4.85, L if kind != 'Taxi' else col); M.b(-2.74, 2.74, .7, 1.05, -2.05, 2.05, D)
    for z in (-3.2, 3.2):
        for s in (1, -1): M.cyl('x', (2.3 * s, .98, z), .85, 1.96, TYRE); M.cyl('x', (2.72 * s, .98, z), .1, 1.3, CHR)
    # ---- cabin in steps, roof
    for y0, y1, z0, z1, w in K['cab']:
        M.b(-w, w, y0, y1, z0, z1, '9fd8ee' if drive else '5f9fc4', **G)
        for s in (1, -1): [M.b((w - .22) * s, (w + .05) * s, y0, y1, *(sorted((z, z + .26 * t))), col) for z, t in ((z0 - .03, 1), (z1 + .03, -1))]
    y, a, b = K['roof']; w = K['cab'][1][4]; M.b(-w - .05, w + .05, y, y + .28, a - .1, b + .1, WHITE if kind == 'Van' else col); M.b(-w + .3, w - .3, y + .27, y + .42, a + .3, b - .3, shade(col, 1.1) if kind != 'Van' else 'e4e9f0')
    # ---- faces: lights, grille, bumpers, plates
    M.b(-2.8, 2.8, .78, 1.3, -5.35, -4.9, D if kind != 'Van' else RUB); M.b(-2.8, 2.8, .78, 1.3, 4.9, 5.35, D if kind != 'Van' else RUB); M.b(-1.25, 1.25, 1.5, 2.2, -5.12, -4.95, BLK, mat='S')
    M.m(1.45, 2.5, 1.65, 2.25, -5.14, -4.9, 'fff6d0', mat='N'); M.m(1.55, 2.55, 1.7, 2.3, 4.9, 5.14, 'ff3b30', mat='N')
    if kind == 'Pickup': M.b(-2.1, 2.1, 2.7, 3.02, 1.1, 4.7, BLK); M.m(2.1, 2.62, 2.95, 3.5, .8, 5, col); M.b(-2.6, 2.6, 2.95, 3.5, 4.75, 5.02, col)
    if kind == 'Taxi': M.b(-1.1, 1.1, 4.5, 5.15, .3, .9, 'fff2b0', mat='N'); M.b(-1.2, 1.2, 4.42, 4.56, .2, 1, BLK)
    with fine():
        for z in (-3.2, 3.2):                                                       # arch lips and wheels
            M.m(2.6, 2.82, 2.02, 2.24, z - 1.02, z + 1.02, D)
            for t in (1, -1): M.m(2.6, 2.82, 1.35, 2.1, *sorted((z + .98 * t, z + 1.2 * t)), D); M.m(2.45, 2.7, 1.75, 2.1, *sorted((z + .7 * t, z + 1.0 * t)), col)
            for s in (1, -1):
                X = 2.76 * s; M.cyl('x', (X, .98, z), .1, 1.02, RUB); M.b(X - .03 * s, X + .09 * s, .9, 1.06, z - .55, z + .55, CHR, mat='S'); M.b(X - .03 * s, X + .09 * s, .43, 1.53, z - .08, z + .08, CHR, mat='S')
                for r in (45, -45): j = 'w%g%g%d' % (z, s, r); M.joint(j, (X, .98, z), rx=r); M.b(X - .03 * s, X + .07 * s, .91, 1.05, z - .52, z + .52, CHR, j, 'S')
                M.cyl('x', (X + .08 * s, .98, z), .1, .34, 'ffffff' if kind == 'Taxi' else D)
        # front
        M.b(-1.35, 1.35, 1.42, 1.52, -5.18, -4.95, CHR, mat='S'); M.b(-1.35, 1.35, 2.18, 2.3, -5.18, -4.95, CHR, mat='S'); [M.b(-1.2, 1.2, 1.64 + i * .18, 1.7 + i * .18, -5.17, -5.1, CHR, mat='S') for i in range(3)]; M.b(-.24, .24, 1.7, 2.06, -5.24, -5.1, GOLD, mat='S')
        M.m(1.38, 2.6, 1.55, 1.66, -5.18, -4.9, BLK, mat='S'); M.m(1.38, 2.6, 2.24, 2.36, -5.2, -4.9, BLK, mat='S'); M.m(2.5, 2.74, 1.65, 2.25, -5.1, -4.4, 'ff9a3c', mat='S'); M.m(1.85, 1.95, 1.65, 2.25, -5.18, -5.1, 'e8dcb0', mat='S')
        M.b(-.75, .75, .92, 1.24, -5.42, -5.3, WHITE, mat='S'); M.b(-.55, .55, 1.0, 1.16, -5.45, -5.4, '3a4a7a', mat='S'); M.m(1.5, 2.1, .9, 1.16, -5.42, -5.3, BLK, mat='S'); M.m(1.65, 1.95, .95, 1.11, -5.45, -5.38, 'fff6d0', mat='S'); M.b(-2.5, 2.5, .62, .78, -5.2, -4.8, BLK)
        # back
        M.m(1.9, 2.15, 1.75, 2.25, 5.1, 5.18, WHITE, mat='S'); M.m(1.5, 2.6, 2.28, 2.38, 4.9, 5.18, BLK, mat='S'); M.b(-.75, .75, 1.5, 1.86, 5, 5.12, WHITE, mat='S'); M.b(-.55, .55, 1.6, 1.76, 5.08, 5.15, '3a4a7a', mat='S'); M.b(-.5, .5, 2.05, 2.2, 5, 5.12, CHR, mat='S'); M.m(1.35, 1.65, .72, .98, 5.2, 5.5, CHR, mat='S'); M.m(1.42, 1.58, .78, .92, 5.45, 5.54, BLK, mat='S')
        # sides: seams, handles, trim, mirrors, sills
        dz = K['doors']
        for i, z in enumerate(dz): M.m(2.69, 2.73, 1.1, 2.75, z - .04, z + .04, D, mat='S'); i < len(dz) - 1 and M.m(2.7, 2.84, 2.36, 2.5, dz[i + 1] - .75, dz[i + 1] - .25, CHR, mat='S')
        M.m(2.69, 2.78, 1.5, 1.64, -2, 2, RUB if kind != 'Taxi' else BLK); M.m(2.54, 2.6, 2.86, 2.96, K['cab'][0][2], K['cab'][0][3], CHR, mat='S')
        zm = K['cab'][0][2] + .5; M.m(2.4, 2.95, 3.0, 3.1, zm - .1, zm + .1, BLK); M.m(2.7, 3.2, 2.98, 3.42, zm - .2, zm + .16, col); M.m(2.76, 3.14, 3.04, 3.36, zm + .15, zm + .2, 'dff2fa', mat='S'); M.m(2.68, 2.76, 2.3, 2.66, 3.9, 4.3, D)
        for i, (y0, y1, z0, z1, w) in enumerate(K['cab']): [M.m(w - .1, w + .06, y0, y1, z - .1, z + .1, col) for z in dz[1:-1]]
        y0, y1, z0, z1, w = K['cab'][0]
        for x in (-1.4, .3): M.b(x, x + 1.3, y0 + .12, y0 + .2, z0 - .1, z0, BLK, mat='S'); M.b(x, x + .12, y0 - .05, y0 + .2, z0 - .16, z0, BLK, mat='S')
        if not drive:
            for (y0, y1, z0, z1, w) in K['cab']: M.b(-w + .5, -w + 1.1, y0 + .08, y1 - .08, z0 - .04, z0, 'c8e8f4', mat='S'); M.b(-w + 1.3, -w + 1.5, y0 + .08, y1 - .08, z0 - .04, z0, 'c8e8f4', mat='S'); [M.m(w, w + .04, y0 + .1, y1 - .1, z + .3, z + .75, 'a8d4e8', mat='S') for z in dz[:-1]]
        h = K['hood']; [M.m(.9, 1.02, 2.97, 3.05, -4.6, h - .3, D)]; M.b(-.5, .5, 2.97, 3.06, h - .9, h - .5, BLK, mat='S'); M.b(-2.5, 2.5, 2.7, 2.77, -4.88, -4.8, D)
        ry, ra, rb = K['roof']; rt = ry + .28
        if kind in ('Sedan', 'Hatch'): M.b(-.1, .1, rt + .1, rt + .45, rb - .7, rb - .2, BLK); M.b(-.9, .9, rt + .12, rt + .17, ra + .5, ra + 1.4, BLK, mat='S')
        if kind == 'Sedan': M.b(-2.2, 2.2, 3.05, 3.2, 4.5, 4.95, col); M.b(-2.3, 2.3, 2.96, 3.02, 2.95, 3.05, D)
        if kind == 'Hatch': M.b(-2, 2, 4.35, 4.5, 3.8, 4.45, D); M.m(1.9, 2.05, rt + .1, rt + .3, ra + .4, rb - .4, CHR, mat='S'); M.b(-.08, .08, 3.1, 3.2, 4.5, 4.62, BLK); M.b(-.1, .9, 3.0, 3.1, 4.52, 4.62, BLK, mat='S')
        if kind == 'Taxi':
            for i in range(10): M.m(2.7, 2.77, 1.8 + .2 * (i % 2), 2.0 + .2 * (i % 2), -2 + i * .4, -1.6 + i * .4, BLK, mat='S')
            M.text(-1, 1, 4.55, 5.1, .24, 'TAXI', INK)
        if kind == 'Van':
            for z in (-.6, 1.4, 3.4): M.b(-2.2, 2.2, 5.2, 5.32, z, z + .2, RUB)
            M.m(1.7, 1.85, 5.08, 5.24, -1.4, 4.2, RUB); [M.b(-1 + i * .6, -.86 + i * .6, 5.32, 5.42, -1.2, 4.1, CHR, mat='S') for i in (0, 1)]; [M.b(-.86, -.4, 5.32, 5.42, -1 + i * .7, -.86 + i * .7, CHR, mat='S') for i in range(8)]; M.m(2.55, 2.62, 3.05, 4.5, 2.1, 4.5, col); M.b(-.05, .05, 1.1, 4.6, 4.98, 5.04, D)
        if kind == 'Pickup': M.b(-1.5, .3, 3, 4, 1.5, 3.1, 'b9803f'); M.b(-1.55, .35, 3.4, 3.56, 1.45, 3.15, '8a5a2a'); M.b(.6, 1.7, 3, 3.6, 2.2, 4.2, 'e8c46a'); M.b(-1.2, 0, 3, 3.5, 3.4, 4.4, '3f8fd0'); M.m(1.85, 2.05, 4.25, 4.95, .6, .8, BLK); M.b(-2.05, 2.05, 4.8, 4.95, .6, .8, BLK); [M.b(x - .25, x + .25, 4.95, 5.25, .5, .8, 'fff6d0', mat='S') for x in (-1.2, 0, 1.2)]
        if drive:                                                                    # seats, dashboard, wheel, driver
            z = dz[0] + 1.15; f = K['cab'][0][0]; skin, top, hair = {'Sedan': ('f2b98c', 'e8534a', '3a2418'), 'Taxi': ('9a6440', '3a4a6a', '1c1a22'), 'Hatch': ('ffd9b0', '4fae6a', 'd8a04a'), 'Van': ('c98a5a', 'f0a030', '2a2030'), 'Pickup': ('e8b088', '3f6fb5', '8a4a24')}[kind]
            [M.b(x - .6, x + .6, f - .1, f + .85, z + .5, z + .8, RUB) for x in (-1.1, 1.1)]; M.b(-2.1, 2.1, f - .1, f + .2, z - 1.1, z - .7, BLK); M.b(-1.5, -.7, f + .15, f + .5, z - .7, z - .6, BLK, mat='S')
            M.b(-1.65, -.55, f - .1, f + .4, z - .05, z + .45, top); [M.b(x - .13, x + .13, f + .1, f + .36, z - .6, z, top) for x in (-1.55, -.65)]; M.b(-1.55, -.65, f + .4, f + 1.12, z - .35, z + .4, skin); M.b(-1.6, -.6, f + .95, f + 1.2, z - .3, z + .46, hair); M.b(-1.6, -.6, f + .55, f + 1.1, z + .2, z + .48, hair); [M.b(x - .07, x + .07, f + .7, f + .86, z - .4, z - .34, INK, mat='S') for x in (-1.3, -.9)]
    return M


COL = dict(Sedan='e8534a', Van='3f8fd0', Pickup='4fae6a', Taxi='ffc42e', Hatch='8a6ad8')
ALL = [lambda k=k, c=c, d=d: car(('Drive' if d else 'Parked') + k, c, k, d) for k, c in COL.items() for d in (False, True)]
