"""Small detail for buildings. Everything here is drawn inside M.fine(), so it lands in <Name>_Detail and only exists near the camera.
Fronts face -Z. All values in studs; nothing sticks out more than the awnings do, so the city layout stays valid."""
import random, zlib
from kit import shade
WHITE, INK, IRON, GLS, LIT, GOLD, WOOD, CHROME = 'ffffff', '1c1a22', '2f3440', '8fd0ea', 'ffdf8a', 'ffc42e', 'a8703f', 'c9d0da'
CLOTH = ('e8e0d0', 'd86a5a', '6f9fc8', 'e8c46a', '8fb88a', 'b89ac8'); FLOWERS = ('ff5d8f', 'ffd23c', 'ffffff', 'ff8a5a', 'c77dff')
def rnd(M, k=''): return random.Random(zlib.crc32((M.name + k).encode()))


def pane(M, x, y, z, w, h, frame, R, lit=False, life=True, s=-1, edges=True):
    """what makes a window a window: cross bars, frame edge, sill lip, and something behind or in front of the glass"""
    a, b = z + .3 * s, z + .44 * s
    M.b(x - w / 2, x + w / 2, y + h * .62, y + h * .62 + .13, a, b, frame)
    if edges: M.b(x - w / 2 - .1, x - w / 2 + .14, y, y + h, a, b, frame); M.b(x + w / 2 - .14, x + w / 2 + .1, y, y + h, a, b, frame); M.b(x - w / 2 - .1, x + w / 2 + .1, y + h - .14, y + h + .1, a, b, frame)
    if not life: return
    k = R.random(); g = z + .32 * s; c = R.choice(CLOTH)
    if k < .32: M.b(x - w / 2 + .1, x - w / 2 + w * .26, y + .1, y + h - .1, a, g, c, mat='S'); M.b(x + w / 2 - w * .26, x + w / 2 - .1, y + .1, y + h - .1, a, g, c, mat='S'); M.b(x - w / 2 + .1, x + w / 2 - .1, y + h - .7, y + h - .1, a, g + .02 * s, shade(c, .85), mat='S')      # curtains
    elif k < .5:                                                                                                                                     # blinds, half down
        n = max(2, int(h * .5 / .45)); [M.b(x - w / 2 + .12, x + w / 2 - .12, y + h - .2 - i * .45, y + h - .5 - i * .45, a, g, 'f0ebe0', mat='S') for i in range(n)]
    elif k < .66: M.b(x - .55, x - .05, y + .1, y + .7, a, g, 'b5623c', mat='S'); M.b(x - .75, x + .15, y + .7, y + 1.5, a, g, '4fae5a', mat='S')              # plant on the sill
    elif k < .74: M.b(x - .5, x + .4, y + .1, y + .8, a, g, '3a3340', mat='S'); M.b(x - .5, x - .25, y + .8, y + 1.05, a, g, '3a3340', mat='S'); M.b(x + .15, x + .4, y + .8, y + 1.05, a, g, '3a3340', mat='S')         # a cat looks out
    if not lit and k > .4: M.b(x + w * .12, x + w * .3, y + h * .1, y + h * .55, a, z + .31 * s, 'd8f2fc', mat='S')                                   # reflection
def flowerbox(M, x, y, z, w, R, s=-1):
    M.b(x - w / 2, x + w / 2, y - .1, y + .5, z + .3 * s, z + 1.1 * s, '8a5228'); M.b(x - w / 2 + .1, x + w / 2 - .1, y + .45, y + .75, z + .35 * s, z + 1.05 * s, '4fae5a')
    n = max(3, int(w / .7)); c = R.choice(FLOWERS); [M.b(x - w / 2 + (i + .5) * w / n - .18, x - w / 2 + (i + .5) * w / n + .18, y + .7, y + 1.05 + .2 * (i % 2), z + (.5 + .3 * (i % 2)) * s, z + (.86 + .1 * (i % 2)) * s, c if i % 3 else WHITE) for i in range(n)]
