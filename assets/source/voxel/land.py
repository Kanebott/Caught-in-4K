"""Second pass on landmarks. Runs inside M.fine() (near-camera layer); big shapes that belong to the silhouette and everything on moving models go into the model itself (base)."""
import math
from contextlib import contextmanager
from kit import shade
from extras import ex
from town import octo
from bld import ring, four
from fine import pane, bricks, pipe, rooftop, flowerbox, ac_box
WHITE, INK, IRON, GLS, LIT, GOLD, CHR = 'ffffff', '1c1a22', '2f3440', '8fd0ea', 'ffdf8a', 'ffc42e', 'c9d0da'


@contextmanager
def base(M):
    d = M.det; M.det = False
    try: yield
    finally: M.det = d


# ------------------------------------------------------------------ fair
@ex('FerrisWheel')
def ferris(M, R):
    C = ('ff5d8f', 'ffd23c', '3fa0e8', '7ed348')
    with base(M):
        for s in (1, -1):
            for t in (1, -1): M.b(-1.25, 1.25, -.6, 3.2, 4.1 * s, 5.9 * s, '3fa0e8', 'A%d%d' % (s, t)); M.b(-1.2, 1.2, 14, 15, 4.2 * s, 5.8 * s, 'ff5d8f', 'A%d%d' % (s, t))
            M.b(-6.6, 6.6, 12, 13.2, 4.6 * s, 5.4 * s, WHITE); M.b(-3.9, 3.9, 19.6, 20.6, 4.6 * s, 5.4 * s, WHITE); M.cyl('z', (0, 30, 6.1 * s), .8, 5, 'ff5d8f'); M.cyl('z', (0, 30, 6.5 * s), .6, 3.2, GOLD)
        M.b(9.5, 14.5, 1, 7.4, -8, -3.6, 'fff4e0'); M.b(9, 15, 7.2, 8.2, -8.6, -3, 'ff5d8f'); M.b(9.6, 14.4, 8.2, 9, -8, -3.6, WHITE); M.b(10.3, 13.7, 3.4, 6.6, -8.15, -7.9, INK, mat='S')                 # ticket booth
        M.m(4, 15.6, 1, 1.3, 8.2, 8.6, STONE := 'b8bcc6'); M.b(-3.4, 3.4, .1, .8, -10.4, -9, STONE); M.b(-3, 3, .1, .5, -11.4, -10.2, STONE)
    M.text(9.6, 14.4, 7.3, 8.1, -8.7, 'TICKETS', WHITE, 32); M.b(10, 14, 3.1, 3.4, -8.9, -7.9, 'a8703f'); [M.b(9.5 + i, 10.02 + i, 1.05, 3, -8.12, -7.95, 'ff5d8f' if i % 2 else 'ffd23c') for i in range(5)]; M.b(11.6, 12.4, 3.5, 5.2, -7.95, -7.6, 'ffc79a'); M.b(11.5, 12.5, 5, 5.5, -8, -7.5, '7a3fd0'); [M.b(9.2 + i * 1.1, 9.8 + i * 1.1, 6.6, 7.2, -8.9, -8.5, C[i % 4]) for i in range(6)]
    for x in (*range(-15, -4, 2), *range(5, 9, 2)): M.b(x - .15, x + .15, 1, 4, -8.5, -8.2, WHITE); M.b(x - .25, x + .25, 4, 4.4, -8.6, -8.1, C[x % 4])
    M.b(-15.2, -4.8, 3.2, 3.5, -8.45, -8.25, 'ff5d8f'); M.b(4.8, 8.4, 3.2, 3.5, -8.45, -8.25, 'ff5d8f'); M.b(-15.2, -4.8, 2, 2.3, -8.45, -8.25, 'ff5d8f'); M.b(4.8, 8.4, 2, 2.3, -8.45, -8.25, 'ff5d8f')
    for s in (1, -1):
        for t in (1, -1): [M.b(-.3, .3, 5 + i * 4, 5.6 + i * 4, 5.55 * s, 5.8 * s, C[i % 4], 'A%d%d' % (s, t), 'N') for i in range(6)]
    [M.b(-3.8 + i * 1.5, -3.1 + i * 1.5, 1.55, 1.68, -6.8, 6.8, 'ffd23c' if i % 2 else WHITE) for i in range(5)]; M.b(-8.5, -6, 1, 4.4, 5, 7, '6b7280'); M.b(-8.3, -6.2, 4.4, 4.8, 5.2, 6.8, INK); [M.b(-8 + i * .7, -7.6 + i * .7, 3.4, 3.8, 4.85, 5, c, mat='N') for i, c in enumerate(('7ed348', 'ffc42e', 'ff4a4a'))]


@ex('FerrisRotor')
def rotor(M, R):                                               # moves: all base
    n = 12; C = ('ffd23c', 'ffffff')
    with base(M):
        for i in range(n):
            j = 'w1_%d' % i; k = M.joint('m%d' % i, (0, 30, 0), rz=(i + .5) * 360 / n); M.b(-.3, .3, 53, 53.6, -2.7, 2.7, WHITE, j); M.b(-.25, .25, 44, 44.5, -2.9, 2.9, WHITE, j)
            for s in (1, -1): M.b(-2.95, 2.95, 40.8, 41.4, 2.75 * s, 3.25 * s, shade('ff5d8f', 1.1) if i % 2 else 'ffd23c', 'w%d_%d' % (s, i)); M.b(-.4, .4, 53.4, 54.2, 3.3 * s, 3.7 * s, C[0], 'w%d_%d' % (s, i), 'N'); M.b(-.4, .4, 52.7, 53.5, 3.3 * s, 3.7 * s, C[1], k, 'N')
        for s in (1, -1): M.cyl('z', (0, 30, 4 * s), .5, 6.4, 'ffd23c'); M.cyl('z', (0, 30, 4.2 * s), .5, 3, WHITE)
