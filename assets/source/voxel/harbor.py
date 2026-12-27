"""Harbor, big bridge, trade dock and the homes district."""
from bld import *
from universe import octo_at
import math
HULL = '8a5228'


def warehouse():
    M = new('Warehouse'); W, D = 18, 13; B = 'b5523c'; M.b(-W, W, 0, 18, -D, D, B); ring(M, W, D, 0, 1.6, '6f6a66', .5); [M.b(x - .6, x + .6, 0, 18, -D - .5, D + .5, shade(B, .8)) for x in (-17.4, -6, 6, 17.4)]; gable(M, W, D, 18, '6b7f94', B, 6, 1, 1.4)
    for x in (-11.7, 0, 11.7): M.b(x - 4.4, x + 4.4, 0, 12, -D - .4, -D, '4a5568'); [M.b(x - 4, x + 4, 1 + i * 2.2, 2.8 + i * 2.2, -D - .6, -D, '8fa0b8') for i in range(5)]
    M.text(-12, 12, 13, 16.6, -D - .55, 'PIER 4K', WHITE); M.b(-3, 3, 19.4, 23, -D - 1.6, -D - 1, LIT, mat='N'); M.b(-.2, .2, 19.4, 23, -D - 1.8, -D - 1, INK); return M
def crane():
    M = new('HarborCrane'); Y, YD = 'ffb52e', 'c97f14'
    for x in (-9, 9):
        for z in (-7, 7): M.b(x - 1, x + 1, 0, 34, z - 1, z + 1, Y); M.b(x - 1.6, x + 1.6, 0, 2, z - 2, z + 2, INK)
        M.b(x - .8, x + .8, 16, 17.6, -7, 7, YD); M.b(x - .9, x + .9, 32, 34, -8, 8, YD)
    M.b(-9, 9, 32, 34, -8, -6, YD); M.b(-9, 9, 32, 34, 6, 8, YD); M.b(-2.4, 2.4, 34, 37, -44, 22, Y); [M.b(-2.6, 2.6, 34, 37.2, z - .5, z + .5, YD) for z in range(-40, 20, 8)]; M.b(-4, 4, 37, 43, 8, 18, 'e8343c'); M.b(-1, 1, 37, 52, -1, 1, YD)
    M.joint('S1', (0, 51, 0), rx=-19); M.b(-.3, .3, 50.7, 51.3, -42, 0, INK, 'S1'); M.b(2.4, 6, 28, 33.5, -10, -5, 'e8343c'); M.b(2.6, 5.8, 29, 32.4, -10.3, -8, GLS, mat='S'); M.b(-.2, .2, 20, 34, -32.2, -31.8, INK); M.b(-3, 3, 19, 20, -36, -28, YD); M.b(-3.4, 3.4, 11, 19, -40, -24, '3fa0e8'); [M.b(-3.6, 3.6, 11, 19, z - .3, z + .3, '2f7fc0') for z in (-39, -35, -29, -25)]; return M
def container():
    M = new('Containers'); 
    for x, y, z, r, c in ((0, 0, 0, 0, 'e8534a'), (8, 0, .6, 0, '3f8fd0'), (1.5, 7.5, 0, 0, 'ffb52e')):
        M.b(x - 3.6, x + 3.6, y, y + 7.4, z - 8, z + 8, c); [M.b(x - 3.8, x + 3.8, y + .5, y + 6.9, z + d - .5, z + d + .5, shade(c, .84)) for d in (-6, -2, 2, 6)]; M.b(x - .1, x + .1, y + .3, y + 7, z - 8.2, z - 8, INK); M.b(x - 1, x - .6, y + 1, y + 6.4, z - 8.3, z - 8, 'dfe3ea')
    return M
def pier():
    M = new('Pier'); [M.b(-8, 8, -1, .1 - .02 * (i % 2), -20 + i * 4, -16.3 + i * 4, WOOD if i % 2 else shade(WOOD, .9)) for i in range(10)]
    for z in (-17, 0, 17): M.m(6.6, 8.6, -9, 2.6, z - 1, z + 1, HULL); M.m(6.4, 8.8, 2.6, 3.1, z - 1.2, z + 1.2, 'f4efe2')
    M.m(7.3, 7.7, 1.5, 1.9, -17, 17, 'e9dcc0'); return M
