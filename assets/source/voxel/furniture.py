"""Furniture for the homes: desks from laptop to 8K rig, frames, trophy wall, lift, drone pad, dish and four decor sets. Sizes as in src/shared/Config/Homes.luau, front -Z.
Screens are parts called Screen_n (picture side = front), photos go on the part called Picture."""
from kit import Model, shade
WHITE, INK, STEEL, GOLD, WOOD, SCR = 'f6f8fc', '23262f', 'b9bfc9', 'ffc42e', '9a6b42', '16213c'
ALL = []
def item(name):
    def deco(fn):
        def make(): M = Model('Furniture_' + name, solid=True); M.whole = .0004; fn(M); return M
        make.__name__ = name; ALL.append(make); return make
    return deco
def screen(M, x, y, z, w, h, n, on=None, look='8fe6ff', stand=True):
    """monitor whose picture looks at the person sitting in front (-Z)"""
    M.b(x - w / 2 - .1, x + w / 2 + .1, y - .1, y + h + .1, z, z + .22, INK, on); M.tag = 'Screen_%d' % n; M.b(x - w / 2, x + w / 2, y, y + h, z - .05, z + .02, SCR, on, 'S'); M.tag = None
    M.b(x - w * .42, x + w * .42, y + h * .12, y + h * .3, z - .08, z - .02, look, on, 'N'); [M.b(x - w * .42 + i * w * .3, x - w * .2 + i * w * .3, y + h * .42, y + h * .86, z - .08, z - .02, c, on, 'N') for i, c in enumerate((look, 'ffd23c', 'ff6f9f'))]
    if stand: M.b(x - .14, x + .14, y - .6, y + .3, z + .16, z + .34, INK, on)
def keys(M, x, y, z, w=1.7, glow='8fe6ff'): M.b(x - w / 2, x + w / 2, y, y + .1, z - .3, z + .3, INK, mat='S'); [M.b(x - w / 2 + .08, x + w / 2 - .08, y + .09, y + .13, z - .22 + i * .19, z - .1 + i * .19, glow if i == 1 else '5d6673', mat='S') for i in range(3)]; M.b(x + w / 2 + .3, x + w / 2 + .62, y, y + .16, z - .22, z + .22, INK, mat='S')
def top(M, w, d, h, col, leg, mat='WoodPlanks'): M.b(-w / 2, w / 2, h - .28, h, -d / 2, d / 2, col, mat=mat); [M.b(s * (w / 2 - .5), s * (w / 2 - .2), 0, h - .28, a, b, leg, mat='S') for s in (1, -1) for a, b in ((-d / 2 + .15, -d / 2 + .45), (d / 2 - .45, d / 2 - .15))]; M.b(-w / 2 + .3, w / 2 - .3, .5, .75, d / 2 - .4, d / 2 - .2, leg, mat='S')