@ex('FerrisCabin')
def cabin(M, R):
    C, D = '3fa0e8', '2b78b8'
    with base(M):
        M.b(-2.15, 2.15, -.2, .3, -2.15, 2.15, D); M.m(1.9, 2.15, .3, 3, -2.15, -1.8, D); M.m(1.9, 2.15, .3, 3, 1.8, 2.15, D); M.b(-2.15, 2.15, 2.9, 3.2, -2.15, 2.15, WHITE); M.b(-1.6, 1.6, 5.05, 5.6, -1.6, 1.6, C); M.b(-.3, .3, 5.5, 6.2, -.3, .3, GOLD); M.b(-1.7, 1.7, 1.7, 2.1, -1.7, -.9, 'fff1dc'); M.b(-1.7, 1.7, 1.7, 2.1, .9, 1.7, 'fff1dc')
        M.b(-.7, .7, .4, 2.6, -2.12, -2, 'ffd23c'); M.b(.35, .5, 1.5, 1.75, -2.2, -2.1, INK, mat='S'); [M.b(x - .3, x + .3, 4.2, 4.5, -2.42, -2.2, c) for x, c in ((-1.7, 'ff5d8f'), (-.85, 'ffd23c'), (0, 'ff5d8f'), (.85, 'ffd23c'), (1.7, 'ff5d8f'))]


# ------------------------------------------------------------------ gates
def pillars(M, wall, trim, glow):
    """stone courses, corner blocks, lamp frames, plinth steps and a planted foot on both sides of the street"""
    for s in (1, -1):
        for i in range(7): y = 3.4 + i * 3; a = .0 if i % 2 else .7; [M.b((X - (.9 + a) * t * 0 - .1 * t * 0) * s, (X + (1.6 - a) * t) * s, y, y + 1.4, -3.22, -2.4, shade(wall, 1.16)) or M.b(X * s, (X + (1.6 - a) * t) * s, y, y + 1.4, 2.4, 3.22, shade(wall, 1.16)) for X, t in ((16.88, 1), (23.12, -1))]
        for i in range(9): y = 3.6 + R_(i, s) * 19; x = 18 + ((i * 7) % 10) * .36; M.b(x * s, (x + 1.5) * s, y, y + .7, -3.12, -2.9, shade(wall, .82 if i % 2 else 1.12))
        for z in (-1, 1):
            for y in (7, 15): zz = 3.45 * z; M.b(19.9 * s, 20.1 * s, y + .4, y + 3, zz, zz + .2 * z, trim); M.b(18.9 * s, 21.1 * s, y + 1.6, y + 1.8, zz, zz + .2 * z, trim); M.b(18.3 * s, 21.7 * s, y - .4, y, 3 * z, 3.7 * z, shade(trim, .85)); M.b(18.3 * s, 21.7 * s, y + 3.4, y + 3.9, 3 * z, 3.6 * z, shade(trim, 1.05))
        M.b(16.6 * s, 23.4 * s, 3, 3.5, -3.4, 3.4, shade(wall, .75)); M.b(16.3 * s, 23.7 * s, 0, .8, -3.8, 3.8, shade(wall, .45)); [M.b(x * s, (x + 1) * s, 23.2, 24.1, -3.3, 3.3, trim) for x in (17, 19, 21)]; [M.b(16.55 * s, 16.75 * s, y, y + .8, -.8, .8, trim) for y in (3, 10, 17, 23.2)]
def R_(i, s): return ((i * 37 + (s > 0) * 13) % 100) / 100
def beam(M, wall, trim, glow, bulbs):
    for z in (-1, 1):
        a, b = sorted((2.6 * z, 2.95 * z)); M.m(16.6, 17, 27.8, 33.4, a, b, trim); M.m(22.4, 23, 27.8, 33.4, a, b, trim); M.m(17.4, 22, 28.2, 28.6, a, b, trim); M.m(17.4, 22, 32.7, 33.1, a, b, trim); M.m(18.6, 20.8, 29.6, 31.7, a, b, shade(wall, 1.2)); M.m(19.2, 20.2, 30.1, 31.2, *sorted((2.8 * z, 3.05 * z)), glow, mat='N')
        for i in range(-10, 11): M.b(i * 2.1 - .35, i * 2.1 + .35, 26, 26.7, *sorted((2.4 * z, 3.1 * z)), shade(trim, .9)) if abs(i) < 8 else None
        if bulbs: [M.b(i * 1.9 - .22, i * 1.9 + .22, 34, 34.45, *sorted((3.15 * z, 3.45 * z)), glow, mat='N') for i in range(-11, 12)]
