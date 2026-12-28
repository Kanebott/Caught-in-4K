"""The 30 pets. Front is -z, about 3 studs tall."""
import math
from soft import *
P = {}
def pet(size=3.):
    def w(f): P[f.__name__] = (f, size); return f
    return w
def base(name, main, belly=None, hy=2.0, hr=(.98, .84, .84), body=(.62, .66, .66), feet=None, arms=True, hz=-.12, tail=None, k=.2, legs=True, extra=(), by=.86):
    """sitting baby animal: big head, small round body, stubby feet"""
    t = Toy('Pet_' + name); t.head = ((0, hy, hz), hr); S = [E(0, hy, hz, *hr), E(0, by, .12, *body), *extra]
    if legs: S += mir(C((.34, .2, -.22), (.36, .55, 0), .23, .24)); S += mir(E(.36, .17, -.36, .24, .17, .30))
    if arms: S += mir(C((.46, 1.12, -.18), (.40, .72, -.52), .17, .16))
    if tail: S += tail
    t.blob(main, S, k=k)
    if belly: t.ball(belly, (0, by - .02, .12 - body[2] * .30), (body[0] * .72, body[1] * .80, body[2] * .78), n=16)
    if feet: [t.ball(feet, (.36 * g, .16, -.50), (.20, .15, .19), n=10) for g in (1, -1)]
    return t
def ears(t, col, inner, x=.58, y=2.72, h=.62, r=.30, lean=16, z=-.05, tip=.07):
    for g in (1, -1): R = rot(0, 0, -lean * g); up = R @ (0, 1, 0); a = (x * g, y - .22, z); b = [a[i] + up[i] * h for i in range(3)]; t.blob(col, C(a, b, r, tip), k=0); m = [a[i] + up[i] * h * .1 + (0, 0, -r * .42)[i] for i in range(3)]; q = [a[i] + up[i] * h * .74 + (0, 0, -r * .16)[i] for i in range(3)]; t.blob(inner, C(m, q, r * .66, tip * .7), k=0) if inner else None
def floppy(t, col, x=.86, y=2.25, h=.75): [t.ball(col, (x * g, y - h * .38, -.12), (.17, h * .62, .30), rot(0, 0, 14 * g), 12) for g in (1, -1)]
def muzzle(t, col, nose='eyek', w=.40, h=.27, d=.26, pitch=-20, nr=.12):
    p, R = t.on(0, pitch, 0); t.ball(col, p, (w, h, d), R, 14); q = p + R @ (0, h * .52, d * .86); t.ball(nose, q, (nr, nr * .72, nr * .7), R, 10); [t.ball('eyek', p + R @ (g * w * .30, -h * .30, d * .90), (w * .30, .025, .04), R @ rot(0, 0, 22 * g), 8) for g in (1, -1)]
def beak(t, col, pitch=-8, w=.24, h=.17, d=.40, low=None): p, R = t.on(0, pitch, -.05); t.ball(col, p + R @ (0, .04, .06), (w, h, d), R @ rot(-8), 12); t.ball(low or col, p + R @ (0, -.09, .02), (w * .74, h * .55, d * .72), R @ rot(10), 10)
def wing(t, col, tip, x=.62, y=1.02, z=.12, a=.14, b=.46, c=.36, out=18, n=3):
    for g in (1, -1): t.ball(col, (x * g, y, z), (a, b, c), rot(-12, 0, out * g), 12); [t.ball(tip, ((x + .04 + .05 * i) * g, y - b * (.45 + .18 * i), z + c * (.25 + .3 * i)), (a * .8, b * .42, c * .34), rot(-30 - 14 * i, 0, out * g), 8) for i in range(n)]
def glasses(t, frame, lens, pitch=4, r=.30, yaw=25):
    for g in (1, -1): p, R = t.on(yaw * g, pitch, .10); t.lathe(frame, [(0, -.05), (r, -.05), (r * 1.06, 0), (r, .05), (r * .84, .055), (0, .055)], p, R @ rot(90), 14); t.ball(lens, p + R @ (0, 0, .055), (r * .84, r * .84, .04), R, 12); t.ball('eyew', p + R @ (r * .3, r * .35, .09), (r * .24, r * .12, .02), R @ rot(0, 0, 35), 8)
    p, R = t.on(0, pitch + 2, .12); t.ball(frame, p, (.14, .045, .045), R, 8)
def horn(t, col, a, b, r0=.12, r1=.02, n=8): d = np.array(b, float) - a; L = np.linalg.norm(d); y = d / L; x = np.cross(y, (.1, .2, 1.)); x /= np.linalg.norm(x); t.lathe(col, [(0, 0), (r0, 0), (r0 * .8 + r1 * .2, L * .3), (r1, L * .97), (0, L)], a, np.stack([x, y, np.cross(x, y)], 1), n)
def star(r0, r1, n=5, turn=90): return [((r1 if i % 2 else r0) * math.cos(math.radians(turn + 180 * i / n)), (r1 if i % 2 else r0) * math.sin(math.radians(turn + 180 * i / n))) for i in range(2 * n)]
def bat(t, bone, skin, x=.5, y=1.35, z=.42, w=1.25, h=1.0):
    """dragon wing: three fingers and skin between them"""
    for g in (1, -1):
        R = rot(0, -24 * g, 0); r = [(0, 0), (w * .35, h * .95), (w, h * .72), (w * .86, h * .10), (w * .60, h * .18), (w * .48, -h * .16), (w * .24, -h * .02)]; t.slab(skin, [(q[0] * g, q[1]) for q in r], 0, .05, (x * g, y, z), R); o = np.array((x * g, y, z))
        t.blob(bone, [C(o + R @ np.array((a[0] * g, a[1], 0)), o + R @ np.array((b[0] * g, b[1], 0)), .075, .045) for a, b in ((r[0], r[1]), (r[1], r[2]), (r[1], r[3]), (r[1], r[5]))], k=.04, h=.07)

# ------------------------------------------------------------------ the street
@pet()
def Pigeon():
    t = base('Pigeon', 'grey', None, arms=False, legs=False, hr=(.80, .78, .78), body=(.74, .72, .86), extra=[C((0, .9, .7), (0, 1.05, 1.35), .30, .16)]); t.ball('teal', (0, 1.42, -.02), (.66, .30, .66), n=16); t.ball('silver', (0, .84, -.18), (.58, .52, .66), n=14); wing(t, 'steel', 'darkgrey', x=.70, y=.98, c=.5); beak(t, 'orange'); t.eyes(27, 8, .22, 'irisy'); t.cheeks(48, -14)
    [t.blob('orange', [C((.26 * g, .32, -.05), (.26 * g, .08, -.1), .07)] + [C((.26 * g, .07, -.1), (.26 * g + d, .06, -.42), .07, .05) for d in (-.14, 0, .14)], k=.05, h=.07) for g in (1, -1)]; t.blob('darkgrey', path([(0, 2.7, -.15), (.06, 2.98, -.02), (.24, 3.04, .1)], [.07, .06, .03]), k=.03, h=.06); return t