@item('Desk1')
def desk1(M): top(M, 5, 3, 2.5, 'c98f5a', INK); M.b(-.95, .95, 2.5, 2.62, -.6, .6, STEEL, mat='S'); M.b(-.8, .8, 2.6, 2.66, -.3, .45, INK, mat='S'); M.joint('l', (0, 2.62, .6), rx=14); M.b(-.95, .95, 2.62, 3.9, .56, .66, STEEL, 'l', 'S'); M.tag = 'Screen_1'; M.b(-.85, .85, 2.72, 3.8, .52, .58, '8fdcff', 'l', 'N'); M.tag = None; M.b(1.5, 1.9, 2.5, 3.05, -.2, .2, 'e8453c', mat='S'); M.b(-2, -1.4, 2.5, 2.7, -.5, .4, 'ffd23c', mat='S'); M.b(-2, -1.4, 2.7, 2.85, -.4, .4, '3fa0e8', mat='S')
@item('Desk2')
def desk2(M): top(M, 6, 3, 2.5, 'b57c4a', INK); screen(M, 0, 3.0, .7, 2.9, 1.7, 1); keys(M, -.2, 2.5, -.6); M.b(2, 2.8, 2.5, 4, .1, 1.1, INK, mat='S'); M.b(2.1, 2.7, 2.7, 3.8, .06, .12, '8fe6ff', mat='N'); M.b(-2.8, -1.6, .7, 2.2, -1.2, 1.2, 'd8dde6'); M.b(-2.3, -2.1, 2.5, 4.3, .8, 1, INK, mat='S'); M.b(-2.6, -1.4, 4.2, 4.5, .1, 1.1, 'ffe08a', mat='N')
@item('Desk3')
def desk3(M): top(M, 7, 3, 2.5, '3a4460', STEEL, 'Wood'); M.joint('a', (1.6, 3, .7), ry=-14); M.joint('c', (-1.6, 3, .7), ry=14); screen(M, 1.6, 3.0, .7, 2.9, 1.8, 1, 'a'); screen(M, -1.6, 3.0, .7, 2.9, 1.8, 2, 'c', 'b4f58a'); keys(M, 0, 2.5, -.6, 2); M.b(2.6, 3.3, .3, 2.1, -1, 1, INK, mat='S'); M.b(2.7, 3.2, .5, 1.9, -1.05, -.98, 'ff4fd0', mat='N'); M.b(-3.4, 3.4, 2.16, 2.24, -1.52, -1.46, '3fe8ff', mat='N'); M.b(3, 3.4, 2.5, 3.6, .2, .6, INK, mat='S'); M.b(-3.4, -3, 2.5, 3.6, .2, .6, INK, mat='S')
@item('Desk4')
def desk4(M):
    top(M, 9, 3, 2.5, '2b2f3a', '5d6673', 'Wood'); M.joint('a', (3, 3, .8), ry=-22); M.joint('c', (-3, 3, .8), ry=22); screen(M, 0, 3.0, .9, 3, 1.9, 1); screen(M, 3, 3.0, .8, 2.7, 1.9, 2, 'a', 'b4f58a'); screen(M, -3, 3.0, .8, 2.7, 1.9, 3, 'c', 'ffb0e0'); keys(M, -.3, 2.5, -.7, 2.2); M.b(3.2, 4.2, .3, 2.1, -1.1, 1, INK, mat='S'); M.b(3.3, 4.1, .5, 1.9, -1.15, -1.08, '3fe8ff', mat='N')
    M.b(-4.4, 4.4, 2.14, 2.24, -1.53, -1.46, 'ff4fd0', mat='N'); M.b(1.9, 2.9, 2.5, 2.8, -1.1, -.4, STEEL, mat='S'); [M.b(2 + i * .22, 2.12 + i * .22, 2.78, 2.95, -1, -.5, GOLD, mat='S') for i in range(4)]; M.b(-2.3, -2.1, 2.5, 4.2, -.6, -.4, INK, mat='S'); M.b(-2.2, -1.2, 4.1, 4.25, -.6, -.4, INK, mat='S'); M.cyl('y', (-1.2, 3.9, -.5), .6, .36, STEEL)
@item('Desk5')
def desk5(M):
    top(M, 10, 3.6, 2.5, WHITE, GOLD, 'Marble'); M.joint('a', (3.4, 3, 1), ry=-24); M.joint('c', (-3.4, 3, 1), ry=24); screen(M, 0, 3.0, 1.1, 4, 2.2, 1); screen(M, 3.5, 3.0, 1, 2.8, 2.2, 2, 'a', 'b4f58a'); screen(M, -3.5, 3.0, 1, 2.8, 2.2, 3, 'c', 'ffb0e0'); screen(M, 0, 5.5, 1.1, 6, 1.7, 4, None, 'c9a2ff', False); M.b(-.2, .2, 2.5, 6, 1.4, 1.7, INK, mat='S')
    keys(M, -.4, 2.5, -.9, 2.4); [M.b(s * 3.4, s * 4.8, .1, 2.15, -1.3, 1.4, INK, mat='S') or M.b(s * 3.5, s * 4.7, .4, 1.9, -1.36, -1.28, c, mat='N') or [M.b(s * 3.6, s * 4.6, y, y + .1, -1.42, -1.34, INK, mat='S') for y in (.8, 1.2, 1.6)] for s, c in ((1, '3fe8ff'), (-1, 'ff4fd0'))]; M.b(-4.9, 4.9, 2.12, 2.24, -1.84, -1.76, '8fe6ff', mat='N'); M.b(1.6, 3, 2.5, 2.75, -1.5, -.5, INK, mat='S'); [M.b(1.7 + i * .42, 1.98 + i * .42, 2.72, 2.84, -1.35 + j * .42, -1.07 + j * .42, c, mat='N') for i, c in enumerate(('ff5d5d', 'ffd23c', '7dff6a')) for j in range(2)]; M.b(3.4, 3.7, 2.5, 3.4, -.9, -.6, GOLD, mat='S'); M.b(3.2, 3.9, 3.4, 4, -1, -.5, GOLD, mat='S')


