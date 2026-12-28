"""Street things and plants, same names and footprints as before: PROPS[name]() -> Build. Trees are a real trunk with branches and leaf cards."""
import math
import numpy as np
from arch import Build, Face, TAU, rot
def start(name, size, seed=1, **col): B = Build(name, seed); B.size = size; B.colours = dict(Wall='a8553c', Trim='cbbfa8', Base='b7a48a', **col); return B
def curve(B, P, r, uv='iron', n=6, r2=None):
    P = [np.array(p, float) for p in P]; k = len(P) - 1; [B.rod('Bits', P[i], P[i + 1], r + ((r2 or r) - r) * i / k, uv, n, r + ((r2 or r) - r) * (i + 1) / k) for i in range(k)]
def lantern(B, c, s=1.): B.lathe('Lit', [(.26 * s, -.75 * s), (.46 * s, .45 * s)], c, 6, 'lamp'); B.lathe('Bits', [(0, -1.05 * s), (.32 * s, -.85 * s), (.32 * s, -.74 * s)], c, 6); B.lathe('Bits', [(.62 * s, .44 * s), (.54 * s, .62 * s), (.2 * s, 1.05 * s), (.07 * s, 1.35 * s), (0, 1.4 * s)], c, 6); [B.rod('Bits', c + np.array((math.cos(a) * .28 * s, -.78 * s, math.sin(a) * .28 * s)), c + np.array((math.cos(a) * .49 * s, .47 * s, math.sin(a) * .49 * s)), .04 * s, n=3) for a in np.arange(6) * TAU / 6]
POST = [(.0, 0), (.62, 0), (.62, .35), (.5, .45), (.5, 1.2), (.38, 1.4), (.42, 1.6), (.26, 1.9), (.2, 2.2)]
def lamp():
    """curved street lamp of the reference: the arm hangs over the road (-z is the front, the old arm went along x)"""
    B = start('LampPost', (3.01, 10.6, 1.71)); B.lathe('Bits', POST + [(.17, 10.2)], (0, 0, 0), 10); [B.lathe('Bits', [(.24, y), (.28, y + .1), (.24, y + .2)], (0, 0, 0), 8) for y in (3.2, 7.6, 10)]
    curve(B, [(0, 10.2 + 2.0 * math.sin(a), -1.75 + 1.75 * math.cos(a)) for a in np.linspace(0, math.pi * .92, 9)], .15, r2=.1); curve(B, [(0, 9.4 + .55 * (1 - math.cos(a)), -.05 - .8 * math.sin(a) * a / 4) for a in np.linspace(0, 4.2, 8)], .06); lantern(B, np.array((0, 9.0, -3.42)), 1.05); B.rod('Bits', (0, 10.4, -3.42), (0, 10.75, -3.42), .08); B.lights.append((0, 8.2, -3.4, 26)); return B
def lamp2():
    B = start('StreetLamp', (3.02, 10.81, 1.8)); B.lathe('Bits', POST + [(.17, 8.2), (.34, 8.35), (.2, 8.55), (.2, 8.9)], (0, 0, 0), 10); lantern(B, np.array((0, 10.0, 0)), 1.25)
    for s in (1, -1): curve(B, [(0, 7.6, 0), (.7 * s, 7.5, 0), (1.2 * s, 7.9, 0), (1.2 * s, 8.4, 0)], .08); lantern(B, np.array((1.2 * s, 9.1, 0)), .8)
    B.lights.append((0, 9.4, 0, 28)); return B