def fish_boat():
    M = new('FishingBoat'); C = 'e8534a'; M.b(-4.6, 4.6, 0, 3, -9, 9, C); M.b(-3.4, 3.4, .4, 3.6, -12, -9, C); M.b(-1.8, 1.8, 1.2, 4.2, -14.4, -12, C); M.b(-4.9, 4.9, 2.8, 3.5, -9, 9.3, WHITE); M.b(-3.7, 3.7, 3.4, 4.1, -12.2, -9, WHITE); M.b(-4, 4, 3, 3.2, -8.6, 8.8, WOOD); M.b(-4.5, 4.5, -1.4, .2, -8.6, 8.6, '2f3f6b')
    M.b(-3, 3, 3.2, 9, 0, 6, WHITE); M.b(-3.4, 3.4, 9, 9.8, -.8, 6.6, '3f8fd0'); M.b(-2.5, 2.5, 6, 8.4, -.2, 0, GLS, mat='S'); M.m(3, 3.15, 6, 8.4, 1, 4, GLS, mat='S'); M.b(-.25, .25, 9.6, 18, 3, 3.5, WOOD); M.joint('B', (0, 12, 3), rx=52); M.b(-.2, .2, 12, 20, 2.9, 3.3, WOOD, 'B'); M.b(.2, 3, 15.6, 17.6, 3.1, 3.3, 'ffd23c'); M.b(-3, -1, 3.2, 4.8, -6, -4, 'ffb52e'); M.b(1, 3, 3.2, 4.4, -7, -5, '8fdcff'); return M
def sail_boat():
    M = new('SailBoat'); M.b(-3, 3, 0, 2.4, -7, 7, WHITE); M.b(-2, 2, .5, 2.8, -10, -7, WHITE); M.b(-3.2, 3.2, 1.6, 2.2, -7, 7.2, '2f7de0'); M.b(-2.6, 2.6, 2.3, 2.6, -6.6, 6.6, WOOD); M.b(-2.8, 2.8, -1.2, .1, -6.6, 6.6, '2f7de0'); M.b(-.25, .25, 2.4, 24, -.8, -.3, WOOD)
    for i in range(6): M.b(-.15, .15, 5 + i * 3, 8.04 + i * 3, 0, 7 - i * 1.15, ('ff6f9f', WHITE)[i % 2]); 
    for i in range(4): M.b(-.12, .12, 5 + i * 3, 8.04 + i * 3, -8 + i * 1.7, -1.2, WHITE)
    M.b(-.3, .3, 4, 4.5, -.5, 7.4, WOOD); return M
def lighthouse():
    M = new('Lighthouse'); [octo(M, r, y, y + 2.4, c) for r, y, c in ((13, 0, '8f94a0'), (10.5, 2.2, 'a5aab5'))]
    for i in range(6): octo(M, 7 - i * .5, 4.4 + i * 7, 11.44 + i * 7, 'e8343c' if i % 2 else WHITE)
    y = 46.4; octo(M, 6.4, y, y + 1, INK); octo(M, 3.4, y + 1, y + 7, 'fff2b0', mat='N'); four(M, 2.9, 3.5, y + 1, y + 7, 1.6, 2.2, INK); four(M, 1.6, 2.2, y + 1, y + 7, 2.9, 3.5, INK); [octo(M, 4.6 - i * 1.3, y + 7 + i * 1.5, y + 8.54 + i * 1.5, 'e8343c' if i % 2 == 0 else 'c22824') for i in range(4)]; M.b(-.3, .3, y + 13, y + 17, -.3, .3, GOLD)
    [M.m(5.9, 6.3, y + 1, y + 3, z - .2, z + .2, WHITE) for z in (-2.4, 0, 2.4)]; M.b(-2, 2, 4.4, 12, -7.6, -6.6, '2f7de0'); win(M, 0, 20, -5.8, 2, 4, WHITE, True); return M
COL6 = ('ff5d8f', 'ffd23c', '3fa0e8', '7ed348', 'ff8a1f', '9b6bff')
def ferris():
    M = new('FerrisWheel'); cy = 30
    for s in (1, -1):
        for t in (1, -1): M.joint('A%d%d' % (s, t), (0, cy, 5 * s), rz=20 * t); M.b(-1, 1, cy - 32, cy, 4.4 * s, 5.6 * s, WHITE, 'A%d%d' % (s, t))
    M.cyl('z', (0, cy, 0), 12, 2.4, GOLD); M.b(-16, 16, 0, 1, -9, 9, STONE); M.b(-4, 4, 1, 1.6, -7, 7, '2f7de0'); return M
