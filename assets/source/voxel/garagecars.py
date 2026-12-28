"""The cars players buy: the same smooth meshes as in traffic, no new uploads. Vehicle_<Name>, Vehicle_<Name>_Press (black and gold), and two raised off-roaders."""
import numpy as np
from kit import Model, rot, MESH, shade
from smoothcars import CARS, PAINT, SC, mesh, body, seats
I3 = np.eye(3); GOLD, INK = 'ffc233', '17181d'
def top(name, k, at=(0, 0, 0)): i = MESH['Car_%s_Paint' % name]; return (i['c'][1] + i['s'][1] / 2) * k + at[1]
def long(name, k): i = MESH['Car_%s_Paint' % name]; return i['s'][2] * k, i['s'][0] * k
def tube(M, a, b, d, col, mat='S'):
    """round bar from a to b"""
    a, b = np.array(a, float), np.array(b, float); v = b - a; L = np.linalg.norm(v); x = v / L; h = np.array((0, 1, 0)) if abs(x[1]) < .9 else np.array((1, 0, 0)); z = np.cross(x, h); z /= np.linalg.norm(z); y = np.cross(z, x)
    M._add((a + b) / 2, (L, d, d), np.stack([x, y, z], 1), col, None, mat, 'cyl', 0)
def press(M, name, k):
    """gold hub caps, gold sills and a small lit PRESS sign on the roof: all round shapes, the body stays as it is"""
    q = CARS[name]; L, W = long(name, k); wf, wr = q['wheels'][0], q['wheels'][2]; R, tw = q['R'] * k, q['tw'] * k
    for w in q['wheels']:
        s = 1 if w[0] > 0 else -1; x = w[0] * k + s * (tw / 2 + .01)
        for d, t, c in ((1.16, .05, GOLD), (.8, .09, INK), (.34, .14, GOLD)): M._add((x, w[1] * k, w[2] * k), (t, d * R, d * R), I3, c, None, 'S', 'cyl', 0)
    for s in (1, -1): x = s * (wf[0] * k + tw * .5 - .12); tube(M, (x, .86 * k, wf[2] * k + R * 1.3), (x, .86 * k, wr[2] * k - R * 1.3), .16 * k, GOLD)
    y, z = top(name, k), CARS[name]['driver'][2] * k + .5; M.cyl('x', (0, y + .16, z), 1.9, .5, INK); [M.cyl('x', (s * .98, y + .16, z), .1, .54, GOLD) for s in (1, -1)]
    M.text(-.85, .85, y - .04, y + .36, z - .27, 'PRESS', GOLD); M.text(-.85, .85, y - .04, y + .36, z + .27, 'PRESS', GOLD, back=True)
def own(name, gold=False, full=None, k=1.0):
    n = 'Vehicle_' + (full or name) + ('_Press' if gold else '')
    def make(): M = Model(n); M.whole = .0002; body(M, name, '121317' if gold else PAINT[CARS[name]['paints'][0]], k); seats(M, name, k, rows=2 if name == 'Regalis' else 1); gold and press(M, name, k); return M
    make.__name__ = n; return make