@pet()
def StreetCat():
    t = base('StreetCat', 'orange', 'cream', tail=path([(0, .5, .7), (.3, .7, 1.15), (.45, 1.3, 1.2), (.25, 1.7, 1.05)], [.17, .16, .15, .13]), feet='cream'); ears(t, 'orange', 'pink'); muzzle(t, 'cream', 'pink', .36, .22, .16, -18, .09); t.eyes(26, 4, .25, 'irisg'); t.cheeks(50, -16)
    [t.disc('brown', a, 52, .07, .26, .05, -.01, turn=0, n=8) for a in (-28, 0, 28)]; [t.disc('brown', g * (70 + 0 * i), -4 + 16 * i, .20, .06, .05, 0, n=8) for g in (1, -1) for i in (0, 1)]; t.lathe('red', [(.52, 1.30), (.60, 1.34), (.60, 1.46), (.52, 1.50)], (0, 0, .02), n=18); t.ball('gold', (0, 1.28, -.60), .13); return t
@pet()
def Corgi():
    t = base('Corgi', 'tan', 'white', tail=[E(0, .85, .85, .2, .2, .2)], feet='white', hr=(1.02, .80, .84)); ears(t, 'tan', 'pink', .60, 2.62, .74, .32, 14); t.disc('white', 0, 30, .13, .46, .06, -.01); muzzle(t, 'white', 'eyek', .44, .28, .30, -20, .13); p, R = t.on(0, -34, .22); t.ball('pink', p, (.13, .19, .06), R); t.eyes(29, 6, .23, 'irisb'); [t.disc('white', g * 26, 34, .09, .06, .04, 0) for g in (1, -1)]; t.lathe('blue', [(.52, 1.28), (.62, 1.33), (.62, 1.46), (.52, 1.51)], (0, 0, .02), n=18); t.slab('gold', star(.17, .08), 0, .05, (0, 1.24, -.62)); return t
@pet()
def Raccoon():
    t = base('Raccoon', 'grey', 'silver', feet='darkgrey', tail=path([(0, .5, .7), (.45, .75, 1.2), (.6, 1.4, 1.25)], [.24, .30, .26])); [t.lathe('darkgrey', [(.28, -.09), (.35, 0), (.28, .09)], c, rot(*r), n=14) for c, r in (((.33, .66, 1.06), (50, 40, 0)), ((.57, 1.12, 1.24), (6, 0, -8)))]; t.ball('darkgrey', (.62, 1.62, 1.24), (.2, .18, .2)); ears(t, 'grey', 'black', .62, 2.62, .36, .30, 24, tip=.18)
    [t.disc('black', g * 30, 2, .40, .30, .07, -.01, turn=-24 * g, n=14) for g in (1, -1)]; [t.disc('white', g * 32, 28, .30, .10, .05, 0, turn=-20 * g) for g in (1, -1)]; muzzle(t, 'white', 'eyek', .34, .24, .28, -20, .12); t.eyes(27, 3, .20, 'irisy'); return t
@pet()
def PaparazziPug():
    t = base('PaparazziPug', 'sand', 'cream', feet='brown', tail=[T(0, 1.05, .86, .16, .1, rot(0, 0, 90))], hr=(1.02, .82, .82)); floppy(t, 'darkbrown', .84, 2.42, .52); t.ball('darkbrown', t.on(0, -14)[0], (.50, .36, .26), t.on(0, -14)[1], 16); p, R = t.on(0, -8, .22); t.ball('eyek', p, (.13, .10, .08), R); [t.disc('tan', 0, 38 + 12 * i, .30 - .06 * i, .05, .05, 0) for i in range(2)]; p, R = t.on(0, -26, .22); t.ball('pink', p + (0, -.05, 0), (.10, .16, .05), R); t.eyes(33, 5, .27, 'irisb', 1.05, white=True)
    t.blob('red', E(0, 2.76, -.06, .58, .24, .56), E(0, 2.66, -.55, .42, .06, .34), k=.05); t.blob('black', B(0, 1.02, -.68, .34, .25, .17, .06), B(0, 1.28, -.68, .13, .08, .10, .03), k=.03, h=.07); t.lathe('silver', [(0, 0), (.20, 0), (.20, .20), (.15, .20), (0, .14)], (0, 1.02, -.83), rot(-90), 14); t.ball('irisb', (0, 1.02, -.97), (.13, .13, .05)); t.ball('eyew', (.21, 1.17, -.86), (.05, .04, .03)); t.blob('black', path([(.36, 1.1, -.62), (.60, 1.45, -.2)], .045), path([(-.36, 1.1, -.62), (-.60, 1.45, -.2)], .045), k=0, h=.07); return t
@pet(3.2)
def GoldenGoose():
    t = Toy('Pet_GoldenGoose'); t.head = ((0, 2.55, -.42), (.55, .52, .58)); t.blob('gold', E(0, .98, .18, .76, .68, .98), C((0, 1.2, -.3), (0, 2.3, -.32), .36, .32), E(*t.head[0], *t.head[1]), C((0, 1.1, .9), (0, 1.45, 1.45), .3, .1), k=.3); wing(t, 'yellow', 'cream', .74, 1.08, .2, .15, .48, .62, 14); beak(t, 'orange', -10, .25, .13, .46); t.eyes(38, 10, .17, 'irisb'); t.cheeks(58, -14, .1)
    [t.blob('orange', [C((.3 * g, .4, .1), (.3 * g, .1, .05), .08), E(.3 * g, .07, -.18, .24, .07, .32)], k=.06, h=.08) for g in (1, -1)]; t.lathe('red', [(.30, -.06), (.42, 0), (.30, .06)], (0, 1.82, -.32), n=14); [t.slab('red', [(0, 0), (g * .34, .2), (g * .34, -.2)], 0, .07, (0, 1.80, -.72)) for g in (1, -1)]; t.ball('darkred', (0, 1.80, -.74), .1)
    t.lathe('yellow', [(.30, 0), (.36, .02), (.36, .16), (.30, .16)], (0, 2.98, -.40), n=15); [t.ball('red' if i % 2 else 'irisb', (.35 * math.cos(i * 1.2566), 3.07, -.40 + .35 * math.sin(i * 1.2566)), .06, n=6) or horn(t, 'yellow', (.33 * math.cos(i * 1.2566), 3.1, -.40 + .33 * math.sin(i * 1.2566)), (.38 * math.cos(i * 1.2566), 3.38, -.40 + .38 * math.sin(i * 1.2566)), .10, .015, 6) for i in range(5)]; return t
