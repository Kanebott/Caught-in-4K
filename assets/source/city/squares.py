"""Town gates in carved stone and the bigger things of squares and parks."""
import math
import numpy as np
from arch import Build, Face
from props import start, disc, curve, TAU
from houses import CORNICE, BAND
from blocks import masonry
GATES = dict(GateHomes=('b06a4c', 'dccdb0', 'HOMES'), GateHarbor=('8f9ca4', 'd9dcd8', 'HARBOR'), GateDock=('a8674a', 'd8c4a2', 'TRADE DOCK'), GateCape=('c9b391', 'efe3c8', 'CAPE CITY'), GateToon=('d99a94', 'f4e6d2', 'TOON TOWN'), GateWilds=('7f8272', 'b3b09c', 'MONSTER WILDS'), GateHaunted=('5c5862', '8c8692', 'HAUNTED SIDE'), GateNeon=('6f7d8c', 'b9c2ca', 'NEON FUTURE'))
def gate():
    """triumphal arch over the street: two rusticated piers with niches, one wide segment arch, frieze with the name, cornice; 32.8 studs stay free between the piers"""
    B = Build('Gate', 9, dict(Wall='Stone', Trim='Stone', Base='Rock')); B.colours = dict(Wall='c9b391', Trim='efe3c8', Base='b8a68a'); W, D = 23.4, 3.; B.size = (47.2, 42., 7.2)
    n = 18; arc = [(16.5 * math.cos(math.pi - math.pi * i / n), 17.5 + 8.6 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for s in (1, -1): a, b = sorted((s * 16.5, s * W)); B.box('Base', a, b, 0, 7, -D, D, None, 'd'); B.box('Trim', a - .35, b + .35, 0, 1.2, -D - .35, D + .35, None, 'd'); B.box('Trim', a - .3, b + .3, 7, 7.8, -D - .3, D + .3)
    for z, k in ((-D, -1), (D, 1)):
        for s in (1, -1): a, b = sorted((s * 16.5, s * W)); B.poly('Wall', [(a, 7.8, z), (b, 7.8, z), (b, 17.5, z), (a, 17.5, z)], (0, 0, k)); B.poly('Wall', [(a, 17.5, z), (b, 17.5, z), (b, 28, z), (a, 28, z)], (0, 0, k))
        for p, q in zip(arc, arc[1:]): B.poly('Wall', [(p[0], p[1], z), (q[0], q[1], z), (q[0], 28, z), (p[0], 28, z)], (0, 0, k))
        F = Face(B, 'f' if k < 0 else 'b', W, D)
        for i in range(n + 1):                                       # arch stones, the key stone bigger
            t = math.pi * (i + .0) / n; w = .47 / n * math.pi; o = 2.0 if i != n // 2 else 2.9; e = .5 if i != n // 2 else .9
            if 0 < i < n: P = [(16.5 * math.cos(math.pi - u) * (1 + q / 16.5), 17.5 + 8.6 * math.sin(u) * (1 + q / 8.6)) for u, q in ((t - w, 0), (t + w, 0), (t + w, o), (t - w, o))]; B.poly('Trim', [(x, y, z + k * e) for x, y in P], (0, 0, k)); [B.poly('Trim', [(p[0], p[1], z), (q[0], q[1], z), (q[0], q[1], z + k * e), (p[0], p[1], z + k * e)], ((p[0] + q[0]) / 2 - sum(c[0] for c in P) / 4, (p[1] + q[1]) / 2 - sum(c[1] for c in P) / 4, 0)) for p, q in zip(P, P[1:] + P[:1])]
        for s in (1, -1):
            F.box('Trim', *sorted((s * 16.6, s * 17.9)), 7.8, 27.4, 0, .5, None, 'bd'); F.box('Trim', *sorted((s * 22.1, s * 23.4)), 7.8, 27.4, 0, .5, None, 'bd'); F.lantern(s * 20, 11.5, 1.2, light=True); F.box('Bits', *sorted((s * 19.3, s * 20.7)), 14.6, 24, 0, .12, 'bluedoor', 'b'); F.box('Bits', *sorted((s * 19., s * 21.)), 24, 24.25, 0, .5, 'iron', 'b'); F.pot(*sorted((s * 18.4, s * 21.6)), 8.2, 1.2, 'terracotta', .4); F.ivy(*sorted((s * 18.2, s * 21.8)), 9., 4.2, 0, 1.6)
        F.box('Bits', -16.4, 16.4, 28.4, 33.1, .02, .22, 'charcoal', 'b')
    for p, q in zip(arc, arc[1:]): B.poly('Trim', [(p[0], p[1], -D), (q[0], q[1], -D), (q[0], q[1], D), (p[0], p[1], D)], (-(p[0] + q[0]) / 2, 14 - (p[1] + q[1]) / 2, 0))
    for s in (1, -1): B.poly('Wall', [(s * 16.5, 7.8, -D), (s * 16.5, 7.8, D), (s * 16.5, 17.5, D), (s * 16.5, 17.5, -D)], (-s, 0, 0)); B.poly('Wall', [(s * W, 7.8, -D), (s * W, 7.8, D), (s * W, 28, D), (s * W, 28, -D)], (s, 0, 0))
    B.box('Wall', -W, W, 28, 34, -D, D, None, 'd'); P = [(-W, -D), (W, -D), (W, D), (-W, D), (-W, -D)]; P = P[::-1]; B.sweep('Trim', P, [(o, 27.4 + v) for o, v in BAND], ends=False); B.sweep('Trim', P, [(o * 1.1, 34.2 + v * 1.1) for o, v in CORNICE], ends=False); B.box('Trim', -W + .5, W - .5, 36, 37.4, -D + .4, D - .4, None, 'd'); B.box('Trim', -9, 9, 37.4, 40.4, -2, 2, None, 'd'); B.box('Trim', -9.6, 9.6, 40.4, 41.1, -2.5, 2.5)
    for s in (1, -1): B.lathe('Trim', [(1.5, 37.4), (1.5, 38.2), (.7, 38.6), (1.7, 40.2), (1.5, 41.2), (.2, 42)], (s * 20, 0, 0), 12, None); B.hull.append(((s * 20, 14, 0), (7.2, 28, 6.4), 'f'))
    B.hull.append(((0, 31.5, 0), (47, 7, 6.4), 'f')); return B
def picnic():
    B = start('PicnicTable', (6., 3., 5.8)); [B.box('Bits', -3, 3, 2.75, 2.92, -1.3 + i * .53, -.82 + i * .53, 'oak') for i in range(5)]; [B.box('Bits', -3, 3, 1.55, 1.72, s * 2.35 + o - .24, s * 2.35 + o + .24, 'oak') for s in (1, -1) for o in (-.27, .27)]
    for x in (-2.1, 2.1): B.box('Bits', x - .1, x + .1, 1.35, 1.55, -2.8, 2.8, 'walnut'); B.box('Bits', x - .1, x + .1, 2.55, 2.75, -1.3, 1.3, 'walnut'); [B.rod('Bits', (x, 0, s * 2.0), (x, 2.7, s * .7), .13, 'walnut', 5) for s in (1, -1)]
    return B
def gazebo():
    """iron park pavilion: stone floor, eight columns, curved copper roof"""
    B = start('Gazebo', (16.8, 13.4, 16.8)); n = 8; o = math.pi / 8; B.lathe('Trim', [(0, 0), (8.2, 0), (8.2, .35), (7.8, .4), (7.8, .75), (0, .75)], (0, 0, 0), 24, None)
    P = [(6.8 * math.cos(TAU * i / n + o), 6.8 * math.sin(TAU * i / n + o)) for i in range(n)]
    for i, (x, z) in enumerate(P):
        B.lathe('Bits', [(.42, .75), (.42, 1.1), (.2, 1.4), (.15, 7.6), (.34, 8.), (.34, 8.3)], (x, 0, z), 8, 'iron'); u, v = P[(i + 1) % n]; B.rod('Bits', (x, 8.2, z), (u, 8.2, v), .16, 'iron', 5); B.rod('Bits', (x, 7.3, z), (u, 7.3, v), .07, 'iron', 4); [B.rod('Bits', (x + (u - x) * t, 7.3, z + (v - z) * t), (x + (u - x) * t, 8.2, z + (v - z) * t), .04, 'iron', 4) for t in np.linspace(.1, .9, 7)]
        if i not in (1, 5): B.rod('Bits', (x, 3.6, z), (u, 3.6, v), .09, 'iron', 4); B.rod('Bits', (x, 1.3, z), (u, 1.3, v), .06, 'iron', 4); [B.rod('Bits', (x + (u - x) * t, 1.3, z + (v - z) * t), (x + (u - x) * t, 3.6, z + (v - z) * t), .04, 'iron', 4) for t in np.linspace(.1, .9, 9)]
        B.hull.append(((x, 4, z), (.8, 8, .8), 'f'))
    B.lathe('Bits', [(8.1, 8.2), (8.1, 8.45), (6.4, 9.3), (4.2, 10.7), (2., 12.0), (.5, 12.6), (.3, 13), (.45, 13.3), (.05, 13.9)], (0, 0, 0), 16, 'copper'); B.lathe('Bits', [(0, 8.6), (8., 8.3)], (0, 0, 0), 16, 'cream'); B.box('Lit', -.3, .3, 7.2, 8., -.3, .3, 'lamp'); B.rod('Bits', (0, 8, 0), (0, 8.6, 0), .05, 'iron'); B.lights.append((0, 7, 0, 22)); B.hull.append(((0, .38, 0), (14.5, .75, 14.5), 'f')); return B
def fountain():
    B = start('Fountain', (12., 5.8, 12.)); B.lathe('Trim', [(6., 0), (6., .5), (5.6, .6), (5.6, 1.6), (6., 1.8), (6., 2.1), (5.1, 2.1), (5.1, .9), (0, .9)], (0, 0, 0), 28, None); B.lathe('Trim', [(1.5, .9), (1.5, 1.3), (.6, 1.6), (.5, 3.), (2.9, 3.7), (3., 4.), (2.6, 4.), (.4, 3.7), (.35, 4.7), (1.2, 5.1), (1.25, 5.3), (.2, 5.25), (.25, 5.8), (.05, 6.1)], (0, 0, 0), 20, None)
    B.poly('Glass', [(5.1 * math.cos(TAU * i / 20), 1.75, 5.1 * math.sin(TAU * i / 20)) for i in range(20)], (0, 1, 0), 'black'); B.poly('Glass', [(2.6 * math.cos(TAU * i / 14), 3.9, 2.6 * math.sin(TAU * i / 14)) for i in range(14)], (0, 1, 0), 'black'); B.hull += [((0, 1.05, 0), (8.6, 2.1, 11.6), 'f'), ((0, 1.05, 0), (11.6, 2.1, 8.6), 'f'), ((0, 3, 0), (2, 6, 2), 'f')]; return B
def newsstand():
    B = start('NewsStand', (8., 9.6, 5.2)); B.box('Bits', -3.9, 3.9, 0, .3, -1.6, 2.5, 'charcoal', 'd'); B.box('Bits', -3.9, 3.9, .3, 8., 2.2, 2.5, 'greendoor', 'd'); [B.box('Bits', s * 3.75 - .15, s * 3.75 + .15, .3, 8., -1.2, 2.2, 'greendoor', 'd') for s in (1, -1)]; B.box('Bits', -3.9, 3.9, .3, 3.2, -1.3, -1., 'greendoor', 'd'); B.box('Bits', -4., 4., 3.2, 3.4, -1.9, .2, 'oak'); B.box('Bits', -4.1, 4.1, 8., 8.4, -1.6, 2.6, 'charcoal'); B.box('Bits', -3.7, 3.7, 8.5, 9.6, -1.6, -1.3, 'greendoor'); B.box('Lit', -3.4, 3.4, 7.8, 7.95, -.6, 0, 'lamp', 'u')
    for r in range(3): [B.box('Bits', -3.3 + i * .95, -2.5 + i * .95, 3.7 + r * 1.35, 4.8 + r * 1.35, 2.05 - r * .05, 2.15, ('poster', 'cream', 'poster2', 'white', 'bluedoor')[(i + r * 2) % 5]) for i in range(7)]
    [B.box('Bits', -3.4 + i * 1.2, -2.5 + i * 1.2, 3.4, 3.6 + (i % 3) * .12, -1.7, -.6, ('white', 'cream', 'grey')[i % 3]) for i in range(6)]; F = Face(B, 'f', 4., 1.6); F.awning(-4, 4, 8.1, 2.4, 1.2, 'greendoor'); B.texts.append((0, 9.05, -1.68, 6.8, .9, 'NEWS', 'ffffff', 'f')); B.lights.append((0, 7, -.6, 14)); return B
def subway():
    """stairs down between stone walls with iron rails, green lamp globes and the sign over the way in"""
    B = start('Subway', (12.2, 12., 18.)); [B.box('Trim', s * 5.4 - .5, s * 5.4 + .5, 0, 1.6, -5, 8.6, None, 'd') for s in (1, -1)]; B.box('Trim', -5.9, 5.9, 0, 1.6, 7.6, 8.6, None, 'd'); [B.box('Trim', -4.9, 4.9, .02, .06 + .0 * i, -4.8 + i * 1.2, -3.7 + i * 1.2, None, 'd') for i in range(4)]
    B.poly('Bits', [(-4.9, .08, 0), (4.9, .08, 0), (4.9, .08, 7.6), (-4.9, .08, 7.6)], (0, 1, 0), 'black'); [B.box('Bits', -4.9, 4.9, .09, .12, .2 + i * .9, .35 + i * .9, 'zinc', 'd') for i in range(6)]
    for s in (1, -1):
        F = Face(B, 'l' if s < 0 else 'r', 5.4, 6.8, 0, 1.8); F.railing(-6.6, 6.6, 1.6, -.5, -.5, 2.6, .6, False, False); B.lathe('Bits', [(.42, 0), (.42, 1.9), (.2, 2.2), (.16, 9.2), (.3, 9.4)], (s * 5.4, 0, -4.8), 8, 'signgreen'); B.lathe('Lit', [(.1, 9.4), (.62, 9.8), (.75, 10.3), (.62, 10.8), (.05, 11.05)], (s * 5.4, 0, -4.8), 12, 'lamp'); B.hull.append(((s * 5.4, 2.1, 1.8), (1.1, 4.2, 13.6), 'f'))
    B.box('Bits', -5.2, 5.2, 7.2, 9.2, -5., -4.6, 'signgreen'); B.box('Bits', -5.2, 5.2, 7.1, 7.2, -5.1, -4.5, 'iron'); B.texts += [(0, 8.2, -5.08, 9.6, 1.7, 'SUBWAY', 'ffffff', 'f'), (0, 8.2, -4.52, 9.6, 1.7, 'SUBWAY', 'ffffff', 'b')]; B.lights.append((0, 8, -5.6, 18)); B.hull.append(((0, 2.1, 8.1), (11.8, 4.2, 1.1), 'f')); return B
TOWN = dict(PicnicTable=picnic, Gazebo=gazebo, Fountain=fountain, NewsStand=newsstand, Subway=subway)
