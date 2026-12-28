"""Eggs (two halves that fit along a zigzag crack), egg stand, fusion machine, leaderboard frame, subway platform. Same colours as the pets."""
import math
import numpy as np
from soft import *
from pets import star, horn
UP, LOW, MID = (2.1, 3.5, 2.1), (2.1, 2.5, 2.1), 2.5; TEETH = 9
def surf(a, y, k=1.):
    """point of the egg skin at angle a and height y above its widest place"""
    r = UP if y >= 0 else LOW; c = math.sqrt(max(0, 1 - (y / r[1]) ** 2)) * k; return np.array((r[0] * c * math.cos(a), MID + y * k, r[2] * c * math.sin(a))), np.array((c * math.cos(a) / r[0], y / r[1] ** 2, c * math.sin(a) / r[2]))
def zig(a): u = (a / (2 * math.pi) * TEETH) % 1; return .42 * (1 - 4 * abs(u - .5)) * .5
def half(name, top, bands, inner='yellow', deco=None):
    """bands = [(from height, colour)] bottom to top"""
    t = Toy(name); n = TEETH * 6; e = [y for y, _ in bands] + [3.5]
    for (y0, col), y1 in zip(bands, e[1:]):
        lo, hi = (max(y0, -.21), y1) if top else (y0, min(y1, .21))
        if hi <= lo: continue
        m = max(1, int((hi - lo) / .4) + (hi > 3 or lo < -2) * 2); V, N, F = [], [], []
        for i in range(m + 1):
            for j in range(n + 1):
                a = 2 * math.pi * j / n; u = [math.asin(max(-1, min(1, v / (UP if top else LOW)[1]))) for v in (lo, hi)]; y = (UP if top else LOW)[1] * math.sin(u[0] + (u[1] - u[0]) * i / m); y = max(y, zig(a)) if top else min(y, zig(a)); y = min(3.495, max(-2.495, y)); p, q = surf(a, y); V.append(p); N.append(q / np.linalg.norm(q))
        for i in range(m):
            for j in range(n):
                q = i * (n + 1) + j; A, B, C_, D = q, q + 1, q + n + 2, q + n + 1; [F.append(f) for f in ((A, C_, B), (A, D, C_)) if np.linalg.norm(np.cross(np.subtract(V[f[1]], V[f[0]]), np.subtract(V[f[2]], V[f[0]]))) > 1e-5]
        if F: t.add(col, V, N, F)
    V, N, F = [], [], []; m = 7                                                       # the glowing inside
    for i in range(m + 1):
        for j in range(n + 1): a = 2 * math.pi * j / n; z = zig(a); y = z + ((3.4 if top else -2.4) - z) * i / m; k = 1 if i == 0 else .93; p, q = surf(a, y, k); V.append(p); N.append(-q / np.linalg.norm(q))
    for i in range(m):
        for j in range(n): q = i * (n + 1) + j; A, B, C_, D = q, q + 1, q + n + 2, q + n + 1; F += [(A, B, C_), (A, C_, D)] if top else [(A, C_, B), (A, D, C_)]
    t.add(inner, V, N, F); t.head = ((0, MID, 0), UP if top else LOW)
    if deco: deco(t, top)
    return t
def spots(col, rows, r=.42, back=None):
    def d(t, top):
        for p, n, o, s in rows:
            if (p > 0) != top: continue
            for i in range(n): t.disc(col[i % len(col)], o + 360 * i / n, p, r * s, r * s, .07, -.01, n=12)
    return d
def streetD(t, top): spots(['white', 'gold'], [(26, 6, 0, 1.), (58, 4, 45, .8), (-30, 6, 30, 1.), (-62, 4, 0, .7)], .46)(t, top)
def neonD(t, top):
    for i in range(6):
        a = 60 * i + 10
        if top: p, R = t.on(a, 34, .02); t.slab('cyan' if i % 2 else 'magenta', [(-.5, 0), (0, .5), (.5, 0), (0, -.5)], 0, .07, p, R); p, R = t.on(a + 30, 62, .02); t.ball('yellow', p, .14)
        else: p, R = t.on(a + 30, -34, .02); t.slab('magenta' if i % 2 else 'cyan', [(-.38, -.38), (.38, -.38), (.38, .38), (-.38, .38)], 0, .07, p, R)