def ghost(): B = lamp2(); B.name = 'GhostLamp'; B.size = (6.41, 9.2, 1.8); return B
def bin_():
    """slatted street bin"""
    B = start('TrashCan', (2.1, 3.21, 2.1)); B.lathe('Bits', [(.0, .15), (.78, .15), (.86, 2.9)], (0, 0, 0), 12, 'black'); n = 16
    for i in range(n): a = TAU * i / n; c, s = math.cos(a), math.sin(a); R = rot(ry=-math.degrees(a)); B.box('Bits', -.03, .05, 0, 2.75, -.13, .13, 'charcoal', 'd', R, (c * .93, .2, s * .93))
    for y, r in ((.12, .98), (1.2, 1.0), (2.6, 1.02)): B.lathe('Bits', [(r - .06, y), (r, y), (r, y + .16), (r - .06, y + .16)], (0, 0, 0), 14, 'iron')
    B.lathe('Bits', [(.98, 2.85), (1.06, 2.95), (1.0, 3.12), (.66, 3.16), (.62, 2.9)], (0, 0, 0), 14, 'charcoal'); B.lathe('Bits', [(.66, 2.75), (.3, 3.05), (0, 3.0)], (0, 0, 0), 7, 'bag'); return B
def hydrant():
    B = start('Hydrant', (1.92, 2.66, 1.92)); H = 'hydrant'; B.lathe('Bits', [(0, 0), (.62, 0), (.62, .16), (.42, .2), (.4, 1.55), (.5, 1.6), (.5, 1.78), (.42, 1.82), (.38, 2.1), (.22, 2.38), (.12, 2.42), (.12, 2.62), (0, 2.64)], (0, 0, 0), 12, H)
    for d, r, L in (((1, 0, 0), .2, .82), ((-1, 0, 0), .2, .82), ((0, 0, -1), .27, .86)): d = np.array(d, float); B.rod('Bits', d * .3 + (0, 1.25, 0), d * L + (0, 1.25, 0), r, H, 8, caps=True); B.rod('Bits', d * (L - .22) + (0, 1.25, 0), d * (L - .08) + (0, 1.25, 0), r + .07, 'zinc', 8, caps=True)
    [B.box('Bits', -.06, .06, 0, .12, -.06, .06, 'zinc', 'd', None, (.53 * math.cos(a), .16, .53 * math.sin(a))) for a in np.arange(6) * TAU / 6]; return B
def bench():
    B = start('Bench', (5.81, 3.13, 1.94))
    for x in (-2.3, 0, 2.3): curve(B, [(x, 0, -.75), (x, .8, -.6), (x, 1.35, -.72), (x, 1.42, .35), (x, 3.05, .8)], .09, n=5); curve(B, [(x, 1.3, .3), (x, .7, .5), (x, 0, .8)], .09, n=5)
    for i in range(5): B.box('Bits', -2.8, 2.8, 1.46, 1.6, -.82 + i * .25, -.62 + i * .25, 'oak')
    for i in range(4): R = rot(rx=15); B.box('Bits', -2.8, 2.8, -.13, .13, -.06, .06, 'oak', '', R, (0, 1.85 + i * .34, .47 + i * .095))
    for x in (-2.7, 2.7): curve(B, [(x, 1.5, -.7), (x, 2.2, -.6), (x, 2.25, .3), (x, 2.2, .55)], .07, n=5)
    return B
def tuft(B, c, r, n, cell, size): F = Face(B, 'f', 0, 0); F.tuft(c[0], c[1], -c[2], r[0], r[1], r[2], n, cell, size)
def planter():
    B = start('Planter', (5.2, 3.1, 2.8)); B.sweep('Trim', [(0, -1.2), (-2.4, -1.2), (-2.4, 1.2), (2.4, 1.2), (2.4, -1.2), (0, -1.2)], [(0, 0), (.12, .06), (.12, .3), (0, .4), (0, 1.3), (.16, 1.4), (.16, 1.62), (-.2, 1.64)], ends=False); B.box('Bits', -2.3, 2.3, 1.4, 1.5, -1.1, 1.1, 'soil', 'd'); tuft(B, (0, 1.9, 0), (2., .7, .7), 16, 2, 1.9); tuft(B, (0, 2.1, -.2), (1.9, .6, .7), 7, 3, 1.7); return B
def flowerbed():
    B = start('FlowerBed', (8., 1.51, 4.)); B.sweep('Trim', [(0, -1.9), (-3.9, -1.9), (-3.9, 1.9), (3.9, 1.9), (3.9, -1.9), (0, -1.9)], [(0, 0), (.08, .05), (.08, .5), (-.3, .52)], ends=False); B.box('Bits', -3.7, 3.7, .2, .4, -1.7, 1.7, 'soil', 'd'); tuft(B, (0, .8, 0), (3.3, .3, 1.4), 20, 2, 1.7); tuft(B, (0, .95, 0), (3.2, .3, 1.3), 14, 3, 1.6); return B