GATES = dict(GateHomes=('4faf6a', 'fff4e0', 'ffe27a'), GateHarbor=('3f9fb8', 'fff4e0', '8fdcff'), GateDock=('e8733a', 'fff1d6', 'ffe27a'), GateCape=('2f5fd0', 'ffc42e', 'ffe27a'), GateToon=('ff6fae', 'ffd23c', '6fd6e8'), GateWilds=('7d8472', '5a6150', '7ef0c8'), GateHaunted=('5b4f7a', '8f84b0', 'a8ffdf'), GateNeon=('232a52', '3a4270', '3fe8ff'))
@ex(*GATES)
def gates(M, R):
    n = M.name; w, t, g = GATES[n]; pillars(M, w, t, g); beam(M, w, t, g, n not in ('GateWilds', 'GateHaunted'))
    if n == 'GateHomes':
        for s in (1, -1):
            z = 1.8 * s; M.b(-3.2, -1.7, 35.8, 37.3, *sorted((1.55 * s, 1.75 * s)), GLS, mat='S'); M.b(1.7, 3.2, 35.8, 37.3, *sorted((1.55 * s, 1.75 * s)), LIT, mat='N'); [M.b(x - .85, x + .85, 35.6, 35.85, *sorted((1.55 * s, 2 * s)), 'a8703f') for x in (-2.45, 2.45)]
            [M.b(x, x + .7, 38 + i * 1.2 + .1, 38.7 + i * 1.2, *sorted((1.95 * s, 2.15 * s)), shade('d9574a', .85 if (i + int(x)) % 2 else 1.12)) for i in range(5) for x in range(-5 + i, 5 - i)]
        with base(M): M.b(2.4, 3.6, 40, 45, -.6, .6, 'b0563f'); M.b(2.2, 3.8, 44.8, 45.4, -.8, .8, INK)
        for x in (-21, -19, 19, 21): M.b(x - .9, x + .9, 35, 35.9, -1.2, 1.2, 'a8703f'); [M.b(x + d - .3, x + d + .3, 35.9, 36.8, e - .3, e + .3, c) for d, e, c in ((-.45, -.5, 'ff5d8f'), (.4, -.4, 'ffd23c'), (0, .5, 'ffffff'))]
    if n in ('GateHarbor', 'GateDock'):
        for s in (1, -1):
            for i in range(9): j = M.joint('rp%d%d' % (i, s), ((-16 + i * 4) * 1.0, 26.2 - (i % 2) * .5, -3.3), rz=14 if i % 2 else -14); M.b(-18 + i * 4, -13.9 + i * 4, 25.9 - (i % 2) * .4, 26.3 - (i % 2) * .4, *sorted((3.2 * s, 3.5 * s)), 'e8d2a0', j) if abs(-16 + i * 4) < 15 else None
            with base(M): [M.cyl('z', (x, 21.5, 3.4 * s), .5, 3, 'e8343c' if n == 'GateHarbor' else '8a5228') for x in (-20, 20)]
            [M.cyl('z', (x, 21.5, 3.5 * s), .5, 1.6, w) for x in (-20, 20)]; [M.b(x + dx - .3, x + dx + .3, 21.5 + dy - .3, 21.5 + dy + .3, *sorted((3.3 * s, 3.75 * s)), WHITE) for x in (-20, 20) for dx, dy in ((1.1, 0), (-1.1, 0), (0, 1.1), (0, -1.1))]
        with base(M):
            for x in (-20, 20): M.b(x - 1.2, x + 1.2, 35, 37.6, -1.2, 1.2, WHITE); M.b(x - .8, x + .8, 35.6, 37.2, -1.3, 1.3, 'fff2b0', mat='N'); M.b(x - 1.5, x + 1.5, 37.6, 38.2, -1.5, 1.5, 'e8343c'); M.b(x - .7, x + .7, 38.2, 39, -.7, .7, 'e8343c')
    if n == 'GateCape':
        for s in (1, -1):
            with base(M): M.b(-14.4, -11.6, 14, 26, *sorted((2.4 * s, 2.7 * s)), 'd8343c'); M.b(11.6, 14.4, 14, 26, *sorted((2.4 * s, 2.7 * s)), 'd8343c')
            for x in (-13, 13): M.b(x - 1.5, x + 1.5, 25.6, 26.4, *sorted((2.2 * s, 2.9 * s)), GOLD); M.b(x - .7, x + .7, 13, 14, *sorted((2.4 * s, 2.7 * s)), 'd8343c'); M.b(x - .8, x + .8, 19, 20.6, *sorted((2.6 * s, 2.8 * s)), GOLD); M.b(x - .35, x + .35, 18.2, 21.4, *sorted((2.6 * s, 2.8 * s)), GOLD); M.b(x - 1.45, x + 1.45, 15, 15.4, *sorted((2.65 * s, 2.78 * s)), GOLD)
    if n == 'GateToon':
        with base(M):
            for i in range(8): x = -14 + i * 4; M.b(x - 1, x + 1, 23.6 - (i % 2), 26.8, -2.2, 2.2, 'ffd23c' if i % 2 else WHITE)                                    # icing drips
            M.b(-3, 3, 35, 36.2, -3.4, -2.6, 'e8343c')
        for s in (1, -1): M.b(4.2 * s, 7.8 * s, 41.7, 42.6, -1.8, 1.4, 'ff5d8f'); M.b(4 * s, 4.7 * s, 38.4, 39.1, -2.2, -1.8, WHITE, mat='N'); [M.b((17.4 + (i * 13 % 6)) * s, (18.4 + (i * 13 % 6)) * s, 4.5 + i * 2.6, 5.5 + i * 2.6, -3.3, 3.3, ('ffd23c', '6fd6e8', WHITE)[i % 3]) for i in range(7)]; [M.b((19 - .1) * s, (21 + .1) * s, 28 + 0 + i * 2.6 + 7, 29.2 + i * 2.6 + 7, -1.1, 1.1, WHITE) for i in range(3)]
    if n == 'GateWilds':
        for i in range(16): x = -22 + i * 2.9; h = 2 + (i * 5 % 7) * .7 if abs(x) > 17 else 1; z = -3.3 if i % 2 else 3.0; (abs(x) > 17 or i % 2 == 0) and M.b(x - .35, x + .35, 33.5 - h, 34, z, z + .35, '4faf4a' if i % 3 else '7ee05a')
        for s in (1, -1): [M.b((17 + (i * 11 % 5)) * s, (18.6 + (i * 11 % 5)) * s, 4 + i * 3.3, 5 + i * 3.3, -3.3, 3.3, '5f8f45') for i in range(6)]; [M.b((18 + i * 1.6) * s, (18.4 + i * 1.6) * s, 10, 14, -3.35, -2.9, '3f463a') for i in range(3)]
        [M.b(-3.6 + i * 1.5, -2.6 + i * 1.5, 33, 34.4, -3.7, -3.3, WHITE) for i in range(5)]; M.b(-.7, .7, 36, 37.2, -3.25, -2.9, INK, mat='S'); [M.m(2.4, 3, 38, 38.7, -3.35, -3.1, '7ef0c8', mat='N') for _ in (0,)]
    if n == 'GateHaunted':
        for s in (1, -1):
            for i in range(8): x = -14.5 + i * 4; h = 1 + (i * 3 % 4) * .7; M.b(x - .8, x + .8, 26.8 - h, 26.8, *sorted((2.6 * s, 2.8 * s)), 'd8d4e8', mat='S'); M.b(x - .3, x + .3, 26 - h, 27 - h, *sorted((2.6 * s, 2.8 * s)), 'd8d4e8', mat='S')
            [M.b((17.2 + (i * 7 % 5)) * s, (17.5 + (i * 7 % 5)) * s, 4 + i * 4, 6.4 + i * 4, -3.12, -2.9, '2f2a4a') for i in range(5)]; M.b(19.6 * s, 20.4 * s, 44.2, 47, -.4, .4, '2f2a4a'); M.b(18.8 * s, 21.2 * s, 45.4, 45.9, -.2, .2, '2f2a4a')
            [M.b(s * (12 - i * .9), s * (12.8 - i * .9), 35 + (i == 1) * .5, 35.9 + (i == 1) * .5, -.6, .6, INK) for i in range(3)]
        [M.b(x - .25, x + .25, 34.9, 40.45, -3.08, -2.95, 'c25f0c') for x in (-1.5, 0, 1.5)]; [M.b(-1.5 + i * .9, -1.1 + i * .9, 36.5, 36.9, -3.3, -3.1, 'e87a14') for i in range(4)]
    if n == 'GateNeon':
        for s in (1, -1):
            for i in range(5): M.b(17.3 * s, 22.7 * s, 4.6 + i * 4.2 + (i > 1) * .6, 4.75 + i * 4.2 + (i > 1) * .6, -3.2, 3.2, 'ff4fd0' if i % 2 else '3fe8ff', mat='N')
            [M.b((17.5 + i * .5) * s, (17.7 + i * .5) * s, 3.6, 23, 2.95, 3.15, '5a63a0') for i in range(3)]; M.b(16.9 * s, 17.1 * s, 27.7, 33.5, -2.75, 2.75, 'ff4fd0', mat='N'); M.b(23 * s, 23.2 * s, 3, 33.5, -.3, .3, '3fe8ff', mat='N')
        with base(M): M.m(15.8, 23.8, 26.9, 27.25, -3.3, 3.3, 'ff4fd0', mat='N'); [M.m(19.4 + i * .5, 21.8 - i * .5, 35 + i * 1.4, 36.45 + i * 1.4, -1.2 + i * .4, 1.2 - i * .4, '3a4270') for i in range(3)]


