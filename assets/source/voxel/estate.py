"""The five homes to buy, inside and outside, the Newsroom and the mechanic.
Outside = Property_<Id>, front -Z, part HomeDoor at the way in. Inside = Interior_<Id>, a closed set the game puts anywhere:
Floor, HomeDoor (way out), HomeSpawn, HomeScreen_n, HomeShelf_n, Garage_n, and sockets for what players buy: Desk_1, Frame_n (size = picture), Trophy_1, Lift_1, DronePad_1, Dish_1 (contract in docs/ASSETS.md)."""
import random
from kit import Model, shade
from bld import new, floors, roof, four, ring, octo, star, WHITE, INK, IRON, GLS, LIT, GOLD, STONE, WOOD
BLACK, RED, SKY = '1b1e27', 'e8343c', '8fd6f5'
def whole(name): M = Model(name, 'big', solid=True); M.whole = .0003; M.R = random.Random(name); return M
def door(M, x, z, w, h, frame, leaf, glass=False, s=-1, y=0):
    M.b(x - w / 2 - .7, x + w / 2 + .7, y, y + h + .8, z, z + .5 * s, frame); M.b(x - w / 2, x + w / 2, y, y + h, z, z + .7 * s, leaf, mat='S'); M.b(x - .1, x + .1, y, y + h, z, z + .8 * s, frame); [M.b(x + a, x + b, y + h * .45, y + h * .85, z, z + .8 * s, GLS if glass else shade(leaf, 1.25), mat='S') for a, b in ((-w / 2 + .5, -.5), (.5, w / 2 - .5))]; [M.b(x + a - .12, x + a + .12, y + h * .38, y + h * .52, z, z + 1.1 * s, GOLD, mat='S') for a in (-.45, .45)]
    M.spot('HomeDoor', x, y + 5, z + 2.4 * s, 0, (w, 10, 1))
def shutter(M, x, z, w, h, col, frame, s=-1, glow=None):
    M.b(x - w / 2 - .8, x + w / 2 + .8, 0, h + .9, z, z + .45 * s, frame); n = int(h / 1.25); [M.b(x - w / 2, x + w / 2, i * h / n + .06, (i + 1) * h / n - .06, z, z + (.7 if i % 2 else .8) * s, col, mat='Metal') for i in range(n)]
    if glow: M.b(x - w / 2, x + w / 2, h + 1, h + 1.35, z, z + 1 * s, glow, mat='N')
def panes(M, x0, x1, y0, y1, z, n, frame, s=-1, lit=(), glass=GLS, rows=1):
    M.b(x0 - .4, x1 + .4, y0 - .4, y1 + .4, z, z + .3 * s, frame); w = (x1 - x0) / n
    for i in range(n): M.b(x0 + i * w + .15, x0 + (i + 1) * w - .15, y0, y1, z, z + .45 * s, LIT if i in lit else glass, mat='N' if i in lit else 'S')
    for k in range(1, rows): y = y0 + (y1 - y0) * k / rows; M.b(x0, x1, y - .12, y + .12, z, z + .6 * s, frame)


# ------------------------------------------------------------------ outside
def ext_studio():
    M = new('Property_Studio'); W, D = 17, 13; C, T = 'a8513c', 'f0e2c8'; M.b(-W, W, 0, 14, -D, D, shade(C, .8), mat='Brick'); M.b(-W, W, 14, 66, -D, D, C, mat='Brick'); floors(M, W, D, 15, 65, 5, T, nx=4, nz=3, lit=((0, 1), (1, 3), (3, 0), (4, 2)))
    ring(M, W, D, 13.4, 14.8, T, .8, mat='Limestone'); door(M, 9, -D, 6, 9, BLACK, '2f7de0', True); shutter(M, -5, -D, 14, 10.5, 'c9d0da', BLACK, glow='3fe8ff'); M.b(4.4, 13.6, 10.6, 11.2, -D - 3.4, -D, BLACK); M.b(4.6, 13.4, 11.2, 13.2, -D - 3.5, -D - 3, '2f7de0'); M.text(4.8, 13.2, 11.3, 13.1, -D - 3.6, 'STUDIO LOFTS', WHITE)
    M.b(-W - .8, W + .8, 65.5, 67.4, -D - .8, D + .8, T, mat='Limestone'); M.b(-9, 9, 67, 77, -7, 9, '3a4460', mat='Metal'); panes(M, -8, 8, 69, 75.6, -7, 6, BLACK, lit=(1, 2, 4)); M.b(-10, 10, 77, 78, -8, 10, BLACK); M.b(11, 15, 67, 70, 2, 8, 'b9bfc9', mat='Metal')          # penthouse studio under glass
    M.b(-W + 1, -W + 1.6, 67, 80, -D + 1, -D + 1.6, IRON); [M.b(-W - 1.4 + i * 0, -W + 4, 70 + i * 3.2, 72.6 + i * 3.2, -D + .8, -D + 1, c, mat='N') for i, c in enumerate(('ff4fd0', '3fe8ff', 'ffc42e'))]
    for y in (24, 34, 44, 54): M.b(W, W + 3.4, y, y + .4, -8, 8, IRON, mat='DiamondPlate'); M.b(W + 3.2, W + 3.4, y + 2.6, y + 2.9, -8, 8, IRON); [M.b(W + 3.2, W + 3.4, y, y + 2.8, z - .1, z + .1, IRON) for z in range(-8, 9, 4)]                               # fire escape
    M.b(-W - 2, W + 2, 0, .4, -D - 7, D + 2, 'b9b4aa', mat='Pavement'); [M.b(x - 1.6, x + 1.6, 0, 1.8, -D - 5, -D - 2, BLACK) or M.b(x - 1.3, x + 1.3, 1.6, 4, -D - 4.7, -D - 2.3, '4fae5a', mat='LeafyGrass') for x in (4, 15)]; return M