def bush(): B = start('Bush', (3.6, 2.9, 3.8)); tuft(B, (0, 1.4, 0), (1.1, 1., 1.1), 26, 2, 2.2); return B
def hedge(): B = start('Hedge', (10., 3.5, 2.6)); B.box('Bits', -4.9, 4.9, 0, 2.6, -.85, .85, 'leafdark', 'd'); F = Face(B, 'f', 5, .9); tuft(B, (0, 1.6, 0), (4.5, 1.3, .9), 46, 2, 2.1); return B
def tree(name, size, h, crown, n, cell=2, seed=1, grate=True, cs=3.6, mix=None):
    """h = trunk to the first fork, crown = (radius, half height, middle)"""
    B = start(name, size, seed); R = B.R; r, v, m = crown; bark = 'bark'
    if grate: [B.box('Bits', *sorted((s * 1.0, s * 1.75)), 0, .08, -1.75, 1.75, 'charcoal', 'd') for s in (1, -1)]; [B.box('Bits', -1.0, 1.0, 0, .08, *sorted((s * 1.0, s * 1.75)), 'charcoal', 'd') for s in (1, -1)]; B.box('Bits', -1, 1, 0, .04, -1, 1, 'soil', 'd')
    P = [(0, 0, 0), (R.uniform(-.1, .1), h * .45, .05), (R.uniform(-.25, .25), h, R.uniform(-.2, .2))]; [B.rod('Bits', a, b, w0, bark, 8, w1) for a, b, w0, w1 in ((P[0], P[1], .46, .34), (P[1], P[2], .34, .27))]; B.lathe('Bits', [(.72, 0), (.46, .5)], (0, 0, 0), 8, bark)
    for i in range(6): a = TAU * i / 6 + R.uniform(-.4, .4); q = np.array((math.cos(a) * r * .62, m + R.uniform(-.2, .5) * v, math.sin(a) * r * .62)); k = np.array(P[2]) + (q - P[2]) * .5 + (0, .3, 0); B.rod('Bits', P[2], k, .19, bark, 5, .12); B.rod('Bits', k, q, .12, bark, 4, .04)
    B.rod('Bits', P[2], (0, m + v * .5, 0), .2, bark, 5, .05); F = Face(B, 'f', 0, 0)
    for i in range(n):                                              # leaves sit on a lumpy shell, a few inside: light comes through
        a = TAU * (i * .618034 % 1); y = 1 - 2 * (i + .5) / n; w = math.sqrt(1 - y * y); y = min(y, .86); k = min(.98, R.uniform(.55, 1.) * (1 + .16 * math.sin(3 * a + 5 * y))) * (1 - .22 * max(0, y - .5) / .36); p = np.array((math.cos(a) * w * r * k, m + y * v * k, math.sin(a) * w * r * k)); out = np.array((math.cos(a) * w, y * .8 + .25, math.sin(a) * w)); out /= np.linalg.norm(out); s = cs * R.uniform(.8, 1.2); t = np.cross(out, (0, 1, 0)); t = t / np.linalg.norm(t) if np.linalg.norm(t) > .25 else np.array((1., 0, 0)) - out * out[0]; t /= np.linalg.norm(t); up = np.cross(t, out); q = R.uniform(-.8, .8); x = (t * math.cos(q) + up * math.sin(q)) * s; d = (-up * math.cos(q) + t * math.sin(q)) * s + out * (R.uniform(-.5, .5) * .3 - .45 * max(0, y)) * s
        c = cell if not mix or R.random() > mix[1] else mix[0]; i0, j0 = c % 2, c // 2; e = .012; U = [(i0 * .5 + e, 1 - j0 * .5 - e), (i0 * .5 + .5 - e, 1 - j0 * .5 - e), (i0 * .5 + .5 - e, .5 - j0 * .5 + e), (i0 * .5 + e, .5 - j0 * .5 + e)]; L = [p - x / 2 - d / 2, p + x / 2 - d / 2, p + x / 2 + d / 2, p - x / 2 + d / 2]; nn = np.cross(x, d); nn /= np.linalg.norm(nn); soft = [(q_ - (0, m - v * .4, 0)) / np.linalg.norm(q_ - (0, m - v * .4, 0)) for q_ in L]; [B.poly('Leaf', L, nn * s_, U, soft) for s_ in (1, -1)]
    return B