def ferris_rotor():                                            # turns around (0, 30, 0), placed like the wheel
    M = new('FerrisRotor'); cy = 30; n = 12
    for s in (1, -1):
        for i in range(n): a = i * 360 / n; j = M.joint('w%d_%d' % (s, i), (0, cy, 0), rz=a); M.b(-6.3, 6.3, cy + 22.6, cy + 23.8, 2.6 * s, 3.4 * s, COL6[i % 6], j); M.b(-.35, .35, cy, cy + 23, 2.8 * s, 3.2 * s, WHITE, j)
    M.cyl('z', (0, cy, 0), 8, 4, 'ff5d8f', mat='P'); return M
def ferris_cabin():                                            # hangs 23 studs from the hub; its hook is 5 above its floor
    M = new('FerrisCabin'); C = '3fa0e8'; M.b(-2, 2, 0, 3, -2, 2, C); M.b(-2.05, 2.05, 1.2, 1.6, -2.05, 2.05, WHITE); M.b(-2.3, 2.3, 4.4, 5.1, -2.3, 2.3, WHITE); M.m(1.5, 1.9, 3, 4.5, -1.8, 1.8, INK); return M
def fish_market():
    M = new('FishMarket'); W, D = 14, 9; B = '3f9fb8'; M.b(-W, W, 0, 15, -D, D, B); shop(M, W, -D, 'FRESH FISH', B, '1f5f7a', '3fa0e8'); gable(M, W, D, 15, 'e8534a', B, 6, 1, 1.2); M.b(-5, 4, 22.4, 26, -1, 1, 'ff9a5a'); M.b(-7, -5, 21.6, 26.8, -.8, .8, 'ff9a5a'); M.b(4, 6, 23, 25.4, -.9, .9, 'ff9a5a'); M.b(3.4, 4.4, 24.4, 25.2, -1.2, -1, INK, mat='S'); M.b(-3, 1, 26, 27, -.4, .4, 'e87a34'); return M
def bridge_tower():
    M = new('BridgeTower'); R, RD = 'd8453a', 'a8322a'; M.m(16, 21, -12, 86, -4, 4, R); M.m(15, 22, -14, 4, -6, 6, '9a9fae'); [M.b(-16, 16, y, y + 5, -3, 3, RD) for y in (30, 54, 78)]; M.m(15.4, 21.6, 84, 88, -4.6, 4.6, RD); M.m(17.6, 19.4, 88, 91, -1, 1, 'ff3b30', mat='N'); M.m(21, 21.6, 10, 80, -1.6, 1.6, RD)
    for s in (1, -1):
        for y in (35, 59): M.joint('X%d%d' % (s, y), (0, y + 9.5, 0), rz=s * 31); M.b(-18, 18, y + 8.7, y + 10.3, -1, 1, RD, 'X%d%d' % (s, y))
    for s in (1, -1):                                             # main cable in three straight pieces, hangers down to the deck
        for t in (1, -1):
            for y0, z0, y1, z1 in ((86, 0, 44, 16), (44, 16, 18, 33), (18, 33, 7, 50)):
                L = math.hypot(y1 - y0, z1 - z0); j = M.joint('c%d%d%d' % (s, t, z0), (18.6 * s, y0, z0 * t), rx=-math.degrees(math.atan2((z1 - z0) * t, y0 - y1))); M.b(18.2 * s, 19 * s, y0 - L, y0, z0 * t - .4, z0 * t + .4, R, j)
            [M.b(18.4 * s, 18.8 * s, 2, y, (z - .15) * t, (z + .15) * t, RD) for y, z in ((56, 11), (38, 20), (26, 28), (15, 37))]
    return M
def bridge_span():                                             # 60 long, road on top at y = 0
    M = new('BridgeSpan'); R = 'a8322a'; M.b(-18, 18, -1.5, 0, -30, 30, '5a5e6b'); M.m(16, 18.4, -3.4, 1, -30, 30, '9a9fae'); M.b(-15, 15, -4, -1.4, -30, 30, R); M.m(17.8, 18.4, 1, 1.4, -30, 30, R); M.m(17.7, 18.3, 3.4, 3.9, -30, 30, R); [M.m(17.7, 18.3, 1, 3.9, z - .4, z + .4, R) for z in (-28, -14, 0, 14, 28)]; [M.b(-.4, .4, 0, .06, z - 4, z + 4, 'ffd23c', mat='S') for z in (-22, -7.4, 7.4, 22)]; return M


