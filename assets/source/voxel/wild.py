"""The country outside the city: desert with canyon and airfield, snowy mountains, beach. Stepped voxel shapes, real surface materials, few big parts."""
import random
from kit import Model, shade
from bld import new, four, ring, octo, gable, WHITE, INK, IRON, GLS, LIT, GOLD, STONE, WOOD
SANDC, REDS, ICE = ('d98f56', 'c9764a', 'e2a266', 'b9643f'), 'b9643f', 'bfe2f5'
def rnd(n): return random.Random(n)
def rocky(M, R, tiers, cols, mat, cap=None, capm=None, bumps=5):
    """stepped rock: tiers = (half width, half depth, y0, y1); every tier gets ledges and buttresses so no face stays flat"""
    for i, (w, d, y0, y1) in enumerate(tiers):
        c = cols[i % len(cols)]; dx, dz = R.uniform(-.06, .06) * w, R.uniform(-.06, .06) * d; M.b(dx - w, dx + w, y0, y1, dz - d * .72, dz + d * .72, c, mat=mat); M.b(dx - w * .74, dx + w * .74, y0, y1 - .3, dz - d, dz + d, shade(c, .94), mat=mat)
        for k in range(bumps):
            a, s = R.uniform(-.75, .75), R.choice((1, -1)); bw, h = R.uniform(.08, .2) * w, R.uniform(.35, .8) * (y1 - y0)
            if k % 2: M.b(dx + a * w - bw, dx + a * w + bw, y0, y0 + h, dz + s * d * .8, dz + s * (d * .8 + d * .3), shade(c, R.choice((.88, 1.06))), mat=mat)
            else: M.b(dx + s * w * .85, dx + s * w * 1.14, y0, y0 + h, dz + a * d * .7 - bw, dz + a * d * .7 + bw, shade(c, R.choice((.88, 1.06))), mat=mat)
        if cap and y1 > cap[1]: M.b(dx - w - .5, dx + w + .5, y1 - .2, y1 + 1.6, dz - d * .72 - .5, dz + d * .72 + .5, cap[0], mat=capm); M.b(dx - w * .74 - .5, dx + w * .74 + .5, y1 - .2, y1 + 1.5, dz - d - .5, dz + d + .5, cap[0], mat=capm)
        else: M.b(dx - w - .4, dx + w + .4, y1 - (y1 - y0) * .22, y1 - (y1 - y0) * .08, dz - d * .72 - .4, dz + d * .72 + .4, shade(c, 1.12), mat=mat)


def cactus():
    M = new('Cactus', 1); G = '4f9a52'; M.b(-.9, .9, 0, 9, -.9, .9, G, mat='S'); M.b(-.6, .6, 8.9, 9.6, -.6, .6, shade(G, 1.15), mat='S')
    for s, y in ((1, 3.4), (-1, 4.8)): M.b(.8 * s, 3 * s, y, y + 1.2, -.6, .6, shade(G, .92), mat='S'); M.b(1.9 * s, 3.1 * s, y + 1, y + 4, -.6, .6, G, mat='S'); M.b(2.1 * s, 2.9 * s, y + 3.9, y + 4.4, -.4, .4, shade(G, 1.15), mat='S')
    M.b(-.4, .4, 9.5, 10.1, -.4, .4, 'ff6f9f', mat='S'); M.b(-2, 2, 0, .4, -1.8, 1.8, 'cf9a5c', mat='Sand')
    with M.fine(): [M.b(x - .07, x + .07, .3, 8.8, z, z + .1 * (1 if z > 0 else -1), shade(G, .78), mat='S') for x in (-.5, 0, .5) for z in (.9, -.9)]
    return M
def desert_rock():
    M = new('DesertRock'); R = rnd(4); rocky(M, R, ((4.2, 3.4, 0, 3), (3, 2.6, 2.8, 5.4), (1.8, 1.5, 5.2, 7.2)), SANDC, 'Sandstone', bumps=2); return M
def mesa(name, k, seed):
    M = new(name); R = rnd(seed); rocky(M, R, [(w * k, d * k, a * k, b * k) for w, d, a, b in ((74, 56, 0, 18), (62, 46, 17, 36), (55, 40, 35, 52), (50, 35, 51, 66), (47, 32, 65, 78))], SANDC, 'Sandstone', ('e8b070', 70 * k), 'Sand', 7); return M
