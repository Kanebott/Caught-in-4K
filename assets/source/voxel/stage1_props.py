"""Props of the first five moments."""
import math
from kit import Model, shade
from town import octo, bench, WHITE, INK, IRON
S, TAU = math.sin, math.tau; GOLD = 'ffcf3d'


def park_bench():
    M = bench(); M.name = 'ParkBench'; M.parts = []; M.j = {None: M.j[None]}; W = 'c98442'
    for i, z in enumerate((-.8, -.26, .28)): M.b(-2.7, 2.7, .88, 1.05, z, z + .48, W if i % 2 == 0 else shade(W, .9))
    M.joint('Back', (0, 1.0, .8), rx=-10)
    for i, y in enumerate((1.35, 1.9, 2.45)): M.b(-2.7, 2.7, y, y + .44, .72, .9, W if i % 2 == 0 else shade(W, .9), 'Back')
    for x in (-2.2, 2.2):
        M.b(x - .16, x + .16, .72, .9, -.85, .85, IRON); M.b(x - .14, x + .14, 0, .75, -.78, -.52, IRON); M.b(x - .14, x + .14, 0, .75, .5, .78, IRON); M.b(x - .12, x + .12, .85, 2.8, .88, 1.02, IRON, 'Back')
        M.b(x - .2, x + .2, 0, .12, -1.0, .95, IRON); M.b(x - .16, x + .16, 1.55, 1.7, -.8, .85, IRON); M.b(x - .12, x + .12, 1.0, 1.6, -.76, -.56, IRON)
    M.b(-1.95, -1.1, 1.05, 1.62, -.5, .1, 'd9b382'); M.b(-1.85, -1.2, 1.6, 1.75, -.42, .02, 'c49a66'); M.b(-1.7, -1.35, 1.2, 1.45, -.54, -.48, 'e8453c', mat='S'); return M      # lunch bag


def ring_box():
    M = Model('RingBox'); R = 'c22b4f'
    M.b(-.36, .36, 0, .36, -.36, .36, R); M.b(-.3, .3, .34, .4, -.3, .3, 'fff1d6'); M.joint('Lid', (0, .36, .36), rx=-12); M.b(-.36, .36, .36, .98, .3, .44, 'e0406a', 'Lid'); M.b(-.29, .29, .42, .9, .24, .32, 'fff1d6', 'Lid')
    M.b(-.17, .17, .38, .46, -.06, .06, GOLD, mat='S'); M.m(.13, .2, .42, .66, -.06, .06, GOLD, mat='S'); M.b(-.17, .17, .62, .7, -.06, .06, GOLD, mat='S')
    M.b(-.2, .2, .74, .92, -.2, .2, '9ff4ff', mat='N'); M.b(-.13, .13, .9, .99, -.13, .13, WHITE, mat='N'); M.b(-.1, .1, .66, .76, -.1, .1, '5fd8f5', mat='N'); return M


def revolving_door():                                          # turns as one piece: four glass wings, brass shaft, round canopy with a star band
    M = Model('RevolvingDoor', 'big'); B, BD, G = 'e0a92e', 'a8761a', 'a9e3f5'
    octo(M, 4, 0, .16, '3a3f4d'); octo(M, 3.7, .1, .2, '6a2436'); octo(M, 4, 7.3, 8.1, '8a2740'); octo(M, 4.15, 7.55, 7.75, B); octo(M, 3.4, 8.1, 8.5, '6a2436'); octo(M, 1.4, 8.5, 8.9, B)
    M.b(-.3, .3, .15, 7.4, -.3, .3, B)
    for s in (1, -1):
        M.b(.3 * s, 3.45 * s, .5, 7.0, -.06, .06, G, mat='G', tr=.45); M.b(3.4 * s, 3.65 * s, .2, 7.35, -.14, .14, BD); M.b(.3 * s, 3.5 * s, .2, .55, -.13, .13, BD); M.b(.3 * s, 3.5 * s, 6.95, 7.3, -.13, .13, BD); M.b(.9 * s, 3.0 * s, 3.2, 3.45, -.2, .2, B, mat='S')
        M.b(-.06, .06, .5, 7.0, .3 * s, 3.45 * s, G, mat='G', tr=.45); M.b(-.14, .14, .2, 7.35, 3.4 * s, 3.65 * s, BD); M.b(-.13, .13, .2, .55, .3 * s, 3.5 * s, BD); M.b(-.13, .13, 6.95, 7.3, .3 * s, 3.5 * s, BD); M.b(-.2, .2, 3.2, 3.45, .9 * s, 3.0 * s, B, mat='S')
    return M