def wifi():
    """free-WiFi totem: two lit screens in a steel slab, the sign on top, a round bench at its foot"""
    B = start('WifiSpot', (6., 10.16, 6.)); B.lathe('Trim', [(0, 0), (2.9, 0), (2.9, .16), (2.6, .2), (0, .2)], (0, 0, 0), 20, None); B.box('Bits', -1.35, 1.35, .2, 8.4, -.42, .42, 'charcoal', 'd'); [B.box('Bits', s * 1.35 - .07, s * 1.35 + .07, .2, 8.5, -.5, .5, 'zinc', 'd') for s in (1, -1)]; B.box('Bits', -1.42, 1.42, 8.4, 8.62, -.52, .52, 'zinc')
    for s in (1, -1):
        B.box('Neon', -1.12, 1.12, 3.2, 7.9, *sorted((s * .42, s * .46)), 'lamp', 'b' if s < 0 else 'f'); B.box('Bits', -.95, .95, 3.35, 5.0, *sorted((s * .46, s * .48)), 'black', 'b' if s < 0 else 'f'); B.box('Bits', -.8, .8, 1.5, 2.8, *sorted((s * .42, s * .5)), 'zinc', 'b' if s < 0 else 'f'); [B.box('Bits', x - .13, x + .13, 1.8 + y * .42, 2.05 + y * .42, *sorted((s * .5, s * .53)), 'black') for x in (-.45, 0, .45) for y in (0, 1)]
        F = Face(B, 'f' if s < 0 else 'b', 0, .5)
        for r in (.55, 1.05, 1.55): A = [(r * math.cos(t), 8.75 + r * math.sin(t)) for t in np.linspace(math.pi * .24, math.pi * .76, 8)]; Q = [(p * (r + .2) / r, 8.75 + (q - 8.75) * (r + .2) / r) for p, q in A]; F.strip('Neon', A, -.38, Q, -.38, 'lamp', face=(0, 0, 1))
    B.lathe('Neon', [(0, 8.62), (.2, 8.7), (.2, 8.95), (0, 9.05)], (0, 0, 0), 8, 'lamp'); [B.lathe('Trim', [(.42, .2), (.42, 1.2), (0, 1.2)], (2.1 * math.cos(a), 0, 2.1 * math.sin(a)), 8, None) for a in (0, math.pi)]; [B.lathe('Bits', [(.75, 1.2), (.75, 1.4), (0, 1.42)], (2.1 * math.cos(a), 0, 2.1 * math.sin(a)), 12, 'oak') for a in (0, math.pi)]
    B.texts += [(0, 7.0, s * .5, 2.1, .9, 'FREE WIFI', '10222e', 'f' if s < 0 else 'b') for s in (1, -1)] + [(0, 4.4, s * .52, 1.8, .55, 'SLOW BUT FREE', '46d8ff', 'f' if s < 0 else 'b') for s in (1, -1)]; B.lights.append((0, 7, -2, 18)); B.hull.append(((0, 4.2, 0), (2.8, 8.4, 1.), 'f')); return B