def mesa_a(): return mesa('MesaA', 1, 11)
def mesa_b(): return mesa('MesaB', .62, 23)
def mesa_arch():                                               # the canyon road runs through it: 84 studs clear
    M = new('MesaArch'); R = rnd(5)
    for s in (1, -1):
        for i, (a, b, y0, y1) in enumerate(((44, 78, 0, 16), (43, 74, 15, 32), (42, 70, 31, 44), (34, 68, 43, 54))): M.b(a * s, b * s, y0, y1, -19 + i, 19 - i, SANDC[i % 4], mat='Sandstone'); M.b((a + 4) * s, (b - 5) * s, y0, y1 - 1, -23 + i, 23 - i, shade(SANDC[i % 4], .92), mat='Sandstone')
        for i in range(4): x = R.uniform(48, 68) * s; M.b(x - 4, x + 4, 0, R.uniform(5, 14), -27, 27, shade(REDS, R.choice((.92, 1.1))), mat='Sandstone')
    M.b(-38, 38, 48, 60, -14, 14, SANDC[0], mat='Sandstone'); M.b(-60, 60, 53, 66, -15, 15, SANDC[2], mat='Sandstone'); M.b(-56, 56, 57, 63, -17, 17, SANDC[1], mat='Sandstone'); M.b(-50, 50, 65, 69, -11, 11, 'e8b070', mat='Sand'); return M
def ranch():
    M = new('DesertHouse'); C = 'e0b48a'; M.b(-13, 13, 0, 11, -9, 9, C, mat='Plaster'); M.b(-13.6, 13.6, 10.4, 12.4, -9.6, 9.6, shade(C, .86), mat='Plaster'); M.b(-7, 11, 11, 19, -5, 8, shade(C, 1.05), mat='Plaster'); M.b(-7.6, 11.6, 18.4, 20, -5.6, 8.6, shade(C, .86), mat='Plaster')
    M.b(-2.4, 2.4, 0, 8.4, -9.4, -9, '3a9a94', mat='WoodPlanks'); M.b(-3, 3, 8.3, 9.1, -10, -9, WOOD, mat='Wood')
    for x, y, z in ((-8.5, 3, -9), (8.5, 3, -9), (-2, 13, -5), (6, 13, -5)): M.b(x - 2.2, x + 2.2, y, y + 4.6, z - .4, z, '5c3519', mat='Wood'); M.b(x - 1.8, x + 1.8, y + .4, y + 4.2, z - .5, z, LIT if x > 6 else GLS, mat='N' if x > 6 else 'S')
    [M.b(x - .35, x + .35, 9.2, 9.9, -11.4, -8.6, WOOD, mat='Wood') for x in range(-12, 13, 4)]; M.b(-13, 13, 6.9, 7.2, -14, -9, 'c9764a', mat='WoodPlanks') if 0 else None; M.b(9, 11.4, 11, 14, -8, -5.6, '3f7a74', mat='Metal'); return M
def pump():
    M = new('DesertGas'); R_ = 'e8453c'; M.b(-16, 16, 0, .5, -14, 14, 'b9b4aa', mat='Concrete'); [M.b(x - .8, x + .8, .4, 14, z - .8, z + .8, WHITE) for x in (-11, 11) for z in (-7,)]; M.b(-17, 17, 14, 16.4, -14, 2, WHITE); M.b(-17.2, 17.2, 14.6, 15.6, -14.2, 2.2, R_); M.text(-10, 10, 14.3, 16.2, -14.3, 'LAST FUEL', WHITE)
    for x in (-6, 6): M.b(x - 2, x + 2, .4, 1, -9.6, -5, 'e6e1d5', mat='Concrete'); M.b(x - 1.1, x + 1.1, .9, 6.2, -8.2, -6.4, R_); M.b(x - .8, x + .8, 3.8, 5.4, -8.35, -6.25, '10172b'); M.b(x - .6, x + .6, 4.2, 5, -8.42, -8.3, '8fe6ff', mat='N')
    M.b(-15, 15, .4, 12, 4, 13.6, 'f0d8b0', mat='Plaster'); M.b(-15.6, 15.6, 11.4, 13, 3.4, 14.2, 'c9764a', mat='Plaster'); M.b(-12, 2, 2.4, 9, 3.6, 4, LIT, mat='N'); M.b(-12.4, 2.4, 2, 2.4, 3.4, 4, INK); M.b(5, 10, .4, 9, 3.6, 4, '3a9a94'); M.m(12.6, 14, 0, 0, 0, 0, WHITE) if 0 else None; return M