# ------------------------------------------------------------------ houses and shops
@ex('Garage')
def garage(M, R):
    W, D = 8, 9; T = '3a4668'
    for i in range(4): y = .3 + i * 2; [M.b(x - 1.2, x + 1.2, y + .35, y + 1.4, -D - .62, -D - .45, 'dfe7f3' if i < 3 else GLS, mat='P' if i < 3 else 'S') for x in (-4.1, -1.37, 1.37, 4.1)]
    M.b(-.7, .7, .7, .95, -D - .85, -D - .5, CHR, mat='S'); M.m(6, 6.6, 0, 9.2, -D - .5, -D + .1, WHITE); M.b(-6.6, 6.6, 8.6, 9.3, -D - .6, -D + .1, WHITE)
    for i in range(12): y = .5 + i * .78; M.m(W - .02, W + .12, y, y + .1, -D + .3, D - .3, 'cfd8e6')
    for s in (1, -1): M.b(7 * s, 7.6 * s, 6.6, 7.8, -D - .8, -D, INK); M.b(7.06 * s, 7.54 * s, 6.75, 7.5, -D - .86, -D - .7, 'fff2b0', mat='N'); M.b(W * s, (W + .2) * s, 4, 7.4, -2, 2, WHITE); M.b((W + .1) * s, (W + .26) * s, 4.3, 7.1, -1.7, 1.7, GLS, mat='S'); M.b((W + .2) * s, (W + .34) * s, 4.3, 7.1, -.12, .12, WHITE); M.b((W + .2) * s, (W + .34) * s, 5.6, 5.8, -1.7, 1.7, WHITE)
    pipe(M, -7.7, -D - .3, 0, 9.4, '9aa7b8'); [M.b(-6.8 + i * 2.7, -6.7 + i * 2.7, .1, .16, -D - 10, -D, '98a0ac', mat='S') for i in range(6)]; M.b(-7.4, 7.4, .1, .16, -D - 5, -D - 4.9, '98a0ac', mat='S')
    with base(M): M.b(-W, W, 11, 11.6, -D, D, shade(T, 1.12)); M.b(-5, -3, 11.4, 13, 2, 4, 'b9c2cf'); M.b(-1, 1, 11.4, 14.4, -D + .4, -D + .8, 'c98442'); M.b(-3, 3, 11.4, 12, -D, -D + .3, 'e8e0d0')
    M.b(-W - .9, W + .9, 10.2, 10.5, -D - .95, D + .95, shade(T, 1.3)); [M.b(-W + .5 + i * 2.2, -W + 2.2 + i * 2.2, 11.55, 11.7, -D + 1, D - 1, shade(T, 1.3 if i % 2 else 1)) for i in range(7)]; M.b(-7.4, -6.4, 0, 2.4, -D - 1.4, -D - .5, '4f8a5c'); M.b(-7.5, -6.3, 2.3, 2.7, -D - 1.5, -D - .4, '3b6b46'); M.b(6.8, 7.7, 0, 1.2, -D - 1.6, -D - .6, 'b5623c'); M.b(6.6, 7.9, 1.2, 2.8, -D - 1.8, -D - .4, '4fae5a')


