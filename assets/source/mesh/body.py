"""Avatar parts: one block body, hands, shoes, clothes to wear on top, hats, face things and hair made of single strands.
Everything is modelled where it sits on the body (feet at y 0, neck 3.2, head top 4.24, front -Z). Tinted in Roblox, so a mesh is grey here."""
from geo import *
import random
OUT = []
HR, HB, HT = .52, 3.2, 4.24                                      # head radius, bottom, top
def reg(name, hard=42):
    def w(fn): g = Geo(); fn(g); OUT.append((name, g, hard)); return fn
    return w
def R(x0, y0, x1, y1, W=1024, H=1024): return (x0 / W, 1 - y1 / H, x1 / W, 1 - y0 / H)
Z = (.998, .998, .999, .999)                                    # empty corner of every clothes picture
TOP = dict(front=R(8, 8, 408, 348), back=R(416, 8, 816, 348), right=R(824, 8, 1016, 348), left=R(824, 8, 1016, 348), top=R(824, 360, 1016, 450), bottom=Z)
def limb(y0, y1): return dict(front=R(8, y0, 200, y1), right=R(208, y0, 400, y1), left=R(208, y0, 400, y1), back=R(408, y0, 600, y1), top=R(616, y0, 808, y0 + 90), bottom=Z)
HIPS = dict(front=R(8, 8, 408, 108), back=R(416, 8, 816, 108), right=R(824, 8, 1016, 108), left=R(824, 8, 1016, 108), top=Z, bottom=Z)