def frame(M, w, h, edge, mat='S', y=0): M.b(-w / 2, w / 2, y, y + h, -.05, .2, edge, mat=mat); M.b(-w / 2 + .15, w / 2 - .15, y + .15, y + h - .15, -.14, -.02, shade(edge, 1.15), mat=mat); M.b(-w / 2 + .35, w / 2 - .35, y + .35, y + h - .35, -.17, -.1, INK, mat='S'); M.tag = 'Picture'; M.b(-w / 2 + .42, w / 2 - .42, y + .42, y + h - .42, -.2, -.14, '2a3a5c', mat='S'); M.tag = None
@item('PictureFrame')
def pf(M): frame(M, 4, 3, 'e8dcc0', 'Wood'); M.joint('b', (0, 0, .2), rx=0); M.b(-.3, .3, 0, 2, .2, .4, WOOD)
@item('PictureFrameLarge')
def pfl(M): frame(M, 8, 5, GOLD); [M.b(s * 3.6, s * 4.05, y, y + .5, -.24, .1, shade(GOLD, 1.2), mat='S') for s in (1, -1) for y in (-.02, 4.52)]; M.b(-1.6, 1.6, 5.1, 5.3, -.7, -.3, GOLD, mat='S'); M.b(-1.5, 1.5, 5, 5.12, -.66, -.34, 'fff2c8', mat='N'); M.b(-.1, .1, 4.9, 5.25, -.5, .1, GOLD, mat='S')
def cup(M, x, y, z, c, k=1): M.b(x - .35 * k, x + .35 * k, y, y + .25 * k, z - .3 * k, z + .3 * k, INK, mat='S'); M.b(x - .1 * k, x + .1 * k, y + .2 * k, y + .6 * k, z - .1 * k, z + .1 * k, c, mat='S'); M.b(x - .35 * k, x + .35 * k, y + .55 * k, y + 1.2 * k, z - .3 * k, z + .3 * k, c, mat='S'); M.b(x - .55 * k, x + .55 * k, y + .75 * k, y + 1.05 * k, z - .1 * k, z + .1 * k, c, mat='S')
@item('TrophyWall')
def tw(M):
    M.b(-6, 6, 0, 8, .1, .5, '5c3a26', mat='WoodPlanks'); M.b(-6, 6, 7.7, 8, -.5, .5, GOLD, mat='S'); M.b(-6, 6, 0, .4, -.5, .5, '4a2c1b', mat='Wood'); M.b(-4.6, 4.6, 3.4, 7.3, -.05, .15, GOLD, mat='S'); M.tag = 'Picture'; M.b(-4.3, 4.3, 3.7, 7, -.12, 0, '2a3a5c', mat='S'); M.tag = None
    for y in (.4, 1.9): M.b(-5.6, 5.6, y + 1.32 if y < 1 else y + 1.2, y + 1.5 if y < 1 else y + 1.35, -.5, .2, '7a5038', mat='Wood')
    [cup(M, x, .42, -.1, c, .72) for x, c in ((-4.6, GOLD), (-1.6, STEEL), (1.6, 'd08a4a'), (4.6, GOLD))]; [cup(M, x, 1.92, -.1, c, .8) for x, c in ((-3.2, STEEL), (0, GOLD), (3.2, '6fe0f0'))]; [M.b(s * 5, s * 5.6, 4, 7, -.1, .1, c, mat='S') for s, c in ((1, 'e8453c'), (-1, '2f7de0'))]; M.light(0, 7, -1.6, 10)