def rig(full, name, paint, k, lift, big, build, gold=False):
    n = full + ('_Press' if gold else '')
    def make():
        M = Model(n); M.whole = .0002; q = CARS[name]; at = np.array((0, lift, 0)); col = '121317' if gold else paint
        for part, c, tex, tr, sh in (('Paint', col, None, 0, .10), ('Trim', 'ffffff', 'Palette', 0, 0), ('Glass', '10161e', None, .38, .18)): i = MESH['Car_%s_%s' % (name, part)]; mesh(M, 'Car_%s_%s' % (name, part), np.array(i['c']) * k + at, np.array(i['s']) * k, I3, c, tex, tr, part, sh)
        R = q['R'] * k * big; W = []
        for w, t in zip(q['wheels'], ('WheelFR', 'WheelFL', 'WheelRR', 'WheelRL')):
            s = 1 if w[0] > 0 else -1; c = np.array((w[0] * k + s * .34, R, w[2] * k)); W.append(c); mesh(M, 'Wheel_off', c, np.array((q['tw'] * big * 1.12, 2 * q['R'] * big, 2 * q['R'] * big)) * k, I3 if s > 0 else rot(ry=180), 'ffffff', 'Palette', 0, t)
        M.wh = W; M.R0 = R; ac = GOLD if gold else build[0]
        for z in (W[0][2], W[2][2]): tube(M, (-W[0][0] + .3, R, z), (W[0][0] - .3, R, z), .34, INK, 'Metal'); [tube(M, (s * 1.3, R, z), (s * 1.5, R + lift + .9, z + .3), .3, ac) for s in (1, -1)]                                              # axles and springs
        L, Wd = long(name, k); yt = top(name, k, at); zf = MESH['Car_%s_Paint' % name]['c'][2] * k - L / 2; yb = lift + 1.2 * k
        for y in (yb, yb + .85): tube(M, (-1.7, y, zf - .35), (1.7, y, zf - .35), .24, INK)                                                              # bull bar with lamps
        [tube(M, (s * 1.2, yb - .25, zf - .33), (s * 1.2, yb + 1.1, zf - .3), .22, INK) for s in (1, -1)]; [M.cyl('z', (s * .6, yb + .43, zf - .4), .24, .66, INK) or M.cyl('z', (s * .6, yb + .43, zf - .54), .06, .52, 'fff6d8', mat='N') for s in (1, -1)]
        for s in (1, -1): tube(M, (s * (q['wheels'][0][0] * k + .1), lift + .7, W[0][2] + R + .3), (s * (q['wheels'][0][0] * k + .1), lift + .7, W[2][2] - R - .3), .3, ac)                 # steps
        z0, z1 = build[1]; w = 1.75 * k; y = yt + .32
        for s in (1, -1): tube(M, (s * w, y, z0), (s * w, y, z1), .16, INK); [tube(M, (s * w, yt - .12, z), (s * w, y, z), .14, INK) for z in (z0 + .3, z1 - .3)]
        for i in range(5): z = z0 + (z1 - z0) * i / 4; tube(M, (-w, y, z), (w, y, z), .14, INK)
        for i in range(4): x = (i - 1.5) * .86; M.cyl('z', (x, y + .3, z0 - .05), .26, .62, INK); M.cyl('z', (x, y + .3, z0 - .2), .06, .5, 'fff6d8', mat='N')
        if full == 'Vehicle_DuneRig': m = MESH['Wheel_off']; mesh(M, 'Wheel_off', (0, y + .5, z1 - 1.5), np.array(m['s']) * k * 1.15 if 0 else np.array((q['tw'], 2 * q['R'], 2 * q['R'])) * k, rot(rz=90), 'ffffff', 'Palette', 0, 'Spare'); tube(M, (-1.3, y + .3, z0 + 1), (-1.3, y + .3, z0 + 2), .5, 'c8402f')
        else: [tube(M, (x, y + .16, z0 + .3), (x, y + .16, z1 + .5), .18, c) for x, c in ((-1.2, 'ff5a3c'), (-.95, 'ff5a3c'), (.95, '3fb8d8'), (1.2, '3fb8d8'))]; M.cyl('z', (0, y + .45, (z0 + z1) / 2 + .4), 2.4, .8, 'e8b03c', mat='Fabric')
        seats(M, name, k, at)
        if gold: M.text(-1.2, 1.2, y + .7, y + 1.2, z0 + .3, 'PRESS', GOLD)
        return M
    make.__name__ = n; return make


NAMES = [n for n in CARS]
ALL = [own(n) for n in NAMES] + [own(n, True) for n in NAMES] + [own('Miravo', True, 'Car', 1.1), own('Bulko', True, 'NewsVan', 1.08)]
for g in (False, True): ALL += [rig('Vehicle_DuneRig', 'Ridgeway', 'e0a24a', 1.02, .95, 1.32, ('e8453c', (-1.5, 1.6)), g), rig('Vehicle_SnowRig', 'Brickton', 'dfe9f5', 1.08, .95, 1.32, ('2f7de0', (-1.6, 4.2)), g)]