def ac_box(M, x, y, z, s=-1):
    M.b(x - 1, x + 1, y - .2, y + 1.1, z, z + 1.3 * s, 'dfe3ea'); M.b(x - .8, x + .3, y, y + .9, z + 1.3 * s, z + 1.38 * s, '6b7280', mat='S'); [M.b(x - .8, x + .3, y + .15 + i * .28, y + .25 + i * .28, z + 1.36 * s, z + 1.44 * s, 'dfe3ea', mat='S') for i in range(3)]; M.b(x + .45, x + .85, y + .5, y + .8, z + 1.3 * s, z + 1.4 * s, '3f8fd0', mat='S'); M.b(x - .9, x - .7, y - .7, y - .2, z, z + 1 * s, IRON); M.b(x + .7, x + .9, y - .7, y - .2, z, z + 1 * s, IRON)


def bricks(M, W, D, y0, y1, col, n, skip=None):
    """single bricks that stand proud in two tones, on the front and both sides"""
    R = rnd(M, 'brick%s' % y0)
    for i in range(n):
        k = shade(col, R.choice((.8, .87, 1.13, 1.2))); y = y0 + int(R.random() * max(1, (y1 - y0 - .7) / .75)) * .75; w = R.choice((1.5, 1.5, 2.2)); q = i % 4
        if q < 2:
            x = R.uniform(-W + .3, W - w - .3)
            if skip and skip(q, x, x + w, y): continue
            M.b(x, x + w, y, y + .62, -D - .1, -D + .1, k)
        else:
            s = 1 if q == 2 else -1; z = R.uniform(-D + .3, D - w - .3)
            if skip and skip(q, z, z + w, y): continue
            M.b((W - .1) * s, (W + .1) * s, y, y + .62, z, z + w, k)
def pipe(M, x, z, y0, y1, col='7a808c'):
    """rain pipe with brackets, hopper on top and a shoe at the pavement"""
    M.b(x - .22, x + .22, y0 + .3, y1, z - .22, z + .22, col); M.b(x - .45, x + .45, y1 - .1, y1 + .8, z - .4, z + .3, shade(col, .85)); M.b(x - .24, x + .24, y0, y0 + .5, z - .8, z + .22, col)
    n = max(1, int((y1 - y0) / 9)); [M.b(x - .34, x + .34, y0 + 3 + i * 9, y0 + 3.35 + i * 9, z - .3, z + .4, shade(col, .7)) for i in range(n)]


def storeys(M, W, D, y0, y1, n, trim, nx, nz, h, lit, wall=None):
    """for bld.floors: bars and life in every bay the street can see, blocks between the storeys, string courses"""
    R = rnd(M, 'st%d' % y0); p = (y1 - y0) / n; w = 2 * W / nx; d = 2 * D / nz
    with M.fine():
        for i in range(n):
            y = y0 + i * p + p * .22; hh = p * h
            if y > 46:                                          # high up only the lines count
                M.b(-W - .2, W + .2, y + hh * .5, y + hh * .5 + .16, -D - .22, D + .22, trim); continue
            for b in range(nx):
                x = W - (b + .5) * w; L = (i, b) in lit; pane(M, x, y, -D + .1, w - 1.3, hh, trim, R, L, not L, edges=False)
                q = R.random()
                if q < .16: flowerbox(M, x, y - .4, -D - .3, w - 1.8, R)
                elif q < .24 and not L: ac_box(M, x, y + .1, -D - .3)
                if wall: M.b(x - w * .3, x + w * .3, y - p * .3, y - p * .3 + .5, -D - .3, -D, shade(wall, .82))
            for s in (1, -1):
                for b in range(nz): z = -D + (b + .5) * d; M.b((W + .1) * s, (W + .3) * s, y + hh * .6, y + hh * .6 + .15, z - d / 2 + .6, z + d / 2 - .6, trim); M.b((W + .1) * s, (W + .3) * s, y, y + hh, z - .08, z + .08, trim)
                if R.random() < .35: z = -D + (R.randrange(nz) + .5) * d; M.b((W + .1) * s, (W + 1.4) * s, y - .1, y + 1.2, z - 1, z + 1, 'dfe3ea'); M.b((W + 1.4) * s, (W + 1.48) * s, y + .15, y + .95, z - .8, z + .4, '6b7280', mat='S')
            M.b(-W - .5, W + .5, y0 + i * p - .1, y0 + i * p + .16, -D - .62, -D - .2, shade(trim, .86))
        n2 = max(4, int(W * 2 / 2.6)); [M.b(-W + (i + .3) * 2 * W / n2, -W + (i + .7) * 2 * W / n2, y1 - .2, y1 + .5, -D - .95, -D - .3, trim) for i in range(n2)]          # teeth under the cornice