def ext_beach():
    M = new('Property_Beach'); W, D = 19, 12; C, T = 'f8fbfd', '2fb3b0'; [M.b(x - .8, x + .8, 0, 7, z - .8, z + .8, WOOD, mat='Wood') for x in (-20, -7, 7, 20) for z in (-16, 0, 12)]; M.b(-23, 23, 6.4, 7.6, -21, 14, 'd8b98a', mat='WoodPlanks')
    M.b(-W, W, 7.6, 20, -D, D, C, mat='WoodPlanks'); four(M, W - .7, W + .4, 7.6, 20, D - .7, D + .4, T); panes(M, -17, -4, 9, 18, -D, 4, T, lit=(1,)); panes(M, 9, 17, 9, 18, -D, 2, T); door(M, 2.4, -D, 6, 9, T, 'ff8a5a', True, y=7.6)
    M.b(-12, 14, 20, 31, -8, 9, 'dff3f2', mat='WoodPlanks'); panes(M, -9, 11, 22, 29.6, -8, 5, T, lit=(0, 3))
    for i in range(5): M.b(-W - 1.6 + i * 1.7, W + 1.6 - i * 1.7, 20 + i * .8, 20.9 + i * .8, -D - 2 + i * 1, D + 1.6 - i * .5, shade('3f8fa8', 1 - i * .03), mat='RoofShingles') if i < 2 else None
    for i in range(7): w = 15 - i * 2.1; M.b(1 - w, 1 + w, 31 + i * 1.3, 32.4 + i * 1.3, -10, 11, shade('3f8fa8', 1 if i % 2 else .9), mat='RoofShingles')
    for x in range(-22, 23, 4): M.b(x - .2, x + .2, 7.6, 11, -20.9, -20.5, WHITE) if not -1 < x < 6 else None
    M.b(-23, -1.4, 10.7, 11.1, -21, -20.4, WHITE); M.b(6.4, 23, 10.7, 11.1, -21, -20.4, WHITE); [M.b(s * 22.6, s * 23, 10.7, 11.1, -21, 13, WHITE) for s in (1, -1)]
    for i in range(8): M.b(-1.2, 6.2, 6.6 - i * .92, 7.5 - i * .92, -22 - i * 1.3, -20.8 - i * 1.3, 'c9a26a', mat='WoodPlanks')
    shutter(M, -24 - 8 + 0, -8, 12, 9, 'ff8a5a', WHITE); M.b(-39, -25, 0, 11, -8, 10, C, mat='WoodPlanks'); M.b(-40, -24, 11, 12.6, -9.4, 11, '3f8fa8', mat='RoofShingles'); M.b(-38, -26, 0, .3, -22, -8, 'e6ddc4', mat='Pavement')
    for x, c in ((14, 'ff5d5d'), (16.4, 'ffd23c'), (18.8, '3fb8d8')): M.b(x - .9, x + .9, 7.6, 16, -13.4, -12.9, c, mat='S'); M.b(x - .6, x + .6, 16, 17, -13.4, -12.9, c, mat='S'); M.b(x - .12, x + .12, 7.8, 16.8, -13.5, -13.3, WHITE)                # surfboards
    M.b(-15, -9, 7.6, 8.4, -19, -16, WHITE); M.b(-15, -9, 8.4, 9, -19, -16, 'ffd23c', mat='Fabric'); M.light(2.4, 17.5, -15, 30); return M


def ext_chalet():
    M = new('Property_Chalet'); W, D = 19, 14; L_, S = '8a5a38', 'f4f8fd'; M.b(-W - 2, W + 2, 0, 11, -D, D, '7d8898', mat='Cobblestone'); ring(M, W + 2, D, 10.6, 11.6, '5c3a26', .8, mat='Wood')
    for i in range(7): M.b(-W, W, 11.6 + i * 1.75, 13.25 + i * 1.75, -D + 1, D, shade(L_, 1 if i % 2 else .88), mat='Wood')
    four(M, W - .8, W + .7, 11.6, 24, D - 1.8, D - .3, shade(L_, .7), mat='Wood')
    n = 10
    for i in range(n): w = (W + 5) * (1 - i / n) + .6; y = 23.4 + i * 2; M.b(-w, w, y, y + 2.1, -D - 5, D + 3, '6b4028', mat='WoodPlanks'); M.b(-w - .5, w + .5, y + 1.5, y + 2.5, -D - 5.4, D + 3.4, S, mat='Snow'); (i < 8) and M.b(-w + 2.6, w - 2.6, y - .1, y + 2.2, -D - 5.6, -D - 5.3, shade(L_, 1.15), mat='WoodPlanks')
    M.b(-6, 6, 24, 36, -D - 5.9, -D - 5.4, '5c3a26', mat='Wood'); panes(M, -5.4, 5.4, 24.6, 35, -D - 5.9, 3, '5c3a26', lit=(0, 1, 2), rows=2); panes(M, -16, -6, 13.4, 22, -D + 1, 3, '5c3a26', lit=(0, 2)); panes(M, 6, 16, 13.4, 22, -D + 1, 3, '5c3a26', lit=(1,))
    M.b(-W, W, 11.2, 12, -D - 5, -D + 1, 'c9945e', mat='WoodPlanks'); M.b(-W, W, 14.8, 15.3, -D - 5, -D - 4.6, '5c3a26', mat='Wood'); [M.b(x - .25, x + .25, 12, 15, -D - 5, -D - 4.6, '5c3a26', mat='Wood') for x in range(-18, 19, 3)]; [M.b(x - .7, x + .7, 0, 24, -D - 5, -D - 3.6, '5c3a26', mat='Wood') for x in (-W, W)]
    shutter(M, -10, -D, 15, 9.4, 'b5452f', '5c3a26', glow='ff8a3c'); door(M, 9, -D, 6, 8.8, '5c3a26', 'b5452f'); M.light(9, 10.4, -D - 3, 26); M.light(-10, 10, -D - 3, 24, 'ffa060')
    M.b(11, 16, 26, 50, 3, 8, '7d8898', mat='Cobblestone'); M.b(10.4, 16.6, 49.6, 51, 2.4, 8.6, S, mat='Snow'); [M.b(13.5 - r + i * .8, 13.5 + r + i * .8, 52 + i * 3.4, 54.4 + i * 3.4, 5.5 - r, 5.5 + r, 'dfe6ee', mat='S', tr=.35 + i * .15) for i, r in enumerate((1.2, 1.8, 2.4))]
    M.b(-18, -2, 0, .35, -D - 16, -D, '6f757f', mat='Concrete'); [M.b(x - .3, x + .3, .3, .42, -D - 15, -D - 1, 'ff8a3c', mat='N') for x in (-15.6, -4.4)]; M.joint('ski', (17.4, 0, -D - 1), rz=8); [M.b(x - .3, x + .3, 0, 8.4, -D - 1.2, -D - .9, 'e8343c', 'ski', 'S') for x in (16.8, 18)]; return M