@item('TuningLift')
def tl(M): M.tag = 'Plate'; M.b(-4.2, 4.2, .1, .5, -7, 7, '3a3f4d', mat='DiamondPlate'); M.tag = None; [M.b(s * 2.2 - .7, s * 2.2 + .7, .5, .7, -6.4, 6.4, STEEL, mat='Metal') for s in (1, -1)]; [M.b(s * 4.3, s * 5, 0, 9, -.6, .6, GOLD, mat='S') or M.b(s * 4.2, s * 5.05, .8, 1.4, -.65, .65, INK, mat='S') or M.b(s * 4.3, s * 5, 9, 9.5, -.8, .8, INK, mat='S') for s in (1, -1)]; [M.b(s * 3 - .15, s * 3 + .15, .5, .56, -7, 7, '3fe8ff', mat='N') for s in (1.35, -1.35)]; M.b(4.9, 5.4, 3, 5, -.5, .5, INK, mat='S'); M.b(5, 5.3, 4, 4.7, -.56, -.48, '7dff6a', mat='N')
@item('DronePad')
def dp(M): M.cyl('y', (0, .25, 0), .5, 8, '3a4460', mat='S'); M.cyl('y', (0, .42, 0), .3, 7, '3fe8ff', mat='N'); M.cyl('y', (0, .48, 0), .3, 6.5, 'e6ecf5', mat='S'); M.cyl('y', (0, .54, 0), .26, 3.4, '3a4460', mat='S'); [M.b(a - .3, a + .3, .6, .7, -1.1, 1.1, GOLD, mat='N') for a in (-.8, .8)]; M.b(-.8, .8, .6, .7, -.3, .3, GOLD, mat='N'); M.b(2.6, 3.6, .4, 2.6, 2, 3, INK, mat='S'); M.b(2.7, 3.5, 1.6, 2.4, 1.93, 2.02, '7dff6a', mat='N')
@item('SatelliteDish')
def sd(M):
    M.b(-1.6, 1.6, 0, .5, -1.6, 1.6, '8f959e', mat='Metal'); M.b(-.4, .4, .4, 3.4, -.4, .4, STEEL, mat='Metal'); M.joint('d', (0, 4, 0), rx=-34)
    for r, z in ((2.9, -.7), (2.4, -.3), (1.7, .05), (.9, .3)): M.cyl('z', (0, 4, z), .42, 2 * r, WHITE if r != 2.4 else 'dfe5ee', 'd', 'S')
    M.cyl('z', (0, 4, -1.8), 2.2, .24, INK, 'd'); M.cyl('z', (0, 4, -2.9), .5, .7, 'e8343c', 'd', 'N')
@item('Spotlight')
def sp(M): M.cyl('y', (0, .15, 0), .3, 1.6, INK); M.cyl('y', (0, 3.4, 0), 6.6, .24, STEEL); M.joint('h', (0, 7, 0), rx=24); M.cyl('z', (0, 7.1, -.1), 1.5, 1.1, INK, 'h'); M.cyl('z', (0, 7.1, -.86), .14, .92, 'fff6d8', 'h', 'N'); [M.b(s * .5, s * .62, 6.7, 7.5, -1.3, -.8, INK, 'h', 'S') for s in (1, -1)]; M.light(0, 6.4, -1.8, 16)


# ------------------------------------------------------------------ the four sets
def sofa(M, body, seat, leg, trim=None, glow=None, mat='Fabric'):
    M.b(-3.6, 3.6, .4, 1.2, -1.4, 1.4, shade(body, .8), mat=mat); M.b(-3.6, 3.6, .9, 3, .7, 1.5, body, mat=mat); M.m(3.2, 4, .4, 2.2, -1.5, 1.5, body, mat=mat); [M.b(x - 1.02, x + 1.02, 1.15, 1.7, -1.45, .7, seat, mat=mat) or M.b(x - .98, x + .98, 1.7, 2.85, .35, .8, shade(seat, .94), mat=mat) for x in (-2.1, 0, 2.1)]; [M.m(3.3, 3.7, 0, .42, a, a + .4, leg, mat='S') for a in (-1.3, .9)]
    if trim: M.b(-3.65, 3.65, 2.95, 3.12, .65, 1.55, trim, mat='S'); M.m(3.15, 4.05, 2.15, 2.3, -1.55, 1.55, trim, mat='S')
    if glow: M.b(-3.5, 3.5, .28, .4, -1.45, 1.4, glow, mat='N'); M.m(4, 4.06, 1.4, 1.55, -1.4, 1.4, glow, mat='N')