def postbox(): B = start('Postbox', (2., 4.01, 2.31)); [B.box('Bits', x - .1, x + .1, 0, .7, z - .1, z + .1, 'bluedoor', 'd') for x in (-.7, .7) for z in (-.7, .7)]; B.box('Bits', -.95, .95, .6, 3., -1, 1, 'bluedoor'); F = Face(B, 'r', .95, 1); A = [(math.cos(t), 3. + .95 * math.sin(t)) for t in np.linspace(0, math.pi, 9)]; [B.poly('Bits', [(s * .95, y, z) for z, y in A], (s, 0, 0), 'bluedoor') for s in (1, -1)]; [B.poly('Bits', [(-.95, a[1], a[0]), (.95, a[1], a[0]), (.95, b[1], b[0]), (-.95, b[1], b[0])], (0, a[1] + b[1] - 6, a[0] + b[0]), 'bluedoor') for a, b in zip(A, A[1:])]; B.box('Bits', -.6, .6, 3., 3.15, -1.06, -.9, 'black'); return B
def cafe():
    B = start('CafeTable', (6.43, 8.83, 6.01)); B.lathe('Bits', [(0, 0), (.8, 0), (.7, .12), (.12, .2), (.1, 2.5), (1.35, 2.55), (1.38, 2.7), (0, 2.72)], (0, 0, 0), 14, 'charcoal'); B.rod('Bits', (0, 2.7, 0), (0, 8.4, 0), .07, 'oak'); n = 8
    for i in range(n):
        a, b = TAU * i / n, TAU * (i + 1) / n; q = 'awningcream' if i % 2 else 'awning'; p = lambda t, r, y: (math.cos(t) * r, y, math.sin(t) * r); [B.poly('Bits', [(0, 8.6, 0), p(a, 3, 7.3), p(b, 3, 7.3)], (0, s, 0), q) for s in (1, -1)]; [B.poly('Bits', [p(a, 3, 7.3), p(b, 3, 7.3), p(b, 3, 6.85), p(a, 3, 6.85)], np.array(p((a + b) / 2, s, 0)), q) for s in (1, -1)]
    for k in range(3):
        a = TAU * k / 3 + .5; c = np.array((math.cos(a) * 2.1, 0, math.sin(a) * 2.1)); B.lathe('Bits', [(0, 1.45), (.62, 1.45), (.62, 1.58), (0, 1.6)], c, 10, 'oak'); [B.rod('Bits', c + (math.cos(t) * .5, 0, math.sin(t) * .5), c + (math.cos(t) * .4, 1.45, math.sin(t) * .4), .05, n=4) for t in np.arange(4) * TAU / 4]; curve(B, [c + (math.cos(a + t) * .6, 1.5 + 1.3 * math.cos(t * 1.1), math.sin(a + t) * .6) for t in np.linspace(-1.35, 1.35, 7)], .055)
    return B
def signal():
    """traffic light on a mast arm over the road"""
    B = start('TrafficLight', (17.01, 8.01, 1.71)); K = 'charcoal'; B.lathe('Bits', [(0, 0), (.6, 0), (.6, .3), (.34, .6), (.26, 1.2), (.2, 12.6), (.0, 12.9)], (0, 0, 0), 10, K); curve(B, [(0, 11., 0), (-1, 12., 0), (-3, 12.5, 0), (-8.4, 12.7, 0)], .15, K, 7, .09)
    def head(x, y, z=0., s=1.): B.box('Bits', x - .62 * s, x + .62 * s, y - 1.9 * s, y + 1.9 * s, z - .5, z + .35, 'hydrant'); [disc(B, 'Red' if i == 1 else 'Bits', (x, y + 1.15 * i * s, z - .53), .42 * s, 'black') or [B.poly('Bits', [(x + .5 * s * math.cos(a), y + 1.15 * i * s + .5 * s * math.sin(a), z - .5), (x + .5 * s * math.cos(b), y + 1.15 * i * s + .5 * s * math.sin(b), z - .5), (x + .5 * s * math.cos(b), y + 1.15 * i * s + .5 * s * math.sin(b), z - 1.05), (x + .5 * s * math.cos(a), y + 1.15 * i * s + .5 * s * math.sin(a), z - 1.05)], (math.cos((a + b) / 2) * g, math.sin((a + b) / 2) * g, 0), 'black') for a, b in zip(np.linspace(0, math.pi, 6), np.linspace(0, math.pi, 6)[1:]) for g in (1, -1)] for i in (1, 0, -1)]
    head(-8., 10.9); head(-3.4, 10.7); [B.box('Bits', x - .06, x + .06, 12.4, 12.9, -.1, .1, K) for x in (-8, -3.4)]; B.box('Bits', -.45, .45, 5.2, 6.9, -.75, -.25, K); B.box('Red', -.3, .3, 6.1, 6.7, -.79, -.75, 'black', 'b'); B.box('Bits', -5.2, -.6, 13.05, 14.0, -.06, .06, 'signgreen'); [B.box('Bits', x - .05, x + .05, 12.4, 13.1, -.05, .05, K) for x in (-1.2, -4.6)]; B.texts += [(-2.9, 13.52, -.1, 4.2, .8, 'MAIN ST', 'ffffff', 'f'), (-2.9, 13.52, .1, 4.2, .8, 'MAIN ST', 'ffffff', 'b')]; B.box('Bits', -.4, .4, 1.6, 3.2, .2, .9, 'zinc'); return B