def ext_bunker():
    M = new('Property_Bunker'); C, SD = '8b8f8a', 'd8a466'
    for i, (w, d, y) in enumerate(((44, 34, 5), (38, 29, 10), (30, 23, 14.5), (20, 15, 18))): M.b(-w, w, y - 5.2, y, -min(d, 24) + 8, d + 6, shade(SD, 1 - i * .03), mat='Sand'); M.b(-w + 7, w - 7, y - 5.2, y - .3, -min(d, 24) + 3, d + 10, shade(SD, .95 - i * .03), mat='Sand')
    M.b(-17, 17, 0, 16, -30, -10, C, mat='Concrete'); M.b(-18.4, 18.4, 14.6, 17.4, -31.4, -10, shade(C, .85), mat='Concrete'); [M.b(x - 1.6, x + 1.6, 0, 15, -32, -29, shade(C, .92), mat='Concrete') for x in (-16, 16)]
    [M.b(-17 + i * 3.4, -15.3 + i * 3.4, 12.8, 14.6, -30.5, -30, ('ffc42e', BLACK)[k], mat='S') if k == 0 else M.b(-15.3 + i * 3.4, -13.6 + i * 3.4, 12.8, 14.6, -30.5, -30, BLACK, mat='S') for i in range(10) for k in (0, 1)]
    M.b(-12, 4, 0, 12.4, -30.7, -30, '3a3f4d', mat='Metal'); M.m(0, 0, 0, 0, 0, 0, C) if 0 else None; [M.b(a, b, .2, 12, -31.2, -30, '5d6673', mat='DiamondPlate') for a, b in ((-11.6, -4.2), (-3.8, 3.6))]; [M.b(-11.6, 3.6, y, y + .9, -31.5, -31, '7c8694', mat='Metal') for y in (2.4, 6, 9.6)]; M.cyl('z', (-4, 6.4, -31.6), .8, 4, RED, mat='S'); M.cyl('z', (-4, 6.4, -31.8), .8, 2, '3a3f4d', mat='S')
    door(M, 10, -30, 5.4, 8.6, '3a3f4d', '5d6673'); M.b(8.4, 11.6, 10, 11.2, -31, -30, RED, mat='N'); M.b(-20, 20, 0, .4, -46, -30, '9d9a94', mat='Concrete'); M.light(-4, 11, -34, 30, 'ffd0a0')
    M.cyl('y', (8, 21, 6), 8, 4.4, '7c8694', mat='Metal'); M.joint('dish', (8, 26, 6), rx=-38)                         # satellite dish on top
    for r, z in ((11, 0), (9.6, -1.2), (7, -2.1)): octo_flat(M, 8, 26, 6 - z * -1, r, 'eef1f5', 'dish')
    M.b(7.7, 8.3, 25.7, 26.3, -4, 6, IRON, 'dish'); M.b(7, 9, 25, 27, -5, -3.6, RED, 'dish', 'N'); M.b(-15.4, -14.8, 15, 34, 2, 2.6, IRON); [M.b(-17 + i * .4, -13.2 - i * .4, 24 + i * 3, 24.4 + i * 3, 2.1, 2.5, IRON) for i in range(4)]; M.b(-15.6, -14.6, 34, 35, 1.8, 2.8, RED, mat='N')
    for x, z in ((-24, -34), (24, -34)): [M.b(x - 3 + i * .5, x + 3 - i * .5, i * 1, 1 + i * 1, z - 1.2, z + 1.2, 'b9a27a', mat='Fabric') for i in range(3)]
    return M
def octo_flat(M, x, y, z, r, col, on):                           # round slab standing up, facing -Z
    for a, b in ((1, .55), (.55, 1), (.8, .8)): M.b(x - r * a, x + r * a, y - r * b, y + r * b, z - .6, z + .6, col, on, 'S')