def rooftop(M, W, D, y, trim, deck, tank=False, busy=True, fan=True):
    """parapet stones, vents, pipes, hatch, skylight, dish, ladder, cables"""
    R = rnd(M, 'roof')
    with M.fine():
        n = max(3, int(W / 2.2))
        for i in range(n + 1): x = -W + i * 2 * W / n; M.b(x - .34, x + .34, y + 1, y + 1.34, -D - 1, -D + .3, shade(trim, .9)); M.b(x - .34, x + .34, y + 1, y + 1.34, D - .3, D + 1, shade(trim, .9))
        if not busy: return
        b, c = shade(deck, 1.18), 'b9bfc9'; x = -W * .55; z = -D * .45
        M.b(x - 1.8, x + 1.8, y + 1.2, y + 1.8, z - 1.3, z + 1.3, c); M.b(x - 1.6, x + 1.6, y + 1.8, y + 2, z - 1.1, z + 1.1, GLS, mat='S'); M.b(x - .1, x + .1, y + 1.8, y + 2.1, z - 1.1, z + 1.1, c); M.b(x - 1.6, x + 1.6, y + 1.8, y + 2.1, z - .1, z + .1, c)      # skylight
        x = W * .15; z = -D * .5
        for i in range(3): M.cyl('y', (x + i * 1.5, y + 2, z), 1.8, .7, c, mat='P'); M.cyl('y', (x + i * 1.5, y + 3, z), .3, 1.1, '7a808c')
        M.cyl('x', (W * .3, y + 1.6, -D * .15), W * .9, .5, '9aa1ad'); M.cyl('z', (W * .72, y + 1.6, D * .1), D * .5, .5, '9aa1ad'); [M.b(W * .3 + k - .2, W * .3 + k + .2, y + 1.2, y + 1.5, -D * .15 - .4, -D * .15 + .4, IRON) for k in (-W * .3, 0, W * .3)]
        if fan: M.cyl('y', (W * .42, y + 3.98, D * .25), .16, 2, '1f222b'); M.cyl('y', (W * .58, y + 3.98, D * .4), .14, 1.6, '1f222b'); M.b(W * .42 - .9, W * .42 + .9, y + 4.02, y + 4.1, D * .25 - .12, D * .25 + .12, c); M.b(W * .42 - .12, W * .42 + .12, y + 4.02, y + 4.1, D * .25 - .9, D * .25 + .9, c)           # fan
        for i in range(4 if fan else 0): M.b(W * .25 - .05, W * .25 + .08, y + 1.6 + i * .45, y + 1.8 + i * .45, D * .15, D * .6, '8a909c')                                              # louvres
        M.b(W * .8, W * .8 + .2, y + 1.2, y + 7, D * .7, D * .7 + .2, IRON); [M.b(W * .8 - 1.2 + i * .2, W * .8 + 1.4 - i * .2, y + 4.6 + i * .7, y + 4.72 + i * .7, D * .7 + .04, D * .7 + .16, IRON) for i in range(4)]                               # aerial
        if tank:
            tx, tz = -W * .45, D * .3; [M.cyl('y', (tx, y + 3.8 + i * 1.7, tz), .22, 5.1, '3a3f4d') for i in range(3)]
            [M.b(tx + 2.55, tx + 2.75, y + 1.3, y + 8, tz + d, tz + d + .14, IRON) for d in (-.5, .4)]; [M.b(tx + 2.55, tx + 2.75, y + 1.8 + i * .8, y + 1.94 + i * .8, tz - .5, tz + .5, IRON) for i in range(8)]