# ------------------------------------------------------------------ neon future
@pet()
def RoboPup():
    t = Toy('Pet_RoboPup'); t.head = ((0, 1.98, -.15), (.9, .72, .75)); t.blob('silver', B(0, 1.98, -.15, .90, .66, .72, .30)); t.blob('steel', B(0, .86, .16, .56, .46, .66, .2)); t.blob('black', B(0, 1.98, -.72, .70, .44, .20, .16), h=.09)
    [t.ball('cyan', (g * .30, 2.03, -.915), (.17, .23, .03), n=12) or t.ball('eyew', (g * .30 + .06, 2.12, -.945), (.05, .06, .02), n=6) for g in (1, -1)]; t.blob('cyan', path([(-.16, 1.74, -.92), (0, 1.69, -.93), (.16, 1.74, -.92)], .03), k=0, h=.05)
    for g in (1, -1): t.blob('blue', B(g * .98, 2.05, -.1, .12, .34, .26, .1, rot(0, 0, 8 * g))); [t.blob('darkgrey', C((g * .36, .72, z), (g * .38, .3, z), .13), k=0) or t.blob('blue', B(g * .38, .17, z - .05, .22, .17, .28, .09)) for z in (-.30, .60)]
    t.lathe('darkgrey', [(.30, 1.22), (.36, 1.26), (.36, 1.36), (.30, 1.42)], (0, 0, 0), n=12); t.lathe('darkgrey', [(.05, 0), (.04, .42)], (0, 2.6, -.1), n=6); t.ball('hot', (0, 3.08, -.1), .13); t.blob('darkgrey', path([(0, 1.1, .78), (0, 1.35, 1.05), (0, 1.65, 1.1)], .07), k=0); t.ball('cyan', (0, 1.72, 1.1), .13); t.ball('cyan', (0, .92, -.50), (.17, .17, .05), n=12); t.blob('blue', B(0, 2.62, -.1, .34, .06, .42, .05)); return t
@pet()
def PixelCat():
    t = Toy('Pet_PixelCat'); b = lambda c, x0, x1, y0, y1, z0, z1: t.slab(c, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (z0 + z1) / 2, (z1 - z0) / 2); b('darkpurple', -.95, .95, 1.25, 2.6, -.95, .55); b('darkpurple', -.55, .55, .35, 1.3, -.4, .75)
    for g in (1, -1): X = lambda a, c: sorted((a * g, c * g)); b('darkpurple', *X(.5, .95), 2.55, 2.9, -.55, -.1); b('darkpurple', *X(.72, .95), 2.85, 3.1, -.55, -.1); b('magenta', *X(.58, .80), 2.58, 2.82, -.62, -.5); b('purple', *X(.18, .55), 0, .42, -.6, -.15); b('purple', *X(.18, .55), 0, .42, .4, .8); b('cyan', *X(.22, .62), 1.75, 2.25, -1.02, -.9); b('eyew', *X(.42, .62), 2.05, 2.25, -1.06, -.95); b('magenta', *X(.62, .85), 1.48, 1.62, -1.0, -.9)
    b('pink', -.1, .1, 1.62, 1.74, -1.03, -.9); b('cyan', -.3, -.1, 1.42, 1.52, -1.0, -.9); b('cyan', .1, .3, 1.42, 1.52, -1.0, -.9); b('cyan', -.1, .1, 1.50, 1.60, -1.0, -.9); b('purple', -.15, .15, .7, 1.0, .7, 1.3); b('purple', -.15, .15, .95, 1.6, 1.15, 1.45); b('cyan', -.15, .15, 1.55, 1.8, 1.15, 1.45); b('cyan', -.35, .35, .6, .72, -.46, -.36); b('magenta', -.35, .35, .85, .97, -.46, -.36); return t
@pet()
def DroneBee():
    t = Toy('Pet_DroneBee'); t.head = ((0, 1.95, -.35), (.74, .66, .62)); t.blob('yellow', E(*t.head[0], *t.head[1])); t.blob('yellow', E(0, 1.35, .42, .64, .58, .86)); [t.lathe('black', [(r * .94, -.10), (r + .03, -.06), (r + .03, .06), (r * .94, .10)], (0, 1.35, z), rot(90), 18) for z, r in ((.35, .60), (.75, .55))]; horn(t, 'black', (0, 1.32, 1.18), (0, 1.25, 1.62), .14); t.eyes(27, 4, .24, 'irisb'); t.cheeks(50, -18); t.smile(-24, .1)
    for g in (1, -1):
        t.blob('black', path([(g * .22, 2.5, -.5), (g * .32, 2.85, -.62), (g * .5, 2.98, -.75)], .05), k=0, h=.07); t.ball('cyan', (g * .52, 3.0, -.77), .12); t.blob('steel', C((g * .4, 1.75, .3), (g * 1.12, 2.15, .3), .09), h=.08); t.lathe('darkgrey', [(0, 0), (.13, 0), (.13, .26), (0, .3)], (g * 1.15, 2.05, .3), n=10); t.lathe('ice', [(.62, 0), (.68, .02), (.68, .07), (.62, .09), (0, .06)], (g * 1.15, 2.33, .3), n=18); t.lathe('cyan', [(.66, -.02), (.74, .03), (.66, .1)], (g * 1.15, 2.33, .3), n=18); [t.ball('black', (g * .25, .92, z), (.09, .16, .09), n=8) for z in (-.02, .4)]
    t.ball('black', (0, .8, .15), (.30, .10, .34)); t.ball('irisr', (0, .72, .0), (.12, .08, .12)); return t
@pet()
def HoloOwl():
    t = base('HoloOwl', 'teal', None, arms=False, legs=False, hr=(.96, .80, .76), body=(.74, .78, .70), k=.35); t.ball('ice', (0, .82, -.16), (.55, .60, .52), n=14); [t.ball('cyan', (x, y, -.60 + .12 * abs(x) + .1 * (y > .9)), (.10, .07, .05), n=6) for x, y in ((-.24, 1.0), (0, 1.0), (.24, 1.0), (-.12, .78), (.12, .78), (0, .56))]
    [t.disc('cyan', g * 26, 5, .44, .44, .06, -.01, n=16) or t.disc('ice', g * 26, 5, .35, .35, .06, .02, n=16) for g in (1, -1)]; t.eyes(26, 5, .24, 'irisp', 1.0); beak(t, 'orange', -10, .13, .16, .22); [horn(t, 'cyan', (g * .55, 2.55, -.2), (g * .95, 3.05, -.12), .22, .03) for g in (1, -1)]; wing(t, 'navy', 'cyan', .74, .95, .1, .14, .52, .42); [t.ball('orange', (g * .25, .1, -.35), (.17, .1, .22), n=8) for g in (1, -1)]; t.lathe('magenta', [(1.02, -.03), (1.10, 0), (1.02, .03)], (0, 2.0, 0), rot(16, 0, 10), 22); return t
