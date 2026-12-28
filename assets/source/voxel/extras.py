"""Detail for the models that are not built from the shared house helpers. Called by make.py after a model is drawn, inside M.fine()."""
import random, zlib
from kit import shade
from fine import pane, flowerbox, pipe, bricks, FLOWERS, CLOTH, WHITE, INK, IRON, GLS, LIT, GOLD, WOOD
EX = {}
def ex(*names): return lambda f: [EX.__setitem__(n, f) for n in names] and f


@ex('ToonHouseA', 'ToonHouseB', 'ToonHouseC', 'ToonHouseD')
def toon(M, R):
    roof = {'A': 'ff5d8f', 'B': 'ff8a1f', 'C': '4fcf6a', 'D': '3fa0e8'}[M.name[-1]]; wall = {'A': 'ffd84a', 'B': '6fd6e8', 'C': 'b48cff', 'D': 'ff9ec4'}[M.name[-1]]; h = {'A': 16, 'B': 18, 'C': 21, 'D': 15}[M.name[-1]]
    M.base = 'Top'
    for i in range(6):                                                                      # candy tiles on the roof
        w = 11 - i * 1.55; y = h + i * 1.35
        for s in (1, -1): [M.b((w - .15) * s, (w + .16) * s, y + .2, y + 1.15, z - .75, z + .75, 'fff4e0' if (i + k) % 3 == 0 else shade(roof, 1.2)) for k, z in enumerate((-6.4, -3.9, -1.4, 1.1, 3.6, 6.1)) if (i + k) % 2]
    [M.b(-10.6 + i * 1.8, -9.5 + i * 1.8, h - .55, h + .1, -9.2, -8.7, 'fff4e0') for i in range(12)]                    # icing under the edge
    [M.b(x - 2.2, x + 2.2, h * .62 - 1.3, h * .62 - .7, -8.1, -7.2, '8a5228') or [M.b(x + d - .35, x + d + .35, h * .62 - .7, h * .62 - .1, -8, -7.3, FLOWERS[(i + (x > 0)) % 5]) for i, d in enumerate((-1.6, -.8, 0, .8, 1.6))] for x in (-4.6, 4.6)]
    M.b(-1, 1, h + 3.4, h + 5.4, -8.9, -8.2, 'fff4e0', mat='S'); M.b(-.6, .6, h + 3, h + 5.8, -8.9, -8.25, 'fff4e0', mat='S'); M.b(-.12, .12, h + 3.4, h + 5.4, -9.05, -8.8, roof); M.b(-.9, .9, h + 4.3, h + 4.5, -9.05, -8.8, roof)
    M.base = 'Bend'; [M.b(x - .3, x + .3, 1.8 + i * 2.1, 2.6 + i * 2.1, -6.7, -6.3, shade(wall, 1.2)) for x in (-7.4, 7.4) for i in range(4)]; [M.b(-1.7, 1.7, 1 + i * 1.7, 1.25 + i * 1.7, -7.5, -7.2, 'b02838' if roof != 'e8343c' else '2f7ab0') for i in range(4)]
    M.b(-.7, .7, 6.1, 7.3, -7.45, -7.2, 'fff2b0', mat='N'); [M.b(x - 1.4, x + 1.4, 4.8, 4.95, -6.85, -6.6, WHITE) or M.b(x - .08, x + .08, 3.4, 6.4, -6.85, -6.6, WHITE) for x in (-5.4, 5.4)]
    [M.b(x - .35, x + .35, 3.3, 3.9, -7.3, -6.6, FLOWERS[int(x * 3) % 5]) for x in (-6.4, -5.4, -4.4, 4.4, 5.4, 6.4)]; M.b(-3, 3, 8.9, 9.4, -8.6, -6.4, roof); M.b(-2.4, 2.4, 9.4, 9.8, -8.2, -6.4, shade(roof, 1.2)); M.b(3, 3.5, 4.9, 6.4, -7.6, -6.9, IRON); M.b(2.95, 3.55, 5.1, 6.1, -7.7, -7, 'fff2b0', mat='N')
    M.base = None; M.b(5, 5.3, 0, 2.6, -9, -8.7, '8a5228'); M.b(4.4, 5.9, 2.5, 3.7, -9.6, -8.2, roof); M.b(4.5, 5.8, 3.6, 4, -9.5, -8.3, shade(roof, 1.2)); M.b(5.9, 6, 3, 4.4, -9, -8.8, 'e8343c')                         # letter box
    [M.b(x - .5, x + .5, .1, .9 + (i % 2) * .3, -8.6, -7.7, '55b84c') or M.b(x - .25, x + .25, .9, 1.7 + (i % 2) * .3, -8.4, -7.9, FLOWERS[i % 5]) for i, x in enumerate((-8.2, -7, -5.8, 7.4, 8.4))]