# ------------------------------------------------------------------ airfield
def hangar():
    M = new('Hangar'); C = 'c9d3de'; [M.m(30, 32, 0, 18, -26, 26, C, mat='Metal')]; M.b(-32, 32, 0, 18, 24, 26, C, mat='Metal'); M.b(-30, 30, 0, .4, -26, 24, '8f959e', mat='Concrete')
    for i, (w, y) in enumerate(((32, 18), (28.5, 22), (23, 25.4), (15, 28))): M.b(-w, w, y, y + (4, 3.4, 2.6, 1.6)[i], -26.6, 26.6, shade('3f7fc9', 1 - i * .04), mat='Metal') if i == 3 else (M.m(w - 5.6, w, y, y + (4, 3.4, 2.6)[i], -26.6, 26.6, shade('3f7fc9', 1 - i * .04), mat='Metal'), M.b(-w, w, y, y + (4, 3.4, 2.6)[i], 24.4, 26.6, C, mat='Metal'))
    M.b(-32.4, 32.4, 16.4, 18.6, -27.2, -26, 'ffc42e'); M.text(-22, 22, 16.4, 18.5, -27.3, 'SUNSET AIRFIELD', INK); [M.b(x - .5, x + .5, 0, 18, 23.4, 24, shade(C, .8), mat='Metal') for x in range(-24, 25, 12)]
    for x in (-16, 0, 16): M.cyl('y', (x, 22, 0), .6, 3, 'fff2c8', mat='N'); M.light(x, 20, 0, 40)
    M.b(-29, -25, .4, 5, 14, 22, 'e8453c'); M.b(-29, -25, 1.6, 1.8, 13.9, 14, WHITE); M.b(20, 28, .4, 4, 18, 23, '4a5568', mat='DiamondPlate'); return M
def tower():
    M = new('ControlTower'); M.b(-6, 6, 0, 40, -6, 6, 'f0e6d6', mat='Concrete'); four(M, 5.2, 6.6, 0, 40, 5.2, 6.6, 'd8cbb8', mat='Concrete'); [M.b(-6.3, 6.3, y, y + 1.4, -6.3, 6.3, 'e8453c') for y in (12, 25)]; M.b(-9, 9, 39.5, 41.4, -9, 9, 'd8cbb8', mat='Concrete'); M.b(-8, 8, 41.4, 47.4, -8, 8, '9fe4ff', mat='G', tr=.35)
    four(M, 7.4, 8.4, 41.4, 47.6, 7.4, 8.4, WHITE); M.b(-9.6, 9.6, 47.4, 49.4, -9.6, 9.6, WHITE); M.b(-9.8, 9.8, 48, 48.6, -9.8, 9.8, 'e8453c'); M.b(-.3, .3, 49, 60, -.3, .3, IRON); M.b(-.8, .8, 59.6, 61.2, -.8, .8, 'ff4040', mat='N'); M.b(-5, 5, 41.4, 43.8, -4, 4, '3a4460'); M.b(-4.6, 4.6, 43.7, 44.4, -4.2, -2, '3fe8ff', mat='N'); M.b(-2.2, 2.2, 0, 8, -6.5, -6, '3f7fc9'); return M