def ext_sky():                                                   # floats on its own: pivot = bottom of the rock, lawn at y 46
    M = new('Property_SkyVilla'); G = 46
    for i, (r, y0, y1, c) in enumerate(((6, 0, 9, '7d6a5a'), (15, 8, 18, '8a7462'), (27, 17, 28, '967e68'), (41, 27, 38, 'a08870'), (54, 37, 44, 'ab9278'))): octo(M, r, y0, y1, c, mat='Rock'); octo(M, r * .8, y0 - 3, y0 + 1, shade(c, .85), mat='Rock')
    octo(M, 57, 43, G, '6fce58', mat='Grass'); octo(M, 59, 41.6, 44, 'c9a06a', mat='Ground'); octo(M, 30, G - .1, G + .4, 'efe9dc', mat='Marble')
    M.b(-24, 24, G, G + 15, -6, 22, 'f6f8fc', mat='Plaster'); panes(M, -22, -5, G + 1.4, G + 13, -6, 5, GOLD, lit=(1, 3), glass='9fe4ff', rows=2); panes(M, 5, 22, G + 1.4, G + 13, -6, 5, GOLD, lit=(0, 2), glass='9fe4ff', rows=2); door(M, 0, -6, 7, 10, GOLD, '6a5cff', True, y=G)
    M.b(-27, 27, G + 15, G + 16.6, -10, 25, WHITE, mat='Marble'); M.b(-27.2, 27.2, G + 15.5, G + 16, -10.2, 25.2, GOLD); M.b(-16, 16, G + 16.6, G + 29, 0, 20, 'eef3fb', mat='Plaster'); panes(M, -14, 14, G + 18, G + 27.6, 0, 7, GOLD, lit=(2, 4), glass='9fe4ff', rows=2); M.b(-19, 19, G + 29, G + 30.6, -3, 23, WHITE, mat='Marble'); M.b(-19.2, 19.2, G + 29.5, G + 30, -3.2, 23.2, GOLD)
    for i, r in enumerate((10, 9, 7.2, 4.6)): M.b(-r, r, G + 30.4 + i * 2.2, G + 32.8 + i * 2.2, 10 - r, 10 + r, '9fe4ff' if i % 2 else 'c8f0ff', mat='S')
    M.b(-.4, .4, G + 39, G + 50, 9.6, 10.4, GOLD, mat='S'); M.b(-1.2, 1.2, G + 49, G + 51.4, 8.8, 11.2, '6a5cff', mat='N')
    panes(M, -20, 20, G + 2, G + 13, 22, 9, GOLD, s=1, lit=(1, 4, 6), glass='9fe4ff', rows=2); panes(M, -14, 14, G + 18, G + 27.6, 20, 7, GOLD, s=1, lit=(1, 5), glass='9fe4ff', rows=2)
    for s in (1, -1): [M.cyl('y', (s * x, G + 7.6, -9), 15.2, 1.7, WHITE, mat='Marble') for x in (6, 15, 25)]
    M.b(-44, -27, G, G + .8, -22, -2, WHITE, mat='Marble'); M.b(-42.6, -28.4, G + .4, G + .95, -20.6, -3.4, '3fb8e8', mat='S'); M.b(-33, -31, G - 44, G + .6, -46 + 0, -44, 'bfeaff', mat='G', tr=.45); M.b(-34, -30, G + .1, G + .5, -46, -22, '7fd4f5', mat='S')
    M.cyl('y', (38, G + .5, -14), .8, 20, '3a4460', mat='S'); M.cyl('y', (38, G + .6, -14), .8, 17, 'e6ecf5', mat='S'); [M.b(36 + q - .6, 36 + q + .6, G + .9, G + 1.1, -18, -10, '6a5cff', mat='N') for q in (0, 4)]; M.b(36, 40, G + .9, G + 1.1, -14.6, -13.4, '6a5cff', mat='N')      # landing pad = where the lift arrives
    M.spot('Arrive', 30, G + 4, -20, 0)
    for x, z in ((-48, 6), (-40, 26), (44, 10), (34, 30), (-14, -40), (18, -42), (4, 44)): M.b(x - .8, x + .8, G, G + 7, z - .8, z + .8, '9a6b42', mat='Wood'); M.b(x - 4, x + 4, G + 6, G + 9, z - 4, z + 4, '4fb055', mat='LeafyGrass'); M.b(x - 3, x + 3, G + 8.8, G + 12, z - 3, z + 3, '6ccc62', mat='LeafyGrass'); M.b(x - 1.6, x + 1.6, G + 11.8, G + 13.6, z - 1.6, z + 1.6, '86de72', mat='LeafyGrass')
    M.light(0, G + 12, -12, 40); return M
def sky_lift():                                                  # on the ground: the lift up to the villa
    M = new('SkyLift'); M.cyl('y', (0, .5, 0), 1, 22, 'e6ecf5', mat='Marble'); M.cyl('y', (0, .9, 0), .8, 17, '6a5cff', mat='N'); M.cyl('y', (0, 1.1, 0), .8, 14, 'f6f8fc', mat='Marble'); M.cyl('y', (0, 151, 0), 300, 7, 'c8d4ff', mat='S', tr=.8)
    for x, z in ((8, 8), (-8, 8), (8, -8), (-8, -8)): M.b(x - 1, x + 1, 0, 12, z - 1, z + 1, WHITE, mat='Marble'); M.b(x - 1.3, x + 1.3, 11.6, 13, z - 1.3, z + 1.3, GOLD); M.b(x - .7, x + .7, 13, 15, z - .7, z + .7, '8fe6ff', mat='N')
    M.b(-6, 6, 13.4, 16.4, -9.4, -8.6, '2a2f5a'); M.text(-5.6, 5.6, 13.7, 16.2, -9.5, 'SKY VILLA', WHITE); M.spot('HomeDoor', 0, 5, 0, 0, (10, 10, 10)); return M


