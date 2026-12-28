"""The influencer houses: real walk-in houses for the plots in Homes. Pivot = middle of the plot on the ground, front -Z, plot 70 wide x 57 deep.
Every house has invisible named parts for the game: Floor, HomeDoor, HomeSpawn, HomeScreen_n, HomeShelf_n, Garage_n (contract in docs/ASSETS.md)."""
import random
import numpy as np
from kit import Model, shade, rot, I3
import fine
from bld import gable, octo, star, WHITE, INK, IRON, GLS, LIT, GOLD, STONE, WOOD
from fine import FLOWERS
F, B, L, R = 'F', 'B', 'L', 'R'          # walls: front, back, left as you walk in (+x) and right (-x). In a wall's own space x runs along it, -Z looks outside


def start(name, W, D, zc, H):
    """W, D = half room size, zc = middle of the room, H = ceiling. Walls are 1 thick and stand outside the room."""
    M = Model(name, 'big', solid=True); M.whole = .0004; M.R = random.Random(name); M.W, M.D, M.zc, M.H = W, D, zc, H; M.y = .5
    c = np.array((0, 0, zc), float); M.j['House'] = (I3, c, None)
    for n, ry in ((F, 0), (B, 180), (L, -90), (R, 90)): M.j[n] = (rot(ry=ry), c, None)
    return M


def wall(M, side, col, inner, holes=(), y1=None, base='6f6a66', trim=WHITE):
    """wall with real openings: holes = (u0, u1, v0, v1), v above the room floor. Outside and inside have their own colour."""
    U, Z = (M.W, M.D) if side in 'FB' else (M.D, M.W); f = M.y; top = y1 or M.H + .6; out = U + (1 if side in 'FB' else 0); M.base = side; hs = sorted(holes)
    def slab(a, b, c, d):
        if b - a > .05 and d - c > .05: M.b(a, b, c, d, -Z - 1, -Z - .4, col); M.b(max(a, -U), min(b, U), max(c, f), min(d, M.H), -Z - .42, -Z, inner)
    x = -out
    for a, b, c, d in hs: slab(x, a, 0, top); slab(a, b, 0, f + c); slab(a, b, f + d, top); x = b
    slab(x, out, 0, top); x = -out - .3
    for a, b, c, d in [h for h in hs if h[2] < 1] + [(out + .3, 0, 9, 0)]:                       # plinth and skirting stop at doors
        M.b(x, a, 0, 1.3, -Z - 1.3, -Z - .9, base); M.b(max(x, -U), min(a, U), f, f + .55, -Z - .1, -Z + .16, trim); x = b
    M.b(-U, U, M.H - .5, M.H, -Z - .1, -Z + .2, trim); M.base = None


def window(M, side, a, b, c, d, frame, nx=2, ny=2, box=None, shutters=None, curtain=None, arch=False):
    """glass you can look through both ways, bars, sill, lintel, shutters, flowers outside and curtains inside"""
    U, Z = (M.W, M.D) if side in 'FB' else (M.D, M.W); f = M.y; c += f; d += f; o, i = -Z - 1.16, -Z + .14; M.base = side; R = M.R
    M.b(a, b, c, d, -Z - .62, -Z - .46, 'bfe8f7', mat='G', tr=.6)
    M.b(a - .35, a + .15, c - .1, d + .1, o, i, frame); M.b(b - .15, b + .35, c - .1, d + .1, o, i, frame); M.b(a - .35, b + .35, d - .15, d + .4, o, i, frame); M.b(a - .7, b + .7, c - .45, c + .1, o - .5, i + .3, frame)
    for k in range(1, nx): x = a + (b - a) * k / nx; M.b(x - .11, x + .11, c, d, -Z - .8, -Z - .3, frame)
    for k in range(1, ny): y = c + (d - c) * k / ny; M.b(a, b, y - .1, y + .1, -Z - .78, -Z - .32, frame)
    M.b(a - .7, b + .7, d + .35, d + .75, o - .25, -Z - .9, shade(frame, .9))
    if shutters:
        for x0, x1 in ((a - 1.9, a - .45), (b + .45, b + 1.9)): M.b(x0, x1, c - .1, d + .2, -Z - 1.25, -Z - .95, shutters); [M.b(x0 + .2, x1 - .2, c + .3 + q * .75, c + .7 + q * .75, -Z - 1.36, -Z - 1.2, shade(shutters, 1.2)) for q in range(int((d - c - .3) / .75))]
    if box:
        M.b(a - .2, b + .2, c - .5, c + .35, o - 1.2, o + .1, box); n = max(3, int((b - a) / .85)); M.b(a, b, c + .3, c + .6, o - 1.1, o, '4fae5a'); [M.b(a + (q + .5) * (b - a) / n - .24, a + (q + .5) * (b - a) / n + .24, c + .55, c + 1 + .25 * (q % 2), o - .95 + .35 * (q % 2), o - .45 + .35 * (q % 2), R.choice(FLOWERS)) for q in range(n)]
    if curtain: M.b(a - .8, b + .8, d + .45, d + .65, i + .05, i + .25, GOLD); w = (b - a) * .16 + .4; [M.b(x, x + w * t, c - .6, d + .5, i, i + .25, curtain) or M.b(x + w * .35 * t, x + w * .6 * t, c - .6, d + .5, i + .2, i + .36, shade(curtain, 1.15)) for x, t in ((a - .6, 1), (b + .6, -1))]
    M.base = None