def barn():
    M = new('Barn'); W, T = 'b83a32', 'f6f0e4'; M.b(-13, 13, 0, 1, -17, 17, '8f8a84', mat='Concrete'); M.b(-12, 12, 1, 13, -16, 16, W, mat='WoodPlanks')
    for i, (w, y, h) in enumerate(((13.4, 13, 2.6), (11.6, 15.6, 2.6), (9.2, 18.2, 2), (6.2, 20.2, 1.6), (2.8, 21.8, 1.2))): M.b(-w, w, y, y + h, -17.2, 17.2, shade('5a4a4c', 1 + i * .05), mat='WoodPlanks'); M.b(-w + .8, w - .8, y, y + h - .1, -17.5, 17.5, shade(W, .92)) if i < 4 else None
    for s in (1, -1): [M.b(min(11.4 * s, 12.5 * s), max(11.4 * s, 12.5 * s), 1, 13, z - .6, z + .6, T) for z in (-15.6, 0, 15.6)]
    for x0, x1 in ((-6, -.2), (.2, 6)): M.b(x0, x1, 1, 11, -16.5, -16, shade(W, .8)); [M.b(x0, x1, y, y + .9, -16.8, -16.3, T) for y in (1, 5.6, 10.1)]; M.b(x0, x0 + .9, 1, 11, -16.8, -16.3, T); M.b(x1 - .9, x1, 1, 11, -16.8, -16.3, T)
    M.b(-2.4, 2.4, 14, 18, -17.9, -17.4, '3a2a28'); M.b(-3, 3, 13.4, 14, -18.2, -17.3, T); M.b(-3, 3, 18, 18.6, -18.2, -17.3, T); [M.b(x, x + 1.8, 14, 15.6, -18, -17.6, 'f0c95a') for x in (-2, .2)]
    M.cyl('y', (18, 11, 6), 22, 9, 'd4d8de', mat='Metal'); [M.cyl('y', (18, y, 6), .8, 9.4, 'a8aeb8', mat='Metal') for y in (4, 11, 18)]; M.cyl('y', (18, 23, 6), 2.4, 7, 'b83a32'); M.cyl('y', (18, 24.8, 6), 1.4, 3.6, 'b83a32'); return M
def jet():
    M = new('PrivateJet'); M.solid = True; W, A = 'f6f8fc', '2f7de0'; M.cyl('z', (0, 6.4, 0), 34, 7, W, mat='S'); M.cyl('z', (0, 6.2, -18.6), 4.4, 5.6, W, mat='S'); M.cyl('z', (0, 6, -21.4), 2, 3.6, W, mat='S'); M.cyl('z', (0, 6.9, 19.4), 6, 5, W, mat='S'); M.cyl('z', (0, 7.3, 23.6), 4, 3, W, mat='S'); M.cyl('z', (0, 6.4, 0), 33.6, 7.06, A, mat='S') if 0 else None
    M.m(3.38, 3.56, 5.2, 5.7, -16, 16, A); M.b(-2.2, 2.2, 7.6, 9.2, -17.9, -16.4, '10172b')
    for s, n in ((1, 'R'), (-1, 'L')): M.joint('W' + n, (3 * s, 5, 2), ry=-22 * s); M.b(2 * s, 24 * s, 4.6, 5.2, -2.5, 4.5, W, 'W' + n); M.b(23.4 * s, 24.2 * s, 5, 8, -.5, 3.6, A, 'W' + n); M.cyl('z', (5.6 * s, 8.4, 15), 8, 3.2, W, mat='S'); M.cyl('z', (5.6 * s, 8.4, 11), .4, 2.6, INK, mat='S'); M.b(1 * s, 8 * s, 15, 15.6, 22, 26, W)
    M.joint('Fin', (0, 9, 22), rx=-24); M.b(-.5, .5, 8, 16, 19.5, 25, A, 'Fin'); [M.m(3.36, 3.6, 7, 8.4, z, z + 1.3, '10172b') for z in range(-12, 11, 3)]
    for x, z in ((0, -14), (4, 4), (-4, 4)): M.b(x - .25, x + .25, 1, 4, z - .25, z + .25, IRON); M.cyl('x', (x, 1, z), 1, 2, '1d1f25')
    return M