def newsroom():
    """walk in: hall with upload desks, news wall and a front page screen; tower with the big screen on top"""
    M = whole('Newsroom'); W, D, H, C = 30, 20, 20, 'e9edf5'; N_ = 'd3202a'; M.b(-W - 3, W + 3, 0, .5, -D - 9, D + 1, 'cfd3da', mat='Marble'); M.b(-W, W, .4, .6, -D, D, '3a4460', mat='Marble')
    M.b(-W, W, 0, H, D - 1, D, C, mat='Plaster'); [M.b(s * (W - 1), s * W, 0, H, -D, D, C, mat='Plaster') for s in (1, -1)]; M.b(-W, W, H - .1, H + 2, -D, D, C, mat='Concrete')
    for a, b in ((-W, -26), (-8, -6.4), (6.4, 8), (26, W)): M.b(a, b, 0, H, -D, -D + 1, C, mat='Plaster')
    for a, b in ((-26, -8), (8, 26)): M.b(a, b, 1, 16, -D + .3, -D + .6, '9fe4ff', mat='G', tr=.55); M.b(a, b, 0, 1, -D, -D + 1, N_); [M.b(x - .2, x + .2, 1, 16, -D, -D + .9, INK) for x in (a + 4.5, a + 9, a + 13.5)]
    M.b(-26, 26, 15.6, H, -D, -D + 1, C, mat='Plaster'); M.b(-6.4, 6.4, 12, 15.8, -D, -D + 1, N_); M.b(-W - 1, W + 1, H, H + 4.6, -D - 1.6, D, N_); M.text(-24, 24, H + .4, H + 4.2, -D - 1.7, 'THE 4K NEWSROOM', WHITE); M.b(-10, 10, 14.6, 15.8, -D - 7, -D, BLACK); [M.cyl('y', (x, 7.4, -D - 6), 14.6, 1.3, WHITE, mat='S') for x in (-9, 9)]
    # tower
    M.b(-22, 22, H + 4.6, 96, -10, D, 'd8e2f2', mat='Concrete'); [M.b(-22.3, 22.3, y, y + 5.4, -10.3, D + .3, '4aa3d8', mat='S') for y in range(28, 92, 9)]; [M.b(x - .5, x + .5, H + 4.6, 96, -10.8, D + .8, WHITE) for x in range(-20, 21, 8)]; M.b(-23.4, 23.4, 95, 98, -11.4, D + 1.4, N_); M.b(-3, 3, 98, 104, 2, 8, 'b9bfc9', mat='Metal'); M.b(-.5, .5, 104, 126, 4.5, 5.5, RED); M.b(-1, 1, 126, 128, 4, 6, 'ff4040', mat='N')
    M.b(-20, 20, 34, 60, -12.4, -10, BLACK); M.b(-20.6, 20.6, 33.4, 34, -12.8, -10, N_, mat='N'); M.b(-20.6, 20.6, 60, 60.6, -12.8, -10, N_, mat='N'); M.b(-19.2, 19.2, 34.8, 59.2, -12.5, -12.3, '20304f', mat='S'); M.spot('Screen', 0, 47, -12.65, 0, (38.4, 24.4, .2))
    # inside
    M.b(-22, 22, 4, 15, D - 1.4, D - 1, BLACK); [M.b(x - 6.6, x + 6.6, 4.8, 14.2, D - 1.6, D - 1.3, c, mat='N') for x, c in ((-14.4, '2f63e8'), (0, 'd3202a'), (14.4, '2f63e8'))]; M.text(-6, 6, 7, 12, D - 1.7, 'LIVE', WHITE); M.text(-20, -9, 7, 12, D - 1.7, 'TOP CLIPS', WHITE); M.text(9, 20, 7, 12, D - 1.7, 'FRONT PAGE', WHITE)
    for i, x in enumerate((-20, -10, 10, 20)): M.b(x - 3.4, x + 3.4, .6, 3.4, 4, 7, 'f6f8fc'); M.b(x - 3.8, x + 3.8, 3.3, 3.8, 3.6, 7.4, N_); M.b(x - 1.6, x + 1.6, 4.4, 6.6, 5.6, 5.9, BLACK); M.b(x - 1.4, x + 1.4, 4.6, 6.4, 5.45, 5.65, '8fe6ff', mat='N'); M.b(x - .3, x + .3, 3.8, 4.5, 5.6, 6, BLACK); M.spot('UploadDesk_%d' % (i + 1), x, 3, 1.6, 180, (6, 6, 5))
    M.b(-7, 7, .6, 4, 9, 12, WHITE, mat='Marble'); M.b(-7.4, 7.4, 3.9, 4.5, 8.6, 12.4, N_); M.b(-5, 5, 1.4, 3.2, 8.9, 9, GOLD); M.text(-4.6, 4.6, 1.5, 3.1, 8.8, 'BREAKING DESK', INK)
    for x in (-15, 0, 15): M.b(x - 4, x + 4, H - .6, H - .1, -6, -5, 'fff6df', mat='N'); M.light(x, H - 3, -4, 34, 'fff0d8', .8)
    [M.b(s * 26.5 - 1.4, s * 26.5 + 1.4, .6, 2.4, -14, -11, WHITE) or M.b(s * 26.5 - 1.1, s * 26.5 + 1.1, 2.3, 5.4, -13.7, -11.3, '4fae5a', mat='LeafyGrass') for s in (1, -1)]; return M


def mechanic():
    M = whole('MechanicShop'); W, D, C, A = 24, 15, '4a5568', 'ff8a1f'; M.b(-W, W, 0, .4, -D - 8, D, '8f959e', mat='Concrete'); M.b(-W, W, 0, 15, D - 1, D, C, mat='Metal'); [M.b(s * (W - 1), s * W, 0, 15, -D, D, C, mat='Metal') for s in (1, -1)]; M.b(-.6, .6, 0, 15, -D, D, shade(C, .8), mat='Metal'); M.b(-W - 1, W + 1, 14.6, 16.4, -D - 2, D + 1, '2b2f3a', mat='Metal')
    M.b(-W - 1, W + 1, 12.6, 18.4, -D - 2.4, -D - 1.4, A); M.text(-21, 21, 13.2, 17.8, -D - 2.6, 'TURBO TUNING', WHITE); M.b(-W, W, .4, .5, -D - 1.6, -D - .9, 'ffc42e', mat='S')
    for i, x in enumerate((-12.3, 12.3)):
        M.b(x - 4.6, x + 4.6, .4, .8, -8.6, 8.6, '2b2f3a', mat='DiamondPlate'); [M.b(x + s * 5.4 - .5, x + s * 5.4 + .5, .4, 11, -.6, .6, A) for s in (1, -1)]; [M.b(x + s * 3 - .7, x + s * 3 + .7, .8, 1.1, -7.6, 7.6, 'c9d0da', mat='Metal') for s in (1, -1)]; M.spot('Bay_%d' % (i + 1), x, .9, 0, 0, (9, 1, 17)); M.b(x - 5, x + 5, 14, 14.4, -.5, .5, 'e8f4ff', mat='N'); M.light(x, 12, 0, 30, 'e8f4ff', .8)
        M.b(x - 8, x - 3, .4, 4.4, D - 3.2, D - 1, RED); [M.b(x - 7.7, x - 3.3, y, y + .12, D - 3.4, D - 3, 'c9d0da') for y in (1.4, 2.4, 3.4)]; M.b(x + 1, x + 8, 5, 10, D - 1.4, D - 1, '2b2f3a'); [M.b(x + 1.6 + q * 1.5, x + 2 + q * 1.5, 5.8 + q % 2, 9.2, D - 1.7, D - 1.3, ('c9d0da', A)[q % 2], mat='S') for q in range(4)]
    for k in range(3): M.cyl('y', (W + 3, .9 + k * 1.5, -8), 1.5, 4.4, '23252c', mat='S'); M.cyl('y', (W + 3, .9 + k * 1.5, -8), 1.54, 2.2, '8f959e', mat='S')
    M.b(-W - 5, -W - 1, 0, 5, 0, 4, '3f7fc9', mat='Metal'); return M


