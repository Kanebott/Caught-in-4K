"""The five crashed universes: Cape City, Toon Town, Monster Wilds, Haunted Side, Neon Future."""
from bld import *
import math

# ================================================================== CAPE CITY: art deco setbacks, gold, white, landmark tops
def cape_tower():
    M = new('CapeTower'); B, T, G = '2f5fd0', 'f4f8ff', '9fe4ff'; y = 0
    for i, (w, h, n) in enumerate(((20, 54, 6), (16, 40, 5), (12, 34, 4), (8, 22, 2))):
        M.b(-w, w, y, y + h, -w, w, B); y0 = y + (17 if i == 0 else 1); floors(M, w, w, y0, y + h - 2, n if i else 5, T, G, (6, 5, 4, 3)[i], (4, 4, 3, 3)[i], lit=((0, 1), (1, 3), (3, 2)), sill=False); ring(M, w, w, y + h - 2, y + h + 1, GOLD, 1); y += h
    M.b(-8, 8, 0, 16, -21.5, -20, T); M.b(-6, 6, 0, 13, -22, -20, GOLD); M.b(-5, 5, .4, 12, -22.2, -20, LIT, mat='N'); M.b(-.3, .3, .4, 12, -22.5, -20, GOLD); ring(M, 20, 20, 14.6, 17, GOLD, 1); M.b(-15, 15, 17.4, 23.4, -21.6, -20, 'd83a44'); M.text(-14, 14, 17.8, 23, -21.7, 'HERO TOWER', WHITE, 22)
    M.b(-5, 5, y, y + 5, -5, 5, T); M.b(-3, 3, y + 5, y + 8, -3, 3, GOLD); M.b(-7, 7, y + 8, y + 22, -1.2, 1.2, 'e8343c'); M.b(-8, 8, y + 10, y + 20, -1, 1, 'e8343c'); star(M, 0, y + 15, -1.2, 6, GOLD); star(M, 0, y + 15, 1.2, 6, GOLD, 1); M.b(-.5, .5, y + 22, y + 34, -.5, .5, GOLD); return M


def cape_hq():
    M = new('CapeHQ'); T, B = 'f4f8ff', 'd83a44'; octo(M, 26, 0, 1.2, STONE); octo(M, 22, 1.2, 22, T); octo(M, 22.4, 9, 13, '8fdcff', mat='S'); octo(M, 22.8, 21, 24, GOLD); octo(M, 23, 1.2, 3, B)
    for i, (r, h) in enumerate(((19, 4), (16.5, 4), (13, 3.4), (8.6, 2.6), (4, 1.6))): y = 24 + (0, 4, 8, 11.4, 14)[i]; octo(M, r, y, y + h + .02, '3f7fe8' if i % 2 else '5b98f5')
    M.b(-1, 1, 39, 46, -1, 1, GOLD); M.b(-3.4, 3.4, 46, 47, -1, 1, GOLD); star(M, 0, 51, 0, 4, 'ffe27a'); star(M, 0, 51, 0, 4, 'ffe27a', 1)
    for x in (-9, -4.5, 4.5, 9): M.cyl('y', (x, 8.5, -24), 15, 2, WHITE, mat='P')
    M.b(-12, 12, 16, 19.4, -26, -20, B); M.text(-11, 11, 16.4, 19, -26.1, 'HERO ACADEMY', WHITE, 22); M.b(-3, 3, 1.2, 11, -22.6, -20, '24407c'); M.b(-.2, .2, 1.2, 11, -22.8, -20, GOLD); M.b(-14, 14, 0, .8, -30, -24, STONE); return M


def cape_block():
    M = new('CapeBlock'); W, D = 13, 12; B, T = '5fa0e8', 'f4f8ff'; M.b(-W, W, 0, 60, -D, D, B); shop(M, W, -D, 'CAPES & CO', B, 'd83a44', 'd83a44', GOLD, font=22); floors(M, W, D, 15, 58, 7, T, nx=4, nz=3, lit=((1, 1), (3, 3), (5, 0))); ring(M, W, D, 58, 61, GOLD, 1)
    M.b(-10, 10, 61, 72, -9, 9, B); floors(M, 10, 9, 62, 71, 1, T, nx=4, nz=2, lit=()); ring(M, 10, 9, 71, 73, GOLD, .8); M.b(-3, 3, 73, 77, -3, 3, T); M.b(-.5, .5, 77, 90, -.5, .5, GOLD); M.b(-1.6, 1.6, 80, 80.8, -1.6, 1.6, GOLD); return M


def cape_block_b():
    M = new('CapeBlockB'); W, D = 15, 11; B, T = 'f0f4fb', 'd83a44'; M.b(-W, W, 0, 40, -D, D, B); shop(M, W, -D, 'SIDEKICK GYM', B, '2f5fd0', '2f5fd0', WHITE, font=22); floors(M, W, D, 15, 38, 4, T, nx=6, nz=3, lit=((0, 0), (2, 4), (3, 2)))
    for i in range(4): ring(M, W - i * 3, D - i * 2, 39 + i * 2.6, 41.7 + i * 2.6, GOLD if i % 2 else T, .6)
    M.b(-4.4, 4.4, 49, 60, -.8, .8, '2f5fd0'); M.b(-5, 5, 51, 58, -.7, .7, '2f5fd0'); M.b(-1, 1, 51.4, 57.6, -1.1, 1.1, GOLD); M.b(-3, 3, 53.5, 55.5, -1.1, 1.1, GOLD); return M


def hero_statue():
    M = new('HeroStatue'); G, GD = 'f0b83a', 'c88a1e'; octo(M, 7, 0, 1, STONE); octo(M, 5.6, 1, 2, 'e9e3d4'); M.b(-3.4, 3.4, 2, 9, -3.4, 3.4, 'e9e3d4'); ring(M, 3.4, 3.4, 8.4, 9.6, STONE, .6); M.text(-3, 3, 4, 7.4, -3.5, 'THE FIRST HERO', '8a6a1c', 22)
    M.m(.3, 1.6, 9.6, 14.6, -.9, .9, G); M.m(.2, 1.8, 9.6, 10.6, -1.6, 1, GD); M.b(-1.8, 1.8, 14.4, 15.6, -1, 1, GD); M.b(-2.2, 2.2, 15.4, 20, -1.2, 1.2, G); star(M, 0, 18, -1.2, 1.2, 'ffe27a'); M.b(-1.3, 1.3, 20.2, 23.2, -1.2, 1.2, G); M.b(-1.4, 1.4, 22.6, 23.8, -1.3, 1.3, GD)
    M.joint('Up', (2.6, 19.4, 0), rz=-12); M.b(2.2, 3.4, 19, 26, -.7, .7, G, 'Up'); M.b(2.1, 3.5, 25.6, 27.2, -.8, .8, GD, 'Up'); M.joint('Dn', (-2.6, 19.4, 0), rz=-40); M.b(-3.4, -2.2, 14.6, 20, -.7, .7, G, 'Dn'); M.joint('Cp', (0, 20, 1.2), rx=-14); M.b(-2.6, 2.6, 10.4, 20, 1.2, 1.8, GD, 'Cp'); M.b(-3.2, 3.2, 9.6, 12, 1.3, 2, GD, 'Cp'); return M