def doorway(M, x, w, h, frame, door, step=STONE, glass=False, dbl=False):
    """open way in with a frame; the door leaf stands open against the inside of the house, so nobody has to wait for it"""
    M.base = F; Z, f = M.D, M.y; a, b = x - w / 2, x + w / 2
    M.b(a - .6, a, 0, f + h + .6, -Z - 1.3, -Z + .2, frame); M.b(b, b + .6, 0, f + h + .6, -Z - 1.3, -Z + .2, frame); M.b(a - .8, b + .8, f + h, f + h + .8, -Z - 1.45, -Z + .25, frame); M.b(a - .3, b + .3, 0, f + .04, -Z - 1.2, -Z + .1, shade(step, .85))
    M.b(a - 1.2, b + 1.2, 0, f * .6, -Z - 3.4, -Z - 1, step); M.b(a + .6, b - .6, f * .6, f * .6 + .1, -Z - 2.9, -Z - 1.5, '5a3a30'); M.b(a + 1, b - 1, f * .6 + .08, f * .6 + .14, -Z - 2.5, -Z - 1.9, GOLD, mat='S')
    for x0, t in ((a, 1), (b, -1))[:2 if dbl else 1]:
        X = x0 + .1 * t; w2 = w / 2 if dbl else w * .8; M.b(X, X + .35 * t, f + .1, f + h - .1, -Z + .2, -Z + .2 + w2, door); [M.b(X + .3 * t, X + .45 * t, f + y0, f + y1, -Z + .6, -Z - .2 + w2, GLS if glass and y0 > 3 else shade(door, 1.18), mat='S' if glass and y0 > 3 else 'P') for y0, y1 in ((.7, h * .42), (h * .48, h * .9))]; M.b(X + .3 * t, X + .7 * t, f + h * .43, f + h * .47, -Z - .3 + w2, -Z + .05 + w2, GOLD, mat='S')
    M.spot('HomeDoor', x, f + 5, -Z - 2.6, 0, (w, 10, 1)); M.spot('HomeSpawn', x, f + 3, -Z + 5, 180)
    for t in (a - 1.5, b + 1.5): M.b(t - .35, t + .35, f + 6.2, f + 7.6, -Z - 1.8, -Z - 1.1, IRON); M.b(t - .25, t + .25, f + 6.4, f + 7.4, -Z - 1.9, -Z - 1.2, LIT, mat='N'); M.b(t - .45, t + .45, f + 7.6, f + 7.85, -Z - 1.95, -Z - 1, IRON)
    M.base = None