def lampbase(M, foot, pole): M.b(-.5, .5, 0, .2, -.5, .5, foot, mat='S'); M.b(-.09, .09, .1, 4.4, -.09, .09, pole, mat='S')
def rug(M, a, b, c, glow=None): M.b(-5, 5, 0, .12, -4, 4, a, mat='Carpet'); M.b(-4.5, 4.5, .1, .16, -3.5, 3.5, b, mat='Carpet'); M.b(-3.9, 3.9, .14, .2, -2.9, 2.9, a, mat='Carpet'); [M.b(x - .8, x + .8, .18, .23, z - .8, z + .8, c, mat='Carpet') for x, z in ((0, 0), (-2.4, 1.4), (2.4, 1.4), (-2.4, -1.4), (2.4, -1.4))]; glow and [M.b(-4.9, 4.9, .1, .2, s * 3.8, s * 3.95, glow, mat='N') for s in (1, -1)]
RD, CY, PK, LX, AG = '8a3a30', '3fe8ff', 'ff4fd0', 'e8c66a', '7dff8a'
@item('RetroSofa')
def a1(M): sofa(M, '8a4a30', 'b5673c', '4a2c1b', mat='Leather')
@item('RetroDesk')
def a2(M): top(M, 7, 3, 2.5, '7a4a2c', '4a2c1b'); [M.b(-3.2 + i * 1.7, -1.8 + i * 1.7, 2.5, 2.8, -.9, .5, c, mat='S') or M.b(-3.1 + i * 1.7, -1.9 + i * 1.7, 2.72, 2.84, -.8, .4, 'c8402f', mat='S') for i, c in enumerate(('d8dde6', '3a3f4d', 'd8dde6'))]; M.b(2, 3.2, 2.5, 3.2, -.4, .8, INK, mat='S'); M.b(2.4, 2.8, 3.2, 5, .2, .6, STEEL, mat='S'); M.b(2, 3.2, 4.6, 5.5, -.6, .7, INK, mat='S'); M.b(2.3, 2.9, 4.4, 4.62, -.3, .4, 'ff4030', mat='N')
@item('RetroLamp')
def a3(M): lampbase(M, INK, INK); M.b(-.55, .55, 4.2, 5.6, -.55, .55, 'b0281e', mat='S'); M.b(-.42, .42, 4.35, 5.45, -.62, .62, 'ff4030', mat='N'); M.b(-.6, .6, 5.6, 5.85, -.6, .6, INK, mat='S'); M.light(0, 5, 0, 16, 'ff5040')
@item('RetroWall')
def a4(M):
    M.b(-5, 5, 0, 9, .1, .5, '5a2620', mat='WoodPlanks'); M.b(-5, 5, 8.7, 9, -.1, .5, '4a2c1b', mat='Wood')
    for y in (7.4, 4.4): M.b(-4.8, 4.8, y, y + .06, -.1, 0, 'd8dde6', mat='S'); [M.b(-4.3 + i * 1.8, -3 + i * 1.8, y - 1.8, y - .1, -.16, -.08, WHITE, mat='S') or M.b(-4.2 + i * 1.8, -3.1 + i * 1.8, y - 1.4, y - .2, -.2, -.14, c, mat='S') or M.b(-3.75 + i * 1.8, -3.55 + i * 1.8, y - .2, y + .15, -.24, -.06, WOOD, mat='S') for i, c in enumerate(('6f8fa8', 'c8a05a', '4a6a4a', 'a85a4a', '3a4460'))]
    M.b(-4.6, 4.6, 1.6, 1.8, -.5, .2, '4a2c1b', mat='Wood'); [M.b(x - .3, x + .3, 1.8, 2.5, -.35, .1, c, mat='S') for x, c in ((-3.6, '6b4a2e'), (-2.6, '3a5a4a'), (2.4, '6b4a2e'), (3.4, 'd8dde6'))]