@ex('LoftHome')
def loft(M, R):
    W, D = 16, 11; B, T = 'a8523c', '2b2f3a'
    bricks(M, W, D, 2, 20.5, B, 60, skip=lambda q, a, b, y: any(b > x - 4.4 and a < x + 4.4 for x in (-10.4, 0, 10.4)) if q == 0 else any(b > z - 3 and a < z + 3 for z in (-5, 5)) if q > 1 else 0)
    for x in (-10.4, 0, 10.4):
        y0 = 3.4 if x else 12.4; [M.b(x - 3.8, x + 3.8, y, y + .16, -D - .72, -D - .5, T) for y in ((6, 8.6, 11, 16.2) if x else (16.2,))]; M.b(x - 4.5, x + 4.5, y0 - .9, y0 - .4, -D - .9, -D, 'c8c0b4'); M.b(x - 4.6, x + 4.6, 19, 19.9, -D - .5, -D, 'c8c0b4')
        if x: M.b(x - 3, x - 1.6, y0, y0 + 1.4, -D - .6, -D - .48, 'b5623c', mat='S'); M.b(x - 3.4, x - 1.2, y0 + 1.4, y0 + 3.6, -D - .6, -D - .48, '4fae5a', mat='S'); M.b(x + 1, x + 3.2, y0, y0 + 1.8, -D - .6, -D - .48, '5a6a8a', mat='S')
    for s in (1, -1):
        for z in (-5, 5): M.b(W * s, (W + .2) * s, 4, 17.6, z - 2.8, z + 2.8, T); M.b((W + .1) * s, (W + .3) * s, 4.5, 17.1, z - 2.3, z + 2.3, GLS, mat='S'); [M.b((W + .2) * s, (W + .4) * s, y, y + .18, z - 2.3, z + 2.3, T) for y in (7.5, 10.6, 13.8)]; M.b((W + .2) * s, (W + .4) * s, 4.5, 17.1, z - .1, z + .1, T); M.b(W * s, (W + .5) * s, 3.4, 4, z - 3.1, z + 3.1, 'c8c0b4')
    M.b(-3.9, 3.9, 10, 10.5, -D - 2.6, -D, T); M.m(3.3, 3.5, 10.4, 12.6, -D - 2.3, -D - 2.1, T); [M.b(-1.9, 1.9, 1 + i * 2.8, 3.1 + i * 2.8, -D - .92, -D - .7, 'c8872a') for i in range(3)]; M.b(-2, -1.6, 3.6, 6, -D - 1.2, -D - .8, CHR, mat='S'); M.b(3.5, 4.3, 5.2, 7, -D - .9, -D - .3, INK); M.b(3.6, 4.2, 5.4, 6.6, -D - 1, -D - .6, 'fff2b0', mat='N'); M.b(-2.8, 2.8, 0, .3, -D - 3, -D - .5, '8a8f9c'); M.b(-2, 2, .3, .42, -D - 2.6, -D - .9, 'a8703f')
    M.m(W - .4, W + .5, 20.8, 23.1, -D - .5, D + .5, shade(T, 1.4)); [M.b(x - .12, x + .12, 23, 25.6, -D - .3, -D - .1, CHR, mat='S') for x in range(-15, 16, 3)]; M.b(-15.2, 15.2, 25.4, 25.65, -D - .35, -D - .05, CHR, mat='S'); M.b(-15.2, 15.2, 24.2, 24.35, -D - .3, -D - .1, CHR, mat='S')
    for x in (-14, 14): M.b(x - 1, x + 1, 23, 24.4, -9.5, -7.6, 'b5623c'); M.b(x - 1.2, x + 1.2, 24.4, 26.8, -9.7, -7.4, '4fae5a'); M.b(x - .8, x + .8, 26.8, 28, -9.3, -7.8, '6fc86a')
    [M.b(-11 + i * 2.2, -10 + i * 2.2, 24.6, 24.8, -7.45, -7.2, 'e8e0d0', mat='S') for i in range(10)]; M.m(4, 4.5, 34, 38.6, -1.1, 1.1, 'b02530'); M.b(-2.5, 2.5, 33.6, 34.4, -1.4, 1.4, T); pipe(M, -15.4, -D - .4, 0, 20.6); ac_box(M, 12.5, 27, 9, 1); [M.b(x - .15, x + .15, 34.2, 37, 6, 6.3, CHR, mat='S') for x in (8, 9)]


@ex('ToonTheater')
def theater(M, R):
    B = 'ff6b5a'
    with base(M): M.b(-15, 15, 16.8, 17.6, -15, -11.4, 'ffd23c'); M.b(-14, 14, 13.4, 17, -14.8, -13, 'b02530'); M.m(17, 18.4, 0, 23, -12, -9.6, 'ffd23c'); M.m(16.6, 18.8, 23, 25, -12.4, -9.2, 'ff9a3c'); M.b(-1.4, 1.4, 34, 38, -7, -5, 'ff5d8f'); M.m(1.2, 5, 35, 37.4, -6.8, -5.2, 'ff5d8f')
    M.text(-13, 13, 13.7, 16.7, -14.95, 'TODAY: PIE FIGHT!', 'fff2b0', 32); [M.b(x - .35, x + .35, 16.9, 17.5, -15.3, -14.95, 'fff2b0' if x % 4 else 'ff5d8f', mat='N') for x in range(-14, 15, 2)]; [M.b(x - .35, x + .35, 13.1, 13.6, -15.0, -14.6, 'fff2b0', mat='N') for x in range(-13, 14, 2)]
    for s in (1, -1):
        [M.b(17.2 * s, 18.6 * s, 1 + i * 2.8, 2.4 + i * 2.8, -12.2, -9.4, 'ff5d8f' if i % 2 else WHITE) for i in range(8)]; M.b(10.6 * s, 13.2 * s, 5, 11, -13.6, -13.2, 'ffd23c'); M.b(10.9 * s, 12.9 * s, 5.3, 10.7, -13.7, -13.5, '6fd6e8' if s > 0 else 'b48cff', mat='S'); M.b(11.3 * s, 12.5 * s, 7.6, 9.4, -13.8, -13.6, 'ffe0b8'); M.b(11.2 * s, 12.6 * s, 9.2, 10, -13.85, -13.6, '4a2a1a'); M.b(11.4 * s, 12.4 * s, 5.8, 7.6, -13.8, -13.6, 'e8343c')
        for z in (-6, 0, 6): M.b(17 * s, 17.3 * s, 5.5, 14.5, z - 1.8, z + 1.8, 'ffd23c'); M.b(17.2 * s, 17.45 * s, 6, 14, z - 1.4, z + 1.4, '3a1f6b'); M.b(17.4 * s, 17.6 * s, 9.8, 10.2, z - 1.4, z + 1.4, 'ffd23c'); M.b(17.4 * s, 17.6 * s, 6, 14, z - .15, z + .15, 'ffd23c')
        M.b(3.2 * s, 5.8 * s, 30.8, 31.5, -9, -7.8, 'c2451f'); M.b(3 * s, 3.7 * s, 28, 28.7, -9, -8.7, WHITE, mat='N'); M.b(5.6 * s, 6.2 * s, 1, 4, -14.8, -14.2, GOLD, mat='S'); M.b(5.5 * s, 6.3 * s, 4, 4.5, -14.9, -14.1, GOLD, mat='S')
    M.b(-5.8, -5.5, 3.2, 3.6, -14.6, -14.4, 'e8343c'); M.b(-3, 3, .75, .95, -15.2, -11.2, 'e8343c'); M.b(-.15, .15, 1.6, 11, -12.2, -11.9, GOLD); M.m(.5, .9, 5, 7, -12.3, -12, GOLD, mat='S'); [M.m(.6, 3.6, y, y + .2, -12.15, -11.95, GOLD) for y in (3, 9.2)]; [M.b(-16 + i * 2.6, -14.8 + i * 2.6, 20, 20.9, -11.25, -10.9, 'ffd23c' if i % 2 else 'd9503f') for i in range(13) if i in (0, 1, 11, 12)]