def beacon():
    M = new('HeroBeacon'); octo(M, 3, 0, .8, IRON); M.b(-1, 1, .8, 3, -1, 1, IRON); M.m(2, 2.5, 2, 5.4, -.4, .4, IRON); M.b(-2.5, 2.5, 2, 2.6, -.4, .4, IRON); M.joint('H', (0, 4.6, 0), rx=-48); M.cyl('z', (0, 4.6, 0), 4, 3.8, '3a4668', 'H', 'P'); M.cyl('z', (0, 4.6, -2.1), .4, 4.3, GOLD, 'H'); M.cyl('z', (0, 4.6, -2.3), .2, 3.5, 'fff6c8', 'H', 'N'); return M


# ================================================================== TOON TOWN: wonky, bright, faces on the houses
def toon_house(name, wall, roof_, trim, tilt, face_=True, h=16):
    M = new(name); M.joint('Bend', (0, 0, 0), rz=tilt); M.b(-9.4, 9.4, 0, 1.4, -7.4, 7.4, shade(wall, .6)); M.base = 'Bend'; M.b(-8, 8, .6, h * .6, -6.4, 6.4, wall)
    M.joint('Top', (0, h * .55, 0), rz=-tilt * 2.4); M.base = 'Top'; M.b(-9, 9, h * .55, h, -7.2, 7.2, shade(wall, 1.12)); M.b(-9.3, 9.3, h * .55 - .3, h * .55 + .5, -7.5, 7.5, trim)
    n = 7
    for i in range(n): w = 11 - i * 1.55; M.b(-w, w, h + i * 1.35, h + i * 1.35 + 1.4, -9 + i * .3, 9 - i * .3, roof_ if i % 2 else shade(roof_, .84))
    M.joint('Ch', (5, h + 2, 2), rz=-16, parent='Top'); M.b(4, 6.4, h, h + 9, 1, 3.4, trim, 'Ch'); M.b(3.6, 6.8, h + 8.6, h + 10, .6, 3.8, shade(trim, .8), 'Ch')
    for x in (-4.6, 4.6):
        M.b(x - 2, x + 2, h * .62, h * .62 + 4.6, -7.5, -7.1, WHITE, mat='S'); M.b(x - 1.6, x + 1.6, h * .62 - .5, h * .62 + 5.1, -7.45, -7.1, WHITE, mat='S')
        if face_: M.b(x - .9, x + .5, h * .62 + .5, h * .62 + 3.2, -7.7, -7.3, INK, mat='S'); M.b(x - .7, x - .1, h * .62 + 2.1, h * .62 + 2.8, -7.8, -7.6, WHITE, mat='S')
        else: M.b(x - .2, x + .2, h * .62, h * .62 + 4.6, -7.7, -7.3, trim)
        M.joint('Lid%d' % (x > 0), (x, h * .62 + 5.2, -7.2), rz=-10 if x > 0 else 10); M.b(x - 2.6, x + 2.6, h * .62 + 4.8, h * .62 + 5.8, -8, -7.1, roof_, 'Lid%d' % (x > 0))
    M.base = 'Bend'; M.b(-2.8, 2.8, 0, 8.4, -7, -6.2, trim); M.b(-2.2, 2.2, .4, 8.9, -7.05, -6.2, trim); M.b(-2.1, 2.1, .4, 7.9, -7.3, -6.2, 'e8343c' if roof_ != 'e8343c' else '3fa0e8'); M.b(1.1, 1.6, 3.6, 4.2, -7.7, -7.2, GOLD, mat='S')
    M.b(-3.4, 3.4, 0, .5, -9.4, -7, STONE); [M.b(x - 1.4, x + 1.4, 3.4, 6.4, -6.7, -6.3, 'fff2b0', mat='N') for x in (-5.4, 5.4)]; [M.b(x - 1.8, x + 1.8, 2.7, 3.4, -7.3, -6.3, trim) for x in (-5.4, 5.4)]; return M
def toon_a(): return toon_house('ToonHouseA', 'ffd84a', 'ff5d8f', 'fff4e0', 4)
def toon_b(): return toon_house('ToonHouseB', '6fd6e8', 'ff8a1f', 'fff4e0', -5, h=18)
def toon_c(): return toon_house('ToonHouseC', 'b48cff', '4fcf6a', 'fff4e0', 3.4, h=21)
def toon_d(): return toon_house('ToonHouseD', 'ff9ec4', '3fa0e8', 'ffffff', -3, False, 15)


def cupcake():
    M = new('CupcakeShop'); P, F = 'ff8fb8', 'fff0d8'
    for i in range(4): octo(M, 9 + i * .9, .5 + i * 3, 3.6 + i * 3, 'e89a4a' if i % 2 else 'd97f38')
    for i, r in enumerate((13.5, 13, 11, 8.4, 5.4, 2.8)): octo(M, r, 12.4 + i * 2.7, 15.2 + i * 2.7, P if i % 2 == 0 else shade(P, 1.12))
    octo(M, 2.2, 28.4, 32, 'e8343c'); M.b(-.3, .3, 32, 35, -.3, .3, '4faf3a'); M.b(.2, 2.6, 33.6, 34.6, -.6, .6, '4faf3a')
    for x, y, z, c in ((-8, 18, -8.6, 'ffd23c'), (2, 17.4, -12, '6fd6e8'), (8, 18.4, -8, '7ed348'), (-3, 22.6, -8.6, 'ffffff'), (5, 24, -5.6, 'ffd23c'), (-10, 16, 5, '7ed348'), (11, 17, 3, 'ffd23c')): M.b(x - .9, x + .9, y - .4, y + .4, z - .5, z + .5, c)
    M.b(-3, 3, 0, 9, -11, -8, F); M.b(-2.3, 2.3, .4, 8.2, -11.3, -8, 'c2506e'); M.b(1.2, 1.7, 3.6, 4.3, -11.7, -11, GOLD, mat='S'); M.b(-6.6, 6.6, 9.4, 12.6, -13.6, -11, 'c2506e'); M.text(-6.2, 6.2, 9.8, 12.3, -13.7, 'SWEET BOOM', WHITE, 32); [M.b(x - 1.4, x + 1.4, 3.6, 7, -10.4, -8, LIT, mat='N') for x in (-5.4, 5.4)]; return M


def toon_theater():
    M = new('ToonTheater'); B, R = 'ff6b5a', '6a35b8'; M.b(-17, 17, 0, 22, -11, 11, B); ring(M, 17, 11, 0, 1.6, '8a2f3a', .6); M.b(-13, 13, 1.6, 17, -11.6, -11, '3a1f6b')
    for i in range(5): M.m(13 - i * 1.5, 11.5 - i * 1.5, 1.6 + i * 2.2, 17, -12.6 + i * .15, -11.4, 'd8343c' if i % 2 else 'b02530')
    M.b(-4, 4, 1.6, 11, -12, -11, LIT, mat='N'); M.b(-14, 14, 14.6, 17.2, -13, -11, 'd8343c'); ring(M, 17, 11, 21, 23, 'ffd23c', .8)
    for i in range(5): M.b(-15 + i * 3.2, 15 - i * 3.2, 23 + i * 2.2, 25.24 + i * 2.2, -8, -4, 'ffd23c' if i % 2 else 'ff9a3c')
    for s in (1, -1): M.cyl('z', (4.4 * s, 28, -8.2), .6, 6, WHITE); M.cyl('z', (4 * s, 27.4, -8.6), .5, 2.8, INK)                  # googly eyes
    M.text(-10, 10, 17.6, 20.8, -11.3, 'GIGGLE THEATER', 'fff2b0', 32); M.b(-15, 15, 0, .8, -15, -11, 'c22b4f'); return M