def cake_table():                                              # exactly 3 high: the cake stands on it
    M = Model('CakeTable'); W, P = 'fdfdf8', 'ff8fb0'
    M.b(-2, 2, 2.7, 3.0, -2, 2, W); M.b(-1.94, 1.94, 1.75, 2.75, -1.94, 1.94, W)
    for i in range(5):
        x = -1.94 + i * .776
        for a, b in ((x, x + .776),):
            c = P if i % 2 == 0 else W; h = 1.45 if i % 2 == 0 else 1.6
            M.b(a, b, h, 1.8, -1.97, -1.9, c); M.b(a, b, h, 1.8, 1.9, 1.97, c); M.b(-1.97, -1.9, h, 1.8, a, b, c); M.b(1.9, 1.97, h, 1.8, a, b, c)
    M.m(1.4, 1.75, 0, 1.8, -1.75, -1.4, '8a5228'); M.m(1.4, 1.75, 0, 1.8, 1.4, 1.75, '8a5228')
    M.b(-1.0, 1.0, 1.9, 2.5, -2.03, -1.9, '2f7de0'); M.b(-.2, .2, 1.98, 2.42, -2.08, -2.0, GOLD, mat='S'); M.b(-.34, .34, 2.1, 2.3, -2.09, -2.0, GOLD, mat='S'); return M   # blue first-prize ribbon


def prize_cake():
    M = Model('PrizeCake'); P, D, C = 'ff8fb0', 'f0608c', 'fff4dc'
    octo(M, 1.35, 0, .1, 'dfe7f5'); octo(M, 1.15, .1, .78, P); octo(M, 1.2, .62, .84, C); octo(M, .76, .84, 1.4, C); octo(M, .8, 1.26, 1.46, D); octo(M, .4, 1.46, 1.8, P)
    for a in range(8):
        x, z = 1.08 * math.cos(a * TAU / 8), 1.08 * math.sin(a * TAU / 8); M.b(x - .13, x + .13, .42 + .1 * (a % 2), .66, z - .13, z + .13, C); M.b(x * .92 - .11, x * .92 + .11, .82, 1.02, z * .92 - .11, z * .92 + .11, 'e8343c' if a % 2 else GOLD, mat='S')
    M.b(-.18, .18, 1.8, 2.1, -.18, .18, 'e8343c', mat='S'); M.b(-.02, .06, 2.1, 2.36, -.03, .03, '4faf3a', mat='S'); return M


def portal():                                                  # stone ring with cables; the swirl disc turns, the glow comes from VFX_PortalSwirl
    M = Model('Portal', 'big'); K, KD, V, VL, CY = '55507a', '3b3658', '8a3ffc', 'c08bff', '5ff0ff'; cy = 5.2
    M.b(-4.4, 4.4, 0, .5, -1.6, 1.6, KD); M.b(-3.6, 3.6, .5, .9, -1.2, 1.2, K)
    n = 16
    for i in range(n):
        a = i * 360 / n; j = M.joint('r%d' % i, (0, cy, 0), rz=a); big = i % 4 == 0
        M.b(-.98, .98, cy + 3.75, cy + (5.0 if big else 4.75), -.75 if big else -.6, .75 if big else .6, K if i % 2 else KD, j)
        if i % 2 == 0: M.b(-.3, .3, cy + 4.0, cy + 4.5, -.85, -.55, CY if big else VL, j, 'N')
    M.bone('Swirl', (0, cy, 0)); M.b(-2.9, 2.9, cy - 2.9, cy + 2.9, .1, .2, '2a0f5e', 'Swirl', 'S'); M.joint('sq', (0, cy, 0), rz=45, parent='Swirl'); M.b(-2.95, 2.95, cy - 2.95, cy + 2.95, .12, .22, '2a0f5e', 'sq', 'S')
    for arm in range(3):
        for k in range(8):
            r = .35 + k * .45; j = M.joint('s%d_%d' % (arm, k), (0, cy, 0), rz=arm * 120 + k * 27, parent='Swirl'); w = .3 + k * .1; M.b(-w, w, cy + r, cy + r + .3, -.02, .12, (WHITE, 'e6ccff', VL, VL, V, V, '6a2fd0', '4f22a8')[k], j, 'N')
    M.b(-.35, .35, cy - .35, cy + .35, -.05, .12, WHITE, 'Swirl', 'N')
    for s in (1, -1): M.b(3.9 * s, 4.5 * s, .5, 1.6, -1.3, -.7, 'ffc42e'); M.b(4.0 * s, 4.4 * s, .9, 1.3, -1.36, -1.28, CY, mat='N')
    M.rest = {}; spin = lambda v: (lambda t: {'Swirl': (0, 0, v * t)})
    M.clips = dict(idle=(12, True, spin(30)), action=(3, True, spin(120)), payoffA=(1, True, spin(360)), payoffB=(12, True, spin(-30))); return M


ALL = [park_bench, ring_box, revolving_door, cake_table, prize_cake, portal]