@ex('CupcakeShop')
def cupcake(M, R):
    C = ('ffd23c', '6fd6e8', '7ed348', 'ffffff', 'ff5d6a', 'c77dff')
    for i, r in enumerate((13.5, 13, 11, 8.4, 5.4)):
        y = 12.4 + i * 2.7
        for k in range(12 - i): a = (k + R.random() * .6) * 6.283 / (12 - i); X, Z = math.sin(a), math.cos(a); m = max(abs(X), abs(Z)); q = r * (1 if m > .9 else .84) ; x, z = (math.copysign(q, X), Z * q) if abs(X) > abs(Z) else (X * q, math.copysign(q, Z)); (y > 15 or z > -8 or abs(x) > 7.5) and M.b(x - .55, x + .55, y + .9, y + 1.35, z - .25, z + .25, C[(k + i) % 6], M.joint('sp%d_%d' % (i, k), (x, y + 1, z), rz=R.uniform(-40, 40), ry=90 if abs(X) > abs(Z) else 0))
    for i in range(4):
        r = 9 + i * .9
        for k in range(-3, 4): M.b(k * 1.5 - .3, k * 1.5 + .3, .6 + i * 3, 3.6 + i * 3, r - .1, r + .35, 'b9682a'); M.m(r - .1, r + .35, .6 + i * 3, 3.6 + i * 3, k * 1.5 - .3, k * 1.5 + .3, 'b9682a')
    M.b(-.8, .4, 29.6, 30.4, -2.4, -1.9, WHITE); M.b(-1.3, -.8, 1, 8, -11.5, -11.2, 'a83f5a'); [M.b(-1.8 + d, .2 + d, y, y + 2, -11.45, -11.25, 'd8738c') for d in (-.2, 1.4) for y in (1.2, 5)]; M.b(-.9, .9, 6.2, 7.8, -11.55, -11.3, GLS, mat='S')
    for x in (-5.4, 5.4): M.b(x - 1.7, x + 1.7, 3.2, 3.7, -11.2, -8, 'fff0d8'); M.b(x - 1.7, x + 1.7, 6.9, 7.4, -10.8, -8, 'fff0d8'); M.b(x - .12, x + .12, 3.6, 7, -10.6, -10.3, 'fff0d8'); M.b(x - 1.4, x + 1.4, 5.2, 5.4, -10.6, -10.3, 'fff0d8'); [M.b(x + d - .35, x + d + .35, 3.7, 4.2, -10.9, -10.4, 'c98442') or M.b(x + d - .42, x + d + .42, 4.2, 4.7, -11, -10.35, c) for d, c in ((-.8, 'ff8fb8'), (.8, '8fe0d0'))]
    [M.b(-6.6 + i * 1.32, -5.28 + i * 1.32, 8.9, 9.5, -14.6, -11, WHITE if i % 2 else 'ff5d8f') for i in range(10)]; M.b(-6.8, 6.8, 12.4, 12.9, -13.9, -11, 'fff0d8'); M.b(-3.6, 3.6, 0, .5, -13.4, -11, 'fff0d8')