def monsterD(t, top):
    if top:
        [horn(t, 'bone', t.on(a, 52, -.1)[0], t.on(a, 58, 1.0)[0], .36, .04, 10) for a in (70, -70)]
        for a, p, r in ((0, 22, .62), (128, 34, .44), (-126, 26, .5)): t.disc('eyew', a, p, r, r, .16, 0, n=16); t.disc('irisr' if a else 'irisy', a, p, r * .66, r * .66, .1, .1, n=14); t.disc('eyek', a, p, r * .22, r * .55, .08, .17, n=10); t.disc('eyew', a, p, r * .18, r * .18, .05, .24, r * .3, r * .35, n=6)
    else:
        spots(['lime'], [(-26, 5, 20, .9), (-52, 5, 55, .7)], .42)(t, top); [horn(t, 'white', t.on(a, -8, -.02)[0], t.on(a, -24, .18)[0], .17, .02, 6) for a in (-26, -9, 9, 26)]
def desertD(t, top):
    if top:
        for i in range(6): p, R = t.on(60 * i, 22, .0); t.ball('teal' if i % 2 else 'red', p, (.3, .36, .14), R, 10)
        p, R = t.on(0, 52, .04); t.slab('gold', star(.62, .3, 8), 0, .08, p, R); [t.slab('gold', star(.5, .24, 8), 0, .08, *t.on(a, 52, .04)) for a in (90, 180, 270)]
    else: [t.slab('gold', [(-.45, -.35), (.45, -.35), (0, .45)], 0, .07, *t.on(45 * i, -34, .02)) for i in range(8)]
def snowD(t, top):
    if top: [t.slab('blue', star(.52, .14, 6), 0, .06, *t.on(72 * i, 24, .03)) for i in range(5)]; [t.ball('white', t.on(a, 44 + 5 * (a % 3), -.05)[0], (.5, .34, .5)) for a in range(0, 360, 40)]; t.ball('white', (0, 5.95, 0), (.62, .3, .62))
    else: [t.disc('white', 60 * i + 30 * k, p, .26, .26, .07, 0) for k, p in enumerate((-22, -48)) for i in range(6)]
def weekD(t, top):
    if top: [t.slab('white' if i % 2 else 'yellow', star(.52, .23), 0, .08, *t.on(72 * i, 26, .03)) for i in range(5)]; [horn(t, c, (x, 5.7, z), (x * 2.6, 6.7, z * 2.6), .2, .03) for x, z, c in ((0, 0, 'yellow'), (.25, .1, 'magenta'), (-.25, .1, 'cyan'), (0, -.25, 'white'))]
    else: [t.slab('white', star(.4, .18), 0, .07, *t.on(60 * i, -32, .03)) for i in range(6)]
EGGS = dict(Street=([(-2.5, 'orange'), (-1.5, 'navy'), (-.9, 'orange'), (1.2, 'navy'), (1.5, 'orange'), (2.7, 'navy')], streetD, 'yellow'), Neon=([(-2.5, 'darkpurple'), (-1.75, 'cyan'), (-1.62, 'darkpurple'), (-.5, 'magenta'), (-.35, 'darkpurple'), (.6, 'cyan'), (.75, 'darkpurple'), (2.5, 'magenta'), (2.65, 'darkpurple')], neonD, 'cyan'),
    Monster=([(-2.5, 'darkgreen'), (-1.6, 'green'), (2.7, 'purple')], monsterD, 'lime'), Desert=([(-2.5, 'sand'), (-.75, 'gold'), (-.5, 'sand'), (.45, 'gold'), (.65, 'tan'), (1.75, 'gold'), (1.95, 'sand')], desertD, 'yellow'), Snow=([(-2.5, 'blue'), (-1.7, 'sky'), (.4, 'ice'), (2.2, 'white')], snowD, 'ice'),
    Weekend=([(-2.5, 'purple'), (-1.8, 'blue'), (-1.05, 'cyan'), (-.45, 'green'), (.5, 'yellow'), (1.25, 'orange'), (2.0, 'red'), (2.8, 'magenta')], weekD, 'white'))