def disc(B, m, c, r, uv, n=10): B.poly(m, [(c[0] + r * math.cos(TAU * i / n), c[1] + r * math.sin(TAU * i / n), c[2]) for i in range(n)], (0, 0, -1), uv)
def stop():
    B = start('StopSign', (2.8, 8.9, .73)); B.rod('Bits', (0, 0, 0), (0, 8.9, 0), .1, 'galv', 6, caps=True); O = lambda r, z: [(r * math.cos(TAU * (i + .5) / 8), 7.4 + r * math.sin(TAU * (i + .5) / 8), z) for i in range(8)]; B.poly('Bits', O(1.5, -.14), (0, 0, -1), 'white'); B.poly('Bits', O(1.38, -.17), (0, 0, -1), 'signred'); B.poly('Bits', O(1.5, -.12), (0, 0, 1), 'galv'); B.texts.append((0, 7.4, -.22, 2.3, 1.1, 'STOP', 'ffffff', 'f')); return B
def shelter():
    """glass and steel bus shelter with a lit poster"""
    B = start('BusStop', (13.61, 13.41, 5.21)); B.box('Trim', -6.6, 6.6, 0, .12, -2.2, 2.3, None, 'd'); [B.box('Bits', x - .12, x + .12, .1, 8.8, z - .12, z + .12, 'charcoal', 'd') for x in (-5.8, 0, 5.8) for z in (1.9,)] ; [B.box('Bits', x - .12, x + .12, .1, 8.8, -1.6, -1.36, 'charcoal', 'd') for x in (-5.8, 5.8)]
    B.box('Bits', -6.5, 6.5, 8.8, 9.15, -2.4, 2.4, 'charcoal'); B.box('Lit', -5.6, 5.6, 8.74, 8.8, -.6, .2, 'lamp', 'u'); [B.box('Bits', -5.8, 5.8, y, y + .1, 1.84, 1.96, 'zinc') for y in (.9, 7.9)]; B.box('Glass', -5.7, 2.6, 1., 7.9, 1.88, 1.93, 'black'); B.box('Bits', 2.7, 5.7, .8, 8.0, 1.5, 2.1, 'charcoal'); B.box('Lit', 2.95, 5.45, 1.2, 7.6, 1.44, 1.5, 'lamp', 'b'); B.box('Bits', 3.2, 5.2, 1.6, 4.4, 1.40, 1.44, 'poster2', 'b'); disc(B, 'Bits', (4.2, 5.6, 1.41), .85, 'poster', 14)
    [B.box('Bits', -5.2, 2., 1.75, 1.9, .3 + i * .36, .56 + i * .36, 'oak') for i in range(4)]; [B.box('Bits', x - .1, x + .1, .1, 1.8, .4, 1.6, 'charcoal', 'd') for x in (-4.4, 1.2)]; B.rod('Bits', (6.2, 0, -1.9), (6.2, 11.8, -1.9), .1, 'charcoal', 6); B.box('Bits', 5.3, 7.1, 10.4, 12.2, -2.05, -1.8, 'bluedoor'); B.texts += [(6.2, 11.3, -2.1, 1.7, 1.2, 'BUS', 'ffffff', 'f')]; B.lights.append((0, 7.8, -.2, 18)); return B