# ---- trade dock
def stall(name, a, words, goods):
    M = new(name); four(M, 5.2, 5.8, 0, 8.4, 2.6, 3.2, WOOD); M.b(-5.6, 5.6, 0, 3, -3, -1.4, HULL); M.b(-6, 6, 3, 3.4, -3.6, -.8, WOOD); M.b(-5.6, 5.6, .6, 1, -3.15, -3, a); M.b(-5.6, 5.6, 0, 8.4, 2.9, 3.2, shade(WOOD, .8)); M.joint('Aw', (0, 9, 0), rx=-14)
    for i in range(7): M.b(-6.6 + i * 1.886, -6.6 + (i + 1) * 1.886, 8.8, 9.2, -4.6, 3.8, a if i % 2 == 0 else WHITE, 'Aw'); M.b(-6.6 + i * 1.886, -6.6 + (i + 1) * 1.886, 8 + .15 * (i % 2), 8.9, -4.8, -4.6, a if i % 2 == 0 else WHITE, 'Aw')
    M.b(-4.4, 4.4, 10, 12.4, -3.4, -3, shade(a, .6)); M.text(-4.2, 4.2, 10.2, 12.2, -3.45, words, WHITE)
    for i, c in enumerate(goods): x = -4.4 + i * 2.2; M.b(x - .9, x + .9, 3.4, 3.8, -3.2, -1.2, HULL); M.b(x - .7, x + .7, 3.7, 4.7, -2.9, -1.5, c); M.b(x - .35, x + .35, 4.6, 5.3, -2.5, -1.9, shade(c, 1.2))
    return M
def stall_a(): return stall('StallLenses', '3f7fe8', 'LENSES', ('2b2f3a', '3fa0e8', '2b2f3a', '9b6bff', '2b2f3a'))
def stall_b(): return stall('StallSkins', 'ff5d8f', 'SKINS', ('ff5d8f', 'ffd23c', '7ed348', '3fa0e8', '9b6bff'))
def stall_c(): return stall('StallRare', 'ffb52e', 'RARE STUFF', ('ffc42e', 'c8f4ff', 'ffc42e', 'ff6fc0', 'ffc42e'))
def trade_hall():
    M = new('TradeHall'); octo(M, 22, 0, 1.2, STONE); octo(M, 21, 1.2, 1.5, WOOD)
    for a in range(8): x, z = 17 * math.cos(a * math.tau / 8 + .39), 17 * math.sin(a * math.tau / 8 + .39); M.b(x - 1.1, x + 1.1, 1.5, 17, z - 1.1, z + 1.1, WHITE); M.b(x - 1.5, x + 1.5, 1.5, 3.4, z - 1.5, z + 1.5, 'e8a23a'); M.b(x - 1.5, x + 1.5, 15.4, 17, z - 1.5, z + 1.5, 'e8a23a')
    for i, r in enumerate((22, 19.5, 16, 12, 8, 4)): octo(M, r, 17 + i * 2.2, 19.25 + i * 2.2, 'e8733a' if i % 2 == 0 else 'fff1d6')
    M.b(-.6, .6, 30, 44, -.6, .6, GOLD); M.b(-9, 9, 40, 41.2, -.6, .6, GOLD); [M.b(8 * s - .15, 8 * s + .15, 35, 40, -.15, .15, INK) or octo_at(M, 8 * s, 0, 3.4, 34, 35, GOLD) for s in (1, -1)]; M.b(-2, 2, 43.6, 46, -.8, .8, GOLD); M.b(-9, 9, 13, 16.6, -20.4, -19.6, '7a3d1c'); M.text(-8.6, 8.6, 13.3, 16.3, -20.5, 'TRADE DOCK', 'ffe27a'); return M
def crates():
    M = new('Crates')
    for x, y, z, s in ((0, 0, 0, 2.2), (4.6, 0, .4, 2), (1.6, 4.4, 0, 1.9), (-3.6, 0, 1, 1.4)): M.b(x - s, x + s, y, y + 2 * s, z - s, z + s, 'c98f4e'); ring_at(M, x, z, s, y, y + .5, HULL); ring_at(M, x, z, s, y + 2 * s - .5, y + 2 * s, HULL)
    return M
def ring_at(M, x, z, s, y0, y1, c): M.b(x - s - .12, x + s + .12, y0, y1, z - s - .12, z + s + .12, c)
def barrels():
    M = new('Barrels'); 
    for x, z in ((0, 0), (3.2, .6), (1.4, 2.8)): octo_at(M, x, z, 1.4, 0, 3.8, HULL); octo_at(M, x, z, 1.5, .7, 1.1, INK); octo_at(M, x, z, 1.5, 2.7, 3.1, INK)
    return M