ITEMS = {'food': ('f0b35a', 'ffca78', '8a4a24', 'e8453c'), 'cloth': ('3f7fe8', 'e8453c', 'ffd23c', '4fae6a', 'b48cff'), 'tech': ('2b2f3a', '3fe8ff', 'c9d0da', 'ff5fd0'), 'all': ('ff6f9f', '3fa0e8', 'ffd23c', '7ed348', 'ff8a1f', 'ffffff')}
def shopfront(M, W, z, wall, accent, d, a, b, kind='all', h=11, awning=True, lamps=True, div=2):
    """street level: d = door middle, a..b = window. z = wall face"""
    R = rnd(M, 'shop'); C = ITEMS[kind]; L = shade(accent, 1.25); K = shade(accent, .7)
    with M.fine():
        # door: rails, two panels, letter box, push plate, mat, opening hours, step edge, house number
        M.b(d - 2.4, d + 2.4, 2.7, 3.1, z - .5, z - .64, L); [M.b(d + x - .85, d + x + .85, .7, 2.4, z - .5, z - .62, L) for x in (-1.15, 1.15)]; M.b(d - .1, d + .1, .3, 8.6, z - .5, z - .66, K); M.b(d - 2.4, d + 2.4, 5.4, 5.62, z - .5, z - .66, accent)
        M.b(d + .3, d + 1.2, 2.72, 2.95, z - .6, z - .7, GOLD, mat='S'); M.b(d - 1.8, d + 1.8, .35, .45, z - 1.4, z - .5, '5a3a30'); M.b(d - 1.6, d - .4, 6, 7.4, z - .56, z - .66, WHITE, mat='S'); [M.b(d - 1.45, d - .55, 7 - i * .3, 7.1 - i * .3, z - .64, z - .7, INK, mat='S') for i in range(4)]
        M.b(d - .8, d + .8, 8.75, 9.2, z - .3, z - .5, INK, mat='S'); [M.b(d + x - .2, d + x + .2, 8.85, 9.1, z - .48, z - .56, GOLD, mat='S') for x in (-.4, .2)]; M.b(d - 3.3, d - 3.05, 0, 9.4, z - .3, z - .55, L); M.b(d + 3.05, d + 3.3, 0, 9.4, z - .3, z - .55, L)
        if b - a > 3:
            n = div * max(1, round((b - a) / 2.8 / div)); w = (b - a) / n; M.b(a, b, 6.7, 6.86, z - .42, z - .6, accent); M.b(a, b, 2.2, 2.7, z - .42, z - .75, WOOD)
            for i in range(1, n): M.b(a + i * w - .09, a + i * w + .09, 2.2, 8.3, z - .42, z - .6, accent)
            M.b(a, b, 4.5, 4.66, z - .42, z - .58, WOOD)                                                  # shelf with goods in two rows
            for y in (2.7, 4.66):
                x = a + .3
                while x < b - .7:
                    q = R.random(); g = R.uniform(.45, .9); c = R.choice(C)
                    if q < .4: M.cyl('y', (x + g / 2, y + .4, z - .58), .8, g * .8, c)
                    elif q < .8: M.b(x, x + g, y, y + R.uniform(.5, 1.3), z - .44, z - .72, c)
                    else: M.b(x, x + g, y, y + .35, z - .44, z - .74, c); M.b(x + .1, x + g - .1, y + .35, y + .7, z - .46, z - .7, shade(c, 1.2) if c != WHITE else 'e8e0d0')
                    x += g + R.uniform(.12, .4)
            M.b(b - 2, b - .5, 6.95, 8.1, z - .42, z - .62, 'e8453c', mat='S'); M.b(b - 1.8, b - .7, 7.3, 7.75, z - .6, z - .66, WHITE, mat='S')                                               # sale poster
            for i in range(int((b - a + 1) / 1.6)): M.b(a - .4 + i * 1.6, a + .9 + i * 1.6, .35, 1.1, z - .45, z - .58, shade(wall, .68))                                   # stone base
        if lamps:
            for x in (-W * .62, 0, W * .62): M.b(x - .09, x + .09, h + 2.6, h + 3.1, z - 1.6, z, IRON); M.b(x - .4, x + .4, h + 2.35, h + 2.75, z - 2, z - 1.3, IRON); M.b(x - .28, x + .28, h + 2.25, h + 2.4, z - 1.9, z - 1.4, 'fff2b0', mat='N')      # sign lamps
        for x in (-W + .75, W - .95): M.b(x, x + .2, h - .6, h + 2.2, z - .6, z - .7, GOLD)
        if awning:
            for x in (-W + .6, 0, W - .6): M.b(x - .07, x + .07, 8.4, 8.55, z - 3, z, IRON); M.b(x - .07, x + .07, 8.4, 9.4, z - .2, z, IRON)
        # what stands in front of the wall: bin bag, crates or a planter, a blade sign
        x = W - .9 if d < 0 else -W + .9; M.b(x - .8, x + .8, .1, 1.5, z - 1.7, z - .5, 'b5623c'); M.b(x - .95, x + .95, 1.3, 1.6, z - 1.85, z - .4, shade('b5623c', 1.15)); M.b(x - .6, x + .6, 1.5, 3, z - 1.5, z - .6, '3f9a45'); M.b(x - .4, x + .4, 3, 3.9, z - 1.3, z - .75, '62c452')
        M.b(-W + .1, -W + .3, h + 3, h + 3.2, z - 2.8, z, IRON); M.b(-W + .08, -W + .32, h + .5, h + 2.9, z - 2.7, z - .7, accent); M.b(-W + .02, -W + .38, h + .9, h + 2.5, z - 2.4, z - 1, WHITE); M.b(-W, -W + .4, h + 1.3, h + 2.1, z - 2, z - 1.4, C[0])
        M.b(W - .8, W - .1, h - 1.6, h - .9, z - .5, z, WHITE); M.b(W - .6, W - .3, h - 1.5, h - 1.2, z - .56, z - .45, 'ff3b30', mat='N')                                                    # alarm box
        pipe(M, W - .35, z - .35, .1, h - 1.4)