def lolly_tree():
    M = new('LollyTree'); octo(M, 1.4, 0, .6, 'fff4e0')
    for i in range(6): M.b(-.6, .6, .5 + i * 1.6, 2.1 + i * 1.6, -.6, .6, WHITE if i % 2 else 'ff5d8f')
    for r, c in ((4.6, 'ff5d8f'), (3.5, 'fff4e0'), (2.4, 'ff5d8f'), (1.2, 'fff4e0')): M.cyl('z', (0, 13.4, 0), 1.6 + (4.6 - r) * .24, r * 2, c, mat='P')
    return M
def toon_tree():
    M = new('ToonTree'); M.joint('A', (0, 0, 0), rz=8); M.b(-.9, .9, 0, 5, -.9, .9, 'a8623c', 'A'); M.joint('B', (0, 5, 0), rz=-14, parent='A'); M.b(-.7, .7, 4.6, 9, -.7, .7, 'a8623c', 'B'); C = '4fd6a0'
    for r, y, h in ((3.4, 7.6, 2), (4.4, 9.4, 3), (3.8, 12.2, 2.4), (2.4, 14.4, 1.6)): M.b(-r, r, y, y + h, -r * .75, r * .75, C, 'B'); M.b(-r * .75, r * .75, y + .1, y + h - .1, -r, r, shade(C, 1.12), 'B')
    M.b(-2, -1, 11, 12.4, -4.7, -4.2, INK, 'B', 'S'); M.b(1, 2, 11, 12.4, -4.7, -4.2, INK, 'B', 'S'); M.b(-1, 1, 9.8, 10.3, -4.7, -4.2, INK, 'B', 'S'); return M
def mushroom():
    M = new('Mushroom'); octo(M, 1.7, 0, 5.6, 'fff0d8'); octo(M, 4.8, 5, 6.4, 'd8343c'); octo(M, 4.4, 6.4, 8, 'e8453c'); octo(M, 3, 8, 9.2, 'f25a50')
    for x, y, z in ((-2, 7, -4.2), (2.2, 6.6, -4.4), (0, 9, -1.6), (3.6, 7, 2), (-3.6, 7.2, 1.6), (1.6, 9.1, 1.4)): M.b(x - .7, x + .7, y - .4, y + .6, z - .7, z + .7, WHITE)
    M.m(.4, .9, 2.6, 3.8, -1.85, -1.6, INK, mat='S'); return M
def toon_car():
    from vehicles import wheels
    M = new('ToonCar'); C = '4fcf6a'; M.b(-2.8, 2.8, 1.2, 3.4, -4, 4, C); M.b(-2.4, 2.4, 3, 4, -3.6, 3.4, shade(C, 1.15)); M.b(-2.2, 2.2, 4, 7, -1.2, 2.8, 'c9f0ff', mat='S'); M.b(-2.5, 2.5, 6.8, 7.6, -1.6, 3.2, C); M.b(-1.8, 1.8, 7.6, 8.2, -1, 2.6, C)
    for s in (1, -1): M.cyl('z', (1.4 * s, 3.4, -4.1), .5, 2.2, WHITE); M.cyl('z', (1.2 * s, 3.3, -4.4), .3, 1, INK)
    M.b(-1.6, 1.6, 1.5, 2.1, -4.3, -4, WHITE, mat='S'); M.b(-2.9, 2.9, .9, 1.4, -4.4, 4.3, 'ffd23c'); wheels(M, 2.4, 'ffd23c', (-2.6, 2.6)); return M
def ice_cream():
    M = new('GiantIceCream'); 
    for i in range(7): octo(M, .8 + i * .75, 1 + i * 2, 3.05 + i * 2, 'e8a85a' if i % 2 else 'd08f42')
    octo(M, 4, 0, 1, 'fff4e0'); octo(M, 6.2, 14.6, 17, 'ff9ec4'); octo(M, 5.8, 17, 20, 'ffb3d2'); octo(M, 4.4, 20, 22.4, 'fff4dc'); octo(M, 3.6, 22.4, 25, 'fffaf0'); octo(M, 1.4, 25, 27, 'e8343c'); M.joint('W', (3, 22, 0), rz=-24); M.b(2.6, 3.8, 21, 29, -.6, .6, 'c98442', 'W'); return M


# ================================================================== MONSTER WILDS
def giant_tree():
    M = new('GiantTree'); B, BD = '6b4a2e', '513520'; G = ('1f6b34', '2b8440', '3da24f', '5cbf5f')
    octo(M, 5, 0, 14, B); octo(M, 4, 14, 44, B); [M.b(-.8 + a, .8 + a, 0, 40, -5.4 + b, -4 + b, BD) for a, b in ((-2, .3), (1.6, .2))]
    for r in range(6): M.joint('R%d' % r, (0, 0, 0), ry=r * 60 + 15); M.b(-1.6, 1.6, 0, 5, 3, 7, BD, 'R%d' % r); M.b(-1.2, 1.2, 0, 2.4, 6, 11, B, 'R%d' % r)
    for x, y, z, r, h, t in ((0, 36, 0, 17, 6, 0), (-9, 42, 5, 13, 6, 1), (10, 41, -4, 13, 7, 1), (0, 47, 0, 15, 7, 2), (3, 54, 3, 10, 5, 3), (-12, 32, -10, 8, 5, 0), (13, 34, 9, 8, 4, 0)): M.b(x - r, x + r, y, y + h, z - r * .74, z + r * .74, G[t]); M.b(x - r * .74, x + r * .74, y + .2, y + h - .2, z - r, z + r, shade(G[t], 1.06))
    for x, z, l in ((8, -14, 18), (-10, -13, 14), (14, 5, 20), (-15, 4, 16), (2, 15, 15)): M.b(x - .35, x + .35, 38 - l, 38, z - .35, z + .35, '4faf4a'); M.b(x - .8, x + .8, 38 - l, 39.5 - l, z - .8, z + .8, '7ed348')
    octo(M, 6.4, 22, 23, WOOD); M.b(-3, 3, 23, 27, 4, 5, WOOD); return M
def palm():
    M = new('JungleTree'); y = 0
    for i in range(6): M.b(-1 + i * .5, 1 + i * .5, y, y + 3.1, -1, 1, ('8a5c34', '7a4f2c')[i % 2]); y += 3
    for r in range(7): M.joint('L%d' % r, (2.8, 18, 0), ry=r * 51.4, rx=0); M.joint('D%d' % r, (2.8, 18, 0), rx=-14, parent='L%d' % r); M.b(1.6, 4, 17.6, 18.2, -7, 0, '3da24f', 'D%d' % r); M.joint('E%d' % r, (2.8, 18, -7), rx=-38, parent='D%d' % r); M.b(1.9, 3.7, 17.6, 18.1, -11, -6.8, '5cbf5f', 'E%d' % r)
    M.b(1.6, 2.8, 16.6, 17.8, -1.6, -.4, '6b4226'); M.b(3, 4.2, 16.4, 17.6, -1, .2, '6b4226'); return M