# ---- body
reg('Torso')(lambda g: g.rbox((0, 2.54, 0), (1.6, 1.36, .8), .07, n=4, rects=TOP))
reg('Hip')(lambda g: g.rbox((0, 1.74, 0), (1.58, .40, .78), .06, n=3, rects=HIPS))
reg('ArmU')(lambda g: g.rbox((1.2, 2.785, 0), (.8, .87, .8), .075, n=4, rects=limb(360, 576)))
reg('ArmL')(lambda g: g.rbox((1.2, 2.10, 0), (.78, .70, .78), .06, n=3, rects=limb(588, 760)))
reg('LegU')(lambda g: g.rbox((.4, 1.25, 0), (.79, .82, .79), .06, n=3, rects=limb(120, 320)))
reg('LegL')(lambda g: g.rbox((.4, .60, 0), (.77, .70, .77), .05, n=3, rects=limb(332, 500)))
@reg('Hand')
def _(g): g.rbox((1.2, 1.66, .0), (.74, .34, .74), .1, n=4); g.rbox((.92, 1.70, -.36), (.2, .26, .2), .08, n=3)
@reg('HandL')
def _(g): g.rbox((-1.2, 1.66, .0), (.74, .34, .74), .1, n=4); g.rbox((-.92, 1.70, -.36), (.2, .26, .2), .08, n=3)
@reg('Joint')
def _(g): g.lathe([(0, -.36), (.33, -.36), (.375, -.32), (.375, .32), (.33, .36), (0, .36)], 'x', n=20)
@reg('Neck')
def _(g): g.lathe([(.24, 3.1), (.24, 3.3)], n=16)
prof = [(0, HB), (.34, HB), (.42, HB + .02), (.475, HB + .07), (.50, HB + .15), (HR, HB + .30), (HR, HT - .30), (.505, HT - .19), (.46, HT - .09), (.38, HT - .025), (.28, HT), (0, HT)]
def head(q):
    def f(g):
        """face = one quarter of a picture seen straight from the front, the rest points at an empty spot"""
        P = np.array(prof); P[:, 0] *= 1; n = 40; t = np.linspace(0, TAU, n, endpoint=False); G_ = np.stack([P[:, :1] * np.sin(t), np.repeat(P[:, 1:], n, 1), -P[:, :1] * np.cos(t)], -1); F, U = [], []; V = G_.reshape(-1, 3); ox, oy = (q % 2) * .5, .5 - (q // 2) * .5
        for i in range(len(P) - 1):
            for j in range(n):
                f_ = (i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n); a = (j + .5) / n * 360; a = min(a, 360 - a); front = a < 72 and 2 < i < 8
                U.append([(ox + .5 * (.5 - V[k][0] / 1.04), oy + .5 * (V[k][1] - HB) / 1.04) if front else (ox + .004, oy + .004) for k in f_]); F.append(f_)
        g.add(V, F, U)
    return f
for q in range(4): reg('Head%d' % q, 60)(head(q))
@reg('Shoe')
def _(g):
    g.rbox((.4, .24, -.10), (.84, .36, 1.02), .12, n=4, taper=lambda v: v * np.stack([1 - .10 * np.clip(-v[:, 2] - .2, 0, 1), 1 - .0 * v[:, 2], np.ones(len(v))], 1) - np.stack([0 * v[:, 0], np.clip(-v[:, 2] - .12, 0, 1) * np.clip(v[:, 1] + .18, 0, 1) * .75, 0 * v[:, 0]], 1)); g.rbox((.4, .38, .12), (.86, .2, .62), .08, n=3); g.rbox((.4, .42, -.24), (.40, .10, .44), .05, n=3, R=rot(-20))
@reg('Sole')
def _(g):
    g.rbox((.4, .07, -.11), (.88, .14, 1.08), .06, n=3); [g.rbox((.4, .40 - .045 * i, -.20 - .10 * i), (.46, .035, .05), .015, n=2) for i in range(4)]
@reg('Boot')
def _(g): g.rbox((.4, .24, -.08), (.86, .40, .98), .13, n=4); g.rbox((.4, .56, 0), (.87, .46, .87), .08, n=3); g.rbox((.4, .78, 0), (.90, .10, .90), .04, n=3)

# ---- clothes on top
def shell(g, w, h0, h1, d, gap0, gap1, t=.05, flare=0, lap=.0):
    """open jacket round the torso: starts and ends at the front, gap = half opening at the bottom / top"""
    ys = np.linspace(h0, h1, 7); P = []
    for y in ys:
        k = (y - h0) / (h1 - h0); a, b, q = w + flare * (1 - k), d + flare * (1 - k), gap0 + (gap1 - gap0) * k; c = [(q, -b), (a * .8, -b), (a, -b * .8), (a, b * .8), (a * .8, b), (0, b)]; c = fillet(c, .5, 4, 2); full = np.concatenate([c, (c * (-1, 1))[::-1][1:]]); P.append([(x, y, z) for x, z in full])
    P = np.array(P); o = P; C_ = np.array((0, 0, 0)); N = P * (1, 0, 1); N /= np.linalg.norm(N, axis=-1, keepdims=True); i = P - N * t; m = P.shape[1]; uv = np.array([(j / (m - 1) * 2, k / 6 * .85) for k in range(7) for j in range(m)]); g.grid(o, uv, flip=False); g.grid(i, uv, flip=True)
    for e in (0, m - 1): g.grid(np.stack([o[:, e], i[:, e]], 1), 'white', flip=e == 0)
    g.grid(np.stack([o[0], i[0]]), 'white', flip=True)
@reg('Jacket')
def _(g):
    shell(g, .86, 1.72, 3.24, .47, .30, .24)
    for s in (1, -1): g.rbox((.30 * s, 2.86, -.475), (.16, .62, .05), .02, n=2, R=rot(0, 0, -9 * s)); g.rbox((.33 * s, 3.18, -.40), (.22, .14, .2), .05, n=3, R=rot(0, 0, -20 * s)); g.rbox((.60 * s, 2.12, -.475), (.26, .05, .03), .012, n=2, R=rot(0, 0, 14 * s))
    g.rbox((0, 3.22, .34), (.86, .16, .22), .07, n=3)
@reg('CoatTail')
def _(g): shell(g, .86, .72, 1.80, .47, .30, .30, flare=.12)
@reg('Hood')
def _(g):
    t = np.linspace(-2.2, 2.2, 13); g.tube([(.46 * S(a), 3.22 - .06 * C(a), .08 + .40 * C(a) * (1 if C(a) > 0 else .8)) for a in t], [.07 + .08 * max(0, C(a)) for a in t], n=8, flat=.9); g.rbox((0, 3.06, .46), (.72, .5, .26), .12, n=4, taper=lambda v: v * np.stack([1 + .5 * v[:, 1], np.ones(len(v)), np.ones(len(v))], 1)); [g.tube([(.13 * s, 3.16, -.41), (.14 * s, 2.95, -.44), (.13 * s, 2.72, -.435)], .018, n=6) for s in (1, -1)]
@reg('HoodUp')
def _(g):
    a = np.linspace(-1, 1, 15); rows = []
    for z, k in ((-.50, .94), (-.42, 1.02), (-.1, 1.06), (.3, 1.04), (.52, .86), (.64, .5), (.68, .02)): rows.append([(.60 * k * S(q * 2.5), 3.70 + .62 * k * C(q * 2.5) * (1.02 if C(q * 2.5) > 0 else .9), z + .06 * C(q * 2.5)) for q in a])
    g.grid(np.array(rows), flip=True); g.grid(np.array(rows[:3]) * (.95, 1, 1) + (0, .0, .01), flip=False); g.tube(np.array(rows[0]), .05, n=8)
@reg('Collar')
def _(g):
    for s in (1, -1): g.rbox((.17 * s, 3.15, -.40), (.26, .13, .05), .02, n=2, R=rot(-14, -8 * s, -26 * s))
    g.rbox((0, 3.23, .18), (.74, .12, .42), .06, n=3)
@reg('Tie')
def _(g): g.plate([(-.06, 3.06), (.06, 3.06), (.12, 2.12), (0, 1.98), (-.12, 2.12)], -.45, -.415, axis='z', bevel=.008); g.rbox((0, 3.09, -.425), (.17, .14, .08), .035, n=3)
@reg('Bow')
def _(g): [g.rbox((.14 * s, 3.08, -.44), (.24, .2, .08), .035, n=3, taper=lambda v, s=s: v * np.stack([np.ones(len(v)), .75 + 1.6 * s * v[:, 0], np.ones(len(v))], 1)) for s in (1, -1)]; g.rbox((0, 3.08, -.45), (.1, .12, .1), .03, n=3)
@reg('Scarf')
def _(g):
    t = np.linspace(0, TAU, 20, endpoint=False); [g.tube([((.42 + d) * S(a), y + .04 * S(3 * a), -.02 - (.38 + d) * C(a)) for a in t], .10, n=8, flat=1.1, close=True) for y, d in ((3.13, .04), (3.25, 0))]; g.rbox((.26, 2.72, -.47), (.26, .72, .09), .035, n=3, R=rot(0, 0, 5)); [g.rbox((.17 + .06 * i + .035, 2.32, -.47), (.035, .14, .05), .012, n=2) for i in range(4)]
def skirt(y0, y1, w0, d0, w1, d1, folds, amp):
    def f(g):
        n = folds * 4; t = np.linspace(0, TAU, n, endpoint=False); rows = []
        for k in np.linspace(0, 1, 6): e = .5; rows.append([(np.sign(S(a)) * abs(S(a)) ** e * (w1 + (w0 - w1) * (1 - k) ** 1.3 + amp * (1 - k) * C(folds * a)), y0 + (y1 - y0) * k, -np.sign(C(a)) * abs(C(a)) ** e * (d1 + (d0 - d1) * (1 - k) ** 1.3 + amp * (1 - k) * C(folds * a))) for a in t])
        r = np.array(rows); uv = np.array([(j / n * 6, .04 + .9 * i / 5) for i in range(6) for j in range(n + 1)]); r2 = np.concatenate([r, r[:, :1]], 1); g.grid(r2, uv); g.grid(r2 * (.97, 1, .97), uv, flip=True)
    return f
reg('Skirt', 60)(skirt(1.02, 1.92, 1.04, .72, .815, .425, 14, .035)); reg('LongSkirt', 60)(skirt(.42, 1.92, 1.08, .80, .815, .425, 12, .04)); reg('Trim', 60)(skirt(1.0, 1.10, 1.06, .74, 1.03, .715, 14, .035))
@reg('Apron')
def _(g): g.plate([(-.56, 2.86), (.56, 2.86), (.62, 2.1), (.70, 1.9), (.66, 1.0), (-.66, 1.0), (-.70, 1.9), (-.62, 2.1)], -.475, -.44, axis='z', bevel=.012); g.rbox((0, 1.55, -.485), (.7, .42, .03), .012, n=2); [g.tube([(.5 * s, 2.84, -.45), (.46 * s, 3.2, -.36), (.40 * s, 3.27, 0), (.3 * s, 3.2, .42)], .03, n=6, flat=.5) for s in (1, -1)]; g.rbox((0, 1.98, 0), (1.68, .08, .88), .03, n=3)
@reg('Backpack')
def _(g): g.rbox((0, 2.56, .70), (1.16, 1.28, .56), .17, n=4); g.rbox((0, 2.30, 1.0), (.84, .58, .2), .08, n=3); g.rbox((0, 3.18, .70), (.3, .12, .1), .04, n=3)
@reg('Straps')
def _(g):
    for s in (1, -1): g.tube([(.46 * s, 2.0, .42), (.50 * s, 2.0, -.30), (.48 * s, 2.3, -.445), (.46 * s, 2.9, -.445), (.44 * s, 3.18, -.36), (.44 * s, 3.265, 0), (.44 * s, 3.18, .38), (.44 * s, 2.9, .47)], .08, n=8, flat=.4, up=[(0, 0, 1), (0, 0, -1), (0, 0, -1), (0, 0, -1), (0, .8, -.8), (0, 1, 0), (0, .8, .8), (0, 0, 1)]); g.rbox((.47 * s, 2.55, -.485), (.2, .08, .03), .012, n=2)
    g.rbox((0, 2.9, .99), (.86, .03, .03), .012, n=2); g.rbox((0, 2.30, 1.105), (.6, .03, .02), .008, n=2)
@reg('Belt')
def _(g): g.rbox((0, 1.90, 0), (1.645, .13, .845), .03, n=3)
@reg('Buckle')
def _(g): g.rbox((0, 1.90, -.435), (.24, .19, .04), .02, n=2); g.rbox((0, 1.90, -.455), (.14, .10, .02), .01, n=2)
@reg('Bag')
def _(g): g.rbox((.46, 1.74, -.60), (.78, .56, .28), .08, n=3); g.rbox((.46, 1.88, -.735), (.80, .30, .05), .02, n=2); g.rbox((.46, 1.76, -.77), (.14, .12, .03), .01, n=2); g.tube([(.74, 1.95, -.50), (.30, 2.42, -.455), (-.34, 3.06, -.455), (-.50, 3.235, -.34), (-.54, 3.27, 0), (-.50, 3.2, .38), (-.1, 2.7, .455), (.70, 1.95, .455), (.86, 1.80, .1), (.82, 1.86, -.44)], .07, n=8, flat=.3, up=[(0, 0, -1), (0, 0, -1), (0, 0, -1), (0, .8, -.8), (0, 1, 0), (0, .8, .8), (0, 0, 1), (0, 0, 1), (1, 0, 0), (.5, 0, -1)])
def cape(y0, y1, w0, w1, z0, z1):
    def f(g):
        rows = [[(x * (w1 + (w0 - w1) * k), y1 + (y0 - y1) * k, z1 + (z0 - z1) * k ** .8 + .05 * (k + .15) * C(x * 9)) for x in np.linspace(-1, 1, 21)] for k in np.linspace(0, 1, 6)]; r = np.array(rows); uv = np.array([(j / 20 * 2, .9 - .85 * i / 5) for i in range(6) for j in range(21)]); g.grid(r, uv, flip=False); g.grid(r - (0, 0, .05), uv, flip=True)
    return f
reg('CapeA', 60)(cape(1.75, 3.26, .98, .72, .64, .44)); reg('CapeB', 60)(cape(.42, 1.80, 1.16, .97, .80, .62)); reg('CapeFull', 60)(cape(.52, 3.26, 1.12, .72, .80, .44))
@reg('CapeCollar')
def _(g): g.tube([(-.74, 3.16, .3), (-.66, 3.24, -.2), (-.3, 3.16, -.44), (0, 3.10, -.46), (.3, 3.16, -.44), (.66, 3.24, -.2), (.74, 3.16, .3)], .085, n=8); g.lathe([(0, -.03), (.10, -.03), (.12, .0), (.12, .03)], 'z', (0, 3.10, -.52), 18)
@reg('Star')
def _(g): g.plate([(( .30 if i % 2 == 0 else .13) * S(math.pi * i / 5), 2.68 + (.30 if i % 2 == 0 else .13) * C(math.pi * i / 5)) for i in range(10)], -.445, -.405, axis='z', bevel=.012)
@reg('Bangle')
def _(g): g.rbox((1.2, 1.93, 0), (.85, .16, .85), .05, n=3)
@reg('Suspenders')
def _(g): [g.tube([(.42 * s, 1.86, -.42), (.46 * s, 2.5, -.43), (.44 * s, 3.18, -.36), (.42 * s, 3.25, 0), (.36 * s, 3.1, .42), (.2 * s, 1.9, .42)], .06, n=6, flat=.35, up=[(0, 0, -1), (0, 0, -1), (0, .7, -.7), (0, 1, 0), (0, .5, .9), (0, 0, 1)]) for s in (1, -1)]
@reg('Shoulder')
def _(g): g.rbox((1.2, 3.12, 0), (.98, .36, .98), .16, n=4); g.rbox((1.22, 2.90, 0), (.92, .2, .92), .08, n=3)
@reg('Plate')
def _(g): g.rbox((0, 2.60, 0), (1.72, 1.16, .94), .16, n=4, taper=lambda v: v * np.stack([1 + .10 * v[:, 1], np.ones(len(v)), 1 + .16 * v[:, 1]], 1)); g.rbox((0, 1.96, 0), (1.66, .22, .90), .07, n=3)

# ---- hats and face things
y1 = HT
@reg('Beanie')
def _(g):
    n = 40; t = np.linspace(0, TAU, n, endpoint=False); pr = [(.565, 3.96), (.60, 3.99), (.605, 4.10), (.58, 4.16), (.55, 4.17), (.555, 4.28), (.50, 4.42), (.38, 4.53), (.20, 4.59), (0, 4.61)]
    g.grid(np.array([[(r * (1 + (.022 if i > 3 or 0 < i < 3 else 0) * C(20 * a)) * S(a), y + .03 * C(a) * (1 if i < 5 else 0), -r * (1 + (.022 if i > 3 or 0 < i < 3 else 0) * C(20 * a)) * C(a)) for a in t] for i, (r, y) in enumerate(pr)]), wrap=True, flip=False)
def cap(g, y=4.04):
    g.lathe([(.55, y), (.56, y + .10), (.54, y + .26), (.46, y + .39), (.30, y + .47), (0, y + .50)], n=32); g.lathe([(.05, y + .49), (.05, y + .53), (0, y + .54)], n=10); [g.tube([(.56 * S(a) * k, y + h, -.56 * C(a) * k) for k, h in ((1.0, .02), (1.005, .12), (.97, .27), (.83, .395), (.5, .48), (.1, .51))], .011, n=4) for a in np.linspace(0, TAU, 6, endpoint=False)]
    a = np.linspace(-1.02, 1.02, 13); g.grid(np.array([[(r * S(q) * (1 - .04 * (r > .8)), y + .04 + (.035 if u else 0) - .16 * (r - .54) - .10 * abs(q) ** 2 * (r - .5) * 2, -r * C(q) * (1.0 + (.12 if r > .8 else 0))) for q in a] for u, r in ((1, .52), (1, .72), (1, .92), (0, .92), (0, .72), (0, .52))]), flip=True); g.rbox((0, y + .24, -.545), (.3, .16, .03), .012, n=2, R=rot(-12))
reg('Cap')(cap)
@reg('Bucket')
def _(g): g.lathe([(.80, 3.86), (.82, 3.87), (.56, 4.10), (.545, 4.14), (.48, 4.48), (.44, 4.53), (0, 4.55)], n=32); g.lathe([(.54, 4.08), (.80, 3.86)], n=32); g.lathe([(.565, 4.13), (.557, 4.19)], n=32)
@reg('TopHat')
def _(g): g.lathe([(.55, 4.10), (.84, 4.10), (.87, 4.13), (.84, 4.16), (.56, 4.18), (.54, 4.4), (.58, 4.92), (.55, 4.97), (0, 4.98)], n=36)
@reg('HatBand')
def _(g): g.lathe([(.555, 4.17), (.565, 4.18), (.56, 4.34), (.545, 4.35)], n=36)
@reg('HardHat')
def _(g): g.lathe([(.60, 4.03), (.70, 4.02), (.71, 4.05), (.60, 4.09), (.595, 4.24), (.52, 4.42), (.34, 4.55), (0, 4.59)], n=32); g.grid(np.array([[(r * S(q), 4.05 + e, -r * C(q)) for q in np.linspace(-.9, .9, 11)] for r, e in ((.6, .03), (.84, .0), (.84, -.025), (.6, -.0))]), flip=True); [g.tube([(x, 4.12 + .46 * S(a) ** .8 - abs(x) * .22, -.60 * C(a)) for a in np.linspace(.12, math.pi - .12, 12)], .035, n=6) for x in (-.16, 0, .16)]
@reg('Straw')
def _(g): g.lathe([(.55, 4.08), (.98, 4.00), (1.02, 4.02), (.98, 4.05), (.56, 4.13), (.53, 4.36), (.44, 4.47), (0, 4.50)], n=36); [g.lathe([(r, 4.13 - (r - .56) * .19), (r + .012, 4.145 - (r - .56) * .19), (r + .03, 4.125 - (r - .56) * .19)], n=36) for r in (.64, .72, .80, .88)]
@reg('FlatCap')
def _(g): g.lathe([(.555, 4.02), (.60, 4.10), (.59, 4.22), (.45, 4.34), (0, 4.38)], n=28); g.grid(np.array([[(r * S(q), 4.09 + e, -r * C(q) * (1.06 if r > .6 else 1)) for q in np.linspace(-1.05, 1.05, 11)] for r, e in ((.50, .13), (.80, -.03), (.80, -.06), (.52, -.05))]), flip=True); g.lathe([(.05, 4.37), (.05, 4.40), (0, 4.41)], n=10)
@reg('Beret')
def _(g): g.lathe([(.54, 4.06), (.55, 4.11), (.74, 4.20), (.76, 4.27), (.62, 4.36), (.2, 4.42), (.03, 4.42), (.03, 4.49), (0, 4.50)], c=(.07, 0, .04), n=32)
@reg('Crown')
def _(g):
    n = 40; t = np.linspace(0, TAU, n, endpoint=False); h = [.20 + .20 * abs(((a / TAU * 8) % 1) - .5) * 2 for a in t]; o = [[(.57 * S(a), 4.08, -.57 * C(a)) for a in t], [(.585 * S(a), 4.18, -.585 * C(a)) for a in t], [(.61 * S(a), 4.10 + k, -.61 * C(a)) for a, k in zip(t, h)]]; g.grid(np.array(o), wrap=True); g.grid(np.array(o) * (.95, 1, .95), wrap=True, flip=True); [g.rbox((.62 * S(a), 4.52, -.62 * C(a)), (.08, .08, .08), .04, n=3) for a in t[::5]]; [g.rbox((.585 * S(a), 4.16, -.585 * C(a)), (.09, .09, .09), .04, n=3, R=rot(0, -math.degrees(a), 0)) for a in t[2::5]]
@reg('ChefHat')
def _(g):
    t = np.linspace(0, TAU, 40, endpoint=False); g.lathe([(.55, 4.05), (.57, 4.07), (.56, 4.40), (.54, 4.42)], n=32); g.grid(np.array([[(r * (1 + q * C(10 * a)) * S(a), y, -r * (1 + q * C(10 * a)) * C(a)) for a in t] for r, y, q in ((.55, 4.40, 0), (.72, 4.52, .04), (.80, 4.72, .06), (.74, 4.90, .06), (.5, 5.00, .05), (0, 5.02, 0))]), wrap=True)
@reg('Phones')
def _(g):
    a = np.linspace(-1.62, 1.62, 17); g.tube([(.62 * S(q), 3.74 + .62 * C(q), 0) for q in a], .05, n=8, flat=1.4)
    for s in (1, -1): g.lathe([(0, -.08), (.20, -.08), (.23, -.03), (.23, .05), (.17, .10), (0, .11)], 'x', (.60 * s, 3.72, 0), 24) if s > 0 else g.join(Geo().lathe([(0, -.08), (.20, -.08), (.23, -.03), (.23, .05), (.17, .10), (0, .11)], 'x', (.60, 3.72, 0), 24), np.diag((-1., 1, 1)))
@reg('Band')
def _(g): g.lathe([(.525, 3.98), (.545, 3.99), (.545, 4.11), (.525, 4.12)], n=32); g.rbox((.10, 3.98, .60), (.09, .3, .03), .012, n=2, R=rot(14, 0, 14)); g.rbox((-.08, 3.96, .60), (.09, .34, .03), .012, n=2, R=rot(18, 0, -12))
def frames(rx, ry, p, thick):
    def f(g):
        for s in (1, -1):
            t = np.linspace(0, TAU, 20, endpoint=False); z = lambda x: -math.sqrt(max(0, .565 ** 2 - x * x)); q = lambda c, e: np.sign(c) * abs(c) ** e; g.tube([((.205 * s + rx * q(C(a), p)), 3.76 + ry * q(S(a), p), z(.205 * s + rx * q(C(a), p))) for a in t], thick, n=6, close=True); g.tube([(.39 * s, 3.79, z(.39)), (.545 * s, 3.80, -.20), (.545 * s, 3.79, .12), (.53 * s, 3.70, .2)], thick, n=6)
        g.tube([(-.05, 3.79, -.565), (0, 3.81, -.58), (.05, 3.79, -.565)], thick, n=6)
    return f
reg('Glasses')(frames(.155, .15, 1, .018)); reg('Square')(frames(.165, .12, .45, .024))
def lenses(g, rx=.17, ry=.12, e=.5):
    for s in (1, -1):
        rows = [[(x, 3.77 + y * ry * 1.0, -math.sqrt(max(0, .575 ** 2 - x * x)) - .012) for x in np.linspace(.205 * s - rx * k, .205 * s + rx * k, 9)] for y, k in ((-1, .72), (-.6, .93), (0, 1), (.6, 1), (1, .93))]; g.grid(np.array(rows), flip=True); g.grid(np.array(rows) * (.97, 1, .97), flip=False)
reg('Lenses')(lenses)
@reg('Goggles')
def _(g): a = np.linspace(-1.1, 1.1, 17); rows = [[((.52 + d) * S(q), 3.77 + h, -(.52 + d) * C(q)) for q in a] for d, h in ((0, -.19), (.07, -.16), (.10, 0), (.07, .16), (0, .19))]; g.grid(np.array(rows), flip=True); g.lathe([(.525, 3.72), (.54, 3.73), (.54, 3.82), (.525, 3.83)], n=32)
@reg('EyeMask')
def _(g):
    a = np.linspace(-1.5, 1.5, 31)
    def y(q, up): b = .155 + .05 * S(abs(q) * 2.1) if up else -.13 - .05 * S(abs(q) * 2.4) + .10 * math.exp(-(q / .16) ** 2); return 3.77 + b
    g.grid(np.array([[((.525 + d) * S(q), y(q, 0) if k < .5 else y(q, 1), -(.525 + d) * C(q)) for q in a] for k, d in ((0, 0), (0, .02), (1, .02), (1, 0))]), flip=True); g.lathe([(.522, 3.74), (.534, 3.75), (.534, 3.82), (.522, 3.83)], n=32)
@reg('MaskEyes')
def _(g):
    for s in (1, -1): rows = [[(x, 3.775 + y * .062 + .16 * (abs(x) - .20), -math.sqrt(.563 ** 2 - x * x)) for x in np.linspace(.20 * s - .095 * k, .20 * s + .095 * k, 7)] for y, k in ((-1, .55), (-.5, .92), (.3, 1), (1, .7))]; g.grid(np.array(rows), flip=True)
@reg('FaceMask')
def _(g):
    a = np.linspace(-1.9, 1.9, 25); g.grid(np.array([[((r + .012 * S(9 * q + k)) * S(q), y + .03 * C(q), -(r + .012 * S(9 * q + k)) * C(q)) for q in a] for k, (r, y) in enumerate(((.40, 3.16), (.53, 3.22), (.565, 3.36), (.56, 3.50), (.555, 3.62), (.52, 3.64)))]), flip=True); g.tube([(.50 * S(q), 3.18 + .05 * C(q), -.10 - .46 * C(q)) for q in np.linspace(0, TAU, 20, endpoint=False)], .10, n=8, close=True)
@reg('Mustache')
def _(g): [g.tube([(0, 3.56, -.545), (.09 * s, 3.575, -.56), (.19 * s, 3.54, -.54), (.28 * s, 3.52, -.485), (.33 * s, 3.57, -.43)], [.04, .055, .05, .03, .008], n=8, flat=.7, up=(0, 0, -1)) for s in (1, -1)]
@reg('Beard')
def _(g):
    rnd = random.Random(5); a = np.linspace(-1.5, 1.5, 17); g.grid(np.array([[(r * S(q), y + (.16 * abs(q) ** 2 if k > 2 else .06 * abs(q)), -r * C(q)) for q in a] for k, (r, y) in enumerate(((.34, 3.06), (.50, 3.10), (.575, 3.22), (.56, 3.38), (.525, 3.42)))]), flip=True)
    for q in np.linspace(-1.35, 1.35, 15): l = .30 - .10 * abs(q); g.tube([(.55 * S(q), 3.42 + .13 * abs(q) ** 2, -.55 * C(q)), (.60 * S(q), 3.26 + .1 * abs(q), -.60 * C(q)), (.54 * S(q) + rnd.uniform(-.03, .03), 3.26 - l + .08 * abs(q), -.55 * C(q))], [.05, .075, .012], n=6, flat=.6, up=(S(q), 0, -C(q)))
@reg('Helmet')
def _(g): g.lathe([(.60, 3.24), (.63, 3.26), (.63, 3.9), (.60, 4.16), (.46, 4.36), (.22, 4.44), (0, 4.46)], n=32); [g.rbox((0, 3.70 - .09 * i, -.635), (.62 - .05 * i, .03, .03), .01, 'ink', n=2) for i in range(3)]; g.tube([(0, 4.42, -.42), (0, 4.62, -.1), (0, 4.62, .3), (0, 4.42, .62), (0, 4.1, .74)], [.04, .11, .13, .11, .04], n=8, flat=.6, up=(1, 0, 0))
@reg('Ears')
def _(g): [g.lathe([(0, -.04), (.17, -.04), (.20, 0), (.17, .04), (0, .05)], 'z', (.36 * s, 4.42, 0), 20) for s in (1, -1)]
@reg('Horns')
def _(g): [g.tube([(.28 * s, 4.18, -.1), (.36 * s, 4.36, -.12), (.34 * s, 4.52, -.16), (.26 * s, 4.62, -.2)], [.09, .075, .045, .005], n=10) for s in (1, -1)]

@reg('Sausage')
def _(g):
    t = np.linspace(0, TAU, 32, endpoint=False); pr = [(0, 1.62), (.55, 1.66), (.80, 1.86), (.86, 2.4), (.86, 3.1), (.78, 4.4), (.74, 4.9), (.58, 5.3), (.30, 5.5), (0, 5.55)]
    rows = [[(r * S(a), y, max(-r * .72 * C(a), -.52 if not 3.2 < y < 4.6 else -.30) + .06) for a in t] for r, y in pr]; g.grid(np.array(rows), wrap=True); g.lathe([(.54, -.12), (.62, -.12), (.64, 0), (.62, .1), (.54, .1)], 'z', (0, 3.72, -.40), 32)
@reg('Bun')
def _(g): [g.tube([(.62 * s, 1.9, .16), (.86 * s, 2.3, .22), (.92 * s, 3.2, .26), (.86 * s, 4.3, .30), (.66 * s, 4.95, .32), (.4 * s, 5.2, .34)], [.18, .36, .42, .40, .28, .06], n=14, up=(0, 0, 1)) for s in (1, -1)]; g.rbox((0, 3.4, .62), (1.5, 3.1, .5), .24, n=4)
@reg('Mustard')
def _(g): g.tube([(.24 * S(i * 1.25), 1.98 + .105 * i, -.52 - .03 * C(i * 1.25)) for i in range(12)], .07, n=8); g.tube([(.22 * S(i * 1.4), 4.52 + .09 * i, -.50 + .035 * i) for i in range(8)], .065, n=8)

# ---- props in palette colours
@reg('Guitar')
def _(g):
    b = curve([(-.95, 2.0), (-.55, 1.72), (-.12, 1.86), (.18, 1.90), (.42, 1.98), (.50, 2.28), (.36, 2.60), (.10, 2.64), (-.12, 2.70), (-.55, 2.86), (-.95, 2.62), (-1.06, 2.3)], 5, True); g.plate(b, -.82, -.50, 'orange', 'z', .05); g.plate((b - (-.28, 2.28)) * .90 + (-.28, 2.28), -.835, -.80, 'gold', 'z', .01); g.lathe([(0, .0), (.20, .0), (.20, .012), (0, .012)], 'z', (-.10, 2.28, -.85), 24, 'brown'); g.rbox((-.62, 2.28, -.85), (.10, .5, .05), .02, 'brown', 2)
    R = rot(0, 0, 22); o = np.array((.1, 2.30, -.78)); g.rbox(o + R @ np.array((1.0, 0, 0)), (1.9, .20, .14), .04, 'brown', 2, R); g.rbox(o + R @ np.array((2.08, 0, 0)), (.42, .32, .12), .04, 'ink', 2, R); [g.rbox(o + R @ np.array((.35 + i * .2, 0, -.072)), (.02, .2, .012), .004, 'silver', 2, R) for i in range(8)]; [g.tube([(-.62, 2.28 + d, -.885), o + R @ np.array((1.9, d, -.09))], .008, 'white', 4) for d in (-.06, -.02, .02, .06)]; [g.rbox(o + R @ np.array((1.96 + .1 * i, s * .2, 0)), (.06, .1, .06), .02, 'silver', 2, R) for i in range(3) for s in (1, -1)]
@reg('Camera')
def _(g): g.rbox((1.2, 1.62, -.1), (.62, .66, 1.5), .08, 'trim', 3); g.rbox((1.2, 1.98, -.2), (.16, .12, .9), .05, 'dark', 3); g.rbox((1.2, 1.99, -.62), (.14, .24, .14), .04, 'dark', 2); g.lathe([(.22, .2), (.27, 0), (.27, -.34), (.33, -.38), (.33, -.56), (.27, -.56), (.25, -.46), (0, -.44)], 'z', (1.2, 1.62, -.84), 26, uvs=['ink', 'dark', 'ink', 'grey', 'ink', 'ink', 'glow']); g.rbox((.84, 1.66, -.3), (.08, .4, .6), .03, 'grey', 2); g.rbox((.795, 1.66, -.3), (.02, .32, .5), .008, 'glow', 2); g.rbox((1.2, 1.64, .72), (.4, .44, .2), .05, 'dark', 2); g.rbox((1.42, 1.9, -.76), (.08, .08, .04), .02, 'red', 2)
@reg('Dish')
def _(g): g.lathe([(.35, 0), (.35, .15), (.12, .2), (.12, 1.0), (0, 1.0)], n=20, uvs=['grey', 'grey', 'mid', 'mid']); T = rot(-50); d = Geo(); d.lathe([(0, .0), (.7, .08), (1.3, .34), (1.7, .72), (1.74, .72), (1.72, .66), (1.32, .26), (.7, -.02), (0, -.1)], n=36, uvs=['white'] * 3 + ['silver'] * 5); d.tube([(0, 0, 0), (0, 1.1, 0)], .05, 'grey', 8); d.lathe([(0, 1.0), (.14, 1.02), (.14, 1.22), (0, 1.26)], n=14, uv='red'); [d.tube([(1.2 * C(a), .28, 1.2 * S(a)), (0, 1.08, 0)], .025, 'mid', 6) for a in (0, 2.09, 4.19)]; g.join(d, T, (0, 1.25, 0))
@reg('Surfboard')
def _(g): b = curve([(0, -2.9), (.42, -2.0), (.56, -.4), (.52, 1.2), (.34, 2.3), (0, 2.6), (-.34, 2.3), (-.52, 1.2), (-.56, -.4), (-.42, -2.0)], 5, True); g.plate(b, 0, .13, 'yellow', 'y', .04); g.rbox((0, .135, -.1), (.12, .012, 5.0), .004, 'pink', 2); [g.rbox((0, .14, z), (.9, .012, .14), .004, 'teal', 2) for z in (-.6, -.35)]; g.plate([(1.9, .1), (2.3, .1), (2.35, .45), (2.15, .3)], -.02, .02, 'ink', 'x')

# ---- hair: strands that follow the head
def prof_(s):
    if s < .30: return s, HT
    if s < .645: a = (s - .30) / .22; return .30 + .22 * S(a), HT - .22 + .22 * C(a)
    return HR, HT - .22 - (s - .645)
class Hair:
    def __init__(self, name, seed=1): self.g = Geo(); self.r = random.Random(seed); self.name = name; self.crown = (0, .06)
    def pt(self, az, s, lift=0):
        r, y = prof_(max(s, 0)); k = min(1, s / .3); cx, cz = self.crown; e = min(1, s / .55); n = np.array((S(az) * e, 1 - e * .92, -C(az) * e)); n /= np.linalg.norm(n); p = np.array((cx * (1 - k) + r * S(az), y, cz * (1 - k) - r * C(az))); return p + n * lift, n
    def lock(self, az, s0, s1, w=.13, lift=.05, drift=0, flick=0, thick=.42, n=7, wave=0, drop=0, taper=1.):
        P, N, W = [], [], []
        for i in range(n):
            u = i / (n - 1); s = s0 + (s1 - s0) * u; p, q = self.pt(az + drift * u ** 1.4 + wave * S(u * 9), s, lift * (1 - .25 * u) + flick * max(0, u - .55) ** 1.5); P.append(p); N.append(q); W.append(w * (.62 + .5 * S(min(1, u * 1.6) * math.pi / 2)) * (1 - taper * max(0, (u - .45) / .55) ** 1.7) + .006)
        self.g.tube(P, W, n=6, flat=thick, up=N, uvf=lambda i, j: (j, .97 - .94 * i))
    def cover(self, front=.70, side=.95, back=1.25, lift=.035, fr=.75):
        """closed scalp under the strands: how far down it reaches in front, at the ears, at the back"""
        rows = []; A = np.linspace(0, TAU, 37)
        for u in np.linspace(0, 1, 9):
            row = []
            for a in A: b = min(a, TAU - a); m = front if b < fr else front + (side - front) * min(1, (b - fr) / .35) if b < 1.7 else side + (back - side) * min(1, (b - 1.7) / .7); row.append(self.pt(a, .02 + (m - .02) * u, lift * (1 - .7 * u ** 6))[0])
            rows.append(row)
        self.g.grid(np.array(rows), np.array([(j / 36 * 5, .95 - .8 * i / 8) for i in range(9) for j in range(37)]), flip=True)
    def layer(self, cnt, a0, a1, s0, s1, w=.13, lift=.05, jit=.06, **k):
        for i in range(cnt):
            a = a0 + (a1 - a0) * (i + .5) / cnt + self.r.uniform(-jit, jit); f = {q: (v(a) if callable(v) else v) for q, v in k.items()}; e = s1(a) if callable(s1) else s1; self.lock(a, s0 + self.r.uniform(-.03, .03), e + self.r.uniform(-1, 1) * jit * .9, w * self.r.uniform(.85, 1.15), lift * self.r.uniform(.8, 1.25), **f)
    def blob(self, p, r):
        self.g.lathe([(0, -r), (r * .7, -r * .7), (r, 0), (r * .7, r * .7), (0, r)], c=p, n=8, uvs=None)
    def end(self): OUT.append(('Hair' + self.name, self.g, 65))
PI = math.pi
def back(a): return abs(((a + PI) % TAU) - PI)                      # 0 in front, pi behind
def tousle():                                                   # thick swept strands, short at the back
    h = Hair('Tousle', 3); h.cover(.62, .98, 1.32); h.layer(20, .9, TAU - .9, .10, lambda a: 1.0 + .34 * min(1, (back(a) - .8) / 1.4), .15, .09, flick=.16); h.layer(14, .6, TAU - .6, .05, .80, .14, .13, flick=.2)
    for a, e, d in ((-.95, .98, -.2), (-.70, 1.02, -.24), (-.45, .92, -.28), (-.2, .86, -.35), (.02, .80, -.4), (.28, .82, .22), (.5, .92, .24), (.74, 1.02, .2), (.98, 1.05, .1)): h.lock(a, .04, e, .16, .12, d, .22)
    h.end()
def fringe():                                                   # layered fringe over the brows
    h = Hair('Fringe', 5); h.cover(.62, 1.08, 1.38); h.layer(22, .8, TAU - .8, .08, lambda a: 1.12 + .30 * min(1, (back(a) - .8) / 1.2), .14, .08, flick=.10); h.layer(13, -.95, .95, .04, lambda a: .80 + .30 * abs(a), .12, .10, drift=lambda a: .22 * a, thick=.35); h.layer(9, -.8, .8, .02, .76, .11, .15, drift=lambda a: -.25 + .1 * a, flick=.1); h.layer(14, 1, TAU - 1, .02, .90, .13, .14, flick=.25); h.end()
def side():
    h = Hair('Side', 7); h.crown = (-.20, -.05); h.cover(.60, .92, 1.22); h.layer(18, 1.1, TAU - 1.1, .06, lambda a: .92 + .30 * min(1, max(0, back(a) - 1.2)), .14, .06)
    for i, a in enumerate(np.linspace(-.75, 1.2, 9)): h.lock(a - .55, .02, .64 + .06 * i * .6, .16, .15, .75, .06, .5)
    for i, a in enumerate(np.linspace(-1.2, -.6, 4)): h.lock(a, .02, .78, .13, .07, -.15)
    h.end()
def short():
    h = Hair('Short', 9); h.cover(.56, .90, 1.18, .05); h.layer(26, 0, TAU, .30, lambda a: .62 + .5 * min(1, max(0, back(a) - .9)), .11, .07, flick=.08); h.layer(18, 0, TAU, .02, .48, .12, .11, flick=.2); h.layer(9, -.8, .8, .10, .64, .11, .14, flick=.3); h.end()
def long_():
    h = Hair('Long', 11); h.crown = (.12, .02); h.cover(.62, 1.35, 1.5); h.layer(17, 1.15, TAU - 1.15, .04, lambda a: 1.75 + .35 * min(1, max(0, back(a) - 1.2)), .17, .10, wave=.03, thick=.4, n=9); h.layer(12, 1.5, TAU - 1.5, .02, 1.95, .16, .16, n=9, wave=-.04)
    for a, d, e in ((-.15, -.75, .95), (-.32, -.75, 1.25), (-.5, -.7, 1.65), (-.8, -.45, 1.85), (.15, .6, .85), (.35, .65, 1.2), (.55, .6, 1.6), (.85, .4, 1.85)): h.lock(a, .03, e, .14, .11, d, .05, .4, 9)
    h.end()
def wavy():
    h = Hair('Wavy', 13); h.cover(.62, 1.3, 1.5); h.layer(20, .95, TAU - .95, .04, lambda a: 1.62 + .25 * min(1, max(0, back(a) - 1.2)), .17, .12, wave=.16, flick=.25, thick=.5, n=11)
    for a, d, e in ((-.2, -.8, 1.0), (-.45, -.75, 1.45), (.1, .75, .95), (.4, .7, 1.4), (-.8, -.3, 1.7), (.85, .3, 1.7)): h.lock(a, .03, e, .15, .13, d, .15, .5, 9, .05)
    h.end()
def pony():
    h = Hair('Pony', 15); h.crown = (0, .30); h.cover(.62, .95, 1.10, .05); h.layer(26, 0, TAU, .08, lambda a: .64 + .36 * min(1, max(0, back(a) - .8)), .12, .055, thick=.3, taper=.3); h.g.tube([(0, 4.02, .52), (0, 4.10, .64)], .13, n=12)
    for i in range(12): a = TAU * i / 12; r = .10; x, y = r * C(a), r * S(a); h.g.tube([(x * .6, 4.08 + y * .6, .60), (x * 1.3, 4.12 + y, .82), (x * 1.9, 3.85 + y, 1.0), (x * 2.0, 3.45, .98 + y * .8), (x * 1.6, 3.05, .90 + y * .7), (x * .6, 2.62 + .1 * S(i * 2), .88 + y * .3)], [.07, .10, .11, .10, .08, .01], n=6, flat=.6, up=(C(a), 0, S(a) + .01), uvf=lambda i, j: (j, .97 - .94 * i))
    [h.lock(s * .95, .62, 1.22, .06, .04, .05 * s, .05) for s in (1, -1)]; h.layer(7, -.6, .6, .1, .82, .11, .09, drift=.35); h.end()
def bun():
    h = Hair('Bun', 17); h.crown = (0, .12); h.cover(.60, .95, 1.22, .05); h.layer(26, 0, TAU, .10, lambda a: .62 + .52 * min(1, max(0, back(a) - .8)), .12, .055, thick=.3, taper=.3)
    for i in range(16): a = TAU * i / 16; h.g.tube([(.10 * C(a), 4.22, .14 + .10 * S(a)), (.27 * C(a + .3), 4.32, .14 + .27 * S(a + .3)), (.27 * C(a + .7), 4.52, .14 + .27 * S(a + .7)), (.04 * C(a + 1), 4.66, .14 + .04 * S(a + 1))], [.06, .085, .08, .02], n=6, flat=.55, up=[(C(a + q), .2, S(a + q)) for q in (0, .3, .7, 1)], uvf=lambda i, j: (j, .97 - .94 * i))
    h.g.rbox((0, 4.42, .14), (.36, .36, .36), .17, n=3); [h.lock(s * .9, .6, 1.15, .055, .05, .05 * s, .08) for s in (1, -1)]; h.end()
def bob():
    h = Hair('Bob', 19); h.cover(.62, 1.35, 1.42); h.layer(24, .75, TAU - .75, .04, 1.46, .16, .09, flick=-.10, jit=.03, thick=.4, taper=.55); h.layer(12, -.85, .85, .04, .76, .12, .10, jit=.02, thick=.3, taper=.35); h.end()
def curly():
    h = Hair('Curly', 21); h.cover(.66, 1.05, 1.32, .07)
    for i in range(120):
        a = h.r.uniform(0, TAU); s = h.r.uniform(.02, .62 + .75 * min(1, max(0, back(a) - .5))); p, n = h.pt(a, s, .10); t = np.cross(n, (h.r.uniform(-1, 1), h.r.uniform(-1, 1), h.r.uniform(-1, 1))); t /= max(np.linalg.norm(t), .1); b = np.cross(n, t); r = h.r.uniform(.06, .095); h.g.tube([p + n * (.03 * q) + (t * C(q * 1.5) + b * S(q * 1.5)) * r for q in range(5)], [.03, .045, .045, .04, .01], n=5, up=n, uvf=lambda i, j: (j, .97 - .94 * i))
    h.end()
def afro():
    h = Hair('Afro', 23); n = 26; A = np.linspace(0, TAU, 45); rows = []
    for i, u in enumerate(np.linspace(0, 1, 17)):
        b = u * 2.35; rows.append([])
        for a in A: f = .92 if back(a) < .85 and b > 1.15 else 1; k = (.80 + .03 * S(9 * a + 3 * i) * S(b) + .025 * C(14 * a - 2 * i) * S(b)); r = k * S(b); y = 3.86 + k * .92 * C(b); z = -r * C(a) + .06; z = max(z, -.47) if b > 1.05 and back(a) < 1.0 else z; rows[-1].append((r * S(a) * (1 if not (back(a) < 1.0 and b > 1.05) else 1.0), y if not (back(a) < .95 and b > 1.05) else max(y, 4.03), z))
    h.g.grid(np.array(rows), np.array([(j / 44 * 7, .95 - .9 * i / 16) for i in range(17) for j in range(45)]), flip=True); h.end()
def spiky():
    h = Hair('Spiky', 25); h.cover(.62, .96, 1.25, .05); h.layer(16, .9, TAU - .9, .18, lambda a: .98 + .3 * min(1, max(0, back(a) - 1)), .14, .07, flick=.35)
    for i in range(20): a = h.r.uniform(0, TAU); s = h.r.uniform(.02, .42); p, q = h.pt(a, s, .02); d = q + np.array((.35 * S(a), .55, -.35 * C(a) - .25)); h.g.tube([p, p + d * .13, p + d * .24, p + d * .36 + (0, .03, -.03)], [.13, .12, .07, .004], n=6, flat=.55, up=np.array((C(a), 0, S(a))), uvf=lambda i, j: (j, .97 - .94 * i))
    h.layer(8, -.75, .75, .15, .84, .12, .10, flick=.35); h.end()
def braids():
    h = Hair('Braids', 27); h.crown = (0, .1); h.cover(.62, 1.0, 1.3, .045); h.layer(28, 0, TAU, .04, lambda a: .62 + .5 * min(1, max(0, back(a) - .8)), .09, .06, jit=.01, thick=.5, taper=.2)
    for s in (1, -1):
        for i in range(9): y = 3.62 - .15 * i; x = (.56 + .05 * S(i * .5)) * s; r = .115 - .005 * i; [h.g.tube([(x + q * .06, y + .10, .08), (x + q * .07, y, .0 + .0 * i), (x - q * .03, y - .10, .08)], [.03, r * .75, .03], n=6, up=(0, 0, -1), uvf=lambda i, j: (j, .97 - .94 * i)) for q in (1, -1)]
        h.g.tube([(x, y - .10, .06), (x, y - .30, .06)], [.07, .01], n=6, uvf=lambda i, j: (j, .97 - .94 * i))
    h.end()
def balding():
    h = Hair('Balding', 29); A = np.linspace(1.25, TAU - 1.25, 25); h.g.grid(np.array([[h.pt(a, s, l)[0] for a in A] for s, l in ((.60, .0), (.66, .06), (.9, .07), (1.15, .05), (1.24, .0))]), np.array([(j / 24 * 4, .95 - .2 * i) for i in range(5) for j in range(25)]), flip=True); h.layer(20, 1.3, TAU - 1.3, .60, 1.16, .10, .075, jit=.03, thick=.4); h.end()
def mohawk():
    h = Hair('Mohawk', 31); h.cover(.55, .85, 1.05, .012)
    for i in range(13): z = -.46 + .075 * i; y = 4.20 if z < .34 else 4.20 - (z - .34) * 1.5; h.g.tube([(0, y - .05, z), (.01, y + .18, z + .03), (-.01, y + .34 + .06 * S(i), z + .10), (0, y + .46 + .08 * S(i * 1.7), z + .18)], [.13, .12, .08, .005], n=6, flat=.8, up=(1, 0, 0), uvf=lambda i, j: (j, .97 - .94 * i))
    h.end()
def under():
    for n, e, seed in (('UnderShort', 1.24, 33), ('UnderLong', 1.95, 35)):
        h = Hair(n, seed); A = np.linspace(.95, TAU - .95, 31); h.g.grid(np.array([[h.pt(a, s, l)[0] for a in A] for s, l in ((.50, .0), (.60, .03), (.95, .045), (1.12, .03 if e < 1.5 else .04), (1.2 if e < 1.5 else 1.4, .0))]), np.array([(j / 30 * 4, .95 - .2 * i) for i in range(5) for j in range(31)]), flip=True); h.layer(24, .85, TAU - .85, .52, lambda a: (.98 if back(a) < 1.6 else e) if e < 1.5 else e - .3 * (back(a) < 1.4), .13, .06, jit=.04, thick=.4, n=7 if e < 1.5 else 9, flick=.06); h.layer(5, -.7, .7, .50, .74, .10, .05, jit=.05, thick=.3, drift=.15); h.end()
for f in (under, tousle, fringe, side, short, long_, wavy, pony, bun, bob, curly, afro, spiky, braids, balding, mohawk): f()
def build(): return [g.done('Av_' + n, h) for n, g, h in OUT]