def shingles(M, W, D, y, col, n, over, step):
    """gable roof: tabs along every course, gutters, ridge tiles, a roof window"""
    R = rnd(M, 'sh'); drain = M.base is None; k = (W + over) / n
    with M.fine():
        for i in range(n):
            w = W + over - i * k; y0 = y + i * step; m = max(3, int((2 * D + 2 * over) / 2.7)); q = (2 * D + 2 * over) / m
            for s in (1, -1):
                for j in range(m):
                    if (j + i) % 2: M.b((w - .12) * s, (w + .14) * s, y0 + .1, y0 + step - .1, -D - over + j * q + .1, -D - over + (j + 1) * q - .1, shade(col, R.choice((.72, .78, 1.08, 1.15))))
        for s in (1, -1): M.b((W + over - .1) * s, (W + over + .55) * s, y - .45, y + .1, -D - over, D + over, 'dfe3ea'); M.b((W + over + .1) * s, (W + over + .4) * s, y - .1, y + .14, -D - over + .1, D + over - .1, '6b7280')
        t = y + n * step + .5; m = max(3, int((2 * D + 2 * over) / 2.2)); [M.b(-.8, .8, t, t + .22, -D - over + (j + .15) * (2 * D + 2 * over) / m, -D - over + (j + .85) * (2 * D + 2 * over) / m, shade(col, .62)) for j in range(m)]
        i = min(n - 1, 2); w = W + over - i * k
        for s in (1, -1): M.b((w - 1.2) * s, (w + .5) * s, y + i * step, y + (i + 1.7) * step, -1.5, 1.5, WHITE); M.b((w + .5) * s, (w + .62) * s, y + i * step + .25, y + (i + 1.7) * step - .25, -1.2, 1.2, GLS, mat='S')
        if drain: pipe(M, W + .1, -D - .3, .1, y - .8, 'dfe3ea')


def windowplus(M, x, y, z, w, h, frame, lit=False, shutters=None, s=-1):
    R = rnd(M, 'w%.1f%.1f' % (x, y))
    with M.fine():
        pane(M, x, y, z, w, h, frame, R, lit, not lit, s); M.b(x - w / 2 - .6, x + w / 2 + .6, y + h + .3, y + h + .7, z, z + .62 * s, frame); [M.b(x + q - .2, x + q + .2, y - 1.1, y - .5, z, z + .5 * s, frame) for q in (-w / 2 + .1, w / 2 - .1)]
        if shutters:
            for t in (1, -1): x0 = x + (w / 2 + .35) * t; M.b(x0, x0 + 1.1 * t, y - .1, y + h + .1, z, z + .24 * s, shutters); [M.b(x0 + .15 * t, x0 + .95 * t, y + .3 + i * .7, y + .62 + i * .7, z + .2 * s, z + .36 * s, shade(shutters, 1.2)) for i in range(int((h - .3) / .7))]


def sides(M, W, ys, h, dz, trim):
    """bars, lintel stones and a drain on the plain side windows"""
    with M.fine():
        for s in (1, -1):
            for y in ys: M.b(W * s, (W + .26) * s, y + h * .6, y + h * .6 + .15, -dz, dz, trim); [M.b(W * s, (W + .26) * s, y, y + h, z - .1, z + .1, trim) for z in (-dz, 0, dz)]; [M.b(W * s, (W + .42) * s, y - 1, y - .3, z - .25, z + .25, trim) for z in (-dz + .2, dz - .2)]