def inside(M, floor, ceil, screens, size, shelf, lamps=1, wood=WHITE, y=None):
    """floor boards, ceiling, screen frames on the back wall, shelves for play buttons and everything the game looks for"""
    W, D, f, H, zc = M.W, M.D, M.y, M.H, M.zc; M.base = 'House'
    M.b(-W - .9, W + .9, 0, f, -D - .9, D + .9, floor); n = max(5, int(W * 2 / 4)); k = 2 * W / n
    for i in range(0, n, 2): M.b(-W + i * k, -W + (i + 1) * k, f - .2, f + .03, -D, D, shade(floor, 1.09))
    M.b(-W - .9, W + .9, H, H + .6, -D - .9, D + .9, ceil)
    M.spot('Floor', 0, f / 2, 0, 180, (2 * W, f, 2 * D)); w, h = size; ys = y or (f + 5.2 + h / 2,); per = -(-screens // len(ys))
    for i in range(screens):                                                                                  # 1 is the best clip: left as you look at the wall
        c, r_ = i % per, i // per; m = min(per, screens - r_ * per); x = (m - 1) / 2 * (w + 1.6) - c * (w + 1.6); yy = ys[r_]
        M.b(x - w / 2 - .3, x + w / 2 + .3, yy - h / 2 - .3, yy + h / 2 + .3, D - .35, D - .02, INK); M.b(x - w / 2 - .42, x + w / 2 + .42, yy - h / 2 - .42, yy + h / 2 + .42, D - .2, D, '8fe6ff', mat='N'); M.spot('HomeScreen_%d' % (i + 1), x, yy, D - .5, 0, (w, h, .3))
    for i in range(3):                                                                                        # shelves on the left wall for the play buttons
        z = shelf + i * 5.4; X = W - 1; yy = f + 7; M.b(X - .6, X + 1, yy - .35, yy, z - 2.3, z + 2.3, wood); [M.b(X + .2, X + 1, yy - 1, yy - .3, z + q - .15, z + q + .15, shade(wood, .8)) for q in (-1.6, 1.6)]; M.spot('HomeShelf_%d' % (i + 1), X + .2, yy, z, 90)
    for i in range(lamps):
        z = (i - (lamps - 1) / 2) * 2 * D / lamps; M.cyl('y', (0, H - 1.1, z), 2.2, .16, IRON); M.cyl('y', (0, H - 2.3, z), .5, 3.4, GOLD); M.cyl('y', (0, H - 2.6, z), .3, 2.8, 'fff2c8', mat='N'); M.light(0, H - 3.4, z, max(26, W * 1.4), power=.9)
    M.base = None


def garden(M, front, path, doorx, dw, drive, cars, fence=None, hedge=None, letter='ffffff', lawn=None):
    """front path, drive with a bay for every vehicle, fence, mailbox, flowers. front = z of the house front; the street is at z -28.5"""
    z0, z1 = -28.4, front; R = M.R; lawn and M.b(-34.8, 34.8, .02, .12, -28.4, 28.4, lawn)
    M.b(doorx - dw / 2, doorx + dw / 2, 0, .22, z0, z1 - 2, path); n = max(2, int((z1 - z0) / 2.6)); [M.b(doorx - dw / 2 + .3, doorx + dw / 2 - .3, .2, .28, z0 + (i + .12) * (z1 - z0 - 2) / n, z0 + (i + .88) * (z1 - z0 - 2) / n, shade(path, 1.08 if i % 2 else .94)) for i in range(n)]
    for i, x in enumerate(cars):
        M.b(x - 4.4, x + 4.4, 0, .2, z0, z1 - .4, drive); [M.b(x + q - .5, x + q + .5, .18, .25, z0, z1 - .6, shade(drive, .88)) for q in (-2.4, 2.4)]; M.b(x - 1.6, x + 1.6, .18, .24, z1 - 2, z1 - 1, shade(drive, 1.25)); M.spot('Garage_%d' % (i + 1), x, .7, z0 + min(7.2, (z1 - z0) / 2), 0, (6, 1, 9))
    gaps = sorted([(doorx - dw / 2 - .3, doorx + dw / 2 + .3)] + [(x - 4.5, x + 4.5) for x in cars]); x = -34.6; runs = []
    for a, b in gaps: runs.append((x, a)); x = max(x, b)
    runs.append((x, 34.6)); z = z0 + .8
    for a, b in runs:
        if b - a < 1.2: continue
        if fence:
            M.b(a, b, 1, 1.35, z, z + .25, fence); M.b(a, b, 2.2, 2.55, z, z + .25, fence); m = max(1, int((b - a) / 1.5)); [M.b(a + (i + .5) * (b - a) / m - .32, a + (i + .5) * (b - a) / m + .32, 0, 3.2 + .3 * (i % 2), z - .2, z + .02, fence) for i in range(m)]
        if hedge: M.b(a, b, 0, 2.6, z, z + 1.8, hedge); m = max(1, int((b - a) / 2.4)); [M.b(a + (i + .5) * (b - a) / m - .8, a + (i + .5) * (b - a) / m + .8, 2.4, 3.1, z + .2, z + 1.6, shade(hedge, 1.15)) for i in range(m)]
    x = doorx + dw / 2 + 1.5; M.b(x - .15, x + .15, 0, 3, z - .9, z - .6, WOOD); M.b(x - .7, x + .7, 2.9, 4.2, z - 1.7, z - .1, letter); M.b(x - .55, x + .55, 4.1, 4.4, z - 1.6, z - .2, shade(letter, 1.12)); M.b(x + .7, x + .82, 3.5, 4.8, z - .9, z - .7, 'e8343c'); M.b(x - .5, x + .5, 3.3, 3.9, z - 1.8, z - 1.65, shade(letter, .75))
def bed(M, x0, x1, z0, z1, edge=STONE, n=5):
    """flower bed"""
    M.b(x0, x1, 0, .6, z0, z1, edge); M.b(x0 + .3, x1 - .3, .5, .75, z0 + .3, z1 - .3, '5c3a22')
    for i in range(n): x = x0 + (i + .5) * (x1 - x0) / n; z = (z0 + z1) / 2 + (.3 if i % 2 else -.3); M.b(x - .5, x + .5, .7, 1.5, z - .5, z + .5, '4fae5a'); M.b(x - .35, x + .35, 1.45, 2.1 + .3 * (i % 2), z - .35, z + .35, M.R.choice(FLOWERS))
def bush(M, x, z, s=1, col='3f9a45', y=0): M.b(x - 1.3 * s, x + 1.3 * s, y, y + 1.7 * s, z - 1.3 * s, z + 1.3 * s, col); M.b(x - .9 * s, x + .9 * s, y + 1.6 * s, y + 2.6 * s, z - .9 * s, z + .9 * s, shade(col, 1.18)); M.b(x - 1.6 * s, x - .4 * s, y, y + 1.1 * s, z - 1.6 * s, z - .3 * s, shade(col, .88))
def topiary(M, x, z, pot='ffffff'): M.b(x - 1, x + 1, 0, 1.6, z - 1, z + 1, pot); M.b(x - 1.15, x + 1.15, 1.4, 1.8, z - 1.15, z + 1.15, shade(pot, .88)); M.b(x - .2, x + .2, 1.7, 3, z - .2, z + .2, '7a4a28'); [M.b(x - r, x + r, y, y + 1.35, z - r, z + r, c) for r, y, c in ((1.15, 2.8, '3f9a45'), (.85, 4, '4fb055'), (.5, 5.2, '6ccc62'))]
def back_windows(M, us, w, c, d, frame, curtain): [window(M, s, u - w / 2, u + w / 2, c, d, frame, curtain=curtain) for s in (L, R) for u in us]


def house_room():
    W, D, zc, H = 12, 10, 13, 13; M = start('House_Room', W, D, zc, H); C, T, RF = 'ffd98a', WHITE, 'e0604e'; I = 'fff0d8'; fr = zc - D - 1
    wall(M, F, C, I, [(-3, 3, 0, 9), (5, 10, 3.5, 9)]); wall(M, B, C, I, []); wall(M, L, C, I, [(-6.5, -2.5, 3.5, 9)]); wall(M, R, C, I, [(-3, 3, 3.5, 9)])
    doorway(M, 0, 6, 9, T, '3a9a94'); window(M, F, 5, 10, 3.5, 9, T, 2, 2, WOOD, None, 'ff9ec4'); window(M, L, -6.5, -2.5, 3.5, 9, T, curtain='ff9ec4', shutters='3a9a94'); window(M, R, -3, 3, 3.5, 9, T, 3, curtain='ff9ec4', shutters='3a9a94')
    M.base = F; M.b(-9.6, -5.4, 4, 9.2, -D - 1.25, -D - 1, T); M.b(-9.2, -5.8, 4.4, 8.8, -D - 1.35, -D - 1.1, 'ff5d8f'); [M.b(-x - .3, -x + .3, 6.6 - h, 6.6 + h, -D - 1.5, -D - 1.3, WHITE, mat='S') for x, h in ((8.1, 1.3), (7.5, .95), (6.9, .5))]; M.base = None         # play button sign
    inside(M, 'c98f5a', 'fff8ea', 1, (10, 6), -6); M.base = 'House'
    gable(M, W + 1, D + 1, H + .6, RF, C, 7, 1.3, 1.25); M.b(4.6, 7.2, H + 2, H + 13, 3, 5.6, 'b0482f'); M.b(4.3, 7.5, H + 12.4, H + 13.4, 2.7, 5.9, T); [M.b(4.55, 7.25, H + 3 + i * 1.6, H + 3.5 + i * 1.6, 2.95, 5.65, '9a3c28') for i in range(6)]; M.b(5.2, 6.6, H + 13.3, H + 14.4, 3.6, 5, IRON)
    M.b(-1.9, 1.9, H + 2.2, H + 6, -D - 2.6, -D - 2.3, T); M.b(-1.5, 1.5, H + 2.6, H + 5.6, -D - 2.7, -D - 2.4, LIT, mat='N'); M.b(-.12, .12, H + 2.6, H + 5.6, -D - 2.85, -D - 2.4, T); M.b(-1.5, 1.5, H + 4, H + 4.24, -D - 2.85, -D - 2.4, T)
    for x in (-5, 5): M.b(x - .35, x + .35, 0, 10.6, -D - 6, -D - 5.3, T); M.b(x - .55, x + .55, 0, .9, -D - 6.2, -D - 5.1, T)            # porch
    M.b(-5.4, 5.4, 0, .45, -D - 6.2, -D - 1, WOOD); [M.b(-6 + i * .0, 6, 10.4 + i * .7, 11.15 + i * .7, -D - 6.8 + i * 1.8, -D - 1, RF if i % 2 else shade(RF, .86)) for i in range(3)]; M.m(3.3, 4.7, 1.9, 2.2, -D - 6, -D - 5.7, T); M.base = None
    garden(M, fr, 'e6d9bd', 0, 6, 'b9b4a8', (17,), fence=WHITE, letter='3a9a94'); bed(M, 5.5, 11, fr - 2, fr - .3); bed(M, -11.5, -5.8, fr - 2, fr - .3)
    x, z = -23, -10; M.b(x - 1, x + 1, 0, 8, z - 1, z + 1, '7a4a28'); [M.b(x - a, x + a, y, y + h, z - a, z + a, c) for a, y, h, c in ((4.4, 7, 3.4, '3f9a45'), (5, 9.6, 3.6, '4fb055'), (3.6, 13, 2.8, '6ccc62'), (2, 15.6, 1.6, '86de72'))]; M.b(x + 2.3, x + 2.5, 3, 7.4, z - .1, z + .1, 'e8dcb8'); M.b(x + 4.9, x + 5.1, 3, 7.4, z - .1, z + .1, 'e8dcb8'); M.b(x + 2, x + 5.4, 2.7, 3.1, z - .6, z + .6, WOOD)
    bush(M, 17, 6); bush(M, -17, 12, 1.2); bush(M, 28, 16, 1.3); M.cyl('y', (26, 1.1, 2), 1.6, .3, '8a5228', mat='P'); return M


def house_apartment():
    W, D, zc, H = 16, 13, 11.5, 14; M = start('House_Apartment', W, D, zc, H); C, T, A = '5fb0a4', 'fffaf0', 'ff8a4a'; I = 'e8f4f0'; fr = zc - D - 1; T2 = H + .6; H2 = T2 + 13
    wall(M, F, C, I, [(-3.5, 3.5, 0, 9.5), (6, 14, 2.4, 10.4), (-14, -6, 2.4, 10.4)]); wall(M, B, C, I); [wall(M, s, C, I, [(-9, -4, 3, 9.6), (3, 8, 3, 9.6)]) for s in (R,)]; wall(M, L, C, I, [(-10.6, -6.2, 3, 9.6)])
    doorway(M, 0, 7, 9.5, T, A, glass=True, dbl=True); window(M, F, 6, 14, 2.4, 10.4, T, 3, 2, WOOD, None, 'ffd23c'); window(M, F, -14, -6, 2.4, 10.4, T, 3, 2, WOOD, None, 'ffd23c'); [window(M, R, a, a + 5, 3, 9.6, T, curtain='ffd23c') for a in (-9, 3)]; window(M, L, -10.6, -6.2, 3, 9.6, T, curtain='ffd23c')
    inside(M, 'b98a5e', 'ffffff', 2, (10, 6), -5.5, 1, wood='c98442'); M.base = 'House'; X, Z = W + 1, D + 1
    M.b(-X, X, T2, H2, -Z, Z, shade(C, 1.08)); M.b(-X - .5, X + .5, T2 - .4, T2 + .5, -Z - .6, Z + .6, T)
    for x in (-11, 0, 11):                                                                                     # upper floor: tall doors to a balcony
        M.b(x - 3, x + 3, T2 + 1, T2 + 10, -Z - .3, -Z, T); M.b(x - 2.6, x + 2.6, T2 + 1.2, T2 + 9.6, -Z - .45, -Z, LIT if x == 0 else GLS, mat='N' if x == 0 else 'S'); fine.pane(M, x, T2 + 1.2, -Z - .15, 5.2, 8.4, T, M.R, x == 0); M.b(x - .14, x + .14, T2 + 1.2, T2 + 9.6, -Z - .7, -Z, T)
        M.b(x - 4, x + 4, T2 - .2, T2 + .6, -Z - 4, -Z, T); M.b(x - 4, x + 4, T2 + 3.4, T2 + 3.8, -Z - 4, -Z - 3.7, IRON); [M.b(x - 3.9 + i * .86, x - 3.7 + i * .86, T2 + .6, T2 + 3.4, -Z - 3.95, -Z - 3.75, IRON) for i in range(10)]; [M.b(x + 4 * s - .12, x + 4 * s + .12, T2 + 3.4, T2 + 3.8, -Z - 4, -Z, IRON) for s in (1, -1)]; M.b(x - 3.4, x - 1.6, T2 + .6, T2 + 1.7, -Z - 3.4, -Z - 2.2, A); M.b(x - 3.2, x - 1.8, T2 + 1.6, T2 + 2.9, -Z - 3.3, -Z - 2.3, '4fae5a')
        M.b(x - 3.6, x + 3.6, T2 + 10.4, T2 + 10.8, -Z - 2.6, -Z, A)
    for s in (1, -1):
        for z in (-6, 5): M.b(X * s, (X + .3) * s, T2 + 3, T2 + 9.6, z - 2.6, z + 2.6, T); M.b(X * s, (X + .42) * s, T2 + 3.4, T2 + 9.2, z - 2.2, z + 2.2, GLS, mat='S'); M.b(X * s, (X + .6) * s, T2 + 6.2, T2 + 6.45, z - 2.2, z + 2.2, T); M.b(X * s, (X + .6) * s, T2 + 3.4, T2 + 9.2, z - .1, z + .1, T)
    M.b(-X - .8, X + .8, H2 - .3, H2 + 1.2, -Z - .8, Z + .8, T); M.b(-X + .4, X - .4, H2 + 1, H2 + 1.35, -Z + .4, Z - .4, '8a6a4a'); [M.b(-X + .6, X - .6, H2 + 1.3, H2 + 1.42, -Z + 1 + i * 2.6, -Z + 2.6 + i * 2.6, 'a8835c') for i in range(10)]         # roof deck
    for x, z in ((-12, -9), (12, 9)): topi = M.j; M.b(x - 1.4, x + 1.4, H2 + 1.3, H2 + 2.8, z - 1.4, z + 1.4, A); bush(M, x, z, .9, y=H2 + 2.7)
    M.cyl('y', (5, H2 + 5, 0), 8, .3, 'dfe3ea'); [M.cyl('y', (5, H2 + y, 0), .8, d, c, mat='P') for y, d, c in ((8.6, 10, A), (9.4, 7, WHITE), (10.2, 3.6, A))]; M.b(1, 4, H2 + 1.4, H2 + 2.4, 4, 9, WHITE); M.b(1, 4, H2 + 2.3, H2 + 4.4, 8, 9, 'ffd23c'); M.b(7, 10, H2 + 1.4, H2 + 2.4, 4, 9, WHITE); M.b(7, 10, H2 + 2.3, H2 + 4.4, 8, 9, 'ff6f9f')
    fine.pipe(M, X - .5, -Z - .3, .1, H2 - 1.4, 'dfe3ea'); M.b(-6, 6, 11, 13.4, -Z - .5, -Z, A); M.text(-5.6, 5.6, 11.2, 13.2, -Z - .6, 'MY PLACE', WHITE); M.base = None
    garden(M, fr, 'd8d2c4', 0, 7, 'a8adb5', (12, 23), hedge='3f9a45', letter=A); bed(M, -14.5, -5.6, fr - 2.2, fr - .3, n=8); topiary(M, -5, fr - 4, A); topiary(M, 5, fr - 4, A); bush(M, -26, -6, 1.4); bush(M, -23, 18, 1.5, '4fb055'); bush(M, 26, 20, 1.3); M.b(-28, -20, .1, .3, -20, -12, 'e8d8b0'); M.b(-27, -21, .3, 1.4, -14, -12.8, WOOD); M.b(-27, -21, 1.2, 1.5, -17, -13, WOOD); return M


def house_loft():
    W, D, zc, H = 20, 16, 9, 18; M = start('House_Loft', W, D, zc, H); C, T, A = 'b0573f', '2b2f3a', 'ffb52e'; I = 'e9e2d8'; fr = zc - D - 1; T2 = H + .6
    wall(M, F, C, I, [(-4, 4, 0, 10), (7, 18, 2.4, 14.4), (-18, -7, 2.4, 14.4)], base='5a5e6b', trim=T); wall(M, B, C, I, base='5a5e6b', trim=T); wall(M, R, C, I, [(-12, -3, 3, 14), (3, 12, 3, 14)], base='5a5e6b', trim=T); wall(M, L, C, I, [(-14, -8, 3, 14)], base='5a5e6b', trim=T)
    doorway(M, 0, 8, 10, T, 'e8a23a', glass=True, dbl=True); [window(M, F, a, a + 11, 2.4, 14.4, T, 4, 4) for a in (7, -18)]; [window(M, R, a, a + 9, 3, 14, T, 3, 4) for a in (-12, 3)]; window(M, L, -14, -8, 3, 14, T, 2, 4)
    inside(M, '8a6a50', 'd8d4cc', 3, (10, 6), -5, 2, wood=T); M.base = 'House'; X, Z = W + 1, D + 1
    for z in (-10, 0, 10): M.b(-W, W, H - 1.4, H - .4, z - .4, z + .4, T); M.m(W - .8, W - .1, .5, H, z - .4, z + .4, T)                 # steel beams inside
    M.cyl('x', (0, H - 2.4, 5), 2 * W - 2, 1.4, 'c9d0da')                                                                             # air duct
    fine.bricks(M, X, Z, 1.6, T2 - 2, C, 90, skip=lambda q, a, b, y: q < 2 and (6 < b and a < 19 or -19 < a + 1 and a < -6 or -6 < b and a < 6) and y < 15.6 or q > 1 and y < 15.2 and -15 < b and a < 14); M.b(-X - .7, X + .7, T2 - .3, T2 + 1.6, -Z - .7, Z + .7, T); [M.b(-X + (i + .2) * 2 * X / 14, -X + (i + .8) * 2 * X / 14, T2 - 1.4, T2 - .2, -Z - .45, -Z, shade(C, .8)) for i in range(14)]
    for k, z in enumerate((-Z + 1, -Z + 12, -Z + 23)):                                                                                # saw-tooth roof with north lights
        for i in range(5): M.b(-X + 1, X - 1, T2 + 1.4 + i * 1.3, T2 + 2.75 + i * 1.3, z + i * 2, z + 10, '4a5568' if i % 2 else '414b5e')
        M.b(-X + 2, X - 2, T2 + 2, T2 + 7.4, z + 9.9, z + 10.2, 'bfe8f7', mat='S'); [M.b(x - .15, x + .15, T2 + 1.6, T2 + 7.8, z + 9.8, z + 10.4, T) for x in range(-18, 19, 6)]
    M.b(-6, 6, T2 + 1.6, T2 + 9.6, -Z - .6, -Z + .6, T); M.b(-5.4, 5.4, T2 + 2.2, T2 + 9, -Z - .8, -Z, 'e8343c'); [M.b(-x - .5, -x + .5, T2 + 5.6 - h, T2 + 5.6 + h, -Z - 1.1, -Z - .7, WHITE, mat='N') for x, h in ((-1.6, 2.4), (-.6, 1.8), (.4, 1.2), (1.4, .6))]; [M.b(x - .2, x + .2, T2 + 9.4, T2 + 10.2, -Z - .2, -Z + .2, A) for x in (-5, 5)]
    M.b(-6.6, 6.6, 11.4, 11.9, -Z - 5, -Z, T); [M.b(x - .1, x + .1, 11.8, 15.6, -Z - 4.4, -Z - 4.2, IRON) for x in (-5.6, 5.6)]; M.b(-6.4, 6.4, 11.5, 11.8, -Z - 5.15, -Z - 4.95, A, mat='N'); fine.pipe(M, X - .5, -Z - .35, .1, T2 - 1.4)
    M.b(15, 17.4, T2 + 1.5, T2 + 12, 10, 12.4, shade(C, .9)); M.b(14.7, 17.7, T2 + 11.6, T2 + 12.6, 9.7, 12.7, T); M.base = None
    garden(M, fr, 'b8b4ac', 0, 8, '7f848e', (11, 21, -14), hedge='4a7a4f', letter=T); [topiary(M, x, fr - 3, '5a5e6b') for x in (-6.4, 6.4)]; bed(M, -33, -24, -4, -1.6, '5a5e6b', 7); bush(M, -29, 8, 1.4); bush(M, 29, 12, 1.5); M.b(26, 33, 0, .3, -4, 4, '9a9488'); M.b(27, 32, .3, 1.7, 1.6, 3, T); return M


def column(M, x, z, y0, y1, r=1): M.cyl('y', (x, (y0 + y1) / 2, z), y1 - y0, 2 * r, WHITE, mat='P'); [M.b(x - r - e, x + r + e, a, b, z - r - e, z + r + e, c) for a, b, e, c in ((y0, y0 + .7, .4, WHITE), (y1 - .7, y1, .4, WHITE), (y1 - 1.1, y1 - .65, .15, GOLD))]


def house_mansion():
    W, D, zc, H = 26, 20, 7, 16; M = start('House_Mansion', W, D, zc, H); C, T, RF = 'fff0dc', WHITE, '3f7fa8'; I = 'fdf3e4'; fr = zc - D - 1; T2 = H + .6; H2 = T2 + 12
    wall(M, F, C, I, [(-4, 4, 0, 10.5)] + [(x - 2.4, x + 2.4, 2.6, 11) for x in (-21, -13, 13, 21)], trim=GOLD); wall(M, B, C, I, trim=GOLD); wall(M, R, C, I, [(z - 2.6, z + 2.6, 2.6, 11) for z in (-12, -2, 8)], trim=GOLD); wall(M, L, C, I, [(-17, -12, 2.6, 11)], trim=GOLD)
    doorway(M, 0, 8, 10.5, T, '7a3f2c', glass=True, dbl=True); [window(M, F, x - 2.4, x + 2.4, 2.6, 11, T, 2, 3, box=T, curtain='c8405a') for x in (-21, -13, 13, 21)]; [window(M, R, z - 2.6, z + 2.6, 2.6, 11, T, 2, 3, curtain='c8405a') for z in (-12, -2, 8)]; window(M, L, -17, -12, 2.6, 11, T, 2, 3, curtain='c8405a')
    inside(M, 'c9a070', 'fffaf0', 4, (10, 6), -7, 2, wood=GOLD); M.base = 'House'; X, Z = W + 1, D + 1; M.b(-3, 3, .52, .62, -D + 1, D - 3, 'c8405a'); M.m(3, 3.3, .52, .64, -D + 1, D - 3, GOLD)
    M.b(-X, X, T2, H2, -Z, Z, C); M.b(-X - .5, X + .5, T2 - .3, T2 + .6, -Z - .5, Z + .5, GOLD)
    for i, x in enumerate((-21, -13, -5, 5, 13, 21)): M.b(x - 2.6, x + 2.6, T2 + 2, T2 + 9.6, -Z - .35, -Z, T); M.b(x - 2.1, x + 2.1, T2 + 2.4, T2 + 9.2, -Z - .5, -Z, LIT if i in (1, 4) else GLS, mat='N' if i in (1, 4) else 'S'); fine.pane(M, x, T2 + 2.4, -Z - .2, 4.2, 6.8, T, M.R, i in (1, 4)); M.b(x - .12, x + .12, T2 + 2.4, T2 + 9.2, -Z - .7, -Z, T); M.b(x - 3, x + 3, T2 + 1.5, T2 + 2, -Z - 1, -Z, T); M.b(x - 2, x + 2, T2 + 9.6, T2 + 10.2, -Z - .7, -Z, GOLD)
    for s in (1, -1):
        for z in (-12, -2, 8): M.b(X * s, (X + .3) * s, T2 + 2.2, T2 + 9.4, z - 2.4, z + 2.4, T); M.b(X * s, (X + .45) * s, T2 + 2.6, T2 + 9, z - 2, z + 2, GLS, mat='S'); M.b(X * s, (X + .62) * s, T2 + 2.6, T2 + 9, z - .1, z + .1, T); M.b(X * s, (X + .62) * s, T2 + 6, T2 + 6.2, z - 2, z + 2, T)
    for s in (1, -1): [M.b((X - 1.5) * s, (X + .4) * s, 1.4 + i * 2.6, 3 + i * 2.6, -Z - .4, -Z + 1.6, T if i % 2 else 'efe2cc') for i in range(10)]                              # corner stones
    M.b(-X - 1, X + 1, H2 - .3, H2 + 1.1, -Z - 1, Z + 1, T); [M.b(-X + (i + .25) * 2 * X / 20, -X + (i + .75) * 2 * X / 20, H2 - 1.1, H2 - .2, -Z - .8, -Z, T) for i in range(20)]
    for i in range(7): k = i * 2.5; M.b(-X - .6 + k, X + .6 - k, H2 + 1 + i * 1.5, H2 + 2.55 + i * 1.5, -Z - .6 + k, Z + .6 - k, RF if i % 2 else shade(RF, .87)); [M.b(-X + k + q * 5 + 1, -X + k + q * 5 + 3.2, H2 + 1.2 + i * 1.5, H2 + 2.3 + i * 1.5, -Z - .75 + k, -Z + k, shade(RF, 1.14)) for q in range(int((2 * X - 2 * k) / 5))]
    M.b(-8, 8, H2 + 11.4, H2 + 12, -3, 3, GOLD); M.b(-.25, .25, H2 + 11.8, H2 + 18, -.25, .25, GOLD); M.b(.25, 4.4, H2 + 15, H2 + 17.8, -.1, .1, 'e8343c'); [M.b(x - .25, x + .25, H2 + 16.4 - h, H2 + 16.4 + h, -.2, .2, WHITE, mat='S') for x, h in ((1.4, .9), (1.9, .65), (2.4, .35))]
    for x in (-12, 12): z = -Z + 4; M.b(x - 2.6, x + 2.6, H2 + 2, H2 + 7, z - 2, z + 4, C); M.b(x - 1.7, x + 1.7, H2 + 2.8, H2 + 6.4, z - 2.2, z - 1.9, LIT, mat='N'); M.b(x - .1, x + .1, H2 + 2.8, H2 + 6.4, z - 2.35, z - 2, T); [M.b(x - 3.2 + i * .9, x + 3.2 - i * .9, H2 + 7 + i * .8, H2 + 7.85 + i * .8, z - 2.6, z + 4, RF if i % 2 else shade(RF, .87)) for i in range(4)]             # dormers
    M.b(-10, 10, 0, .5, -Z - 6.6, -Z, STONE); [column(M, x, -Z - 5, .5, T2 + 11, 1) for x in (-8.6, -5.4, 5.4, 8.6)]; M.b(-10.4, 10.4, T2 + 11, T2 + 13, -Z - 6.8, -Z, T); M.b(-10.6, 10.6, T2 + 12.4, T2 + 12.8, -Z - 7, -Z, GOLD)
    [M.b(-10.4 + i * 2.1, 10.4 - i * 2.1, T2 + 13 + i * 1.2, T2 + 14.25 + i * 1.2, -Z - 6.6, -Z + 4, T if i < 1 else (RF if i % 2 else shade(RF, .87))) for i in range(5)]; star(M, 0, T2 + 14.8, -Z - 6.7, 1.6, GOLD); M.b(-7, 7, T2 + .2, T2 + .8, -Z - 5.6, -Z, T); M.b(-7, 7, T2 + 3.4, T2 + 3.8, -Z - 5.6, -Z - 5.3, GOLD); [M.b(-6.8 + i * 1.23, -6.5 + i * 1.23, T2 + .8, T2 + 3.4, -Z - 5.55, -Z - 5.35, T) for i in range(12)]
    M.base = None; garden(M, fr, 'efe0c0', 0, 9, 'cfc6b4', (13, 24, -13, -24), hedge='3f9a45', letter=GOLD); [topiary(M, x, fr - 1.8) for x in (-18.5, 18.5)]; [bush(M, s * 31.5, z, 1.2) for s in (1, -1) for z in (-6, 6, 18)]; return M


def house_sky():
    W, D, zc, H = 30, 22, 5.4, 18; M = start('House_SkyMansion', W, D, zc, H); C, T, A, P = 'f4f8ff', 'c8d4f0', GOLD, '6a5cff'; I = 'eef2ff'; fr = zc - D - 1; T2 = H + .6; GL = '9fe4ff'
    wall(M, F, C, I, [(-5, 5, 0, 12), (8, 27, 1.4, 14.6), (-27, -8, 1.4, 14.6)], base=A, trim=A); wall(M, B, C, I, base=A, trim=A); wall(M, R, C, I, [(-18, -2, 1.4, 14.6), (2, 18, 1.4, 14.6)], base=A, trim=A); wall(M, L, C, I, [(-20, -9, 1.4, 14.6)], base=A, trim=A)
    doorway(M, 0, 10, 12, A, P, glass=True, dbl=True); [window(M, F, a, a + 19, 1.4, 14.6, A, 5, 2) for a in (8, -27)]; [window(M, R, a, a + 16, 1.4, 14.6, A, 4, 2) for a in (-18, 2)]; window(M, L, -20, -9, 1.4, 14.6, A, 3, 2)
    inside(M, 'e4e8f4', 'ffffff', 6, (10, 5.4), -5.5, 2, wood=A, y=(5.4, 12.2)); M.base = 'House'; X, Z = W + 1, D + 1
    M.b(-X, X, .5, .58, -.2, .2, P, mat='N'); M.m(W - .25, W - .05, H - 1.3, H - 1, -D, D, '8fe6ff', mat='N')
    M.b(-X - .8, X + .8, T2 - .3, T2 + 1, -Z - .8, Z + .8, A); M.b(-X - .4, X + .4, T2 + .1, T2 + .5, -Z - 1.1, -Z - .7, '8fe6ff', mat='N')
    w, d = 20, 14; y = T2 + 1; M.b(-X + .4, X - .4, y - .1, y + .3, -Z + .4, Z - .4, '6fce58')                                                    # roof garden round a glass storey
    M.b(-w, w, y, y + 11, -d, d, C); M.b(-w - .15, w + .15, y + 2, y + 9.4, -d - .15, d + .15, GL, mat='S'); [M.b(x - .3, x + .3, y, y + 11, -d - .5, d + .5, T) for x in range(-20, 21, 5)]; [M.b(-w - .5, w + .5, y, y + 11, z - .3, z + .3, T) for z in (-7, 0, 7)]; M.b(-w - .4, w + .4, y + 5.6, y + 5.9, -d - .4, d + .4, T); M.b(-w - 1.2, w + 1.2, y + 11, y + 12.4, -d - 1.2, d + 1.2, A)
    for x0, x1, c in ((-14.7, -10.3, LIT), (5.3, 9.7, LIT), (-4.7, -.3, 'c8f4ff')): M.b(x0, x1, y + 2.2, y + 5.4, -d - .3, -d, c, mat='N')
    for i, r in enumerate((11, 10.2, 8.6, 6, 3)): octo(M, r, y + 12.2 + i * 2.4, y + 14.7 + i * 2.4, GL if i % 2 == 0 else 'c8f0ff')                                               # dome
    octo(M, 11.6, y + 12, y + 13, A); M.b(-.4, .4, y + 24, y + 34, -.4, .4, A); M.b(-1.2, 1.2, y + 27, y + 28.2, -1.2, 1.2, P, mat='N'); [octo(M, r, y + h, y + h + .5, A) for r, h in ((2.6, 30), (1.6, 31.6))]
    for x in (-X + 4, X - 4):                                                                                                                                                     # corner towers
        z = -Z + 4; M.cyl('y', (x, y + 8, z), 16, 6.4, C, mat='P'); M.cyl('y', (x, y + 9, z), 7, 6.7, GL); M.cyl('y', (x, y + 5.4, z), .6, 7, A); M.cyl('y', (x, y + 12.6, z), .6, 7, A); [M.cyl('y', (x, y + 16.6 + i * 1.6, z), 1.65, 7.6 - i * 1.7, P if i % 2 else shade(P, .85), mat='P') for i in range(4)]; M.b(x - .2, x + .2, y + 22, y + 26, z - .2, z + .2, A)
    for x, z in ((-25, 6), (25, 6), (-25, 14), (25, 14), (-14, -19), (14, -19)): bush(M, x, z, 1.1, '4fcf6a', y=y + .2)
    M.b(-X, X, y + 2.6, y + 2.9, -Z + .2, -Z + .4, A); [M.b(-X + i * 3.875 - .1, -X + i * 3.875 + .1, y, y + 2.6, -Z + .2, -Z + .4, A) for i in range(17)]; M.b(-X, X, y + .4, y + 2.6, -Z + .26, -Z + .34, 'bfe8f7', mat='G', tr=.6)
    M.b(-8, 8, 13.6, 14.4, -Z - 5, -Z, A); M.b(-7.6, 7.6, 14.3, 14.5, -Z - 4.6, -Z, GL, mat='S'); M.b(-7.8, 7.8, 13.7, 14.1, -Z - 5.15, -Z - 4.95, P, mat='N'); star(M, 0, 16.8, -Z - 1.2, 2.2, A); M.base = None
    garden(M, fr, 'f4ead2', 0, 9.4, 'dfe4f0', (11, 21.5, -11, -21.5), letter=P); [topiary(M, x, fr - 2, A) for x in (-28.6, 28.6)]
    for s in (1, -1): M.b(s * 5.4, s * 5.9, .2, .5, -28.4, fr - 3, '8fe6ff', mat='N')
    return M


def house_for_sale():
    M = Model('HouseForSale', 'big', solid=True); M.whole = .0004; M.R = random.Random(4); M.b(-22, 22, 0, .25, -6, 22, 'b58a5c'); M.b(-20, 20, .2, .45, -4, 20, 'a07848')
    for x in (-20, 0, 20):                                                                                                                # string lines and corner posts of the house to come
        for z in (-4, 20): M.b(x - .25, x + .25, .4, 3, z - .25, z + .25, 'e8c98a'); M.b(x - .3, x + .3, 2.4, 2.9, z - .3, z + .3, 'ff6a3c')
    [M.b(-20, 20, 2.2, 2.3, z - .05, z + .05, WHITE, mat='S') for z in (-4, 20)]; [M.b(x - .05, x + .05, 2.2, 2.3, -4, 20, WHITE, mat='S') for x in (-20, 20)]
    M.m(6.4, 7.2, 0, 11.6, -17.6, -16.8, WHITE); M.b(-8, 8, 5, 11, -17.8, -17.2, WHITE); M.b(-7.6, 7.6, 5.4, 10.6, -17.95, -17.6, 'e8453c'); M.text(-7.2, 7.2, 7.8, 10.4, -18.05, 'FREE PLOT', WHITE); M.text(-7.2, 7.2, 5.6, 7.6, -18.05, 'YOUR HOUSE HERE', 'ffe9a8'); M.b(-8.6, 8.6, 11, 11.6, -18, -17, shade('e8453c', .8))
    [M.b(-14 + i * .0, -8, .4 + i * .8, 1.1 + i * .8, 4 + (i % 2) * .4, 6 + (i % 2) * .4, 'd8a05a') for i in range(4)]; [M.b(6 + (i % 3) * 2.2, 8 + (i % 3) * 2.2, .4 + (i // 3) * 1.05, 1.4 + (i // 3) * 1.05, 6, 10, 'b5523c' if i % 2 else 'c8644c') for i in range(8)]                    # planks and bricks
    M.b(-3, 3, .4, 2.6, 10, 14, 'ffc42e'); M.b(-2.4, 2.4, 2.5, 3, 10.4, 13.6, '5c3a22'); M.b(2.9, 6, 1.6, 2, 10.4, 10.8, '7a4a28'); M.b(2.9, 6, 1.6, 2, 13.2, 13.6, '7a4a28'); M.cyl('x', (-3.6, 1, 12), .6, 1.8, '22252d')
    for x in (-12, 12): M.b(x - 1.4, x + 1.4, 0, .4, -14.4, -11.6, 'ff6a3c'); M.b(x - .9, x + .9, .4, 1.5, -13.9, -12.1, 'ff6a3c'); M.b(x - .6, x + .6, 1.5, 2.4, -13.6, -12.4, WHITE); M.b(x - .35, x + .35, 2.4, 3.6, -13.35, -12.65, 'ff6a3c')
    for a, b in ((-34.6, -8), (8, 34.6)): M.b(a, b, 1.2, 1.5, -27.7, -27.5, 'd8a05a'); [M.b(a + i * 3.3, a + i * 3.3 + .4, 0, 2.2, -27.8, -27.4, 'c98f4a') for i in range(9)]
    bush(M, -27, 14, 1.3); bush(M, 27, -8, 1.1); return M


ALL = [house_room, house_apartment, house_loft, house_mansion, house_sky, house_for_sale]