def dragon(name, main, belly, bone, skin, iris, horns='bone', spikes='gold', glow=False, tail=True):
    t = base(name, main, belly, feet=None, hr=(.94, .80, .86), tail=path([(0, .5, .6), (.25, .4, 1.15), (.6, .5, 1.5), (.8, .85, 1.55)], [.34, .25, .17, .1]), extra=[E(0, 1.78, -.72, .52, .36, .40)]); [t.ball(spikes, (0, 1.95 + .1, -1.10), (.0001,) * 3, n=6)] if 0 else None; [t.ball('eyek', (g * .18, 1.93, -1.09), (.06, .04, .04), n=6) for g in (1, -1)]; t.blob('eyek', path([(-.34, 1.66, -.98), (0, 1.58, -1.10), (.34, 1.66, -.98)], .025), k=0, h=.045); [horn(t, 'white', (g * .24, 1.64, -1.03), (g * .25, 1.48, -1.06), .06, .01, 6) for g in (1, -1)]
    t.eyes(36, 14, .25, iris, glow=glow); [horn(t, horns, (g * .45, 2.62, .1), (g * .78, 3.2, .42), .19, .03) or horn(t, horns, (g * .78, 2.3, .1), (g * 1.2, 2.45, .3), .13, .02) for g in (1, -1)]; [horn(t, spikes, (0, y, z), (0, y + .28, z + .18), .13, .02, 6) for y, z in ((2.76, .02), (2.55, .42), (2.15, .68), (1.3, .72), (.85, .85))]; bat(t, bone, skin); t.slab(spikes, [(0, .3), (.22, 0), (0, -.22), (-.22, 0)], 0, .07, (.86, 1.05, 1.56), rot(0, 60)); return t
@pet(3.3)
def CyberDragon():
    t = dragon('CyberDragon', 'navy', 'steel', 'darkgrey', 'cyan', 'cyan', 'silver', 'magenta', True); [t.ball('cyan', (0, .5 + .22 * i, -.50 - .06 * (i == 1)), (.26 - .03 * i, .04, .05), n=8) for i in range(4)]; [t.disc('magenta', g * 62, -2 - 10 * i, .22, .035, .04, .0, turn=12 * g) for g in (1, -1) for i in range(2)]; t.disc('cyan', 0, 42, .10, .14, .06, .02, n=6); return t
@pet(3.4)
def GlitchPhoenix():
    t = base('GlitchPhoenix', 'magenta', None, arms=False, legs=False, hr=(.78, .74, .74), body=(.62, .70, .74)); t.ball('yellow', (0, .86, -.18), (.48, .52, .54), n=14); beak(t, 'gold', -8, .18, .17, .36); t.eyes(28, 8, .23, 'irisy'); t.cheeks(50, -14, .12, 'yellow')
    [horn(t, c, (x, 2.62, z), (x * 2.4, 2.62 + h, z + .5), .17, .02) for x, z, h, c in ((0, -.2, .85, 'yellow'), (.18, -.08, .66, 'cyan'), (-.18, -.08, .66, 'cyan'), (.32, .05, .44, 'purple'), (-.32, .05, .44, 'purple'))]
    for g in (1, -1): [horn(t, c, (g * .52, 1.15 - .06 * i, .2), (g * (1.75 - .16 * i), 1.95 - .42 * i, .55), .24, .03) for i, c in enumerate(('purple', 'magenta', 'hot', 'yellow'))]; t.blob('gold', [C((g * .22, .32, -.05), (g * .22, .08, -.1), .06)] + [C((g * .22, .07, -.1), (g * .22 + d, .06, -.38), .06, .04) for d in (-.12, 0, .12)], k=.04, h=.07)
    [horn(t, c, (x * .3, .8, .72), (x, .75 + y, 1.9), .20, .04) for x, y, c in ((0, .5, 'yellow'), (.5, .25, 'cyan'), (-.5, .25, 'cyan'), (.9, -.1, 'purple'), (-.9, -.1, 'purple'))]; [t.blob(c, B(x, y, z, .1, .1, .1, .02), h=.1) for x, y, z, c in ((1.15, 2.75, .1, 'cyan'), (-1.2, 2.45, .2, 'yellow'), (.95, .35, .9, 'cyan'), (-1.05, .5, .7, 'magenta'))]; return t
# ------------------------------------------------------------------ monster wilds
@pet(2.6)
def SlimeBlob():
    t = Toy('Pet_SlimeBlob'); t.head = ((0, 1.1, 0), (1.15, 1.05, 1.1)); t.blob('slime', E(0, 1.05, 0, 1.12, 1.0, 1.06), E(0, .3, 0, 1.42, .32, 1.36), E(.95, .22, -.85, .36, .2, .32), E(-1.1, .2, .5, .34, .2, .4), C((.2, 1.9, .1), (.34, 2.45, .1), .30, .13), k=.35); t.ball('slime', (.42, 2.62, .08), .18); t.eyes(24, 8, .30, 'irisg', 1.25); t.cheeks(46, -10, .18, 'lime'); p, R = t.on(0, -14, -.02); t.ball('darkgreen', p, (.24, .20, .08), R, 14); t.ball('pink', p + R @ (0, -.08, .04), (.14, .09, .05), R, 10)
    [t.disc('lime', a, b, r, r, .05, 0, n=8) for a, b, r in ((60, 40, .13), (-64, 30, .17), (-50, 56, .09), (110, 10, .16), (150, 40, .14), (-130, 14, .12))]; t.disc('white', -34, 48, .20, .10, .04, 0, turn=35); return t
@pet()
def BabyTroll():
    t = base('BabyTroll', 'teal', 'mint', hr=(.98, .82, .84), body=(.70, .68, .64)); [t.blob('teal', C((g * .9, 2.0, -.05), (g * 1.5, 2.32, .1), .24, .07), k=0) or t.blob('pink', C((g * .98, 2.03, -.14), (g * 1.36, 2.23, -.02), .13, .04), k=0, h=.08) for g in (1, -1)]; t.ball('mint', t.on(0, -8)[0], (.24, .20, .24), n=12); t.eyes(29, 6, .24, 'irisy'); t.smile(-28, .2); [horn(t, 'white', (g * .24, 1.58, -.84), (g * .26, 1.84, -.94), .08, .01, 6) for g in (1, -1)]
    [horn(t, c, (x, 2.62, z), (x * 1.7, 3.5 - abs(x) * .8, z + .1), .26, .03) for x, z, c in ((0, -.1, 'hot'), (.28, 0, 'orange'), (-.28, 0, 'orange'), (.16, .25, 'hot'), (-.16, .25, 'hot'))]; t.blob('brown', E(0, .52, .1, .72, .30, .68), k=0); t.lathe('darkbrown', [(.70, .70), (.77, .74), (.77, .84), (.70, .88)], (0, 0, .1), n=16); t.blob('tan', C((.62, .75, -.62), (.86, 1.75, -.72), .10, .24), k=0); return t