Y = lambda x, y, z: (x, y, z)
def eggstand():
    t = Toy('EggStand'); t.lathe('darkpurple', [(0, 0), (4.2, 0), (4.3, .1), (4.3, .5), (4.1, .65), (3.4, .65)], n=28); t.lathe('gold', [(3.45, .6), (3.6, .7), (3.45, .82), (2.9, .82)], n=28); t.lathe('purple', [(3.0, .8), (2.6, 1.3), (1.6, 1.8), (1.4, 2.4), (1.9, 3.0)], n=24); t.lathe('gold', [(1.45, 2.2), (1.62, 2.3), (1.62, 2.5), (1.45, 2.6)], n=24); t.lathe('purple', [(1.7, 2.9), (2.1, 3.3), (2.3, 3.9), (2.12, 3.9), (1.7, 3.3), (0, 3.1)], n=24); t.lathe('gold', [(2.2, 3.8), (2.4, 3.9), (2.36, 4.05), (2.1, 4.05)], n=24)
    [t.ball(('cyan', 'magenta', 'yellow')[i % 3], (3.85 * math.cos(math.pi * i / 6), .68, 3.85 * math.sin(math.pi * i / 6)), .22, n=8) for i in range(12)]; return t
def fusion():
    t = Toy('FusionMachine'); box = t.rbox; t.lathe('darkpurple', [(0, 0), (6.8, 0), (7, .15), (7, .7), (6.7, .9), (0, .9)], n=36); t.lathe('gold', [(6.4, .88), (6.6, 1.0), (6.4, 1.1), (5.9, 1.1)], n=36)
    t.lathe('purple', [(3.7, .9), (3.9, 1.6), (3.6, 2.2)], (0, 0, 1.4), n=28); t.lathe('steel', [(3.5, 2.1), (3.75, 2.3), (3.75, 2.9), (3.5, 3.1)], (0, 0, 1.4), n=28); t.lathe('purple', [(3.55, 3.0), (3.7, 5.2), (3.2, 7.2), (2.2, 8.4), (1.4, 8.8)], (0, 0, 1.4), n=28); t.lathe('gold', [(3.68, 5.0), (3.95, 5.2), (3.6, 5.5)], (0, 0, 1.4), n=28); t.lathe('gold', [(1.35, 8.7), (1.7, 8.8), (1.7, 9.1), (1.2, 9.2)], (0, 0, 1.4), n=20)
    F = rot(-90); t.lathe('gold', [(2.5, 0), (2.6, .9), (2.4, 1.1), (2.0, 1.1), (1.9, .8)], (0, 4.7, -1.9), F, 28); t.lathe('black', [(1.95, .82), (0, .82)], (0, 4.7, -1.9), F, 24); t.slab('cyan', star(1.35, .6), 0, .16, (0, 4.7, -2.85), rot(0, 180)); [t.ball('yellow', (2.27 * math.cos(math.pi * i / 6), 4.7 + 2.27 * math.sin(math.pi * i / 6), -3.02), .2, n=6) for i in range(12)]
    t.blob('steel', C((0, 9.1, 1.4), (0, 10.4, 1.4), .3), h=.3); t.ball('magenta', (0, 11.1, 1.4), .85, n=18); [t.lathe('cyan', [(1.25, -.09), (1.42, 0), (1.25, .09)], (0, 11.1, 1.4), rot(*r), 24) for r in ((25, 0, 20), (-25, 0, -20))]
    for i, (x, z, c) in enumerate(((-4.6, -2.6, 'cyan'), (0, -5.0, 'yellow'), (4.6, -2.6, 'magenta'))): t.lathe('steel', [(1.55, 1.0), (1.45, 1.7), (1.55, 1.9), (0, 1.9)], (x, 0, z), n=20); t.lathe(c, [(1.5, 1.88), (1.65, 2.0), (1.5, 2.12), (1.15, 2.12)], (x, 0, z), n=20); t.lathe(c, [(.8, 1.93), (0, 1.97)], (x, 0, z), n=16)
    for g in (1, -1): c = 'cyan' if g < 0 else 'magenta'; t.blob(c, path([(4.4 * g, 1.6, .4), (5.0 * g, 3.4, 1.2), (4.6 * g, 6.2, 1.4), (2.9 * g, 6.9, 1.4)], .42), k=.3, h=.36); [t.lathe('steel', [(.42, -.25), (.6, -.2), (.6, .2), (.42, .25)], q, R, 14) for q, R in (((4.9 * g, 3.3, 1.15), None), ((3.25 * g, 6.85, 1.4), rot(0, 0, 80)))]
    box('red', 3.3, 3.0, -1.3, .5, .7, .4); t.blob('steel', C((3.3, 3.5, -1.5), (3.9, 5.0, -2.2), .16), h=.2); t.ball('red', (3.95, 5.15, -2.28), .42); return t