def fern():
    M = new('Fern')
    for r in range(6): M.joint('F%d' % r, (0, .4, 0), ry=r * 60); M.joint('G%d' % r, (0, .4, 0), rx=34, parent='F%d' % r); M.b(-.7, .7, .3, .6, -3.4, 0, '3da24f' if r % 2 else '5cbf5f', 'G%d' % r); M.b(-.4, .4, .3, .62, -4.4, -3.2, '7ed348', 'G%d' % r)
    return M
def glow_shroom():
    M = new('GlowShrooms')
    for x, z, h, r, c in ((0, 0, 7, 3.4, '7a5cff'), (3.4, 1.6, 4, 2, '3fc8d8'), (-3, 1, 3, 1.7, 'ff6fc0')): M.b(x - .6, x + .6, 0, h, z - .6, z + .6, 'e6dcff'); M.b(x - r, x + r, h, h + r * .4, z - r * .7, z + r * .7, c); M.b(x - r * .7, x + r * .7, h, h + r * .4, z - r, z + r, c); M.b(x - r * .7, x + r * .7, h + r * .4, h + r * .75, z - r * .6, z + r * .6, shade(c, 1.2)); M.b(x - r * .62, x + r * .62, h - .2, h, z - r * .62, z + r * .62, 'c8fff4', mat='N')
    return M
def rib_cage():
    M = new('RibCage'); C = 'efe6cc'; M.b(-1, 1, 14, 16, -20, 20, C)
    for i in range(6):
        z = -17 + i * 6.8; k = 1 - abs(i - 2.5) * .1
        for s in (1, -1): M.b(1 * s, 6 * k * s, 14, 15.4, z - .8, z + .8, C); M.b(5 * k * s, 8 * k * s, 11, 14.6, z - .8, z + .8, C); M.b(7 * k * s, 8.6 * k * s, 4, 11.4, z - .8, z + .8, C); M.b(5.6 * k * s, 7.8 * k * s, 0, 4.6, z - .8, z + .8, shade(C, .9))
    M.b(-4, 4, 3, 11, -33, -25, C); M.b(-3.4, 3.4, 1, 4, -36, -27, C); M.b(-4.4, 4.4, 9.4, 12.6, -31, -24, C); M.m(1.4, 3.2, 6, 9, -33.2, -32, INK, mat='S'); M.b(-1, 1, 11, 14.6, -25, -19, C); [M.b(x - .3, x + .3, 0, 1.4, -35.8, -35, WHITE) for x in (-2.6, -1.3, 0, 1.3, 2.6)]; return M
def volcano():
    M = new('Volcano'); C = ('5a4038', '4a332d', '6b4c42')
    for i, r in enumerate((52, 46, 40, 34, 28, 22.5, 18, 14)): octo(M, r, i * 7, i * 7 + 7.1, C[i % 3], .5)
    octo(M, 10, 55.8, 56.6, 'ff7a1f', mat='N')
    for a, top in ((0, 7), (1, 6), (2, 7)):                       # lava rivers run down the steps
        for i in range(top + 1): r = (52, 46, 40, 34, 28, 22.5, 18, 14)[i]; w = 2.2 + (7 - i) * .3; x = (-6, 8, 0)[a] * (1 - i / 9); M.b(x - w, x + w, i * 7, i * 7 + 7.3, *((-r - .4, -r + 4) if a < 2 else (r - 4, r + .4)), 'ff8a2a')
    for x, y, z in ((30, 14, -30), (-34, 14, 20), (20, 28, 22), (-20, 35, -14)): M.b(x - 4, x + 4, y - 1, y + 4, z - 4, z + 4, '6b4c42')
    return M
def nest():
    M = new('MonsterNest'); octo(M, 9, 0, 2, '7a5530'); octo(M, 9.6, 2, 3.4, '8f6638'); octo(M, 7.4, 3.3, 3.5, 'c9a56a')
    for x, z, c in ((-3, 0, '7ed3c8'), (2.6, -2.4, 'c89cff'), (2, 3, 'ffb35a')): octo_at(M, x, z, 2, 3, 5, c); octo_at(M, x, z, 1.6, 5, 7.4, shade(c, 1.1)); octo_at(M, x, z, .9, 7.4, 8.4, shade(c, 1.2)); M.b(x - 1.2, x - .4, 5, 6, z - 2, z - 1.4, WHITE)
    for a in range(8): M.joint('T%d' % a, (0, 2.6, 0), ry=a * 45 + 10); M.b(-3, 4, 3, 3.6, -9.8, -9, '5c3c1e', 'T%d' % a)
    return M
def octo_at(M, x, z, r, y0, y1, c, **k): M.b(x - r, x + r, y0, y1, z - r * .62, z + r * .62, c, **k); M.b(x - r * .62, x + r * .62, y0, y1, z - r, z + r, c, **k)
def ruin_arch():
    M = new('RuinArch'); S, SD, G = '9aa08c', '7d8472', '4faf4a'; M.m(7, 11, 0, 18, -2.4, 2.4, S); M.m(6.4, 11.6, 0, 2.4, -3, 3, SD); M.m(6.6, 11.4, 15, 17, -2.8, 2.8, SD); M.b(-12.5, 12.5, 18, 22, -2.6, 2.6, S); M.b(-10, 10, 22, 24, -2.2, 2.2, SD); M.b(-4, 4, 24, 29, -2, 2, S); M.m(1, 2.6, 25.8, 27.6, -2.2, -1.9, '7ef0c8', mat='N'); M.b(-2, 2, 24.6, 25.2, -2.2, -1.9, INK, mat='S')
    M.b(-12.6, -4, 21.6, 22.6, -2.8, 2.8, G); M.b(8, 12, 21.8, 22.4, -2.8, 1, G); M.b(-11.8, -10, 12, 22, -2.8, -2.4, G); M.b(9, 10, 8, 18, -2.8, -2.4, G); [M.m(8, 10, y, y + 1.6, -2.55, -2.3, SD) for y in (4, 7.4, 10.8)]; return M
def ranger_hut():
    M = new('RangerHut'); four(M, 6, 7, 0, 10, 5, 6, DARKW); M.b(-9, 9, 10, 10.8, -8, 8, WOOD); M.b(-7, 7, 10.8, 20, -5, 6, '9a6a3c')
    for y in (13, 15.4, 17.8): M.b(-7.15, 7.15, y, y + .4, -5.15, 6.15, '7a5230')
    gable(M, 7, 6, 20, '4f8f3f', '9a6a3c', 5, 2, 1.3); M.b(-2, 2, 10.8, 18.6, -5.3, -5, DARKW); win(M, 4.6, 13.6, -5, 2.4, 3, 'e0c088', True); win(M, -4.6, 13.6, -5, 2.4, 3, 'e0c088')
    M.b(-9, 9, 12.8, 13.3, -8, -7.6, DARKW); [M.b(x - .25, x + .25, 10.8, 13, -8, -7.6, DARKW) for x in (-8.7, -4, 4, 8.7)]; M.joint('St', (0, 10.4, -8), rx=36); M.m(1.6, 2.1, -3.2, 10.4, -8.4, -7.8, DARKW, on='St'); [M.b(-2, 2, -2 + i * 1.9, -1.6 + i * 1.9, -8.5, -7.8, WOOD, 'St') for i in range(7)]; M.b(-4, 4, 19, 21, -9, -8.6, '4f8f3f'); M.text(-3.8, 3.8, 19.1, 20.9, -9.1, 'RANGER', WHITE); return M