@pet()
def YetiCub():
    t = Toy('Pet_YetiCub'); t.head = ((0, 1.95, -.2), (.72, .60, .66)); S = [E(0, 1.95, 0, 1.0, .88, .86), E(0, .9, .1, .84, .80, .74), *mir(C((.4, .2, -.2), (.4, .6, 0), .30), C((.72, 1.2, -.1), (.92, .62, -.3), .27, .24)), *mir(*[C((.75, 2.3 - .32 * i, -.05), (1.12, 2.2 - .36 * i, -.02), .2, .05) for i in range(3)]), *[C((x, 2.6, -.1), (x * 1.6, 3.02, -.12), .22, .05) for x in (-.3, 0, .3)]]; t.blob('ice', S, k=.16); t.ball('blue', (0, 1.90, -.40), (.70, .56, .52), n=18); t.eyes(26, 5, .22, 'irisb'); t.cheeks(46, -18, .13, 'lilac'); t.smile(-24, .16); [horn(t, 'white', (g * .15, 1.64, -.84), (g * .16, 1.78, -.88), .05, .01, 6) for g in (1, -1)]
    [horn(t, 'bone', (g * .62, 2.6, 0), (g * 1.05, 3.02, -.12), .16, .03) or t.ball('blue', (g * .94, .52, -.36), (.18, .16, .18)) or t.ball('blue', (g * .4, .12, -.42), (.24, .12, .20)) for g in (1, -1)]; return t
@pet()
def KrakenKid():
    t = Toy('Pet_KrakenKid'); t.head = ((0, 1.95, 0), (.98, .92, .90)); S = [E(0, 1.95, 0, .98, .92, .90), E(0, 2.45, .15, .72, .72, .70), E(0, 1.05, 0, .60, .5, .60)]
    for i in range(8): a = math.radians(45 * i + 22); u = np.array((math.cos(a), 0, math.sin(a))); S += path([u * .4 + (0, .9, 0), u * .95 + (0, .32, 0), u * 1.35 + (0, .16, 0), u * 1.62 + (0, .42, 0)], [.30, .22, .16, .08])
    t.blob('purple', S, k=.2); [t.ball('pink', (r * math.cos(math.radians(45 * i + 22)), y, r * math.sin(math.radians(45 * i + 22))), (.08, .06, .08), n=6) for i in range(8) for r, y in ((1.05, .44), (1.36, .30))]; t.eyes(25, -4, .29, 'irisy'); t.cheeks(47, -22, .15); t.smile(-24, .12); [t.disc('lilac', a, b, r, r, .05, 0, n=8) for a, b, r in ((20, 52, .13), (-26, 46, .17), (-50, 30, .10), (120, 30, .16), (170, 40, .2))]
    t.lathe('gold', [(.40, 0), (.46, .03), (.46, .18), (.40, .2)], (0, 3.0, .15), n=15); [horn(t, 'gold', (.43 * math.cos(i * 1.2566 + .3), 3.12, .15 + .43 * math.sin(i * 1.2566 + .3)), (.5 * math.cos(i * 1.2566 + .3), 3.45, .15 + .5 * math.sin(i * 1.2566 + .3)), .11, .02, 6) for i in range(5)]; return t
@pet(2.8)
def SkyWhale():
    t = Toy('Pet_SkyWhale'); t.head = ((0, 1.3, -.35), (1.12, .92, 1.15)); t.blob('blue', E(0, 1.3, -.2, 1.12, .92, 1.3), C((0, 1.35, .8), (0, 1.75, 1.9), .52, .18), *mir(C((0, 1.78, 1.9), (.75, 2.1, 2.2), .2, .1)), k=.35); t.ball('ice', (0, 1.02, -.32), (.98, .72, 1.18), n=18); [t.blob('sky', C((x, .55 + .1 * abs(x), -1.05 + .22 * abs(x)), (x, .42, .4), .035), k=0, h=.07) for x in (-.5, -.25, 0, .25, .5)]; t.eyes(44, 4, .23, 'irisy'); t.cheeks(62, -12, .14); t.blob('navy', path([(-.55, 1.12, -1.32), (0, 1.0, -1.52), (.55, 1.12, -1.32)], .03), k=0, h=.05)
    [t.ball('blue', (g * 1.2, .95, -.1), (.55, .12, .32), rot(0, -24 * g, -26 * g), 12) for g in (1, -1)]; [t.slab('yellow', star(.13, .055), 0, .04, *t.on(a, b, .02)) for a, b in ((150, 34), (100, 38), (-120, 30), (-90, 48))]; t.blob('white', E(0, 2.55, -.1, .34, .2, .3), E(.3, 2.68, -.05, .24, .18, .22), E(-.28, 2.66, -.12, .24, .17, .22), C((0, 2.1, -.1), (0, 2.5, -.1), .1, .14), k=.12); return t
# ------------------------------------------------------------------ desert
@pet(3.2)
def Camel():
    t = Toy('Pet_Camel'); t.head = ((0, 2.42, -.92), (.56, .50, .62)); t.blob('tan', E(0, 1.25, .3, .72, .58, .96), E(0, 1.86, .0, .42, .46, .36), E(0, 1.84, .72, .40, .44, .36), C((0, 1.35, -.45), (0, 2.2, -.8), .32, .30), E(*t.head[0], *t.head[1]), E(0, 2.24, -1.34, .38, .30, .34), *mir(C((.40, 1.0, -.30), (.40, .22, -.32), .22, .17), C((.40, 1.0, .88), (.40, .22, .88), .22, .17)), C((0, 1.4, 1.2), (0, .9, 1.42), .09), k=.2); [t.ball('brown', (g * .4, .12, z), (.21, .13, .24), n=8) for g in (1, -1) for z in (-.38, .82)]; t.ball('brown', (0, .85, 1.45), .15)
    ears(t, 'tan', 'pink', .40, 2.86, .26, .13, 50, -.72); t.eyes(40, 14, .18, 'irisb', lid='tan'); [t.ball('eyek', (g * .13, 2.36, -1.64), (.045, .03, .03), n=6) for g in (1, -1)]; t.blob('eyek', path([(-.2, 2.14, -1.60), (0, 2.09, -1.66), (.2, 2.14, -1.60)], .022), k=0, h=.045); t.blob('brown', E(0, 2.88, -.82, .24, .16, .24), k=0)
    t.blob('red', B(0, 1.50, .37, .80, .42, .30, .12), h=.1); [t.ball('gold', (g * .80, 1.14, .37 + d), (.07, .1, .07), n=6) for g in (1, -1) for d in (-.2, 0, .2)]; return t