@ex('NoodleBar')
def noodle(M, R):
    for i, x in enumerate((-7, -3.5, 0, 3.5, 7)): M.cyl('y', (x, 1.2, -5.6), .3, 1.8, CHR); M.cyl('y', (x, 2.75, -5.6), .2, 1.5, 'c23a48'); i % 2 or (M.cyl('y', (x, 4.4, -3.7), .5, 1.1, WHITE), M.cyl('y', (x, 4.62, -3.7), .12, .95, 'ffd98a'), M.b(x - .3, x + .1, 4.6, 4.75, -3.9, -3.6, 'ff8f8a'), M.b(x + .1, x + .35, 4.6, 4.78, -3.6, -3.3, '7ed348'))
    [M.b(x - .04, x + .04, 4.2, 5.2, -3.2, -3.1, 'c98442') for x in (-5.4, -5.2, 1.6, 1.8)]; [M.b(-8.5 + i * 2.1, -7.5 + i * 2.1, 9, 9.3 + (i % 3) * .5, 1.4, 1.9, ('e8343c', 'ffd23c', '7ed348', '3fe8ff')[i % 4]) for i in range(9)]; M.b(-9, 9, 8.8, 9, 1.2, 2, 'c98442')
    M.b(-6, -3, 4.2, 5.6, -1, 1, CHR, mat='S'); M.b(-5.7, -3.3, 5.5, 5.8, -.8, .8, '3a3f4a', mat='S'); M.b(1, 4, 1, 4, -1, 1.6, '6b7280'); M.cyl('y', (2.5, 4.8, .2), 1.6, 2, CHR); M.b(5.4, 6.6, 4.2, 6, -.4, .6, 'fff0f0'); M.b(5.5, 6.5, 6, 7, -.35, .55, 'ffc79a'); M.b(5.3, 6.7, 6.9, 8, -.5, .7, WHITE)
    for i in range(6): M.b(-9 + i * 3.2, -6.4 + i * 3.2, 10.6 + 0, 11.9, -6.95, -6.75, 'e8343c' if i % 2 else 'fff0d8', mat='S')
    for s in (1, -1): [M.b(9.95 * s, 10.15 * s, 2 + i * 2.4, 2.2 + i * 2.4, -4.8, 1.8, 'ff4fd0' if i % 2 else '3fe8ff', mat='N') for i in range(4)]; M.b(9.9 * s, 10.3 * s, 8, 11, 3, 6.4, '232a52'); [M.b(10.2 * s, 10.4 * s, 8.4 + i * .6, 8.6 + i * .6, 3.3, 6.1, '5a63a0') for i in range(4)]
    [M.b(-9 + i * 2.6, -7 + i * 2.6, 1.3, 3.3, -4.15, -4, '5b468c') for i in range(7)]; M.b(-9.2, 9.2, 4.1, 4.35, -4.8, -4.5, shade('c98442', .75)); [M.b(x - .7, x + .7, 15.9, 17.3, -6.2, -5.9, 'ffd23c') for x in (-2, 0, 2)]; [M.b(x - .8, x + .8, 18, 18.5, z - .5, z + .5, c) for x, z, c in ((-2.4, -1, 'ff8f8a'), (0, 2, WHITE), (2.6, 2.4, '7ed348'), (-2, 2.4, '7ed348'))]; M.b(-.5, .5, 18.1, 18.6, 1.6, 2.4, 'ffb02e')


# ------------------------------------------------------------------ nature and transport
@ex('Volcano')
def volcano(M, R):
    rr = (52, 46, 40, 34, 28, 22.5, 18, 14); C = ('5a4038', '4a332d', '6b4c42')
    with base(M):
        for i, r in enumerate(rr):                              # broken edges: boulders on the steps, so it is a mountain and not a cake
            for k in range(8 if i < 5 else 5):
                a = (k + R.random() * .8) * 6.283 / (8 if i < 5 else 5); X, Z = math.sin(a), math.cos(a); q = r * .8 + 1.5; x, z = X * q / max(abs(X), abs(Z), .78), Z * q / max(abs(X), abs(Z), .78); w = R.uniform(2.2, 4.6) * (1 - i * .06); h = R.uniform(2, 4.8)
                if min(abs(x - v) for v in (-6 * (1 - i / 9), 8 * (1 - i / 9), 0)) < w + 3.5: continue
                M.b(x - w, x + w, i * 7 - .5, i * 7 + 2 + h, z - w * .9, z + w * .9, shade(C[(i + k) % 3], R.choice((.88, 1.12))), M.joint('bo%d_%d' % (i, k), (x, i * 7, z), ry=R.uniform(-25, 25)))
        for k in range(9): a = k * .698; M.b(math.sin(a) * 10.6 - 1.8, math.sin(a) * 10.6 + 1.8, 55, 57.4 + (k % 3), math.cos(a) * 10.6 - 1.8, math.cos(a) * 10.6 + 1.8, C[k % 3])
        for a in (0, 1, 2):                                     # lava falls down the front of every step, brighter core
            for i, r in enumerate(rr):
                x = (-6, 8, 0)[a] * (1 - i / 9)
                if a == 1 and i > 6: continue
                w = 1 + (7 - i) * .16; M.b(x - w, x + w, i * 7 + .4, i * 7 + 7.5, *((-r - .7, -r + 4) if a < 2 else (r - 4, r + .7)), 'ffc23a', mat='N')
        M.b(-9, -3, 0, .6, -58, -51, 'ff8a2a'); M.b(5, 11, 0, .6, -56, -51, 'ff8a2a')
    for i, r in enumerate(rr[:4]):
        for k in range(10): x = R.uniform(-r * .55, r * .55); y = i * 7 + R.uniform(1, 5.6); (abs(x + 6) > 5 and abs(x - 8) > 5) and M.b(x - 1.4, x + 1.4, y, y + .9, -r - .16, -r + .2, shade(C[i % 3], R.choice((.8, 1.2)))); z = R.uniform(-r * .55, r * .55); M.m(r - .2, r + .16, y, y + .9, z - 1.4, z + 1.4, shade(C[i % 3], R.choice((.8, 1.2))))