def totem():
    M = new('Totem')
    for i, (w, h, c) in enumerate(((2.6, 5, '3da24f'), (3, 5, 'd8743a'), (2.6, 5, '3f8fc9'))): y = i * 5; M.b(-w, w, y, y + h, -w, w, c); M.m(.6, 1.7, y + 2.6, y + 3.9, -w - .2, -w, WHITE, mat='S'); M.m(.7, 1.2, y + 2.7, y + 3.5, -w - .3, -w, INK, mat='S'); M.b(-1.6, 1.6, y + .8, y + 1.8, -w - .15, -w, INK, mat='S'); M.b(-1.2, 1.2, y + 1.4, y + 1.8, -w - .25, -w, WHITE, mat='S')
    M.m(2.6, 7, 11, 13.4, -.6, .6, 'ffd23c'); M.m(2, 3, 15, 18, -.6, .6, 'efe6cc'); return M


# ================================================================== HAUNTED SIDE (gentle)
def mansion():
    M = new('HauntedMansion'); B, T, R = '5b4f7a', '8f84b0', '2f2a4a'; M.b(-20, 20, 0, 24, -11, 11, B); ring(M, 20, 11, 0, 2, '3a3352', .7); ring(M, 20, 11, 12, 13, T, .5)
    for x in (-14, -7.4, 7.4, 14): win(M, x, 4, -11, 3.6, 6, T, x in (-14, 7.4)); win(M, x, 15, -11, 3.6, 6, T, x in (-7.4, 14))
    for i in range(6): M.b(-21.4 + i * 2, 21.4 - i * 2, 24 + i * 1.8, 25.84 + i * 1.8, -12.4 + i * 1.8, 12.4 - i * 1.8, R if i % 2 else shade(R, 1.25))
    M.joint('Tw', (24, 0, -4), rz=-3); M.b(18, 30, 0, 40, -10, 2, shade(B, 1.12), 'Tw'); M.b(17.4, 30.6, 38, 40, -10.6, 2.6, T, 'Tw'); [M.b(24 - (7.6 - i * 1.4), 24 + (7.6 - i * 1.4), 40 + i * 3, 43.05 + i * 3, -4 - (7.6 - i * 1.4), -4 + (7.6 - i * 1.4), R if i % 2 else shade(R, 1.25), 'Tw') for i in range(6)]; M.b(23.6, 24.4, 58, 64, -4.4, -3.6, 'c9a03a', 'Tw'); M.b(22, 26, 28, 34, -10.4, -10, LIT, 'Tw', 'N'); M.b(23.8, 24.2, 28, 34, -10.6, -10, T, 'Tw'); M.b(22, 26, 16, 22, -10.3, -10, 'b8a8e0', 'Tw', 'S')
    M.b(-6, 6, 0, 16, -15, -10, shade(B, .9)); [M.b(-7 + i * 1.4, 7 - i * 1.4, 16 + i * 1.4, 17.44 + i * 1.4, -16, -10, R) for i in range(5)]; M.b(-3.4, 3.4, 0, 11, -15.4, -15, T); M.b(-2.7, 2.7, 0, 10.2, -15.6, -15, '3a2430'); M.b(-.12, .12, 0, 10.2, -15.8, -15, INK); M.m(.5, 1, 4.6, 5.4, -16, -15.5, 'c9a03a', mat='S'); M.b(-8, 8, 0, 1, -19, -15, '6f678c'); M.m(3.8, 4.8, 11, 13, -15.5, -15, LIT, mat='N')
    M.b(-17, -14, 24, 36, 2, 5, '4a4262'); M.b(-17.4, -13.6, 35, 36.4, 1.6, 5.4, T); return M
def crooked_house():
    M = new('CrookedHouse'); M.joint('L', (0, 0, 0), rz=5); M.base = 'L'; B, T, R = '6f8a7a', 'c9c0a8', '3a3352'; M.b(-7, 7, 0, 13, -6, 6, B); ring(M, 7, 6, 0, 1.4, '3a4a44', .5); M.joint('U', (0, 13, 0), rz=-11); M.base = 'U'; M.b(-8.4, 8.4, 12.4, 24, -7, 7, shade(B, 1.1)); ring(M, 8.4, 7, 12.2, 13.2, T, .3); gable(M, 8.4, 7, 24, R, shade(B, 1.1), 7, 1.4, 1.8); win(M, -4, 16, -7, 3, 5, T, True); win(M, 4, 16, -7, 3, 5, T); M.b(4.6, 6.8, 24, 38, 1, 3.2, '5a4a5c'); win(M, 0, 26.4, -8.4, 2, 3, T, True)
    M.base = 'L'; M.b(-2.6, 2.6, 0, 9.4, -6.4, -6, T); M.b(-2, 2, .3, 8.6, -6.6, -6, '4a2f3a'); M.b(1.1, 1.5, 3.8, 4.4, -6.9, -6.5, GOLD, mat='S'); win(M, 4.9, 4, -6, 2, 3.6, T, True); win(M, -4.9, 4, -6, 2, 3.6, T); return M
def clock_spire():
    M = new('ClockSpire'); B, T, R = '4f4a6b', '9a90b8', '2a2542'; M.b(-7, 7, 0, 46, -7, 7, B); ring(M, 7, 7, 0, 3, '34304c', 1); [ring(M, 7, 7, y, y + 1, T, .5) for y in (16, 31, 45)]
    for s in (1, -1): M.cyl('z', (0, 38, 7.1 * s), .4, 9.4, T); M.cyl('z', (0, 38, 7.4 * s), .3, 8, 'ffe9a8', mat='N'); M.b(-.3, .3, 38, 41, 7.4 * s, 7.8 * s, INK); M.b(0, 2.4, 37.7, 38.3, 7.4 * s, 7.8 * s, INK)
    for i in range(7): w = 8.4 - i * 1.2; M.b(-w, w, 46 + i * 3.4, 49.45 + i * 3.4, -w, w, R if i % 2 else shade(R, 1.3))
    M.b(-.3, .3, 69, 75, -.3, .3, 'c9a03a'); win(M, 0, 20, -7, 3, 8, T, True); M.b(-2.6, 2.6, 0, 10, -7.6, -7, T); M.b(-2, 2, 0, 9.2, -7.8, -7, '3a2430'); four(M, 6.4, 8, 0, 8, 6.4, 8, T); return M
def tomb():
    M = new('Tombstones')
    for x, z, h, t, r in ((-5, 0, 4, 1.6, 6), (0, 1, 5, 1.9, -4), (5, -.5, 3.4, 1.5, 9)): M.joint('t%d' % x, (x, 0, z), rz=r); M.b(x - t, x + t, 0, h, z - .5, z + .5, '9a96ac', 't%d' % x); M.b(x - t * .7, x + t * .7, h, h + .7, z - .5, z + .5, '9a96ac', 't%d' % x); M.b(x - t - .4, x + t + .4, 0, .7, z - .9, z + .9, '6f6a85'); M.text(x - t * .8, x + t * .8, h * .4, h * .8, z - .56, 'ZZZ' if x else 'BRB', '4a4560', 23, on='t%d' % x)
    M.b(-7, 7, 0, .25, -4, -.6, '5c7a4a'); return M