@pet(2.7)
def Scorpion():
    t = Toy('Pet_Scorpion'); t.head = ((0, .95, -.45), (.92, .64, .76)); t.blob('darkred', E(0, .95, -.45, .92, .64, .76), E(0, .85, .45, .66, .48, .62), k=.15); T_ = [(0, .9, .95), (0, 1.2, 1.45), (0, 1.8, 1.6), (0, 2.35, 1.3), (0, 2.55, .75)]; t.blob('darkred', path(T_, [.26, .24, .21, .18, .16]), k=.05); [t.ball('red', p, .36 - .03 * i, n=12) for i, p in enumerate(T_)]; horn(t, 'gold', (0, 2.55, .55), (0, 2.25, -.05), .20, .02)
    for g in (1, -1): t.blob('red', path([(g * .7, .9, -.8), (g * 1.2, 1.0, -1.15), (g * 1.25, 1.1, -1.5)], .15), k=.1); t.blob('red', E(g * 1.25, 1.18, -1.85, .36, .28, .42), C((g * 1.42, 1.2, -2.0), (g * 1.30, 1.2, -2.5), .17, .05), C((g * 1.02, 1.2, -2.05), (g * 1.12, 1.2, -2.45), .13, .04), k=.08); [t.blob('darkred', path([(g * .6, .75, z), (g * 1.25, .95, z + .1), (g * 1.5, .06, z + .15)], [.12, .1, .05]), k=.05) for z in (-.2, .2, .6)]
    t.eyes(24, 16, .24, 'irisy'); t.cheeks(46, -8, .14, 'orange'); t.smile(-12, .14); [t.lathe('red', [(.50, 0), (.62, .03), (.5, .1)], (0, .85, .2 + .28 * i), rot(90), 14) for i in range(3)]; return t
@pet(3.1)
def SandWorm():
    t = Toy('Pet_SandWorm'); t.head = ((0, 2.3, -.35), (.82, .78, .80)); L = [(0, .35, 1.3, .32), (.1, .5, .85, .42), (.12, .75, .4, .52), (.04, 1.15, .08, .6), (0, 1.65, -.12, .66)]; [t.ball('sand' if i % 2 else 'tan', (x, y, z), r, n=14) for i, (x, y, z, r) in enumerate(L)]; t.blob('sand', E(*t.head[0], *t.head[1])); p, R = t.on(0, -14, .0); t.ball('darkred', p, (.42, .36, .12), R, 16); t.ball('pink', p + R @ (0, -.14, .06), (.22, .13, .08), R, 10)
    for i in range(10): a = math.radians(36 * i); q = R @ np.array((.38 * math.cos(a), .32 * math.sin(a), .10)); e = R @ np.array((.22 * math.cos(a), .19 * math.sin(a), .20)); horn(t, 'white', p + q, p + e, .07, .01, 6)
    t.eyes(32, 26, .23, 'irisr'); [horn(t, 'brown', (g * .4 * i, 2.95 - .12 * abs(i), -.1), (g * .6 * i, 3.35 - .15 * abs(i), .15), .13, .02, 6) for g in (1, -1) for i in ((0, 1) if g > 0 else (1,))]; t.lathe('sand', [(1.35, 0), (1.1, .16), (.7, .3), (0, .34)], (0, 0, .7), n=18); return t
@pet(3.2)
def Sphinx():
    t = Toy('Pet_Sphinx'); t.head = ((0, 2.15, -.42), (.74, .74, .70)); t.blob('sand', E(*t.head[0], *t.head[1]), E(0, .95, .3, .66, .60, .98), *mir(C((.40, .2, -1.0), (.42, .42, .1), .23, .3), E(.46, .4, .85, .36, .40, .46)), C((0, 1.2, -.3), (0, 1.7, -.4), .5, .4), path([(0, .5, 1.2), (.4, .4, 1.6), (.7, .7, 1.7)], [.14, .11, .1]), k=.2); t.ball('blue', (.72, .82, 1.7), .17)
    t.blob('gold', E(0, 2.36, -.12, .96, .74, .72), *mir(C((.82, 2.1, -.2), (.74, 1.25, -.42), .28, .2)), k=.15); t.ball('sand', (0, 2.10, -.62), (.70, .60, .56), n=16); [t.lathe('blue', [(.93 - .1 * i, -.045), (1.0 - .1 * i, 0), (.93 - .1 * i, .045)], (0, 2.42 + .2 * i, -.12), n=20) for i in range(3)]; [t.ball('blue', (g * .78, 1.72 - .2 * i, -.52 - .02 * i), (.25, .05, .16), n=8) for g in (1, -1) for i in range(3)]
    t.head = ((0, 2.10, -.62), (.70, .60, .56)); t.eyes(26, 2, .21, 'irisb'); [t.disc('eyek', g * 48, -2, .16, .035, .03, .01, turn=-16 * g, n=8) for g in (1, -1)]; t.smile(-26, .1); t.ball('sand', t.on(0, -8)[0], (.08, .07, .08)); horn(t, 'blue', (0, 1.55, -1.02), (0, 1.12, -1.1), .11, .08); t.blob('blue', path([(0, 2.78, -.80), (0, 3.02, -.98), (0, 3.22, -.90)], [.09, .1, .07]), k=.02, h=.07); [t.ball('gold', (g * .4, .14, -1.2), (.24, .14, .16), n=8) for g in (1, -1)]; return t
@pet(3.4)
def MirageGenie():
    t = Toy('Pet_MirageGenie'); t.head = ((0, 2.3, -.1), (.80, .72, .72)); t.blob('sky', E(*t.head[0], *t.head[1]), E(0, 1.32, 0, .56, .46, .42), *mir(C((.5, 1.55, 0), (.86, 1.2, -.2), .19, .16), C((.86, 1.2, -.2), (.3, 1.15, -.55), .16, .14)), path([(0, 1.1, 0), (.12, .8, .1), (-.1, .58, .12), (.05, .42, .1)], [.44, .32, .2, .1]), k=.18); ears(t, 'sky', None, .74, 2.42, .34, .13, 72, -.05); t.eyes(26, 4, .22, 'irisp'); t.cheeks(46, -16, .13, 'lilac'); t.smile(-24, .15)
    t.lathe('purple', [(.62, 2.72), (.74, 2.80), (.72, 3.0), (.44, 3.18), (0, 3.24)], (0, 0, -.06), n=16); t.lathe('gold', [(.66, 2.66), (.78, 2.72), (.66, 2.80)], (0, 0, -.06), n=16); t.ball('irisr', (0, 2.88, -.80), (.13, .15, .07)); horn(t, 'magenta', (0, 2.98, -.74), (0, 3.5, -.72), .12, .02); [t.lathe('gold', [(.17, -.06), (.21, 0), (.17, .06)], (g * .62, 1.2, -.36), rot(0, 0, 60 * g), 10) for g in (1, -1)]; t.lathe('purple', [(.50, 1.0), (.60, 1.05), (.58, 1.2), (.50, 1.24)], n=16); t.ball('gold', (0, 1.12, -.52), .12)
    t.lathe('gold', [(0, 0), (.46, 0), (.40, .08), (.20, .14), (.66, .30), (.62, .46), (.24, .54), (.12, .56)], (0, 0, .1), n=18); t.blob('gold', path([(.55, .36, .1), (.95, .42, .1), (1.15, .62, .1)], [.13, .1, .07]), path([(-.55, .46, .1), (-.92, .5, .1), (-.9, .2, .1), (-.56, .24, .1)], .06), k=.03, h=.08); return t