@ex('Cliff')
def cliff(M, R):
    S = ('8a7f74', '9a8f82', '7a7066')
    for i, (y0, y1, d) in enumerate(((0, 16, 0), (16, 34, 5), (34, 54, 11))):
        with base(M):
            for k in range(6): x = -36 + k * 13 + R.uniform(-3, 3); w = R.uniform(2.5, 5); h = R.uniform(.25, .7) * (y1 - y0); M.b(x - w, x + w, y0, y0 + h, d - R.uniform(1.5, 5.6), d + 2, shade(S[(i + k) % 3], R.choice((.9, 1.08))))
            for k in range(3): x = R.uniform(-34, 34); w = R.uniform(2, 4); M.b(x - w, x + w, y1 - R.uniform(3, 6), y1 + .3, d - 1.1, d + 1, '5fae4c')
        for k in range(14): x = R.uniform(-38, 38); y = R.uniform(y0 + 1, y1 - 3); w = R.uniform(.8, 2.4); M.b(x - w, x + w, y, y + R.uniform(.5, 1.3), d - .35, d + .3, shade(S[i], R.choice((.84, 1.15))))
        for k in range(9): x = R.uniform(-38, 38); h = R.uniform(1.5, 5); M.b(x - .3, x + .3, y1 - h, y1 + .4, d - 1.35, d - .9, '4c9640' if k % 2 else '74c25e'); x = R.uniform(-38, 38); M.b(x - .7, x + .7, y1 + 1.5, y1 + 2.4, d + .2, d + 1.4, '74c25e'); k % 3 or M.b(x - .3, x + .3, y1 + 2.3, y1 + 2.9, d + .5, d + 1.1, ('ffd23c', WHITE, 'ff8fb0')[k // 3])


@ex('HoverTrain')
def train(M, R):
    with base(M):                                              # it drives: all base
        for s in (1, -1):
            M.b(-17.4, 17.4, 34.6, 35, *sorted((4 * s, 4.3 * s)), 'c3cdf0'); M.b(-17.4, 17.4, 31.5, 31.9, *sorted((4 * s, 4.3 * s)), 'c3cdf0'); M.b(-18, 18, 29.3, 30.1, *sorted((4 * s, 4.16 * s)), '3a4270')
            for x in (-9, 9): M.b(x - 1.6, x + 1.6, 29.6, 35.2, *sorted((4.1 * s, 4.34 * s)), 'cfd8f4'); M.b(x - .06, x + .06, 29.6, 35.2, *sorted((4.3 * s, 4.38 * s)), '3a4270'); [M.b(x + d - .55, x + d + .55, 32, 34.6, *sorted((4.3 * s, 4.4 * s)), '1f3a66', mat='S') for d in (-.8, .8)]; M.b(x - .5, x + .5, 35.3, 35.6, *sorted((4.1 * s, 4.36 * s)), '7dff6a', mat='N')
            for i, x in enumerate((-15, -4.2, -2, 2.4, 4.4, 14.6)): M.b(x - .5, x + .5, 32.1, 33.4, *sorted((4.14 * s, 4.24 * s)), ('ff8a5a', '6fd6e8', 'ffd23c', 'b48cff')[i % 4], mat='S'); M.b(x - .35, x + .35, 33.4, 34.1, *sorted((4.14 * s, 4.24 * s)), ('ffc79a', '8a5a3c', 'ffe0b8')[i % 3], mat='S')
        for s in (1, -1): a = lambda u, v: sorted((u * s, v * s)); M.b(*a(18, 20.4), 33, 34.8, -3, 3, 'e6ecff'); M.b(*a(18, 20), 33.2, 35.4, -2.5, 2.5, '1f3a66', mat='S'); M.b(*a(20.8, 21.3), 30.4, 31.2, -3.2, -1.8, 'fff6d0' if s > 0 else 'ff4a5a', mat='N'); M.b(*a(20.8, 21.3), 30.4, 31.2, 1.8, 3.2, 'fff6d0' if s > 0 else 'ff4a5a', mat='N'); M.b(*a(23.2, 23.7), 30.2, 30.8, -2.4, 2.4, '3fe8ff', mat='N')
        for x in (-11, -3.5, 4, 11.5): M.b(x - 1.6, x + 1.6, 36.8, 37.5, -1.8, 1.8, '5a63a0'); [M.b(x - 1.3 + i * .8, x - .9 + i * .8, 37.5, 37.65, -1.5, 1.5, '232a52') for i in range(4)]
        [M.b(x - 1.5, x + 1.5, 28.5, 29.1, -2, 2, '3a4270') or M.b(x - 1.2, x + 1.2, 28.42, 28.6, -1.6, 1.6, '3fe8ff', mat='N') for x in (-13, 0, 13)]
@ex('HoverRail')
def rail(M, R):
    for s in (1, -1): [M.b(x - .3, x + .3, 25.9, 28.1, *sorted((2.9 * s, 3.3 * s)), '5a63a0') for x in range(-24, 25, 4)]; M.b(-2.2, 2.2, 5, 20, *sorted((1.55 * s, 1.75 * s)), '3a4270'); M.b(-.3, .3, 6, 19, *sorted((1.7 * s, 1.9 * s)), '3fe8ff', mat='N'); M.b(1.9 * s, 2.3 * s, 2, 23, -.4, .4, '5a63a0'); M.b(3.1 * s, 4.1 * s, 21.4, 23.2, -1.6, 1.6, '3a4270'); [M.b((2.1 + i * .7) * s, (2.9 + i * .7) * s, 20.2 + i * .9, 23 + i * .3, -1.4, 1.4, '3a4270') for i in range(3)]
    [M.b(-2.15, 2.15, y, y + .3, -1.75, 1.75, '5a63a0') for y in (4.6, 9.8, 15, 20.2)]; octo(M, 4.15, .7, .95, 'ff4fd0', mat='N')


@ex('Billboard')
def board(M, R):
    M.b(-11.3, 11.3, 23.8, 24.4, -1, 1, IRON); M.b(-11.3, 11.3, 11.7, 12.2, -1, 1, IRON); M.m(10.9, 11.4, 11.7, 24.4, -1, 1, IRON); [M.m(5.1, 5.9, y, y + .25, -.8, .8, IRON) for y in (2, 4, 6, 8, 10)]; M.m(4.4, 6.6, 0, .8, -1.2, 1.2, '8a8f9c'); [M.b(x - .08, x + .08, 11.6, 13.6, -2.6, -2.45, IRON) for x in range(-11, 12, 2)]; M.b(-11, 11, 13.4, 13.6, -2.65, -2.45, IRON); [M.b(-11 + i * .8, -10.6 + i * .8, 11.68, 11.76, -2.5, -.1, '6b7280') for i in range(28)]
    for i in range(6): M.b(5.2, 5.8, 1 + i * 1.8, 1.2 + i * 1.8, -1, -.5, CHR, mat='S')
    [M.b(-9.6 + i * 1.6, -9 + i * 1.6, 13.2, 13.8, -1.12, -.95, 'ffd23c', mat='S') for i in range(13)]; M.b(-10.8, 10.8, 24.4, 24.6, -.3, .3, 'ffd23c')