def dead_tree():
    M = new('DeadTree'); C = '4a3f52'; octo(M, 1.6, 0, 1.2, C); M.joint('T', (0, 1, 0), rz=6); M.b(-1, 1, 1, 9, -1, 1, C, 'T')
    for n, y, rz, ry, l in (('a', 8.6, 38, 0, 7), ('b', 8.4, -44, 20, 6), ('c', 6, 62, 80, 5), ('d', 8.8, -8, 0, 6)): M.joint(n, (0, y, 0), rz=rz, ry=ry, parent='T'); M.b(-.55, .55, y, y + l, -.55, .55, C, n); M.joint(n + '2', (0, y + l, 0), rz=-50, parent=n); M.b(-.35, .35, y + l - .3, y + l + 3.2, -.35, .35, shade(C, 1.15), n + '2'); M.joint(n + '3', (0, y + l * .6, 0), rz=60, parent=n); M.b(-.3, .3, y + l * .6, y + l * .6 + 2.6, -.3, .3, shade(C, 1.15), n + '3')
    return M
def big_pumpkin():
    M = new('PumpkinLamp'); O = 'ff8a1f'; M.b(-2.6, 2.6, .3, 4.2, -1.8, 1.8, O); M.b(-1.8, 1.8, .2, 4.3, -2.6, 2.6, shade(O, .9)); M.b(-1, 1, 0, 4.6, -2.8, 2.8, O); M.b(-.35, .35, 4.5, 5.6, -.35, .35, '4f7a3a'); M.b(.3, 1.4, 5.1, 5.5, -.3, .3, '4f7a3a'); M.m(.7, 1.6, 2.5, 3.4, -2.9, -2.5, 'ffe27a', mat='N'); M.b(-1.5, 1.5, 1.1, 1.7, -2.9, -2.6, 'ffe27a', mat='N'); M.m(1.3, 1.8, 1.5, 2, -2.85, -2.4, 'ffe27a', mat='N'); return M
def iron_fence():
    M = new('IronFence'); K = '2f2a42'; [M.b(x - .16, x + .16, 0, 5.4, -.16, .16, K) for x in (-3.6, -2.4, -1.2, 0, 1.2, 2.4, 3.6)]; M.m(4.6, 5.4, 0, 6.4, -.5, .5, '6f678c'); M.m(4.4, 5.6, 6.4, 7, -.7, .7, '8f84b0'); M.b(-5, 5, 1, 1.3, -.2, .2, K); M.b(-5, 5, 4.2, 4.5, -.2, .2, K); return M
def ghost_lamp():
    M = new('GhostLamp'); K = '2f2a42'; octo(M, .9, 0, .6, K); M.b(-.25, .25, .6, 9, -.25, .25, K); M.b(-.25, 2.6, 8.8, 9.2, -.2, .2, K); M.b(1.6, 3.2, 7.8, 8.2, -.8, .8, K); M.b(1.8, 3, 6, 7.8, -.6, .6, 'a8ffdf', mat='N'); [M.b(x, x + .2, 5.8, 7.9, z, z + .2, K) for x in (1.65, 2.95) for z in (-.75, .55)]; M.b(1.6, 3.2, 5.5, 5.9, -.8, .8, K); return M


# ================================================================== NEON FUTURE
def neon_tower(name, body, a, b, W, D, H, words, top):
    M = new(name); M.b(-W, W, 0, H, -D, D, body); ring(M, W, D, 0, 2, '10142a', .8); n = int(H / 9)
    for i in range(n): y = 16 + i * (H - 20) / n; ring(M, W, D, y, y + 3.6, '1f3a66' if i % 3 else '2a5a8a', .12, mat='S'); [M.b(x0, x1, y + .4, y + 3.2, -D - .3, -D, c, mat='N') for x0, x1, c in (((-W + 1.5, -W * .3, LIT),) if i % 3 == 0 else ((W * .1, W * .6, 'c8f4ff'),) if i % 3 == 1 else ())]
    four(M, W - .3, W + .5, 0, H, D - .3, D + .5, a, mat='N'); ring(M, W, D, 12.6, 13.4, b, .7, mat='N'); ring(M, W, D, H - .8, H + .4, a, .6, mat='N'); ring(M, W, D, H + .3, H + .7, shade(body, .7), -.3)
    M.b(-W + 1, W - 1, .4, 11, -D - .6, -D, '10142a'); M.b(-W + 2, -2.8, 1.6, 9.6, -D - .8, -D, '2a5a8a', mat='S'); M.b(-W + 1.6, -2.4, 9.6, 10, -D - 1, -D, b, mat='N'); M.b(-1.6, W - 2, .4, 9.8, -D - .8, -D, '232a52'); M.b(0, W - 3.6, .6, 9, -D - 1, -D, 'c8f4ff', mat='S'); M.b((W - 3.6) / 2 - .1, (W - 3.6) / 2 + .1, .6, 9, -D - 1.1, -D, INK)
    M.b(W - 1, W + 4.6, H * .35, H * .35 + len(words) * 5.4 + 1.4, -D + 1, -D + 2.2, '10142a'); M.b(W + 4.6, W + 5, H * .35, H * .35 + len(words) * 5.4 + 1.4, -D + .9, -D + 2.3, b, mat='N')
    for i, c in enumerate(reversed(words)): M.text(W - .2 + .5, W + 4.4, H * .35 + .8 + i * 5.4, H * .35 + 5.8 + i * 5.4, -D + .95, c, a, 13)
    if top == 'ring': M.b(-1, 1, H, H + 16, -1, 1, '3a4270'); [octo(M, r, H + y, H + y + 1, c, mat='N') for r, y, c in ((7, 5, a), (5, 9, b), (3, 13, a))]
    elif top == 'pad': M.b(-2, 2, H, H + 4, -2, 2, '3a4270'); octo(M, 11, H + 4, H + 5, '232a52'); octo(M, 11.4, H + 4.3, H + 4.7, a, mat='N'); octo(M, 4, H + 5, H + 5.1, b, mat='N')
    else: [M.b(-W + i * W * .24, W - i * W * .24, H + i * 4, H + 4.05 + i * 4, -D + i * D * .24, D - i * D * .24, body) for i in range(4)]; M.b(-.4, .4, H + 14, H + 34, -.4, .4, a, mat='N')
    return M