def windsock(): M = new('Windsock', 1); M.b(-.25, .25, 0, 14, -.25, .25, WHITE); [M.cyl('x', (1.4 + i * 1.7, 13.2 - i * .12, 0), 1.7, 2.6 - i * .35, ('ff6a3c', WHITE)[i % 2]) for i in range(5)]; M.b(-1.4, 1.4, 0, .6, -1.4, 1.4, 'b9b4aa', mat='Concrete'); return M
def tank():
    M = new('FuelTank'); M.cyl('y', (0, 7, 0), 14, 16, 'e6ebf2', mat='Metal'); M.cyl('y', (0, 14.3, 0), .8, 16.6, 'e8453c', mat='S'); M.cyl('y', (0, 3, 0), .8, 16.4, 'e8453c', mat='S'); M.b(-3, 3, 8, 11, -8.4, -7.6, WHITE); M.text(-3, 3, 8, 11, -8.5, 'FUEL', 'e8453c'); [M.b(x - .12, x + .12, 0, 15, 8, 8.3, IRON) for x in (-1, 1)]; [M.b(-1, 1, y, y + .2, 8, 8.3, IRON) for y in range(1, 15, 2)]; return M


# ------------------------------------------------------------------ snow
ROCKC = ('6f7a8a', '7d8898', '626d7c', '8794a5')
def peak(name, k, seed):
    """a mountain out of rock columns: high in the middle, ridges running down, snow lying on every step above the tree line"""
    M = new(name); R = rnd(seed); n = 11; c = 15 * k; H = 138 * k; tops = [(R.uniform(-1.2, 1.2), R.uniform(-1, 1), 1), (R.uniform(2, 3.4), R.uniform(-2.4, 2.4), .66), (R.uniform(-3.6, -2.2), R.uniform(-2, 2), .74), (R.uniform(-1.6, 1.6), R.uniform(2, 3), .5)]
    h = {}
    for i in range(n):
        for j in range(9):
            x, z = i - (n - 1) / 2, j - 4; v = max(t * (1 - ((abs(x - a) ** 1.25 + abs(z - b) ** 1.25) ** .8) / (6.2 * t ** .55)) for a, b, t in tops) + R.uniform(-.05, .05)
            if v > .05: h[i, j] = max(4 * k, round(v * H / (5 * k)) * 5 * k)
    done = set()
    for (i, j), y in sorted(h.items(), key=lambda q: -q[1]):
        if (i, j) in done: continue
        w = 2 if h.get((i + 1, j)) == y and (i + 1, j) not in done else 1; done.update({(i, j), (i + w - 1, j)}); x0, x1, z0, z1 = (i - n / 2) * c, (i + w - n / 2) * c, (j - 4.5) * c, (j - 3.5) * c; g = shade(ROCKC[(i + j) % 4], R.uniform(.93, 1.06)); near_ = [h.get((i + a, j + b), 0) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        M.b(x0, x1, 0, y, z0, z1, g, mat='Rock')
        if y > 26 * k: o = .6; M.b(x0 - o, x1 + o, y - (2.2 if y < 70 * k else 5) * k, y + 1.4 * k, z0 - o, z1 + o, 'f4f8fd', mat='Snow')
        if y - min(near_) > 24 * k: q = R.uniform(.45, .7) * y; M.b(x0 + c * .2, x1 - c * .2, 0, q, z0 - c * .18, z1 + c * .18, shade(g, .9), mat='Rock'); M.b(x0 + c * .15, x1 - c * .15, q - .2, q + 1.2 * k, z0 - c * .22, z1 + c * .22, 'f4f8fd', mat='Snow') if q > 26 * k else None
    return M
def peak_a(): return peak('SnowPeakA', 1, 3)
def peak_b(): return peak('SnowPeakB', .7, 8)
def snow_pine():
    M = new('SnowPine'); M.b(-.7, .7, 0, 4, -.7, .7, '6a452b', mat='Wood')
    for i, (r, y) in enumerate(((4.2, 3), (3.4, 6), (2.6, 9), (1.7, 12), (.9, 14.6))): M.b(-r, r, y, y + 2.4, -r, r, shade('2f6a55', 1 + i * .06), mat='LeafyGrass'); M.b(-r * .92, r * .92, y + 2.2, y + 2.9, -r * .92, r * .92, 'f4f8fd', mat='Snow')
    with M.fine(): [M.b(s * r - .3, s * r + .3, y + 1.6, y + 2.5, z - .3, z + .3, 'f4f8fd', mat='S') for r, y in ((4.1, 3), (3.3, 6), (2.5, 9)) for s in (1, -1) for z in (-r * .5, r * .5)]
    return M
def ice_rock(): M = new('IceRock'); R = rnd(2); rocky(M, R, ((3.6, 2.8, 0, 2.4), (2.6, 2, 2.2, 4.4)), ROCKC, 'Rock', ('f4f8fd', 3), 'Snow', 2); M.b(-1, 1.6, 2, 6, 1, 2.6, ICE, mat='Ice'); return M
def cabin():
    M = new('LogCabin'); C = '8a5a38'; [M.b(-11, 11, i * 1.6, i * 1.6 + 1.5, -8, 8, shade(C, 1 if i % 2 else .9), mat='Wood') for i in range(6)]; four(M, 10.4, 11.8, 0, 9.8, 7.4, 8.8, shade(C, .75), mat='Wood')
    n = 6
    for i in range(n): w = 13 - i * 2.05; M.b(-w, w, 9.4 + i * 1.3, 10.8 + i * 1.3, -9.6, 9.6, '5c3a26', mat='WoodPlanks'); M.b(-w - .1, w + .1, 10.6 + i * 1.3, 11.3 + i * 1.3, -9.9, 9.9, 'f4f8fd', mat='Snow')
    M.b(-2, 2, 0, 7.4, -8.5, -8, 'b5452f', mat='WoodPlanks'); M.b(1.2, 1.6, 3.4, 4, -8.8, -8.4, GOLD); M.b(6, 9, 8, 21, 2, 5, '7d8898', mat='Cobblestone'); M.b(5.7, 9.3, 20.6, 21.6, 1.7, 5.3, 'f4f8fd', mat='Snow')
    for x in (-7, 7): M.b(x - 2.2, x + 2.2, 2.6, 7, -8.4, -8, 'f3e6d0'); M.b(x - 1.8, x + 1.8, 3, 6.6, -8.5, -8, LIT, mat='N'); M.b(x - .14, x + .14, 3, 6.6, -8.6, -8, 'f3e6d0'); M.b(x - 1.8, x + 1.8, 4.7, 4.95, -8.6, -8, 'f3e6d0')
    M.b(-3.4, 3.4, 0, .5, -11, -8, WOOD, mat='WoodPlanks'); M.light(0, 8.6, -10, 22); return M
def ski_lift():                                                # one pylon; cables reach 60 studs to the next
    M = new('SkiLift'); M.b(-1.4, 1.4, 0, 30, -1.4, 1.4, '4a5568', mat='Metal'); M.b(-2.4, 2.4, 0, 1.6, -2.4, 2.4, 'b9b4aa', mat='Concrete'); M.b(-9, 9, 28.6, 30.2, -.9, .9, 'e8453c', mat='Metal')
    for s in (1, -1):
        M.b(8 * s - .12, 8 * s + .12, 28.2, 28.45, -30, 30, INK); z = 9 * s; M.b(8 * s - .12, 8 * s + .12, 21, 28.3, z - .12, z + .12, IRON); M.b(8 * s - 2.6, 8 * s + 2.6, 17.4, 18, z - 1, z + 1, 'e8453c'); M.b(8 * s - 2.6, 8 * s + 2.6, 18, 21, z + .7 * s, z + 1 * s, 'e8453c'); M.b(8 * s - 2.6, 8 * s + 2.6, 19.4, 19.7, z - 1.2 * s, z - .9 * s, IRON)
    M.b(-9, 9, 30.2, 30.8, -1, 1, 'f4f8fd', mat='Snow'); return M
def snowman():
    M = new('Snowman', 1); [M.b(-r, r, y, y + 2 * r * .92, -r, r, 'f8fbff', mat='Snow') for r, y in ((1.7, 0), (1.25, 2.9), (.9, 5))]; M.b(-1.05, 1.05, 6.5, 6.8, -1.05, 1.05, INK); M.b(-.7, .7, 6.8, 8.1, -.7, .7, INK); M.b(-.72, .72, 6.85, 7.2, -.72, .72, 'e8453c'); M.m(.25, .5, 5.9, 6.15, -1, -.88, INK); M.b(-.15, .15, 5.5, 5.8, -1.9, -.9, 'ff8a2a'); M.b(-1.05, 1.05, 4.7, 5.15, -1.05, 1.05, '2f7de0', mat='Fabric'); M.b(.5, 1, 3.4, 4.9, -1.4, -1.2, '2f7de0', mat='Fabric'); [M.b(-.15, .15, y, y + .3, -1.36, -1.2, INK) for y in (3.3, 4)]; M.m(1.2, 3, 4, 4.25, -.12, .12, '6a452b'); return M
def pond(): M = new('FrozenLake'); octo(M, 34, .02, .25, 'f4f8fd', mat='Snow'); octo(M, 31, .05, .32, ICE, mat='Ice'); [M.b(a, a + 9, .3, .35, b, b + .3, WHITE, mat='S') for a, b in ((-18, -6), (4, 9), (-6, -15), (9, -9))]; return M


# ------------------------------------------------------------------ beach
def beach_palm():
    M = new('PalmTree')
    for i in range(6): M.b(-.75 + i * .42 - i * i * .03, .75 + i * .42 - i * i * .03, i * 2.3, i * 2.3 + 2.4, -.75, .75, '9a6b42' if i % 2 else '86592f', mat='Wood')
    for k, (dx, dz) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        for i in range(3): a, b = i * 2.1, i * 2.1 + 2.5; x0, x1 = sorted((1.7 + dx * a, 1.7 + dx * b)); z0, z1 = sorted((dz * a, dz * b)); w = 1.1 - i * .2; M.b(x0 - (w if dz else 0), x1 + (w if dz else 0), 14.4 - i * .75, 15.1 - i * .75, z0 - (w if dx else 0), z1 + (w if dx else 0), ('3f9a45', '4fb055', '6ccc62')[i], mat='LeafyGrass')
    M.b(.3, 3.1, 14, 15.4, -1.4, 1.4, '4fb055', mat='LeafyGrass'); [M.b(1.7 + x - .45, 1.7 + x + .45, 13, 13.9, z - .45, z + .45, '6a452b') for x, z in ((.9, .5), (-.8, -.6))]; return M
def umbrella(): M = new('BeachUmbrella', 1); M.b(-.12, .12, 0, 7, -.12, .12, WHITE); [M.b(-r, r, 6 + i * .5, 6.55 + i * .5, -r, r, ('ff5d5d', WHITE)[i % 2], mat='Fabric') for i, r in enumerate((3.6, 2.8, 1.9, 1))]; M.b(2, 4.2, .4, .8, -3, 3, 'ffd23c', mat='Fabric'); M.b(2, 4.2, .7, 2, 2.6, 3, 'ffd23c', mat='Fabric'); M.b(-4, -1.8, .05, .16, -3, 3, '3fb8d8', mat='Fabric'); return M
def lifeguard():
    M = new('LifeguardTower'); [M.b(x - .35, x + .35, 0, 9, z - .35, z + .35, WOOD, mat='Wood') for x in (-4, 4) for z in (-3.4, 3.4)]; M.b(-5.4, 5.4, 8.6, 9.2, -6.4, 4.6, 'd8b98a', mat='WoodPlanks'); M.b(-4, 4, 9.2, 15, -2.6, 3.8, 'ff6a4a', mat='WoodPlanks'); M.b(-3, 3, 10.6, 13.6, -2.9, -2.5, '9fe4ff', mat='S'); M.b(-5, 5, 15, 15.8, -4, 4.8, WHITE); M.b(-4, 4, 15.8, 16.4, -3, 3.8, WHITE); M.b(-5.4, 5.4, 11.4, 11.8, -6.4, -6, WHITE); [M.b(x - .2, x + .2, 9, 11.6, -6.4, -6, WHITE) for x in (-5.2, 5.2)]
    [M.b(-1.4, 1.4, y, y + .3, -6.4 - (9 - y) * .5, -5.6 - (9 - y) * .5, WOOD, mat='Wood') for y in range(1, 9, 1)]; M.b(-.15, .15, 16, 21, 0, .3, WHITE); M.b(.1, 3, 19, 21, .05, .2, 'e8453c', mat='Fabric'); return M


ALL = [cactus, desert_rock, mesa_a, mesa_b, mesa_arch, ranch, pump, hangar, tower, barn, jet, windsock, tank, peak_a, peak_b, snow_pine, ice_rock, cabin, ski_lift, snowman, pond, beach_palm, umbrella, lifeguard]