# ------------------------------------------------------------------ snow
@pet()
def Penguin():
    t = base('Penguin', 'navy', 'white', arms=False, legs=False, hr=(.88, .80, .80), body=(.76, .82, .72), k=.35); [t.disc('white', g * 24, -2, .40, .46, .08, -.02, n=16) for g in (1, -1)]; t.disc('white', 0, -18, .42, .30, .08, -.02); beak(t, 'orange', -10, .20, .12, .30); t.eyes(25, 6, .21, 'irisb'); t.cheeks(43, -14, .13); [t.ball('navy', (g * .80, .98, 0), (.13, .48, .28), rot(-8, 0, 24 * g), 10) or t.ball('orange', (g * .32, .10, -.36), (.26, .1, .34), rot(0, -12 * g, 0), 10) for g in (1, -1)]
    t.lathe('red', [(.60, 1.32), (.76, 1.38), (.76, 1.54), (.60, 1.60)], n=18); t.blob('red', C((.42, 1.4, -.62), (.52, .92, -.78), .13, .15), k=0, h=.09); t.blob('red', E(0, 2.72, -.05, .56, .30, .54), k=0); t.lathe('white', [(.60, 2.56), (.74, 2.62), (.74, 2.76), (.60, 2.82)], (0, 0, -.05), n=18); t.ball('white', (0, 3.08, -.05), .19); return t
@pet()
def SnowFox():
    t = base('SnowFox', 'white', None, feet='sky', tail=path([(0, .5, .65), (.5, .6, 1.15), (.85, 1.15, 1.2), (.8, 1.75, .95)], [.22, .38, .42, .16]), hr=(1.0, .78, .82), extra=[E(0, 1.78, -.80, .34, .24, .34), E(0, 1.2, -.22, .48, .36, .40)]); ears(t, 'white', 'sky', .58, 2.60, .84, .34, 15); t.ball('sky', (.80, 1.86, .92), (.18, .24, .18), rot(-30)); t.ball('eyek', (0, 1.90, -1.12), (.11, .08, .08), n=8); t.eyes(30, 4, .23, 'irisb', lid=None); t.cheeks(50, -14, .14); [t.disc('sky', g * 72, -14, .22, .15, .05, -.01, n=10) for g in (1, -1)]; t.slab('sky', star(.18, .05, 6), 0, .04, *t.on(0, 42, .01)); t.blob('eyek', path([(-.12, 1.70, -1.08), (0, 1.66, -1.12), (.12, 1.70, -1.08)], .022), k=0, h=.04); return t
@pet()
def Mammoth():
    t = Toy('Pet_Mammoth'); t.head = ((0, 1.98, -.42), (.92, .82, .80)); t.blob('brown', E(*t.head[0], *t.head[1]), E(0, 1.15, .4, .92, .82, .95), *mir(C((.46, .8, -.18), (.46, .28, -.2), .30), C((.46, .8, .95), (.46, .28, .95), .30)), path([(0, 1.8, -1.1), (0, 1.25, -1.45), (0, .75, -1.5), (0, .55, -1.8)], [.30, .22, .17, .13]), k=.2); [horn(t, 'darkbrown', (x, 2.62, z), (x * 1.5, 3.1 - abs(x) * .4, z + .15), .24, .03) for x, z in ((0, -.35), (.26, -.3), (-.26, -.3), (.12, -.05), (-.12, -.05))]
    for g in (1, -1): t.ball('brown', (g * 1.02, 2.0, -.15), (.14, .50, .42), rot(0, 20 * g, 10 * g), 12); t.ball('pink', (g * 1.06, 1.98, -.22), (.10, .36, .30), rot(0, 20 * g, 10 * g), 10); t.blob('bone', path([(g * .42, 1.62, -1.0), (g * .62, 1.2, -1.45), (g * .55, 1.12, -1.85), (g * .38, 1.36, -2.05)], [.14, .13, .1, .04]), k=.04); [t.ball('bone', (g * .46 + d, .10, z), (.08, .08, .06), n=6) for z in (-.48, .68) for d in (-.16, 0, .16)]
    [horn(t, 'darkbrown', (1.0 * 0.86 * math.cos(math.radians(a)), .85, .4 + .92 * math.sin(math.radians(a))), (.95 * math.cos(math.radians(a)), .28, .4 + 1.02 * math.sin(math.radians(a))), .20, .03, 6) for a in (0, 25, 50, 90, 130, 155, 180, -20, 200)]; t.eyes(30, 8, .21, 'irisb'); t.cheeks(50, -10, .14); return t
@pet(3.3)
def FrostDragon():
    t = dragon('FrostDragon', 'sky', 'white', 'blue', 'ice', 'irisb', 'ice', 'white'); [horn(t, 'ice', (g * .3, 1.42, -.45), (g * .52, 1.22, -.72), .14, .02, 6) for g in (1, -1)]; t.slab('white', star(.2, .06, 6), 0, .04, *t.on(0, 46, .02)); t.cheeks(58, -6, .13); return t
@pet(3.3)
def AuroraSpirit():
    t = Toy('Pet_AuroraSpirit'); t.head = ((0, 2.1, 0), (.86, .80, .78)); t.blob('mint', E(*t.head[0], *t.head[1]), C((0, 1.6, .0), (0, .9, .15), .6, .46), k=.25); t.blob('cyan', C((0, .95, .15), (.12, .45, .4), .46, .28), C((.12, .45, .4), (-.1, .12, .95), .28, .08), k=.15); [t.blob(c, path([(g * .5, 1.45, .1), (g * 1.05, 1.62, .3), (g * 1.45, 1.3, .55), (g * 1.85, 1.5, .7)], [.19, .17, .13, .04]), k=.1) for g, c in ((1, 'lilac'), (-1, 'lilac'))]
    [horn(t, c, (x, 2.7, z), (x * 2.1, 3.55 - abs(x), z + .3), .20, .02) for x, z, c in ((0, 0, 'lilac'), (.3, .05, 'cyan'), (-.3, .05, 'cyan'), (.52, .1, 'magenta'), (-.52, .1, 'magenta'))]; t.eyes(24, 2, .25, 'irisp', 1.3); t.cheeks(45, -18, .14, 'lilac'); t.smile(-24, .1); t.slab('yellow', star(.2, .09), 0, .05, *t.on(0, 38, .03)); [t.ball(c, (x, y, z), r, n=8) for x, y, z, r, c in ((1.1, 2.6, -.2, .1, 'cyan'), (-1.2, 2.3, -.1, .13, 'lilac'), (.9, .7, -.3, .09, 'mint'), (-.8, .5, .1, .11, 'cyan'))]; t.lathe('white', [(.98, -.03), (1.05, 0), (.98, .03)], (0, 1.35, .05), rot(12, 0, -10), 22); return t