# ---- homes
def cottage():
    M = new('Cottage'); W, D = 10, 8; B, T, R = 'ffe0b0', WHITE, 'd9574a'; M.b(-W, W, 0, 13, -D, D, B); ring(M, W, D, 0, 1.4, 'a59c8a', .4); gable(M, W, D, 13, R, B, 7, 1.4, 1.35); four(M, W - .8, W + .3, 0, 13, D - .8, D + .3, T); win(M, 5.6, 4.4, -D, 4, 5, T, True, -1); M.b(-6, -.6, 0, 9.2, -D - .3, -D, T); M.b(-5.4, -1.2, .3, 8.6, -D - .5, -D, '2f8f8a'); M.b(-4.4, -2.2, 5, 7.6, -D - .6, -D, GLS, mat='S'); M.b(-1.9, -1.5, 3.8, 4.6, -D - .8, -D, GOLD, mat='S'); M.b(-7, .4, 0, .6, -D - 3.4, -D, STONE); M.b(-7.4, .8, 9.6, 10.4, -D - 3.8, -D, R); M.b(-6.8, -6.2, .6, 9.6, -D - 3.4, -D - 2.8, T); M.b(-.4, .2, .6, 9.6, -D - 3.4, -D - 2.8, T); win(M, 0, 15.6, -D - 1.4, 2.8, 3.4, T, True); M.b(5, 7.4, 13, 24, 2, 4.4, 'b0482f'); M.b(4.7, 7.7, 23.4, 24.4, 1.7, 4.7, T); [M.m(W, W + .2, 5, 9.4, z - 2, z + 2, GLS, mat='S') for z in (-3, 3.4)]; return M
def apartment_home():
    M = new('ApartmentHome'); W, D, H = 15, 10, 38; B, T = '6fb8a8', 'fffaf0'; M.b(-W, W, 0, H, -D, D, B); ring(M, W, D, 0, 1.6, '4a7a70', .5); floors(M, W, D, 13, H - 2, 4, T, nx=5, nz=3, lit=((0, 1), (1, 4), (2, 0), (3, 3))); roof(M, W, D, H, T); M.b(-4, 4, 0, 11, -D - .6, -D, T); M.b(-3, 3, .4, 10, -D - .8, -D, GLS, mat='S'); M.b(-.2, .2, .4, 10, -D - 1, -D, T); M.b(-5.4, 5.4, 11, 12, -D - 5, -D, 'ff8a4a'); M.m(4.6, 5.2, 0, 11, -D - 4.8, -D - 4.2, T); M.text(-4.6, 4.6, 12.1, 14, -D - .7, 'APARTMENTS', 'ff8a4a')
    for x in (-10, 10): win(M, x, 3.6, -D, 4.6, 6, T, x > 0)
    for f in range(4): [M.b(x - 2.6, x + 2.6, 14.6 + f * 5.75, 16.6 + f * 5.75, -D - 3, -D - 2.7, 'ff8a4a') or M.b(x - 2.6, x + 2.6, 14.2 + f * 5.75, 14.6 + f * 5.75, -D - 3, -D, T) for x in ((-12, 0, 12) if f % 2 else (-6, 6))]
    return M
def loft_home():
    M = new('LoftHome'); W, D = 16, 11; B, T = 'a8523c', '2b2f3a'; M.b(-W, W, 0, 22, -D, D, B); ring(M, W, D, 0, 1.6, '5a5e6b', .5); ring(M, W, D, 21, 23, T, .7)
    for x in (-10.4, 0, 10.4): M.b(x - 4.2, x + 4.2, (3 if x else 12), 19, -D - .3, -D, T); M.b(x - 3.8, x + 3.8, (3.4 if x else 12.4), 18.6, -D - .5, -D, GLS if x < 5 else LIT, mat='S' if x < 5 else 'N'); [M.b(x + d - .15, x + d + .15, (3.4 if x else 12.4), 18.6, -D - .7, -D, T) for d in (-1.3, 1.3)]; M.b(x - 3.8, x + 3.8, 13.4, 13.8, -D - .7, -D, T)
    M.b(-3, 3, 0, 10, -D - .5, -D, T); M.b(-2.4, 2.4, .3, 9.4, -D - .8, -D, 'e8a23a'); M.b(-12, 12, 23, 33, -7, 9, '3a4668'); M.b(-11, 11, 24.4, 31.6, -7.3, -7, GLS, mat='S'); [M.b(x - .2, x + .2, 24.4, 31.6, -7.5, -7, T) for x in (-7, -2.4, 2.4, 7)]; M.b(-13, 13, 33, 34.2, -8.4, 10, T); M.b(-4, 4, 34.2, 38.4, -1, 1, 'e8343c'); M.b(-3.4, 3.4, 33.9, 38.8, -.9, .9, 'e8343c'); [M.b(-x - .4, -x + .4, 36.3 - h, 36.3 + h, -1.2, -.9, WHITE, mat='S') for x, h in ((-1, 1.5), (-.2, 1), (.6, .5))]; return M