def neon_a(): return neon_tower('NeonTowerA', '2a2f5a', '3fe8ff', 'ff4fd0', 12, 11, 84, 'CYBER', 'ring')
def neon_b(): return neon_tower('NeonTowerB', '3a2560', 'ff4fd0', '7dff6a', 14, 12, 62, 'NOVA', 'pad')
def neon_c(): return neon_tower('NeonTowerC', '1f3a4f', '7dff6a', '3fe8ff', 11, 11, 108, 'ORBIT', 'spire')
def noodle_bar():
    M = new('NoodleBar'); M.b(-10, 10, 0, 1, -6, 7, '232a52'); M.b(-10, 10, 1, 14, 2, 7, '3a2560'); M.m(9, 10, 1, 12, -5, 2, '3a2560'); M.b(-10.6, 10.6, 12, 13.4, -7, 7.4, '10142a'); M.b(-10.8, 10.8, 13.4, 13.8, -7.2, 7.6, 'ff4fd0', mat='N'); M.b(-9, 9, 3.6, 4.2, -4.6, -2.4, 'c98442'); M.b(-9, 9, 1, 3.6, -4, -3, '4a3478'); [M.cyl('y', (x, 1.9, -5.6), 1.8, 1.4, 'ff5d6a', mat='P') for x in (-7, -3.5, 0, 3.5, 7)]
    for i, x in enumerate((-7.4, -3.7, 0, 3.7, 7.4)): M.b(x - 1, x + 1, 9.2, 11.6, -6.4, -4.8, 'ff6a4a', mat='N'); M.b(x - 1.1, x + 1.1, 11.4, 11.9, -6.5, -4.7, INK); M.b(x - 1.1, x + 1.1, 9, 9.3, -6.5, -4.7, INK)
    M.b(-7.5, 7.5, 13.7, 16.7, -7.5, -7.1, '10142a'); M.b(-7.8, 7.8, 16.6, 16.9, -7.6, -7, '3fe8ff', mat='N'); M.text(-7.2, 7.2, 13.9, 16.5, -7.55, 'RAMEN 9000', 'fff2b0', 32); octo_at(M, 0, 0, 5, 13.8, 15.4, WHITE); octo_at(M, 0, 0, 6, 15.4, 18, 'e8343c'); octo_at(M, 0, 0, 5, 17.6, 18.2, 'ffd98a'); M.joint('Ck', (2, 18, 0), rz=-28); M.b(1.8, 2.2, 17, 28, -.6, -.2, 'c98442', 'Ck'); M.b(1.8, 2.2, 17, 28, .4, .8, 'c98442', 'Ck'); return M
def holo_tree():
    M = new('HoloTree'); octo(M, 2.4, 0, .8, '232a52'); octo(M, 2.6, .3, .5, 'ff4fd0', mat='N'); M.b(-.6, .6, .8, 8, -.6, .6, '5a63a0')
    for r, y, c in ((4.4, 7, '3fe8ff'), (3.6, 9.6, '6af0e0'), (2.6, 12, '9ffbd0'), (1.4, 14.2, 'd8fff0')): M.b(-r, r, y, y + 2.2, -r * .7, r * .7, c, mat='G', tr=.35); M.b(-r * .7, r * .7, y, y + 2.2, -r, r, c, mat='G', tr=.35)
    return M
def hover_rail():
    M = new('HoverRail'); M.b(-25, 25, 26, 28, -3, 3, '3a4270'); M.b(-25, 25, 28, 28.4, -1, 1, '3fe8ff', mat='N'); M.b(-25, 25, 26.6, 27.2, -3.2, 3.2, 'ff4fd0', mat='N'); M.b(-2, 2, 0, 26, -1.6, 1.6, '4a5388'); M.b(-4, 4, 23, 26, -3, 3, '4a5388'); octo(M, 4, 0, 1.6, '232a52'); return M
def hover_train():
    M = new('HoverTrain'); M.b(-18, 18, 29, 36, -4, 4, 'e6ecff'); M.b(-21, 21, 29.6, 33, -3.4, 3.4, 'e6ecff'); M.b(-23.4, 23.4, 29.8, 31.6, -2.6, 2.6, 'c3cdf0'); M.b(-17, 17, 32, 34.6, -4.15, 4.15, '1f3a66', mat='S'); M.b(-18.2, 18.2, 30.4, 31, -4.2, 4.2, 'ff4fd0', mat='N'); M.b(-15, 15, 36, 36.8, -3, 3, '3a4270'); [M.b(x - .3, x + .3, 31.8, 34.8, -4.25, 4.25, 'e6ecff') for x in (-12, -6, 0, 6, 12)]; return M
def holo_board():
    M = new('HoloBoard'); octo(M, 3, 0, 1, '232a52'); octo(M, 3.2, .4, .6, '3fe8ff', mat='N'); M.b(-.5, .5, 1, 8, -.5, .5, '5a63a0'); M.b(-8, 8, 8, 19, -.3, .3, '2a7ab8', mat='G', tr=.4); M.b(-8.4, 8.4, 18.8, 19.3, -.5, .5, '3fe8ff', mat='N'); M.b(-8.4, 8.4, 7.7, 8.2, -.5, .5, '3fe8ff', mat='N'); M.text(-7.6, 7.6, 13, 18.4, -.4, 'UPLOAD', WHITE, 13); M.text(-7.6, 7.6, 8.6, 12.6, -.4, 'YOUR FUTURE', 'ff9ae8', 13); return M
def charge_pad():
    M = new('ChargePad'); octo(M, 5, 0, .6, '232a52'); octo(M, 4.4, .5, .7, '7dff6a', mat='N'); octo(M, 3.6, .55, .8, '10142a'); M.b(3.6, 5, .6, 7, -1, 1, '3a4270'); M.b(3.4, 3.7, 4, 6.4, -.7, .7, '7dff6a', mat='N'); M.b(-.5, 1, .8, .9, -2, 0, '7dff6a', mat='N'); M.b(-1, .5, .8, .9, -.2, 1.8, '7dff6a', mat='N'); return M


# ================================================================== gates between the universes, floating crash pieces, cliffs
def gate(name, words, wall, trim, glow, topper):
    M = new(name); M.m(17, 23, 0, 26, -3, 3, wall); M.m(16.4, 23.6, 0, 3, -3.6, 3.6, shade(wall, .6)); M.m(16.6, 23.4, 24, 27, -3.4, 3.4, trim); M.b(-23, 23, 27, 34, -2.6, 2.6, wall); M.b(-23.6, 23.6, 33.6, 35, -3.2, 3.2, trim); M.b(-23.4, 23.4, 26.6, 27.6, -3, 3, trim)
    M.text(-16, 16, 28, 33.4, -2.75, words, WHITE, 32); M.text(-16, 16, 28, 33.4, 2.75, words, WHITE, 32, back=True); M.m(16.7, 17, 3, 24, -.5, .5, glow, mat='N'); [M.m(18.5, 21.5, y, y + 3.4, -3.3, 3.3, trim) for y in (7, 15)]
    [M.m(19, 21, y + .5, y + 2.9, -3.45, 3.45, glow, mat='N') for y in (7, 15)]; topper(M); return M
def _star(M): M.m(18, 22, 27, 31, -2, 2, GOLD); star(M, 0, 40, -.6, 5.4, GOLD); star(M, 0, 40, .6, 5.4, GOLD, 1); M.b(-3.6, 3.6, 37, 42, -.6, .6, 'c88a1e')
def _toon(M):
    for s in (1, -1): M.cyl('z', (6 * s, 38, 0), 3, 8, WHITE); M.cyl('z', (5.2 * s, 37.6, 0), 3.8, 3.6, INK)
    M.m(19, 21, 27, 41, -1, 1, 'ff5d8f'); M.m(17.6, 22.4, 41, 45, -2.4, 2.4, 'ffd23c')