# ------------------------------------------------------------------ weekend event
@pet()
def DiscoBall():
    t = Toy('Pet_DiscoBall'); t.head = ((0, 1.62, 0), (1.05, 1.05, 1.05)); n, m = 16, 9; V, N, F = [], [], []
    for i in range(m):
        for j in range(n):
            u = lambda a, b: np.array((math.sin(math.pi * a / m) * math.cos(2 * math.pi * b / n), math.cos(math.pi * a / m), math.sin(math.pi * a / m) * math.sin(2 * math.pi * b / n))); c = u(i + .5, j + .5); V_ = [u(i + a, j + b) * 1.05 for a, b in ((.06, .06), (.94, .06), (.94, .94), (.06, .94))]; col = ('silver', 'white', 'silver', 'lilac', 'cyan', 'silver', 'pink')[(i * 5 + j * 3) % 7]; t.add(col, [v + (0, 1.62, 0) for v in V_], [c] * 4, [(0, 2, 1), (0, 3, 2)])
    t.ball('darkgrey', (0, 1.62, 0), 1.02, n=16); glasses(t, 'magenta', 'black', 8, .34, 24); t.smile(-16, .2); t.lathe('gold', [(.24, 0), (.24, .16), (.1, .2), (.1, .3)], (0, 2.62, 0), n=10); t.blob('gold', T(0, 3.0, 0, .12, .045, rot(90)), h=.05)
    for g in (1, -1): t.blob('magenta', path([(g * .95, 1.5, 0), (g * 1.4, 1.4 + .3 * g, -.1), (g * 1.5, 1.7 + .5 * g, -.2)], .09), k=.02, h=.08); t.ball('white', (g * 1.52, 1.82 + .5 * g, -.22), .2, n=10); t.blob('magenta', C((g * .35, .7, 0), (g * .38, .25, -.05), .1), k=0, h=.08); t.ball('white', (g * .4, .14, -.16), (.22, .14, .34), n=10); t.ball('magenta', (g * .4, .06, -.16), (.24, .07, .36), n=10)
    return t
@pet()
def Firefly():
    t = Toy('Pet_Firefly'); t.head = ((0, 2.05, -.3), (.82, .74, .72)); t.blob('darkbrown', E(*t.head[0], *t.head[1]), E(0, 1.22, .1, .48, .46, .46), *mir(C((.36, 1.3, -.2), (.62, 1.0, -.45), .09, .08), C((.25, .95, 0), (.32, .5, -.15), .1, .1)), k=.15); t.disc('peach', 0, -4, .64, .52, .12, -.03, n=18); t.eyes(23, 2, .23, 'irisy'); t.cheeks(38, -20, .12); t.smile(-24, .1); t.blob('yellow', E(0, 1.0, .85, .58, .56, .74)); [t.lathe('lime', [(r * .95, -.05), (r + .02, 0), (r * .95, .05)], (0, 1.0, z), rot(90), 16) for z, r in ((.6, .55), (.95, .56), (1.25, .46))]
    for g in (1, -1): t.ball('red', (g * .36, 1.55, .5), (.34, .10, .62), rot(24, 24 * g, -22 * g), 12); t.ball('ice', (g * .92, 1.75, .5), (.62, .05, .32), rot(0, -28 * g, 22 * g), 12); t.blob('darkbrown', path([(g * .25, 2.7, -.35), (g * .42, 3.05, -.5), (g * .68, 3.1, -.62)], .05), k=0, h=.07); t.ball('yellow', (g * .72, 3.1, -.64), .12); t.ball('red', (g * .33, .42, -.2), (.17, .14, .24), n=10)
    return t
@pet(3.4)
def MoonUnicorn():
    t = Toy('Pet_MoonUnicorn'); t.head = ((0, 2.15, -.55), (.72, .66, .70)); t.blob('white', E(*t.head[0], *t.head[1]), E(0, 1.92, -1.1, .42, .34, .34), C((0, 1.3, -.2), (0, 2.0, -.4), .44, .40), E(0, 1.1, .28, .62, .54, .82), *mir(C((.36, .9, -.22), (.38, .25, -.26), .21, .17), C((.36, .9, .78), (.38, .25, .80), .21, .17)), k=.2); [t.lathe('lilac', [(0, 0), (.21, 0), (.19, .22), (0, .22)], (g * .38, 0, z), n=10) for g in (1, -1) for z in (-.28, .80)]; ears(t, 'white', 'pink', .40, 2.78, .36, .16, 18, -.4)
    for i in range(6): horn(t, ('gold', 'yellow')[i % 2], (0, 2.72 + .14 * i, -.88 - .05 * i), (0, 2.98 + .14 * i, -.97 - .05 * i), .145 - .02 * i, .10 - .018 * i, 8)
    M = [(0, 2.80, -.62), (.05, 2.95, -.2), (.1, 2.7, .22), (.14, 2.2, .40), (.12, 1.7, .42)]; [t.ball(c, p, (.24, .32, .28), rot(20 * i), 10) for i, (p, c) in enumerate(zip(M, ('purple', 'magenta', 'pink', 'cyan', 'purple')))]; [t.blob(c, path([(x, 1.35, 1.0), (x * 1.5, 1.5, 1.45), (x * 2.4, .95, 1.8), (x * 3, .5, 1.75)], [.13, .19, .18, .05]), k=.05) for x, c in ((-.12, 'purple'), (0, 'magenta'), (.12, 'cyan'))]
    t.eyes(36, 10, .23, 'irisp'); t.cheeks(56, -10, .13); [t.ball('eyek', (g * .13, 1.98, -1.41), (.04, .03, .03), n=6) for g in (1, -1)]; t.blob('eyek', path([(-.15, 1.80, -1.36), (0, 1.76, -1.40), (.15, 1.80, -1.36)], .02), k=0, h=.04)
    c = [(.30 * math.cos(math.radians(a)), .30 * math.sin(math.radians(a))) for a in range(50, 311, 26)]; d = [(.10 + .22 * math.cos(math.radians(a)), .22 * math.sin(math.radians(a))) for a in range(300, 59, -30)]; [t.slab('yellow', [(q[0] * g, q[1]) for q in c + d], 0, .04, (g * .60, 1.2, .42), rot(0, 90)) for g in (1, -1)]; return t