def mansion_home():
    M = new('MansionHome'); W, D = 27, 13; B, T, R = 'fff4e0', 'ffffff', '3f7fa8'; M.b(-W, W, 0, 24, -D, D, B); ring(M, W, D, 0, 2, STONE, .6); ring(M, W, D, 12.4, 13.2, GOLD, .4); ring(M, W, D, 23, 24.6, T, 1)
    for x in (-22, -15, 15, 22): win(M, x, 4, -D, 3.8, 6, GOLD, x in (-15, 22)); win(M, x, 15, -D, 3.8, 5.4, GOLD, x in (-22, 15))
    for i in range(5): M.b(-W - 1 + i * 2.4, W + 1 - i * 2.4, 24.6 + i * 1.6, 26.24 + i * 1.6, -D - 1 + i * 2.2, D + 1 - i * 2.2, R if i % 2 else shade(R, .86))
    M.b(-10, 10, 0, 1.6, -D - 9, -D, STONE); [M.cyl('y', (x, 11.6, -D - 6.4), 20, 2, T, mat='P') for x in (-8, -3.4, 3.4, 8)]; M.b(-10.6, 10.6, 21.4, 24, -D - 8.6, -D, T); [M.b(-10.6 + i * 2.4, 10.6 - i * 2.4, 24 + i * 1.3, 25.34 + i * 1.3, -D - 8.8, -D + 2, R if i % 2 == 0 else shade(R, .86)) for i in range(4)]
    M.b(-3.4, 3.4, 1.6, 12, -D - .5, -D, GOLD); M.b(-2.8, 2.8, 1.6, 11.4, -D - .7, -D, '6b3a2a'); M.b(-.14, .14, 1.6, 11.4, -D - .9, -D, GOLD); M.b(-3, 3, 15, 20.4, -D - .5, -D, LIT, mat='N'); M.b(-17, 17, 0, .3, -D - 24, -D - 9, 'e9dcc0'); octo_y(M, 0, -D - 17, 4.4, .3, 1.3, STONE); octo_y(M, 0, -D - 17, 3.8, 1.2, 1.4, '45b8f0', mat='S'); octo_y(M, 0, -D - 17, 1, 1.3, 4.4, T); octo_y(M, 0, -D - 17, 1.8, 4.2, 4.7, GOLD); return M
def octo_y(M, x, z, r, y0, y1, c, **k): octo_at(M, x, z, r, y0, y1, c, **k); M.b(x - r * .8, x + r * .8, y0, y1, z - r * .8, z + r * .8, c, **k)
def sky_mansion():
    M = new('SkyMansion'); Y = 90; octo(M, 40, Y, Y + 4, '6fce58'); octo(M, 38, Y - 6, Y, 'c98a5a'); octo(M, 30, Y - 13, Y - 6, 'a8703f'); octo(M, 20, Y - 21, Y - 13, '8a5a34'); octo(M, 10, Y - 28, Y - 21, '6f4628'); octo(M, 4, Y - 33, Y - 28, '5a3820')
    y = Y + 4; W, D = 18, 11; M.b(-W, W, y, y + 22, -D, D, 'f4f8ff'); ring(M, W, D, y, y + 1.6, GOLD, .6); floors(M, W, D, y + 2, y + 21, 2, 'c8d4f0', '9fe4ff', nx=6, nz=3, lit=((0, 1), (1, 4))); ring(M, W, D, y + 21, y + 23, GOLD, 1)
    for i, r in enumerate((11, 9.6, 7.4, 4.4)): octo(M, r, y + 23 + i * 2.6, y + 25.65 + i * 2.6, 'ffd76a' if i % 2 else GOLD)
    M.b(-.5, .5, y + 33, y + 42, -.5, .5, GOLD); M.b(-3.4, 3.4, y, y + 11, -D - .8, -D, GOLD); M.b(-2.6, 2.6, y, y + 10.2, -D - 1, -D, '5b4fd0'); M.b(-5, 5, y, y + .3, -34, -D, 'f4e6cc')
    for x, z in ((26, -10), (-27, 8), (22, 18), (-24, -16)): octo_y(M, x, z, 3.6, y + 5, y + 8, '4fcf6a'); octo_y(M, x, z, 2.4, y + 8, y + 10.4, '7ee05a'); M.b(x - .7, x + .7, y, y + 5, z - .7, z + .7, WOOD)
    M.b(8, 20, y - .01, y + .3, -30, -17, WHITE); M.b(9, 19, y + .2, y + .4, -29, -18, '45b8f0', mat='S'); [M.b(-3 + dx, 3 + dx, Y - 40 - k * 9, Y - 38 - k * 9, -30 + dz, -24 + dz, 'fffaf0') for k, (dx, dz) in enumerate(((0, 0), (5, 5), (-4, 8), (2, 1), (6, -4), (0, 2)))]; return M