@ex('NeonTowerA', 'NeonTowerB', 'NeonTowerC')
def neon(M, R):
    a, b, W, D, H = dict(A=('3fe8ff', 'ff4fd0', 12, 11, 84), B=('ff4fd0', '7dff6a', 14, 12, 62), C=('7dff6a', '3fe8ff', 11, 11, 108))[M.name[-1]]; n = int(H / 9); body = '3a4270'
    for i in range(min(n, 5)):
        y = 16 + i * (H - 20) / n; m = 5
        for k in range(m): x = W - (k + .5) * 2 * W / m; M.b(x - .12, x + .12, y, y + 3.6, -D - .36, -D - .1, body); R.random() < .4 and M.b(x + .3, x + 1.9, y + .3, y + R.uniform(1.4, 3), -D - .34, -D - .12, R.choice((a, b, 'c8f4ff', '6a4fd8')), mat='S')
        M.b(-W - .3, W + .3, y - .8, y - .5, -D - .5, D + .3, body); M.b(W * .3, W * .75, y - 2.9, y - 1.1, -D - .9, -D, '232a52'); [M.b(W * .3 + .2, W * .75 - .2, y - 2.7 + j * .5, y - 2.45 + j * .5, -D - 1, -D - .85, body) for j in range(3)]              # vents
        s = 1 if i % 2 else -1; M.b((W + .1) * s, (W + 1.6) * s, y - .4, y + 1.8, -2, 1.4, '4a5388'); M.b((W + 1.6) * s, (W + 1.7) * s, y, y + 1.4, -1.6, .4, '10142a', mat='S'); M.b((W + .1) * s, (W + .5) * s, y + 3.9, y + 4.4, -D + 1, D - 1, a if i % 2 else b, mat='N')
    for x in (-W * .7, -W * .55, W * .85): M.cyl('y', (x, 24, -D - .5), 22, .5, '4a5388')
    [M.b(-W + 2.6 + i * 1.3, -W + 3.4 + i * 1.3, 2, 2.8 + (i * 7 % 5) * .5, -D - 1, -D - .7, (a, b, 'ffd23c', 'c8f4ff')[i % 4], mat='S') for i in range(int((W - 6) / 1.3) + 2)]; M.b(-W + 2, -2.8, 5.4, 5.6, -D - 1, -D - .7, a, mat='N')
    M.b(-1.4, W - 2.2, 10, 11.6, -D - 1.1, -D - .5, '10142a'); M.text(-1.2, W - 2.4, 10.15, 11.45, -D - 1.15, 'OPEN 24H', b, 13); M.b((W - 3.6) / 2 - .7, (W - 3.6) / 2 - .4, 4, 5.4, -D - 1.3, -D - 1, b, mat='N'); M.b(W - 2, W - .8, 3.4, 5.4, -D - .9, -D - .5, body); [M.b(W - 1.8 + (k % 3) * .3, W - 1.6 + (k % 3) * .3, 4.7 - (k // 3) * .35, 4.9 - (k // 3) * .35, -D - 1, -D - .85, a, mat='N') for k in range(9)]
    M.b(-W + .4, -W + 1.6, .1, 3.8, -D - 1.9, -D - .7, 'e8343c'); M.b(-W + .5, -W + 1.3, 1.4, 3.5, -D - 2, -D - 1.8, 'c8f4ff', mat='N'); [M.b(-W + .6 + (k % 2) * .35, -W + .85 + (k % 2) * .35, 1.6 + (k // 2) * .6, 1.95 + (k // 2) * .6, -D - 2.06, -D - 1.95, ('ff8a1f', '4fae6a', '3f7fe8', 'ffd23c')[k % 4], mat='S') for k in range(6)]


@ex('CrookedHouse')
def crooked(M, R):
    M.base = 'L'; B = '6f8a7a'; [M.b(-7.15, 7.15, 2.4 + i * 1.9, 2.55 + i * 1.9, -6.15, 6.15, shade(B, .78)) for i in range(5)]; [M.b(x, x + 1.4, 1.6 + k, 2.3 + k, -6.2, -6, shade(B, 1.2)) for x, k in ((-6.6, 3), (-3.2, 8), (3.4, 9.6), (5.2, 1))]
    M.b(-3, 3, 9.4, 9.9, -7.6, -6, '3a3352'); M.b(-3.6, 3.6, 0, .4, -8.4, -6, '6f678c'); M.b(2.8, 3.2, 5.6, 7, -7.2, -6.4, IRON); M.b(2.7, 3.3, 5.7, 6.6, -7.3, -6.5, 'ffb347', mat='N'); [M.b(-1.8, 1.8, 1.4 + i * 2, 1.6 + i * 2, -6.75, -6.5, '6a4a55') for i in range(4)]; M.b(-.9, .9, 6.2, 7.6, -6.75, -6.55, 'c98ae0', mat='S')
    for x in (4.9, -4.9): M.joint('Pl%d' % x, (x, 5.6, -6.5), rz=18 if x > 0 else -14, parent='L'); M.b(x - 1.9, x + 1.9, 5.3, 5.9, -6.9, -6.5, '8a6f5a', 'Pl%d' % x)
    M.base = 'U'; [M.b(-8.55, 8.55, 14.6 + i * 2, 14.75 + i * 2, -7.15, 7.15, shade(B, .84)) for i in range(5)]
    for x in (-4, 4): M.b(x - 1.5, x + 1.5, 18.6, 18.75, -7.55, -7.3, 'c9c0a8'); M.b(x + (1.9 if x > 0 else -1.9) - .5, x + (1.9 if x > 0 else -1.9) + .5, 15.8, 21.2, -7.35, -7, '3a3352'); [M.b(x + (1.9 if x > 0 else -1.9) - .4, x + (1.9 if x > 0 else -1.9) + .4, 16.2 + j, 16.6 + j, -7.5, -7.3, '5b4f7a') for j in range(5)]
    [M.b(4.4, 7, 25.5 + i * 2.4, 25.8 + i * 2.4, .8, 3.4, '7a6a7c') for i in range(5)]; M.b(-7.4, -7, 23, 24, -8.8, -8.4, '8f84b0'); M.b(-7.9, -6.5, 23.4, 24.2, -9, -8.2, '8f84b0'); M.base = None
    [M.b(x - .7, x + .7, .1, 1.2, z - .7, z + .7, 'ff8a1f') or M.b(x - .15, x + .15, 1.2, 1.6, z - .15, z + .15, '4a7a3a') or M.b(x - .4, x + .4, .4, .8, z - .78, z - .6, 'ffe27a', mat='N') for x, z in ((-5, -8), (5.6, -7.6))]


@ex('HauntedMansion')
def haunted(M, R):
    [M.b(-20.2, 20.2, 3.4 + i * 1.6, 3.55 + i * 1.6, -11.2, 11.2, shade('5b4f7a', .8)) for i in range(5)]; [M.b(-20.2, 20.2, 14 + i * 1.6, 14.15 + i * 1.6, -11.2, 11.2, shade('5b4f7a', .8)) for i in range(6)]; [M.b(x - .3, x + .3, 22.6, 24, -12.4, -11, '8f84b0') for x in range(-19, 16, 2)]
    [M.b(x - .16, x + .16, 1, 3.4, -18.8, -18.4, IRON) or M.b(x - .25, x + .25, 3.4, 3.9, -18.9, -18.3, 'c9a03a') for x in (-7.6, -6, -4.6, 4.6, 6, 7.6)]; [M.b(s * 7.8, s * 4.4, 3, 3.25, -18.8, -18.4, IRON) for s in (1, -1)]; [M.b(-2.3, 2.3, 1 + i * 2.2, 1.3 + i * 2.2, -15.8, -15.5, '5a3a48') for i in range(4)]


@ex('CapeHQ')
def hq(M, R):
    [M.b(x - .25, x + .25, 1.2, 21, -22.3, -21.9, 'c8d4f0') for x in range(-8, 9, 4)]; [M.b(x - 1.6, x + 1.6, 9.2, 12.8, -22.6, -22.3, 'e8f6ff', mat='S') or M.b(x - .1, x + .1, 9, 13, -22.8, -22.3, WHITE) for x in (-10, -6, 6, 10)]; [M.b(-13.6 + i * .5, 13.6 - i * .5, .8 + i * .3, 1.1 + i * .3, -29 + i * 1.2, -24, 'e9e3d4') for i in range(3)]
    [M.b(x - 1.6, x + 1.6, 16.6, 17.2, -24.9, -22.8, GOLD) or M.b(x - 1.7, x + 1.7, .8, 2, -25.2, -22.6, 'e9e3d4') for x in (-9, -4.5, 4.5, 9)]; [M.b(x - 1.3, x + 1.3, 3, 14, -26.05, -25.95, c, mat='S') for x, c in ((-11.6, 'd83a44'), (11.6, '3f7fe8'))]


@ex('Diner')
def diner(M, R):
    W, D = 15, 9; [M.b(x - 1.6, x + 1.6, 3, 4.4, -D - .3, -D - .1, 'e8343c') or M.b(x - 1.3, x + 1.3, 5.6, 5.8, -D - .3, -D - .1, WHITE) for x in (-12.4, -7.5, 7.5, 12.4)]; [M.b(-W - .5, W + .5, y, y + .12, -D - .5, D + .5, WHITE, mat='S') for y in (2.2, 2.6, 8.5, 8.9)]; [M.b(x - .3, x + .3, 10.7, 11.9, -D - 1.15, -D - .9, 'e8343c') for x in range(-14, 15, 2)]
    [M.b(-8.6 + i * 1.9, -8.2 + i * 1.9, 19.3, 19.8, -2.4, -2, 'fff2b0', mat='N') for i in range(10)]; M.b(1.2, 1.6, 4, 5.4, -D - 2.1, -D - 1.8, GOLD); M.b(-2.2, 2.2, 2.4, 2.8, -D - 2, -D - 1.8, 'c9d0da'); M.b(-4.4, -3.4, 0, 3, -D - 2.2, -D - 1.4, '3f7fe8'); M.b(-4.3, -3.5, 1.6, 2.7, -D - 2.3, -D - 2.1, WHITE, mat='S')
    [M.cyl('y', (10.8 + i * 1.3, 14.8, 5), .8, .9, '7a808c') for i in range(2)]; [M.cyl('y', (x, 1.9, -D - 2.6), .3, 1.4, 'e8343c') or M.cyl('y', (x, 1, -D - 2.6), 1.7, .3, 'c9d0da') for x in (-11, -8, 8, 11)]


@ex('LampPost')
def lamp(M, R): M.b(-.55, .55, .7, 1.1, -.55, .55, IRON); M.b(-.36, .36, 1.1, 1.8, -.36, .36, IRON); M.b(-.34, .34, 3.6, 3.8, -.34, .34, GOLD); M.m(.4, 1.35, 5.3, 5.7, -.09, .09, WHITE); M.b(-.3, .3, 1.9, 2.5, -.28, -.2, 'c9d0da', mat='S'); M.m(1.35, 1.5, 6.3, 6.6, -.12, .12, GOLD); M.b(-.3, .3, 7.9, 8.1, -.3, .3, GOLD)
@ex('Hydrant')
def hydrant(M, R): M.m(.95, 1.1, 1.05, 1.4, -.16, .16, 'c98a1e'); [M.b(x - .09, x + .09, .3, .5, z - .09, z + .09, 'c9d0da') for x in (-.5, .5) for z in (-.5, .5)]; M.b(-.12, .12, 1.05, 1.35, -1.05, -.95, 'c98a1e'); M.b(-.5, .5, .6, .75, -.6, .6, 'ff6a5a')
@ex('TrashCan')
def trash(M, R): [M.b(x - .06, x + .06, .3, 2.4, -1, -.9, '2f5c46') for x in (-.7, .7)]; M.b(-.35, .25, 3.1, 3.5, -.2, .4, 'e8453c', mat='S'); M.b(.1, .5, 3.1, 3.7, -.4, 0, WHITE, mat='S'); M.b(-.9, .9, 1.65, 1.75, -1.02, -.9, GOLD); M.b(1, 1.5, 0, .35, .3, .8, 'f0b35a', mat='S')
@ex('TreeRound', 'TreeBlossom', 'TreeTall')
def tree(M, R):
    big = [p for p in M.parts if not p.get('d') and p['mat'] == 'P' and p['s'][0] > 2.2 and p['c'][1] > 4]
    for i in range(38): p = R.choice(big); q = R.choice((.5, .75, 1, 1.35)); s = R.choice((1, -1)); c = p['c']; h = [v / 2 for v in p['s']]; k = R.random(); x, z = (c[0] + h[0] * s, c[2] + R.uniform(-1, 1) * (h[2] - .4)) if k < .5 else (c[0] + R.uniform(-1, 1) * (h[0] - .4), c[2] + h[2] * s); y = c[1] + R.uniform(-.8, .8) * h[1]; M.b(x - q / 2, x + q / 2, y - q / 2, y + q / 2, z - q / 2, z + q / 2, shade(p['col'], R.choice((.84, 1.14, 1.22))))
    M.b(-.75, .75, .4, 1, -.75, .75, '5c3519'); M.b(-1.3, 1.3, .42, .6, -1.3, 1.3, '6b4226'); M.joint('Tb', (0, 4, 0), rz=38); M.b(-.2, .2, 4, 5.8, -.2, .2, '7a4a28', 'Tb'); [M.b(-1.6 * a - .1, -1.6 * a + .1, .45, 1.6, -1.6 * b - .1, -1.6 * b + .1, IRON) for a in (1, -1) for b in (1, -1)]
@ex('Bench')
def bench(M, R): [M.b(x - .07, x + .07, 1.4, 1.48, z - .06, z + .06, 'c9d0da', mat='S') for x in (-2.3, 2.3) for z in (-.55, -.08, .4)]; M.b(-.7, .7, 2.2, 2.55, .4, .52, GOLD, mat='S'); M.b(.6, 1.5, 1.42, 1.5, -.5, .2, 'f4f4f0', mat='S')
@ex('CafeTable')
def cafe(M, R): M.cyl('y', (-.5, 3, .4), .4, .35, 'e8453c'); M.b(-.9, -.2, 2.8, 2.86, .1, .7, WHITE, mat='S'); M.b(.2, 1, 2.8, 2.85, .2, .9, 'fff4e0', mat='S'); M.b(.35, .85, 2.85, 3.1, .35, .75, 'f0b35a'); [M.m(2.9, 3.05, 7, 7.3, z, z + .5, WHITE) for z in (-1, 0, 1)]
@ex('TrafficLight')
def light(M, R): [M.b(x - .7, x + .7, y + .45, y + .6, -1.1, -.7, INK) for x in (-8, -3) for y in (12.8, 11.6, 10.4)]; M.b(-.4, .4, 2.4, 3.2, -.5, -.25, 'ffd23c'); M.b(-.15, .15, 2.6, 2.9, -.6, -.45, 'c9d0da', mat='S'); M.b(-6.6, -4.4, 12.6, 13.4, -.3, -.2, '2f8f5c', mat='S'); M.text(-6.5, -4.5, 12.65, 13.35, -.34, 'MAIN ST', WHITE); M.b(-.3, .3, 13.9, 14.3, -.3, .3, IRON); M.b(-9.4, -9, 13.3, 14, -.25, .25, IRON)
@ex('BusStop')
def bus(M, R): [M.b(x - .08, x + .08, 1.4, 8.6, 1.7, 1.95, '2f7de0') for x in (-3.6, -1.8, 0, 1.8)]; M.b(3.3, 4.9, 4.6, 7.6, 1.4, 1.52, 'ffd23c', mat='S'); M.b(3.6, 4.6, 5.4, 6.8, 1.3, 1.42, WHITE, mat='S'); M.b(-5.2, -4, 3.4, 6.4, 1.6, 1.76, WHITE, mat='S'); [M.b(-5, -4.2, 3.8 + i * .5, 3.95 + i * .5, 1.52, 1.62, INK, mat='S') for i in range(5)]; M.b(-5.8, 5.8, 8.75, 8.95, -2.3, -2.1, 'fff2b0', mat='N'); [M.b(-4.6, 2, 2.3, 2.36, .3 + i * .32, .5 + i * .32, '8a5a30') for i in range(4)]; M.b(-.6, .3, 2.35, 2.75, .6, 1, 'e8d8b8')
@ex('NewsStand')
def news(M, R): [M.b(-3.3 + i * 1.05, -2.45 + i * 1.05, 1.9 - (i % 2) * .1, 2.9, -1.62, -1.4, ('fffaf0', 'e8e0d0')[i % 2], mat='S') or M.b(-3.2 + i * 1.05, -2.6 + i * 1.05, 2.3, 2.7, -1.68, -1.6, ('3fa0e8', 'ff6f9f', 'ffd23c')[i % 3], mat='S') for i in range(6)]; [M.b(-4 + i * 1, -3.4 + i * 1, 7.5, 8, -2.7, -2.5, ('ffd23c', WHITE)[i % 2]) for i in range(8)]; M.b(-3.4, 3.4, 1.1, 1.3, -1.5, -1.4, GOLD); M.b(1.4, 2.4, 3, 3.7, -1, -.3, 'c9d0da', mat='S')
@ex('StallLenses', 'StallSkins', 'StallRare')
def stall(M, R): pass


# plain walls that a street or a court can see: framed windows, few big parts, always there. (half width, half depth, rows, columns, w, h, frame, sides too)
WALLS = dict(BuildingC=(10, 8, (4, 13, 21, 29, 36), (-5, 5), 5, 4.2, 'dfe7f5', 0), FishMarket=(14, 9, (4,), (-8, 0, 8), 5, 5, WHITE, 1), Warehouse=(18, 13, (8,), (-11.7, 0, 11.7), 6, 5, '4a5568', 1), Cottage=(10, 8, (4,), (-5, 5), 4, 4.6, WHITE, 0), Arcade=(13, 11, (5,), (-6.5, 6.5), 7, 6, '3fe8ff', 0), CapeTower=(20, 20, (3,), (-13, -4.4, 4.4, 13), 6, 9, 'f4f8ff', 1))
def walls(M):
    if M.name not in WALLS: return
    W, D, ys, xs, w, h, f, side = WALLS[M.name]
    for y in ys: [M.b(x - w / 2 - .4, x + w / 2 + .4, y - .4, y + h + .4, D, D + .25, f) or M.b(x - w / 2, x + w / 2, y, y + h, D, D + .4, GLS, mat='S') for x in xs]
    if side: [M.m(W, W + .25, ys[0] - .4, ys[0] + h + .4, z - w / 2 - .4, z + w / 2 + .4, f) or M.m(W, W + .4, ys[0], ys[0] + h, z - w / 2, z + w / 2, GLS, mat='S') for z in (-D * .45, D * .45)]


def apply(M):
    walls(M)
    f = EX.get(M.name)
    if f:
        with M.fine(): f(M, random.Random(zlib.crc32(M.name.encode())))