@item('RetroRug')
def a5(M): rug(M, '6a2a24', 'd8a45a', 'e8d8b8')
@item('CyberSofa')
def b1(M): sofa(M, '1f2440', '2c3460', INK, None, CY, 'Leather')
@item('CyberDesk')
def b2(M): top(M, 7, 3, 2.5, '1b2038', '3a4270', 'Metal'); M.b(-3.4, 3.4, 2.14, 2.24, -1.53, -1.46, PK, mat='N'); screen(M, -1, 3, .8, 3, 1.8, 1, None, CY); screen(M, 2.2, 3, .8, 2, 2.4, 2, None, PK); keys(M, -.9, 2.5, -.6, 2, PK); M.b(-3.4, -2.8, .3, 2.1, -1, 1, INK, mat='S'); M.b(-3.3, -2.9, .5, 1.9, -1.06, -.98, CY, mat='N')
@item('CyberLamp')
def b3(M): M.b(-.5, .5, 0, .3, -.5, .5, INK, mat='S'); M.b(-.35, .35, .3, 5.6, -.12, .12, CY, mat='N'); M.b(-.12, .12, .3, 5.8, -.35, .35, PK, mat='N'); M.b(-.5, .5, 5.6, 6, -.5, .5, INK, mat='S'); M.light(0, 3.4, 0, 16, 'b090ff')
@item('CyberWall')
def b4(M): M.b(-5, 5, 0, 9, .1, .5, '171b33', mat='Metal'); [M.b(-5 + i * 2.5 - .06, -5 + i * 2.5 + .06, .2, 8.8, 0, .12, '3a4270', mat='S') for i in range(5)]; M.b(-4.6, 1.4, 4, 8.2, -.1, .1, INK, mat='S'); [M.b(-4.3, -4.3 + w, 7.6 - i * .55, 7.85 - i * .55, -.16, -.08, c, mat='N') for i, (w, c) in enumerate(((4, AG), (2.6, AG), (4.8, CY), (3.4, AG), (1.8, PK), (4.2, AG)))]; [M.b(2 + (i % 2) * 1.4, 3.2 + (i % 2) * 1.4, 4 + (i // 2) * 1.45, 5.2 + (i // 2) * 1.45, -.1, .1, (CY, PK, AG, CY, PK, AG)[i], mat='N') for i in range(6)]; M.b(-4.8, 4.8, 3.3, 3.42, -.06, .1, PK, mat='N'); M.b(-4.8, 4.8, 8.6, 8.72, -.06, .1, CY, mat='N'); [M.b(-4.4 + i * 1.8, -3 + i * 1.8, .4, 2.8, -.3, .1, INK, mat='S') or M.b(-4.2 + i * 1.8, -4.05 + i * 1.8, .7, 2.5, -.36, -.28, (CY, AG)[i % 2], mat='N') for i in range(5)]
@item('CyberRug')
def b5(M): rug(M, '1b2038', '3a2a60', '2f8fb0', CY)
@item('LuxurySofa')
def c1(M): sofa(M, 'f4efe4', 'fffaf0', LX, LX)
@item('LuxuryDesk')
def c2(M): M.b(-3.5, 3.5, 2.2, 2.5, -1.5, 1.5, 'f4f1ea', mat='Marble'); M.b(-3.55, 3.55, 2.1, 2.22, -1.55, 1.55, LX, mat='S'); M.m(1.8, 3.3, 0, 2.1, -1.2, 1.2, '6b3f2a', mat='Wood'); [M.m(1.9, 3.2, y, y + .5, -1.28, -1.18, '7f4d34', mat='Wood') for y in (.2, .85, 1.5)]; [M.m(2.4, 2.7, y, y + .1, -1.36, -1.26, LX, mat='S') for y in (.4, 1.05, 1.7)]; screen(M, 0, 3, .7, 3, 1.8, 1, None, 'ffe9a8'); keys(M, 0, 2.5, -.6, 1.8, LX); cup(M, 2.6, 2.5, .3, LX, .8); M.b(-2.9, -2.1, 2.5, 3, .1, .7, LX, mat='S'); M.b(-2.8, -2.2, 3, 4, .1, .7, 'ff6f9f', mat='S')
@item('LuxuryLamp')
def c3(M): lampbase(M, LX, LX); [M.b(-r, r, y, y + .5, -r, r, 'fff4d8', mat='N' if i == 1 else 'S') for i, (r, y) in enumerate(((.6, 4.3), (.52, 4.75), (.44, 5.2)))]; M.b(-.65, .65, 4.2, 4.34, -.65, .65, LX, mat='S'); M.b(-.12, .12, 5.7, 6, -.12, .12, LX, mat='S'); M.light(0, 4.8, 0, 18)
@item('LuxuryWall')
def c4(M): M.b(-5, 5, 0, 9, .1, .5, 'f4f1ea', mat='Marble'); [M.b(a, a + .2, .6, 8.4, -.02, .14, LX, mat='S') for a in (-4.7, -1.75, 1.55, 4.5)]; [M.b(a, b, y, y + .2, -.02, .14, LX, mat='S') for a, b in ((-4.7, -1.55), (-1.75, 1.75), (1.55, 4.7)) for y in (.6, 8.2)]; M.b(-1.3, 1.3, 3, 7.4, -.1, .12, LX, mat='S'); M.b(-1.05, 1.05, 3.25, 7.15, -.16, -.06, 'cfe6f2', mat='G', tr=.05); [M.b(x - .15, x + .15, 5, 6.2, -.3, .1, LX, mat='S') or M.b(x - .3, x + .3, 6.2, 7, -.5, -.1, 'fff4d8', mat='N') for x in (-3.1, 3.1)]; M.b(-5, 5, 8.7, 9, -.3, .5, LX, mat='S'); M.b(-5, 5, 0, .4, -.2, .5, LX, mat='S')
@item('LuxuryRug')
def c5(M): rug(M, '7a1f34', LX, 'f4e4b8')
@item('AlienSofa')
def d1(M): sofa(M, '3a4a5c', '5a7288', 'c9d6e2', None, AG, 'Metal')
@item('AlienDesk')
def d2(M): top(M, 7, 3, 2.5, 'dfe8f0', '7c8ea0', 'Metal'); M.b(-3.4, 3.4, 2.14, 2.24, -1.53, -1.46, AG, mat='N'); screen(M, -1.4, 3, .8, 3, 1.8, 1, None, AG); M.cyl('y', (2, 2.7, 0), .4, 1.7, '3a4a5c'); M.cyl('y', (2, 4, 0), 2.3, 1.5, 'b8ffd0', mat='G', tr=.55); M.b(1.75, 2.25, 3.1, 3.9, -.2, .2, AG, mat='N'); M.b(1.6, 2.4, 3.9, 4.6, -.3, .3, '8ae08a', mat='S'); [M.b(2 + s * .12, 2 + s * .32, 4.1, 4.4, -.36, -.28, INK, mat='S') for s in (1, -1)]; M.cyl('y', (2, 5.2, 0), .24, 1.7, '3a4a5c'); keys(M, -1.4, 2.5, -.6, 1.8, AG)
@item('AlienLamp')
def d3(M): M.cyl('y', (0, .15, 0), .3, 1.1, '7c8ea0'); M.cyl('y', (0, 3, 0), 5.2, .8, 'b8ffd0', mat='G', tr=.5); [M.b(-r, r, y, y + h, -r, r, AG, mat='N') for r, y, h in ((.24, .6, .8), (.18, 2, .6), (.26, 3.2, .7), (.16, 4.6, .5))]; M.cyl('y', (0, 5.7, 0), .4, 1.1, '7c8ea0'); M.light(0, 3, 0, 16, '90ffb0')
@item('AlienWall')
def d4(M): M.b(-5, 5, 0, 9, .1, .5, 'cfdbe6', mat='Metal'); [M.b(-5 + i * 3.33, -4.8 + i * 3.33, 0, 9, -.05, .15, '7c8ea0', mat='S') for i in range(4)]; [M.cyl('y', (x, 4.4, -.4), 5.4, 2.2, 'b8ffd0', mat='G', tr=.55) or M.cyl('y', (x, 1.4, -.4), .7, 2.4, '3a4a5c') or M.cyl('y', (x, 7.4, -.4), .7, 2.4, '3a4a5c') for x in (-3.2, 3.2)]; M.b(-3.6, -2.8, 3, 4.6, -.7, -.1, '8ae08a', mat='S'); M.b(-3.8, -2.6, 4.6, 5.8, -.8, 0, '9af09a', mat='S'); [M.b(-3.2 + s * .15, -3.2 + s * .45, 4.9, 5.4, -.88, -.78, INK, mat='S') for s in (1, -1)]; M.b(2.8, 3.6, 3.2, 5.6, -.6, -.2, 'c9a2ff', mat='N'); M.b(-1.3, 1.3, 4, 7.2, -.05, .12, INK, mat='S'); [M.b(-1 + i * .34, -.8 + i * .34, 4.3, 4.3 + h, -.1, -.02, AG, mat='N') for i, h in enumerate((1, 2.2, 1.5, 2.6, .8, 1.9))]; M.b(-4.8, 4.8, 8.4, 8.55, -.05, .12, AG, mat='N')
@item('AlienRug')
def d5(M): rug(M, '2c3a48', '5a7288', '8ae0a0', AG)