def garden_shed():
    M = new('Garage'); W, D = 8, 9; M.b(-W, W, 0, 10, -D, D, 'e8eef7'); ring(M, W, D, 9.6, 11, '3a4668', .8); M.b(-6, 6, 0, 8.6, -D - .3, -D, '3a4668'); [M.b(-5.6, 5.6, .3 + i * 2, 2 + i * 2, -D - .5, -D, 'c9d4e6') for i in range(4)]; M.b(-7.4, 7.4, 0, .12, -D - 10, -D, 'b9bfc9', mat='S'); return M
def pool():
    M = new('Pool'); M.b(-10, 10, 0, .5, -7, 7, WHITE); M.b(-8.6, 8.6, .3, .6, -5.6, 5.6, '45b8f0', mat='S'); M.b(-6, 6, .5, .64, -1, 1, '8fdcff', mat='S'); M.b(8.4, 10, .5, 3, -1.2, 1.2, STONE); M.b(5, 9.4, 3, 3.3, -1, 1, '3fa0e8'); octo_at(M, -4, -2.4, 1.5, .6, 1.2, 'ff6f9f'); M.b(-13.6, -11, .4, 1.4, -5, 0, 'ffd23c'); M.joint('B', (-12.3, 1.2, 0), rx=34); M.b(-13.6, -11, 1.1, 1.6, 0, 3.4, 'ffd23c', 'B'); return M
def gate_harbor():
    from universe import gate
    def top(M): M.b(-3, 3, 35, 36, -1, 1, INK); M.b(-.6, .6, 35, 43, -.6, .6, WHITE); M.b(-3, 3, 40.4, 41.4, -.6, .6, WHITE); M.m(3, 4.4, 36, 39, -.6, .6, WHITE); M.b(-4, 4, 35.4, 36.6, -.7, .7, WHITE)
    return gate('GateHarbor', 'HARBOR', '3f9fb8', 'fff4e0', '8fdcff', top)
def gate_homes():
    from universe import gate
    def top(M): [M.b(-6 + i, 6 - i, 38 + i * 1.2, 39.25 + i * 1.2, -2, 2, 'd9574a') for i in range(6)]; M.b(-4, 4, 35, 38, -1.6, 1.6, 'fff4e0'); M.b(-1, 1, 35, 37.4, -1.8, -1.6, '6b4226')
    return gate('GateHomes', 'HOMES', '4faf6a', 'fff4e0', 'ffe27a', top)
def gate_dock():
    from universe import gate
    def top(M): M.b(-3, 3, 35, 40, -3, 3, 'c98f4e'); M.b(-3.2, 3.2, 35, 36, -3.2, 3.2, HULL); M.b(-3.2, 3.2, 39, 40, -3.2, 3.2, HULL); star(M, 0, 37.6, -3.2, 1.6, GOLD); star(M, 0, 37.6, 3.2, 1.6, GOLD, 1)
    return gate('GateDock', 'TRADE DOCK', 'e8733a', 'fff1d6', 'ffe27a', top)