def big_screen():                                                # a street billboard; picture side = front, screen 30 x 17
    M = new('BigScreen'); [M.b(x - 1, x + 1, 0, 18, -.6, 1.4, '3a4460', mat='Metal') for x in (-9, 9)]; M.b(-16.4, 16.4, 16.4, 36, -.6, 1.6, BLACK); M.b(-15.4, 15.4, 17.3, 35.1, -.8, -.5, '20304f', mat='S'); [M.b(-16.8, 16.8, y, y + .5, -.9, 1.8, 'ffc42e', mat='N') for y in (15.9, 36)]; M.b(-12, 12, 13.6, 14, -3, 1, IRON, mat='DiamondPlate'); [M.b(x - .8, x + .8, 14, 14.9, -3.2, -2, 'fff2c8', mat='N') for x in (-9, 0, 9)]; M.b(-12, -9, 0, 1, -1.6, 2.4, 'b9b4aa', mat='Concrete'); M.b(9 - 2, 9 + 2, 0, 1, -1.6, 2.4, 'b9b4aa', mat='Concrete'); return M


# ------------------------------------------------------------------ inside
VIEW = dict(city=('8fd6f5', 'c9ecfb', ('7f9cc4', '6a86b3', '56719e')), sea=('7fd0f5', 'd8f3ff', ('3fa8d8', '2f8fc4', 'ecd9a0')), snow=('9fc9ee', 'e2f0fb', ('b8cbe0', 'e8f0f8', 'f6fafd')), sky=('5a6fd8', 'b8c4ff', ('f6f8ff', 'e2e8ff', 'ffffff')))
def view(M, x0, x1, y0, y1, z, kind, frame, n=4):
    """window in the back or front wall with a small painted world behind the glass"""
    top, low, cs = VIEW[kind]; s = 1 if z > 0 else -1; R = M.R; M.b(x0, x1, y0, y1, z + .02 * s, z + .3 * s, top, mat='N'); M.b(x0, x1, y0, y0 + (y1 - y0) * .5, z - .02 * s, z + .3 * s, low, mat='N')
    for i, c in enumerate(cs):
        if kind == 'city': x = x0; h0 = (.62, .44, .26)[i]
        if kind == 'city':
            while x < x1 - .4: w = R.uniform(1.2, 2.6); h = (y1 - y0) * h0 * R.uniform(.7, 1.3); M.b(x, min(x1, x + w), y0, y0 + h, z - (.06 + i * .06) * s, z + .3 * s, c, mat='S'); x += w + .1
        elif kind == 'sea': M.b(x0, x1, y0, y0 + (y1 - y0) * (.46, .3, .14)[i], z - (.06 + i * .06) * s, z + .3 * s, c, mat='S')
        else:
            for k in range(3):
                c0 = x0 + (x1 - x0) * R.uniform(.1, .9)
                for q in range(4): w = (x1 - x0) * .16 * (1 - q / 4.5); a, b = max(x0, c0 - w), min(x1, c0 + w); a < b and M.b(a, b, y0, y0 + (y1 - y0) * (.24 + q * .13) * (1 - i * .22), z - (.05 + i * .06 + k * .012) * s, z + .3 * s, shade(c, 1 - q * .03 if kind == 'sky' else 1), mat='S')
    M.b(x0 - .5, x1 + .5, y0 - .5, y0, z - .5 * s, z + .3 * s, frame); M.b(x0 - .5, x1 + .5, y1, y1 + .5, z - .5 * s, z + .3 * s, frame); [M.b(x - .22, x + .22, y0, y1, z - .45 * s, z + .3 * s, frame) for x in [x0 - .2 + (x1 - x0 + .4) * i / n for i in range(n + 1)]]; M.b(x0, x1, (y0 + y1) / 2 - .15, (y0 + y1) / 2 + .15, z - .4 * s, z + .3 * s, frame)


