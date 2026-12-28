"""Everything a paparazzo carries: Gear_<Id>. Cameras stand on their grip with the lens to -Z; lenses reach from z 0 to -Z with their pivot on the axis, so the game can put them on any camera."""
from kit import Model, shade
INK, DARK, MID, STEEL, WHITE, GOLD, RED, BLUE, CY = '1f222b', '2b2f3a', '4a5062', 'b9bfc9', 'f2f4f8', 'ffc42e', 'e8343c', '2f63e8', '8fe6ff'
ALL = []
def item(name, mid=False):
    def deco(fn):
        def make(): M = Model('Gear_' + name); M.whole = .0003; M.mid = mid; fn(M); return M
        make.__name__ = name; ALL.append(make); return make
    return deco
def tube(M, z0, z1, d, col, mat='S', y=0): M.cyl('z', (0, y, -(z0 + z1) / 2), z1 - z0, d, col, mat=mat)


@item('Phone')
def phone(M): M.b(-.44, .44, 0, 1.75, -.07, .07, '2f7de0', mat='S'); M.b(-.4, .4, .05, 1.7, .05, .1, INK, mat='S'); M.b(-.36, .36, .1, 1.65, .08, .115, '1d2c55', mat='N'); [M.b(-.3 + (i % 3) * .22, -.14 + (i % 3) * .22, .95 - (i // 3) * .24, 1.11 - (i // 3) * .24, .1, .125, c, mat='N') for i, c in enumerate(('ff5d8f', 'ffd23c', '7dff6a', '3fe8ff', 'c77dff', 'ff8a3c'))]; M.b(-.3, .3, 1.25, 1.52, .1, .125, WHITE, mat='N'); M.b(-.12, .12, 1.58, 1.62, .1, .125, INK, mat='S'); M.b(.02, .38, 1.25, 1.65, -.13, -.05, INK, mat='S'); [M.cyl('z', (x, y, -.13), .06, .13, CY) for x, y in ((.12, 1.54), (.28, 1.54), (.12, 1.36))]
@item('Handycam')
def handycam(M): M.b(-.4, .4, .1, 1, -.9, .7, STEEL, mat='S'); M.b(-.42, .42, .34, .52, -.92, .72, BLUE, mat='S'); M.cyl('z', (0, .56, -1.05), .5, .74, DARK); M.cyl('z', (0, .56, -1.28), .08, .54, CY); M.b(-.3, .3, 1, 1.18, -.6, .4, DARK, mat='S'); M.b(.38, .55, .15, .9, -.4, .4, '4a3428', mat='Leather'); M.joint('s', (-.4, .5, .3), ry=-35); M.b(-1.2, -.4, .2, .95, .28, .38, DARK, 's', 'S'); M.b(-1.1, -.5, .28, .86, .36, .42, CY, 's', 'N'); M.b(.12, .26, .85, .98, -.95, -.88, 'ff4a4a', mat='N')
@item('Mirrorless')
def mirrorless(M): M.b(-.78, .78, .1, 1.05, -.24, .24, DARK, mat='S'); M.b(-.78, .78, .8, .98, -.26, .26, STEEL, mat='S'); M.b(-.26, .26, 1.03, 1.32, -.24, .22, STEEL, mat='S'); M.b(.5, .84, .1, 1, -.42, .1, INK, mat='Leather'); M.cyl('y', (.62, 1.1, -.2), .1, .18, RED); M.cyl('y', (-.52, 1.1, 0), .12, .3, INK); M.cyl('z', (-.06, .55, -.5), .6, .82, INK); M.cyl('z', (-.06, .55, -.62), .1, .85, GOLD); M.cyl('z', (-.06, .55, -.8), .06, .62, CY); M.b(-.5, .5, .2, .8, .23, .27, '16213c', mat='S'); M.b(-.42, .42, .28, .72, .25, .285, CY, mat='N')
@item('Cinema')
def cinema(M):
    M.b(-.55, .55, .3, 1.55, -.9, .9, DARK, mat='S'); M.b(-.58, .58, .5, .66, -.93, .93, GOLD, mat='S'); M.cyl('z', (0, .95, -1.3), .9, .9, MID); M.cyl('z', (0, .95, -1.5), .12, .96, GOLD); M.b(-.66, .66, .35, 1.55, -2.1, -1.7, INK, mat='S'); M.b(-.42, .42, .62, 1.28, -2.14, -2.06, CY, mat='S'); M.b(-.74, .74, 1.5, 1.62, -2.5, -1.75, INK, mat='S'); [M.b(-.1, .1, 1.5, 2.1, z, z + .2, MID, mat='S') for z in (-.6, .4)]; M.b(-.13, .13, 2.05, 2.28, -.75, .8, '4a3428', mat='Leather')
    M.b(-.95, -.55, 1.1, 1.75, -.5, .3, INK, mat='S'); M.b(-.9, -.6, 1.18, 1.68, .29, .33, CY, mat='N'); M.b(-.35, .35, .5, 1.4, .9, 1.35, MID, mat='S'); [M.cyl('z', (s * .32, .18, -.7), 2.6, .12, STEEL) for s in (1, -1)]; M.b(.55, .62, 1.2, 1.35, -.7, -.5, 'ff4a4a', mat='N')
@item('Broadcast')
def broadcast(M):
    M.b(-.6, .6, .35, 1.7, -1.1, 1.3, '3a4460', mat='S'); M.b(-.63, .63, 1.05, 1.3, -1.12, 1.32, BLUE, mat='S'); M.b(-.5, .5, .1, .4, -.4, .8, '4a3428', mat='Leather'); M.cyl('z', (0, 1, -1.7), 1.3, 1.1, INK); M.cyl('z', (0, 1, -2.45), .4, 1.35, DARK); M.cyl('z', (0, 1, -2.66), .06, 1.1, CY); M.cyl('z', (0, 1, -1.9), .14, 1.2, RED); [M.b(-.1, .1, 1.7, 2.3, z, z + .2, INK, mat='S') for z in (-.7, .6)]; M.b(-.14, .14, 2.2, 2.45, -.9, .9, INK, mat='S')
    M.b(-.42, .42, 2.5, 3.1, -.9, -.4, INK, mat='S'); M.b(-.36, .36, 2.56, 3.04, -.95, -.88, 'fffbe8', mat='N'); M.cyl('z', (.8, 1.9, -.8), 1.4, .34, INK); M.cyl('z', (.8, 1.9, -1.7), .6, .42, MID); M.b(-.55, .55, .5, 1.6, 1.3, 1.9, GOLD, mat='S'); M.b(-.12, .12, 1.6, 3.2, 1.5, 1.7, INK, mat='S'); M.b(-.2, .2, 3.1, 3.4, 1.4, 1.8, 'ff4a4a', mat='N'); M.text(-.55, .55, .5, 1, -1.13, '4K LIVE', WHITE)


@item('LensWide', True)
def wide(M): tube(M, 0, .35, .8, DARK); tube(M, .3, .55, 1, MID); tube(M, .38, .46, 1.03, '2fd0a0'); tube(M, .5, .66, 1.12, INK); tube(M, .62, .7, .9, CY)
@item('LensMacro', True)
def macro(M): tube(M, 0, .4, .84, DARK); tube(M, .2, .3, .9, 'c77dff'); tube(M, .36, .6, 1.02, INK); M.parts.append(dict(M.parts[-1])); M.parts[-1].update(shape='ball', s=[.86, .86, .86], col=CY, c=M.parts[-1]['c'] * 0 + (0, 0, -.42))
@item('LensTele', True)
def tele(M): tube(M, 0, .5, .8, DARK); tube(M, .45, 1.1, .92, WHITE); tube(M, .56, .68, .96, RED); tube(M, 1.05, 1.6, 1.06, DARK); tube(M, 1.2, 1.45, 1.1, MID); tube(M, 1.56, 1.64, .86, CY)
@item('LensSuper', True)
def sup(M): tube(M, 0, .5, .84, DARK); tube(M, .45, 1.5, 1, WHITE); tube(M, .6, .74, 1.05, GOLD); tube(M, 1.45, 2.5, 1.3, WHITE); tube(M, 1.9, 2.04, 1.35, RED); tube(M, 2.45, 3.3, 1.5, INK); tube(M, 3.26, 3.34, 1.3, CY); M.b(-.14, .14, -1.05, -.5, -1.5, -1.1, INK, mat='S'); M.b(-.2, .2, -1.15, -1, -1.9, -.8, INK, mat='S')
@item('Flash')
def flash(M): M.b(-.3, .3, 0, .16, -.3, .3, STEEL, mat='S'); M.b(-.36, .36, .14, 1, -.26, .26, DARK, mat='S'); M.joint('h', (0, 1, 0), rx=12); M.b(-.5, .5, .95, 1.55, -.55, .3, INK, 'h', 'S'); M.b(-.43, .43, 1.02, 1.48, -.61, -.53, 'fffbe8', 'h', 'N'); M.b(-.2, .2, .3, .7, .24, .29, 'ffd23c', mat='N')
@item('NightVision')
def nv(M): M.b(-.6, .6, .1, .7, -.1, .4, '4a5a44', mat='S'); [M.cyl('z', (s * .32, .4, -.45), .9, .48, INK) or M.cyl('z', (s * .32, .4, -.9), .08, .4, '7dff6a', mat='N') or M.cyl('z', (s * .32, .4, .48), .2, .42, INK) for s in (1, -1)]; M.b(-.12, .12, .7, 1, -.1, .3, INK, mat='S'); M.b(-.64, .64, .32, .48, .1, .5, '6b7a5e', mat='S')
def card(name, col, words, gold=False):
    @item(name)
    def f(M): M.b(-.6, .6, 0, 1.25, -.09, .09, col, mat='S'); M.b(-.6, .34, 1.2, 1.6, -.09, .09, col, mat='S'); M.b(.3, .46, 1.2, 1.42, -.09, .09, col, mat='S'); M.b(-.46, .46, .2, 1.05, -.12, -.06, WHITE if not gold else INK, mat='S'); M.text(-.44, .44, .3, .95, -.14, words, INK if not gold else GOLD); [M.b(-.48 + i * .2, -.36 + i * .2, 1.12, 1.52, .05, .11, GOLD, mat='S') for i in range(5)]; M.b(-.62, -.58, .6, .85, -.07, .07, STEEL, mat='S')
for n, c, w, g in (('SDCard1', '5d6673', '8', 0), ('SDCard2', '2f7de0', '32', 0), ('SDCard3', '8a5ac8', '128', 0), ('SDCard4', 'e8343c', '512', 0), ('SDCard5', INK, '4K', 1)): card(n, c, w, g)
def radar(name, col, k, extra):
    @item(name)
    def f(M):
        M.b(-.5 * k, .5 * k, 0, 1.5 * k, -.16, .16, col, mat='S'); M.b(-.42 * k, .42 * k, .55 * k, 1.38 * k, .13, .19, INK, mat='S'); [M.cyl('z', (0, .96 * k, .19 + i * .012), .02, d * k, c, mat='N') for i, (d, c) in enumerate(((.74, '1f7a4a'), (.5, '2fae6a'), (.26, '7dff8a')))]; M.b(.12 * k, .22 * k, 1.1 * k, 1.2 * k, .22, .26, 'ff5a3c', mat='N'); [M.cyl('z', (x * k, .28 * k, .17), .08, .2 * k, c) for x, c in ((-.26, RED), (0, GOLD), (.26, '3fb8d8'))]; M.b(.3 * k, .4 * k, 1.5 * k, 2.3 * k, -.05, .05, INK, mat='S')
        if extra > 0: M.b(-.4 * k, -.3 * k, 1.5 * k, 2.1 * k, -.05, .05, INK, mat='S'); M.b(-.45 * k, -.25 * k, 2.05 * k, 2.2 * k, -.1, .1, RED, mat='N')
        if extra > 1: [M.cyl('z', (0, 2.0 * k, -.02 + i * .07), .08, (1.1 - i * .35) * k, WHITE if i % 2 == 0 else STEEL) for i in range(3)]; M.b(-.54 * k, .54 * k, .02, .1 * k, -.18, .18, GOLD, mat='S')
radar('Radar1', 'ffb52e', 1, 0); radar('Radar2', '3a4460', 1.1, 1); radar('Radar3', 'e6ecf5', 1.25, 2)
@item('Uplink')
def uplink(M): M.b(-.8, .8, 0, 1.3, -.4, .4, DARK, mat='S'); M.b(-.82, .82, .5, .66, -.42, .42, GOLD, mat='S'); M.b(-.5, .5, .75, 1.15, .38, .43, CY, mat='N'); M.b(-.6, -.5, 1.3, 2.6, -.05, .05, INK, mat='S'); M.joint('d', (.2, 1.9, 0), rx=-24); [M.cyl('z', (.2, 2, z), .14, d, c, 'd') for z, d, c in ((-.16, 1.5, WHITE), (-.02, 1.1, 'dfe5ee'), (.1, .6, STEEL))]; M.cyl('z', (.2, 2, -.5), .6, .1, INK, 'd'); M.cyl('z', (.2, 2, -.8), .16, .22, RED, 'd', 'N'); M.b(.1, .3, 1.25, 1.9, -.05, .1, INK, mat='S')


def copter(M, k, col, trim, arms, cam, glow):
    """smooth little camera drone: round hub, tube arms, clear rotor discs"""
    y = .75 * k; M.cyl('z', (0, y, 0), 1.7 * k, .62 * k, col); M.cyl('z', (0, y, -.9 * k), .16 * k, .5 * k, trim); M.cyl('z', (0, y + .08 * k, .86 * k), .1 * k, .4 * k, glow, mat='N'); M.b(-.42 * k, .42 * k, y - .1 * k, y + .06 * k, -.7 * k, .7 * k, trim, mat='S')
    import math
    for i in range(arms):
        a = 45 + i * 360 / arms; dx, dz = math.cos(math.radians(a)), math.sin(math.radians(a)); M.joint('a%d' % i, (0, y, 0), ry=-a); M.cyl('x', (.8 * k, y + .05 * k, 0), 1.6 * k, .14 * k, trim, 'a%d' % i); cx, cz = dx * 1.6 * k, dz * 1.6 * k
        M.cyl('y', (cx, y + .12 * k, cz), .36 * k, .26 * k, INK); M.cyl('y', (cx, y + .34 * k, cz), .04, 1.5 * k, 'dfe9f5', mat='G', tr=.6); M.cyl('y', (cx, y - .1 * k, cz), .08 * k, .2 * k, glow if dz > 0 else '7dff6a', mat='N')
    M.cyl('x', (0, y - .42 * k, -.45 * k), .34 * k, .42 * k, INK); M.cyl('z', (0, y - .42 * k, -.72 * k), .3 * k, .32 * k * cam, DARK); M.cyl('z', (0, y - .42 * k, -.88 * k), .05 * k, .24 * k * cam, CY); [M.cyl('z', (s * .5 * k, .06 * k, 0), 1.3 * k, .1 * k, trim) or M.b(s * .5 * k - .04, s * .5 * k + .04, .06 * k, y - .1 * k, -.05, .05, trim, mat='S') for s in (1, -1)]
@item('Drone')
def drone(M): copter(M, 1.05, WHITE, MID, 4, 1, RED)
@item('DroneScout')
def scout(M): copter(M, 1.05, WHITE, MID, 4, 1, RED)
@item('DronePro')
def pro(M): copter(M, 1.35, INK, GOLD, 4, 1.3, GOLD)
@item('ReconDrone')
def recon(M): copter(M, 1.6, '4a5a6c', 'c9d6e2', 6, 1.6, '7dff8a')