def _wild(M):
    for i in range(5): M.m(18 + i * .4, 22 - i * .6, 35 + i * 3, 38.05 + i * 3, -1.8 + i * .3, 1.8 - i * .3, 'efe6cc')
    M.b(-6, 6, 35, 41, -3, 3, 'efe6cc'); M.b(-4.4, 4.4, 33, 36, -3.4, 3, 'efe6cc'); M.m(1.6, 4, 37, 39.6, -3.2, -2.8, INK, mat='S'); M.b(-24, -12, 33, 35.6, -3.4, 3.4, '4faf4a'); M.b(9, 24, 34, 35.8, -3.4, 3.4, '4faf4a'); M.b(-22, -20, 18, 34, -3.8, -3, '4faf4a')
def _haunt(M):
    [M.m(16.4 + i * .8, 23.6 - i * .8, 35 + i * 2.4, 37.45 + i * 2.4, -3.2 + i * .7, 3.2 - i * .7, '2f2a4a') for i in range(4)]; M.b(-3.4, 3.4, 35, 40, -2.4, 2.4, 'ff8a1f'); M.b(-2.2, 2.2, 34.8, 40.4, -3, 3, 'e87a14'); M.b(-.5, .5, 40.4, 42, -.5, .5, '4f7a3a'); M.m(1, 2, 37.6, 38.8, -3.2, -2.4, 'ffe27a', mat='N'); M.b(-1.8, 1.8, 36, 36.8, -3.2, -2.4, 'ffe27a', mat='N')
def _neon(M): [octo_at(M, 0, 0, r, 36 + y, 37 + y, c, mat='N') for r, y, c in ((10, 0, '3fe8ff'), (7, 3, 'ff4fd0'), (4, 6, '7dff6a'))]; M.b(-1, 1, 35, 46, -1, 1, '3a4270')
def gate_cape(): return gate('GateCape', 'CAPE CITY', '2f5fd0', GOLD, 'ffe27a', _star)
def gate_toon(): return gate('GateToon', 'TOON TOWN', 'ff6fae', 'ffd23c', '6fd6e8', _toon)
def gate_wilds(): return gate('GateWilds', 'MONSTER WILDS', '7d8472', '5a6150', '7ef0c8', _wild)
def gate_haunted(): return gate('GateHaunted', 'HAUNTED SIDE', '5b4f7a', '8f84b0', 'a8ffdf', _haunt)
def gate_neon(): return gate('GateNeon', 'NEON FUTURE', '232a52', '3a4270', '3fe8ff', _neon)
def crash_chunk(name, top, under, glow, extra):
    """floating island torn out of another universe"""
    M = new(name); octo(M, 16, 0, 3, top); octo(M, 15, -4, 0, under); octo(M, 11, -9, -4, shade(under, .85)); octo(M, 6.5, -14, -9, shade(under, .72)); octo(M, 2.6, -18, -14, shade(under, .6))
    for x, y, z in ((14, -3, -8.6), (-13, -6, 4), (5, -10, -9), (-6, -12, 5)): M.b(x - 1, x + 1, y - 2, y + 2, z - 1, z + 1, glow, mat='N')
    extra(M); return M
def _ct(M): M.b(-6, 6, 3, 14, -5, 5, 'ffd84a'); [M.b(-8 + i * 1.6, 8 - i * 1.6, 14 + i * 1.5, 15.54 + i * 1.5, -7, 7, 'ff5d8f' if i % 2 else 'd93a6e') for i in range(5)]; M.m(1.6, 4, 8, 11.6, -5.3, -5, WHITE, mat='S'); M.m(2, 3, 8.4, 10.4, -5.5, -5.2, INK, mat='S'); M.b(-1.4, 1.4, 3, 7, -5.4, -5, 'e8343c')
def _cn(M): M.b(-5, 5, 3, 26, -5, 5, '2a2f5a'); four(M, 4.7, 5.4, 3, 26, 4.7, 5.4, '3fe8ff', mat='N'); [ring(M, 5, 5, y, y + 2, '2a5a8a', .15, mat='S') for y in (7, 12, 17, 22)]; ring(M, 5, 5, 25.4, 26.4, 'ff4fd0', .5, mat='N')
def _cw(M): M.b(-1.6, 1.6, 3, 15, -1.6, 1.6, '6b4a2e'); [M.b(-r, r, y, y + 4, -r * .8, r * .8, c) for r, y, c in ((9, 13, '2b8440'), (7, 17, '3da24f'), (4.4, 21, '5cbf5f'))]; M.b(8, 11, 3, 6, -6, -3, '9aa08c')
def _ch(M): M.b(-5, 5, 3, 17, -5, 5, '5b4f7a'); [M.b(-6.6 + i * 1.3, 6.6 - i * 1.3, 17 + i * 2.6, 19.65 + i * 2.6, -6.6 + i * 1.3, 6.6 - i * 1.3, '2f2a4a') for i in range(5)]; M.b(-1.6, 1.6, 9, 14, -5.3, -5, LIT, mat='N'); M.b(-1.6, 1.6, 3, 8, -5.3, -5, '3a2430')
def chunk_toon(): return crash_chunk('ChunkToon', '7ee05a', 'c98a5a', '6fd6e8', _ct)
def chunk_neon(): return crash_chunk('ChunkNeon', '3a4270', '4a5388', 'ff4fd0', _cn)
def chunk_wild(): return crash_chunk('ChunkWild', '4faf4a', '7a5530', '7ef0c8', _cw)
def chunk_haunt(): return crash_chunk('ChunkHaunt', '6a7a5c', '4a4262', 'a8ffdf', _ch)
def cliff():
    M = new('Cliff'); S = ('8a7f74', '9a8f82', '7a7066')
    for i, (y0, y1, d) in enumerate(((0, 16, 0), (16, 34, 5), (34, 54, 11))):
        M.b(-40, 40, y0, y1, d, 40, S[i]); M.b(-41 + i * 3, -14 - i * 4, y0, y1 - 3, d - 5, d + 2, S[(i + 1) % 3]); M.b(4 - i * 6, 30 - i * 3, y0, y1 - 5, d - 4, d + 2, S[(i + 2) % 3]); M.b(-40, 40, y1, y1 + 1.6, d - .8, 40, '5fae4c'); M.b(-30 + i * 14, -18 + i * 14, y1 - 2.4, y1 + .2, d - 1.2, d + 1, '5fae4c')
    M.b(24, 33, 0, 6, -8, 0, S[1]); M.b(-20, -14, 0, 4, -7, 0, S[0]); return M


ALL = [cape_tower, cape_hq, cape_block, cape_block_b, hero_statue, beacon, toon_a, toon_b, toon_c, toon_d, cupcake, toon_theater, lolly_tree, toon_tree, mushroom, toon_car, ice_cream, giant_tree, palm, fern, glow_shroom, rib_cage, volcano, nest, ruin_arch, ranger_hut, totem,
       mansion, crooked_house, clock_spire, tomb, dead_tree, big_pumpkin, iron_fence, ghost_lamp, neon_a, neon_b, neon_c, noodle_bar, holo_tree, hover_rail, hover_train, holo_board, charge_pad, gate_cape, gate_toon, gate_wilds, gate_haunted, gate_neon, chunk_toon, chunk_neon, chunk_wild, chunk_haunt, cliff]