def room(name, L, G, D, H, cols, rows, floor, wall, trim, fmat='WoodPlanks', wmat='Plaster', accent='ffc42e', screens=2, frames=4, gfloor='8f959e', gmat='Concrete', ceil=None):
    """living side x -L..0, showroom side x 0..G, door in the front wall of the living side. Walk through the wide opening between them."""
    M = whole('Interior_' + name); c = (G - L) / 2; M.j['In'] = (M.j[None][0], M.j[None][1] - (c, 0, 0), None); M.base = 'In'; M.L, M.G, M.D, M.H = L, G, D, H; ceil = ceil or shade(wall, 1.08)
    M.b(-L - 1, 0, 0, 1, -D - 1, D + 1, floor, mat=fmat); M.b(0, G + 1, 0, 1, -D - 1, D + 1, gfloor, mat=gmat); M.b(-L - 1, G + 1, H, H + 1, -D - 1, D + 1, ceil, mat='Plaster')
    for z in (-D - 1, D): M.b(-L - 1, 0, 0, H, z, z + 1, wall, mat=wmat); M.b(0, G + 1, 0, H, z, z + 1, shade(wall, .8), mat=wmat)
    M.b(-L - 1, -L, 0, H, -D, D, wall, mat=wmat); M.b(G, G + 1, 0, H, -D, D, shade(wall, .8), mat=wmat); [M.b(-.5, .5, 1, H, *q, wall, mat=wmat) for q in ((-D, -9), (9, D))]; M.b(-.5, .5, 12, H, -9, 9, wall, mat=wmat); [M.b(-.8, .8, 1, 12.5, z - .4, z + .4, trim) for z in (-9, 9)]; M.b(-.8, .8, 12, 12.8, -9.4, 9.4, trim)
    M.b(-L, -.5, 1, 1.7, -D, -D + .25, trim); M.b(-L, -.5, 1, 1.7, D - .25, D, trim); M.b(-L, -L + .25, 1, 1.7, -D, D, trim); M.b(-L, -.5, H - .7, H, -D, -D + .3, trim); M.b(-L, -.5, H - .7, H, D - .3, D, trim); M.b(-L, -L + .3, H - .7, H, -D, D, trim)
    M.spot('Floor', (G - L) / 2, .5, 0, 0, (L + G, 1, 2 * D)); dx = -L + 7; M.b(dx - 3.6, dx + 3.6, 1, 10.6, -D - .1, -D + .3, trim); M.b(dx - 3, dx + 3, 1, 10, -D, -D + .5, accent, mat='S'); M.b(dx + 2, dx + 2.4, 5, 6, -D, -D + .9, GOLD, mat='S'); M.b(dx - 3.4, dx + 3.4, 1, 1.12, -D + .5, -D + 4, shade(accent, .6), mat='Carpet'); M.spot('HomeDoor', dx, 6, -D + 1.4, 180, (6, 10, 1)); M.spot('HomeSpawn', dx, 4, -D + 6, 180)
    px, pz = 12.4, 21; ox = (G - cols * px) / 2 + px / 2                                                                     # car bays, noses to the opening's wall
    for i in range(cols * rows):
        x = ox + (i % cols) * px; z = (i // cols - (rows - 1) / 2) * pz; M.spot('Garage_%d' % (i + 1), x, 1.6, z, 0, (10, 1, 18)); M.b(x - 5.4, x + 5.4, 1, 1.12, z - 9.4, z + 9.4, shade(gfloor, .7), mat='S'); [M.b(x + s * 5.4 - .15, x + s * 5.4 + .15, 1, 1.16, z - 9.4, z + 9.4, accent, mat='N') for s in (1, -1)]
        M.b(x - 1.6, x + 1.6, H - .5, H - .1, z - 5, z + 5, 'f4f9ff', mat='N'); M.light(x, H - 2, z, 26, 'f4f9ff', .7)
    w, h = 9, 5.4; xs = -L / 2                                                                                                    # screens on the back wall
    for i in range(screens): x = xs + (i - (screens - 1) / 2) * -(w + 1.4); M.b(x - w / 2 - .35, x + w / 2 + .35, 8 - h / 2 - .35, 8 + h / 2 + .35, D - .4, D, BLACK); M.b(x - w / 2 - .5, x + w / 2 + .5, 8 - h / 2 - .7, 8 - h / 2 - .4, D - .5, D, accent, mat='N'); M.spot('HomeScreen_%d' % (i + 1), x, 8, D - .55, 0, (w, h, .3))
    for i in range(3): z = -6 + i * 5.4; M.b(-L, -L + 1.7, 7.6, 8, z - 2.3, z + 2.3, trim); M.spot('HomeShelf_%d' % (i + 1), -L + .9, 8, z, -90)
    for i in range(frames): z = -D + 5 + i * (2 * D - 10) / max(1, frames - 1); y = H - 4.2; M.spot('Frame_%d' % (i + 1), G - .2, y, z, 90, (6, 4, .3)); M.b(G - .12, G, y - 2.3, y + 2.3, z - 3.3, z + 3.3, trim)
    M.spot('Desk_1', -L * .5, 1, D - 4.2, 0, (9, .2, 4)); M.spot('Trophy_1', -L + .4, 9.6, D - 6, -90, (8, 8, .4)); M.spot('Lift_1', ox, 1, -(rows - 1) / 2 * pz, 0, (10, .2, 18)); M.spot('DronePad_1', -4.5, 1, -D + 5, 0, (6, .2, 6)); M.spot('Dish_1', -4.5, 1, D - 4.5, 0, (6, .2, 6))
    for x in (-L * .72, -L * .28): M.light(x, H - 3, 0, max(26, D * 1.8), power=.9)
    return M
def lamp(M, x, z, col='fff2c8', drop=2.6): M.b(x - .1, x + .1, M.H - drop, M.H, z - .1, z + .1, INK); M.b(x - 1.2, x + 1.2, M.H - drop - .5, M.H - drop, z - 1.2, z + 1.2, INK); M.b(x - .9, x + .9, M.H - drop - .8, M.H - drop - .45, z - .9, z + .9, col, mat='N')


def in_studio():
    M = room('Studio', 28, 16, 14, 15, 1, 1, 'a8744a', 'b0604a', BLACK, wmat='Brick', accent='3fe8ff', screens=2, frames=3, ceil='4a4f5c'); view(M, -20, -3, 4, 13, -14, 'city', BLACK, 5)
    for x in (-21, -14, -7): M.b(x - .5, x + .5, 13.6, 15, -14, 14, '5c3a26', mat='Wood')
    M.cyl('x', (-14, 13, 5), 27, 1.3, 'b9bfc9', mat='Metal'); [lamp(M, x, 0) for x in (-20, -8)]; M.b(-24, -8, 1, 1.15, -6, 6, '3a5a8a', mat='Carpet'); M.b(-22, -10, 1.1, 1.2, -4.6, 4.6, 'e8d8b8', mat='Carpet'); return M
def in_beach():
    M = room('Beach', 32, 28, 16, 15, 2, 1, 'd8bd92', 'f4fafb', '2fb3b0', wmat='WoodPlanks', accent='ff8a5a', screens=2, frames=4); view(M, -24, -3, 3.4, 13.4, -16, 'sea', WHITE, 5); [M.b(-31.6, -.5, 14.2, 15, z - .4, z + .4, WHITE, mat='Wood') for z in (-10, 0, 10)]
    M.b(-26, -8, 1, 1.15, -7, 7, 'bfe6e4', mat='Carpet'); [M.b(-26, -8, 1.1, 1.18, z, z + 1, WHITE, mat='Carpet') for z in (-5, -1, 3)]; M.joint('sb', (-30.6, 1, -12), rz=-6, parent='In'); M.b(-31.4, -30, 1, 11, -13, -12.6, 'ff5d5d', 'sb', 'S'); [lamp(M, x, 0, 'fff6df') for x in (-24, -10)]; [M.b(3 + i * 9, 9 + i * 9, 9, 13, 15.6, 16, c, mat='S') for i, c in enumerate(('ff8a5a', 'ffd23c', '3fb8d8'))]; return M
def in_chalet():
    M = room('Chalet', 36, 30, 23, 18, 2, 2, '8a5a38', 'b07a4c', '5c3a26', wmat='Wood', accent='ff8a3c', screens=3, frames=5, gfloor='6f757f'); view(M, -28, -4, 3.6, 16, -23, 'snow', '5c3a26', 5); [M.b(-35.6, -.5, 16.6, 18, z - .7, z + .7, '5c3a26', mat='Wood') for z in (-15, -5, 5, 15)]
    M.b(-36, -32.4, 1, 18, 5.4, 14.6, '7d8898', mat='Cobblestone') if 0 else None; M.b(-4.6, -.5, 1, 18, 11, 21, '7d8898', mat='Cobblestone'); M.b(-5, -4.4, 1.6, 7, 13, 19, '23201f', mat='S'); [M.b(-5.4 - i * .1, -4.7, 1.8, 3.2 + i * .9, 14 + i * .8, 18 - i * .8, c, mat='N') for i, c in enumerate(('ff6a1f', 'ff9a3c', 'ffd25a'))]; M.b(-5.8, -.5, 7.6, 8.4, 11.4, 20.6, '5c3a26', mat='Wood'); M.light(-8, 4, 16, 26, 'ff9a50', 1.2)
    M.b(-30, -12, 1, 1.2, -8, 8, 'f0e8dc', mat='Carpet'); [lamp(M, x, 0, 'ffe0a0') for x in (-26, -11)]; [M.b(.6 + i * 6, 1.1 + i * 6, 1, 1.18, -22, 22, 'ff8a3c', mat='N') for i in range(6)] ; return M           # heated garage floor
def in_bunker():
    M = room('Bunker', 38, 40, 23, 16, 3, 2, '7d807c', '9a9d96', '4a5048', fmat='DiamondPlate', wmat='Concrete', accent='ffc42e', screens=4, frames=6, gfloor='6b6f6a', ceil='7d807c')
    [M.b(-38 + i * 6.3, -37 + i * 6.3, 1, 16, s * 22.2, s * 23, '6f736d', mat='Concrete') for i in range(7) for s in (1, -1)]; [M.cyl('x', (0, 14, z), 77, 1.8, c, mat='Metal') for z, c in ((-19, 'b5452f'), (-16.4, '8f959e'), (19, '8f959e'))]
    M.b(-24, -6, 3.4, 13, -22.9, -22.2, BLACK); M.b(-23.4, -6.6, 4, 12.4, -22.3, -22, '0f3a2c', mat='S'); [M.b(-23.4, -6.6, 4 + i * 1.7, 4.1 + i * 1.7, -22.1, -21.9, '3fe89a', mat='N') for i in range(5)]; [M.b(-23 + i * 2.7, -22.9 + i * 2.7, 4, 12.4, -22.1, -21.9, '3fe89a', mat='N') for i in range(7)]; [M.b(x - .35, x + .35, y - .35, y + .35, -22, -21.7, 'ff5a3c', mat='N') for x, y in ((-19, 9), (-13.4, 6.4), (-9, 10.6))]        # map wall
    for i in range(4): M.b(-31 + i * 1.2 - .0, -30.4 + i * 1.2, 1, 1.14, -18, 18, 'ffc42e' if i % 2 else BLACK, mat='S')
    [M.b(x - 2, x + 2, 1, 4.6, 17, 20.6, 'b58a4c', mat='WoodPlanks') or M.b(x - 2.1, x + 2.1, 2.4, 2.9, 16.8, 20.8, '7a5a30') for x in (-34, -29.4)]; [lamp(M, x, z, 'ffe9b0', 1.4) for x in (-26, -12) for z in (-8, 8)]; return M
def in_sky():
    M = room('SkyVilla', 44, 66, 25, 22, 5, 2, 'f0f2f8', 'f6f8fd', GOLD, fmat='Marble', accent='6a5cff', screens=5, frames=8, gfloor='2a2f45', gmat='Marble', ceil='e6ebfa'); view(M, -34, -4, 3, 19.6, -25, 'sky', GOLD, 7); view(M, 6, 60, 5, 19.6, -25, 'sky', GOLD, 9)
    for x, z in ((-34, -14), (-34, 14), (-10, -14), (-10, 14)): M.cyl('y', (x, 11, z), 21, 2.2, WHITE, mat='Marble'); M.b(x - 1.6, x + 1.6, 1, 2, z - 1.6, z + 1.6, GOLD, mat='S'); M.b(x - 1.6, x + 1.6, 20.6, 22, z - 1.6, z + 1.6, GOLD, mat='S')
    M.b(-32, -12, 1, 1.15, -10, 10, '6a5cff', mat='Carpet'); M.b(-30, -14, 1.1, 1.2, -8, 8, 'dcd8ff', mat='Carpet'); [M.b(-22 - r, -22 + r, 19 - i * 1.3, 19.7 - i * 1.3, -r, r, 'fff6df' if i % 2 else GOLD, mat='N' if i % 2 else 'S') for i, r in enumerate((4, 3.6, 2.8, 2.4, 1.6))]; [M.b(3, 63, 1.02, 1.2, z - .15, z + .15, '8fe6ff', mat='N') for z in (-.4, .4)]; return M


ALL = [ext_studio, ext_beach, ext_chalet, ext_bunker, ext_sky, sky_lift, newsroom, mechanic, big_screen, in_studio, in_beach, in_chalet, in_bunker, in_sky]