def carousel():
    M = new('Carousel'); C = ('ff5d8f', 'ffd23c', '3fa0e8', '7ed348'); octo(M, 14, 0, 1.4, 'fff4e0'); octo(M, 13, 1.4, 1.7, 'e8a23a'); octo(M, 3, 1.6, 15, 'ff5d8f'); M.b(-3.2, 3.2, 5, 10, -3.2, 3.2, LIT, mat='N')
    for i in range(8):
        a = i * math.tau / 8; x, z = 9.6 * math.cos(a), 9.6 * math.sin(a); y = 3.4 + (i % 2) * 1.2; M.b(x - .2, x + .2, 1.6, 15, z - .2, z + .2, GOLD); j = M.joint('h%d' % i, (x, 0, z), ry=-math.degrees(a)); c = C[i % 4]
        M.b(x - .8, x + .8, y, y + 1.6, z - 1.7, z + 1.7, WHITE, j); M.b(x - .6, x + .6, y + 1.2, y + 3.2, z - 2.5, z - 1.4, WHITE, j); M.b(x - .55, x + .55, y + 2.2, y + 3.1, z - 3.3, z - 2.4, WHITE, j); M.b(x - .9, x + .9, y + 1.5, y + 1.9, z - .8, z + .8, c, j); M.b(x - .2, x + .2, y + 1.6, y + 3.6, z - 1.5, z - 1.2, c, j); [M.b(x + d - .25, x + d + .25, y - 1.3, y, z + e - .25, z + e + .25, WHITE, j) for d in (-.5, .5) for e in (-1.3, 1.3)]
    for i, r in enumerate((15, 12, 8.6, 5, 2)): octo(M, r, 15 + i * 2, 17.05 + i * 2, C[0] if i % 2 == 0 else WHITE)
    M.b(-.3, .3, 25, 29, -.3, .3, GOLD); M.b(.3, 3.4, 27, 29, -.1, .1, C[2]); return M
def balloon():                                                 # hangs in the sky, basket at y = 0
    M = new('HotAirBalloon'); M.b(-3, 3, 0, 4, -3, 3, 'a8703f'); M.b(-3.3, 3.3, 3.6, 4.3, -3.3, 3.3, HULL); four(M, 2.6, 3, 4, 13, 2.6, 3, INK); M.b(-.8, .8, 5, 7, -.8, .8, 'c9d0da', mat='S')
    for i, (r, h) in enumerate(((5, 3), (9, 4), (12.4, 5), (13.6, 6), (12, 4), (8.6, 3), (4.4, 1.6))): y = 13 + sum((3, 4, 5, 6, 4, 3, 1.6)[:i]); octo(M, r, y, y + h + .05, ('e8343c', 'ff8a1f', 'ffd23c', '7ed348', '3fa0e8', '7a5cd8', 'e8343c')[i])
    return M
def windmill():
    M = new('Windmill'); [octo(M, 8 - i * .9, i * 6, i * 6 + 6.05, 'fff4e0' if i % 2 else 'f0dfc0') for i in range(5)]; octo(M, 8.6, 0, 1.4, '8f94a0'); [octo(M, 5.4 - i * 1.5, 30 + i * 1.8, 31.85 + i * 1.8, 'c2453c') for i in range(3)]; M.b(-2.2, 2.2, 0, 9, -9, -7.4, WOOD); M.b(-1.7, 1.7, 0, 8.5, -9.3, -8, HULL); win(M, 0, 16, -6.6, 2.4, 3.4, WOOD, True); M.b(-1, 1, 27, 29, -8.6, -4, WOOD)
    return M
def windmill_sails():                                          # turns around its hub (0, 28, -8), placed like the windmill
    M = new('WindmillSails'); M.b(-1.2, 1.2, 26.8, 29.2, -9, -7.8, WOOD)
    for i in range(4): j = M.joint('s%d' % i, (0, 28, -8), rz=20 + i * 90); M.b(-.35, .35, 28, 47, -8.6, -8, WOOD, j); M.b(.3, 3.8, 32, 46.6, -8.4, -8.2, 'fffaf0', j); [M.b(.2, 4, y, y + .4, -8.6, -8.1, WOOD, j) for y in (32, 39, 46.4)]
    return M


ALL = [carousel, balloon, windmill, windmill_sails, ferris_rotor, ferris_cabin, warehouse, crane, container, pier, fish_boat, sail_boat, lighthouse, ferris, fish_market, bridge_tower, bridge_span, stall_a, stall_b, stall_c, trade_hall, crates, barrels, cottage, apartment_home, loft_home, mansion_home, sky_mansion, garden_shed, pool, gate_harbor, gate_homes, gate_dock]