def board():
    t = Toy('LeaderBoard'); box = t.rbox; box('darkpurple', 0, .6, .2, 8.4, .6, 2.2); box('gold', 0, 1.35, .2, 7.6, .25, 1.8, .12); box('purple', 0, 11.6, .75, 7.0, 10.2, .5)
    for g in (1, -1): box('magenta', 6.85 * g, 11.6, .1, .75, 10.3, 1.0); [t.lathe('gold', [(.85, -.2), (1.15, -.1), (1.15, .1), (.85, .2)], (6.85 * g, y, .1), n=16) for y in (2.2, 21.4)]; [t.ball('yellow' if i % 2 else 'white', (6.85 * g, 3.6 + 1.85 * i, -.98), .34, n=8) for i in range(9)]; t.slab('yellow', star(1.5, .68), 0, .25, (6.85 * g, 23.2, .1))
    box('magenta', 0, 21.7, .1, 6.5, .7, 1.0); box('magenta', 0, 1.95, .1, 6.5, .45, 1.0)
    t.lathe('gold', [(0, 22.3), (1.7, 22.3), (1.7, 22.8), (.7, 23.0), (.45, 23.9), (.9, 24.4), (2.1, 25.2), (2.5, 27.4), (2.25, 27.4), (0, 26.6)], (0, 0, .1), n=26); [t.blob('gold', path([(2.3 * g, 26.9, .1), (3.7 * g, 26.9, .1), (3.7 * g, 25.7, .1), (2.0 * g, 25.0, .1)], .24), k=.2, h=.26) for g in (1, -1)]; t.slab('white', star(1.0, .45), 0, .2, (0, 26.0, -2.2)); return t
def pad():
    t = Toy('SubwayPad'); t.lathe('darkgrey', [(0, .02), (7.6, .02), (7.6, .16), (7.2, .22), (0, .22)], n=40); [t.lathe('cyan' if r > 5 else 'white', [(r - .22, .2), (r - .16, .3), (r + .16, .3), (r + .22, .2)], n=40) for r in (6.6, 4.4)]
    R = rot(90); t.slab('white', [(-1.7, -1.6), (1.7, -1.6), (1.7, 1.2), (1.1, 2.0), (-1.1, 2.0), (-1.7, 1.2)], 0, .09, (0, .25, 0), R); [t.slab('blue', [(x - .6, .1), (x + .6, .1), (x + .6, 1.15), (x - .6, 1.15)], 0, .09, (0, .3, 0), R) for x in (-.8, .8)]; [t.slab('yellow', [(x - .32, -1.1), (x + .32, -1.1), (x + .32, -.55), (x - .32, -.55)], 0, .09, (0, .3, 0), R) for x in (-1, 1)]; [t.slab('white', [(g * .8, -1.7), (g * 1.2, -1.7), (g * 1.9, -2.7), (g * 1.5, -2.7)], 0, .08, (0, .25, 0), R) for g in (1, -1)]
    for i in range(4): a = 90 * i + 45; t.slab('cyan', [(-.6, 0), (0, .75), (.6, 0), (.6, .45), (0, 1.2), (-.6, .45)][:3], 0, .08, (5.5 * math.cos(math.radians(a)), .24, 5.5 * math.sin(math.radians(a))), rot(90, 90 - a))
    return t
ALL = {'%s_%s' % (h, n): (lambda n=n, h=h, b=b, d=d, i=i: half('%s_%s' % (h, n), h == 'EggTop', b, i, d)) for n, (b, d, i) in EGGS.items() for h in ('EggTop', 'EggBottom')}
ALL.update(EggStand=eggstand, FusionMachine=fusion, LeaderBoard=board, SubwayPad=pad)