def dead(name='DeadTree', size=(12.11, 13.09, 2.)):
    B = start(name, size, 5); R = B.R
    def grow(p, d, L, r, k):
        q = p + d * L; B.rod('Bits', p, q, r, 'bark', 6 if k > 1 else 4, r * .66)
        if k: [grow(q, (lambda v: v / np.linalg.norm(v))(d + np.array((R.uniform(-.8, .8), R.uniform(-.1, .5), R.uniform(-.5, .5)))), L * R.uniform(.6, .8), r * .62, k - 1) for _ in range(3 if k > 2 else 2)]
    grow(np.zeros(3), np.array((.05, 1., 0)), 4.2, .62, 4); B.lathe('Bits', [(1.0, 0), (.62, .7)], (0, 0, 0), 8, 'bark'); return B
def conifer(name, size, h, r, snow=False, seed=3):
    """fir tree: tiers of drooping branch cards round a trunk"""
    B = start(name, size, seed); R = B.R; B.rod('Bits', (0, 0, 0), (0, h, 0), .42, 'bark', 7, .05); t = 9; e = .012; c = 1 if snow else 0; U = [(c * .5 + e, 1 - e), (c * .5 + .5 - e, 1 - e), (c * .5 + .5 - e, .5 + e), (c * .5 + e, .5 + e)]
    for i in range(t):
        y = h * (.16 + .80 * i / (t - 1)); w = r * (1 - .86 * i / (t - 1)); n = 7 if i < 5 else 5
        for k in range(n): a = TAU * (k + .5 * (i % 2)) / n + R.uniform(-.15, .15); o = np.array((math.cos(a), 0, math.sin(a))); s = np.array((-math.sin(a), 0, math.cos(a))); p = np.array((0, y + w * .32, 0)); q = o * w + (0, y - w * .28, 0); b = w * .62 + .35; L = [p - s * b * .55, p + s * b * .55, q + s * b * .62, q - s * b * .62]; nn = np.cross(L[1] - L[0], L[3] - L[0]); nn /= np.linalg.norm(nn); soft = [(o * .7 + (0, .75, 0)) / 1.03] * 4; [B.poly('Needle', L, nn * g, U, soft) for g in (1, -1)]
    B.colours['Needle'] = 'ffffff'; return B
PROPS = dict(TrafficLight=signal, StopSign=stop, BusStop=shelter, DeadTree=dead, Pine=lambda: conifer('Pine', (8., 9., 8.), 13., 4.2), SnowPine=lambda: conifer('SnowPine', (8.4, 17.51, 8.4), 18., 4.6, True, 4), HoloTree=lambda: tree('HoloTree', (8.81, 14.21, 8.81), 6., (4.6, 4.2, 11.), 64, seed=17), LampPost=lamp, StreetLamp=lamp2, GhostLamp=ghost, TrashCan=bin_, Hydrant=hydrant, Bench=bench, Planter=planter, FlowerBed=flowerbed, Bush=bush, Hedge=hedge, WifiSpot=wifi, Postbox=postbox, CafeTable=cafe,
             TreeRound=lambda: tree('TreeRound', (6.6, 11.71, 6.61), 5.6, (4.6, 3.9, 10.), 64, seed=3), Tree=lambda: tree('Tree', (6.01, 12.23, 6.01), 5.2, (4.2, 4.2, 9.8), 60, seed=5), TreeTall=lambda: tree('TreeTall', (5., 13.4, 5.01), 5.6, (3.5, 5.4, 11.2), 60, seed=7, grate=False), TreeBlossom=lambda: tree('TreeBlossom', (7.6, 9.6, 6.81), 4.4, (4.4, 3.2, 8.2), 60, 3, 9, mix=(2, .25)),
             ToonTree=lambda: tree('ToonTree', (9.23, 16.27, 8.81), 6.4, (5.0, 4.6, 11.8), 70, seed=13, mix=(3, .3)), LollyTree=lambda: tree('LollyTree', (9.21, 9.21, 2.14), 4.6, (3.6, 3.0, 8.), 48, 3, seed=15, cs=3.2))
