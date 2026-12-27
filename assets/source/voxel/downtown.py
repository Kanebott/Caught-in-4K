"""Downtown: towers, hotel, cinema, news house, bank, town hall, flats, diner, arcade, subway, and all the street furniture."""
from bld import *


def office_tower():
    M = new('OfficeTower'); W, D, H = 14, 12, 92; T = 'e9edf5'; M.b(-W, W, 0, H, -D, D, '3f6fb5'); shop(M, W, -D, 'PIXEL & CO', '3f6fb5', '2f4f86', '2f7de0')
    floors(M, W, D, 15, H - 2, 12, T, '8fd8ff', 5, 4, lit=((1, 1), (3, 3), (4, 0), (7, 2), (9, 4), (10, 1))); ring(M, W, D, 13.8, 15, T, .8); roof(M, W, D, H, T); M.b(-6, 2, H, H + 7, -3, 5, T); M.b(-6.4, 2.4, H + 7, H + 8, -3.4, 5.4, '2f7de0')
    M.b(-2.4, -1.6, H + 8, H + 24, .6, 1.4, IRON); M.b(-3.4, -.6, H + 13, H + 13.5, .8, 1.2, IRON); M.b(-3, -1, H + 18, H + 18.5, .8, 1.2, IRON); M.b(-2.5, -1.5, H + 24, H + 25, .5, 1.5, 'ff3b30', mat='N'); return M


def deco_tower():
    M = new('DecoTower'); B, T, G = 'e8b27a', 'fff0d8', '6fc4d8'; y = 0
    for i, (w, h, n) in enumerate(((16, 48, 6), (12.5, 34, 4), (9, 24, 3), (5.5, 14, 2))):
        M.b(-w, w, y, y + h, -w * .85, w * .85, B if i % 2 == 0 else shade(B, 1.05)); floors(M, w, w * .85, y + (14 if i == 0 else 1), y + h - 2, n if i else 4, T, G, 5 if i < 2 else 3, 4 if i < 2 else 3, lit=((0, 1), (1, 3), (2, 0)))
        ring(M, w, w * .85, y + h - 1.6, y + h + .6, T, .8); y += h
    shop(M, 16, -13.6, 'GRAND PLAZA', B, 'b0482f', 'e8453c'); M.b(-3.4, 3.4, y + .6, y + 5, -3, 3, '2f8f8a'); M.b(-2.3, 2.3, y + 5, y + 9, -2, 2, '3fb0a8'); M.b(-1.2, 1.2, y + 9, y + 14, -1, 1, '2f8f8a'); M.b(-.4, .4, y + 14, y + 26, -.4, .4, GOLD); M.b(-.9, .9, y + 16, y + 16.6, -.9, .9, GOLD); return M


def glass_tower():
    M = new('GlassTower'); W, D = 13, 13; C = '4fc3d9'; M.b(-W, W, 0, 118, -D, D, '2b5f86'); shop(M, W, -D, 'SKY BANK', '2b5f86', '1f3f5c', None)
    for i in range(13): y = 15 + i * 7.8; ring(M, W, D, y, y + 6.4, (C, '6fd6e8', '45b0cc')[i % 3], .3, mat='S')
    four(M, W - 1.2, W + .8, 0, 120, D - 1.2, D + .8, WHITE); M.b(-W - .7, W + .7, 14, 119, -.6, .6, WHITE)
    M.b(-.6, .6, 14, 119, -D - .7, D + .7, WHITE)
    for i in range(6): M.b(-W + i * 3.6, W, 118 + i * 3, 121.02 + i * 3, -D, D, C if i % 2 else '6fd6e8', mat='S')
    M.b(W - 4, W + .8, 136, 137, -D - .8, D + .8, WHITE); M.b(-3, -2, 118, 121, 2, 3, IRON); return M


def hotel():
    M = new('Hotel'); W, D, H = 18, 11, 58; B, T = '9c3f5c', 'ffe9c9'; M.b(-W, W, 0, H, -D, D, B); M.b(-W, W, 0, 1.5, -D - .5, D + .4, shade(B, .5))
    floors(M, W, D, 14, H - 3, 6, T, nx=6, nz=3, lit=((0, 0), (1, 3), (2, 5), (3, 1), (4, 4), (5, 2)))
    ring(M, W, D, 12.6, 14, T, .9); roof(M, W, D, H, T, tank=True)
    M.b(-6, 6, 0, 11, -D - .4, -D + .1, GOLD); M.b(-5, 5, .3, 10, -D - .6, -D, '3a2430'); M.b(-4.6, 4.6, .5, 9.6, -D - .7, -D, LIT, mat='N'); M.b(-.2, .2, .5, 9.6, -D - .9, -D, GOLD); M.b(-7.5, 7.5, 10.5, 12, -D - 6, -D, B); M.b(-7.8, 7.8, 11.4, 12.2, -D - 6.3, -D, GOLD); M.text(-6.5, 6.5, 10.45, 11.5, -D - 6.4, 'GRAND HOTEL', WHITE)
    M.m(6.6, 7.2, 0, 10.6, -D - 5.8, -D - 5.2, GOLD); M.b(-3, 3, 0, .15, -D - 8, -D, 'c22b4f', mat='S')
    for x in (-13.5, 13.5): M.b(x - 3.2, x + 3.2, 2.4, 9.4, -D - .4, -D, T); M.b(x - 2.7, x + 2.7, 2.9, 8.9, -D - .5, -D, GLS, mat='S')
    M.b(W - 3, W + 1.2, 18, 52, -D - 5.2, -D - 1, '3a2430'); M.b(W - 3.3, W + 1.5, 52, 53, -D - 5.5, -D - .7, GOLD); M.b(W - 3.3, W + 1.5, 17, 18, -D - 5.5, -D - .7, GOLD)
    for i, c in enumerate('HOTEL'): M.text(W - 2.6, W + .8, 45.4 - i * 6.4, 51 - i * 6.4, -D - 5.3, c, 'ffdf6a')
    return M


def cinema():
    M = new('Cinema'); W, D, H = 17, 14, 30; B, T, R = '4a2d6b', 'ffd23c', 'e8343c'; M.b(-W, W, 0, H, -D, D, B); M.b(-W, W, 0, 1.4, -D - .5, D + .4, '2a1840')
    for x in (-11, -3.8, 3.8, 11): M.b(x - 2.6, x + 2.6, .3, 9.4, -D - .4, -D, T); M.b(x - 2.1, x + 2.1, .5, 8.8, -D - .55, -D, GLS, mat='S'); M.b(x - .12, x + .12, .5, 8.8, -D - .65, -D, T)
    M.b(-15, 15, 11, 16.4, -D - 7, -D, 'f7f3ea'); M.b(-15.5, 15.5, 16.2, 17.2, -D - 7.5, -D, R); M.b(-15.5, 15.5, 10.2, 11.2, -D - 7.5, -D, R); M.text(-14.4, 14.4, 13.6, 16, -D - 7.1, 'CAUGHT IN 4K', 'c2232b'); M.text(-14.4, 14.4, 11.3, 13.4, -D - 7.1, 'NOW SHOWING: YOU', INK)
    for i in range(11): x = -15 + i * 3; M.b(x - .35, x + .35, 10.4, 11, -D - 7.8, -D - 7.4, 'fff2b0', mat='N'); M.b(x - .35, x + .35, 16.4, 17, -D - 7.8, -D - 7.4, 'fff2b0', mat='N')
    M.b(-4, 4, 17, 44, -D - 3.4, -D + 1, R); M.b(-4.5, 4.5, 43.5, 45, -D - 3.9, -D + 1.4, T); M.m(4, 4.4, 17.4, 43.6, -D - 3.6, -D - 3, T, mat='N')
    for i, c in enumerate('CINEMA'): M.text(-3, 3, 38.6 - i * 4.2, 42.6 - i * 4.2, -D - 3.5, c, WHITE)
    for s in (1, -1): M.b(6 * s, 15 * s, 19, 28, -D - .5, -D, '1b2138'); M.b(6.5 * s, 14.5 * s, 19.5, 27.5, -D - .7, -D, ('ff6f9f', '3fa0e8')[s > 0], mat='S'); star(M, 10.5 * s, 23.6, -D - .7, 2.6, 'fff2b0')
    roof(M, W, D, H, T); return M


def news_house():
    M = new('NewsHouse'); W, D, H = 16, 12, 46; T = 'f4f7fc'; M.b(-W, W, 0, H, -D, D, '24407c'); shop(M, W, -D, 'CITY NEWS LIVE', '24407c', '1b2f5c', None, sign='e8343c')
    floors(M, W, D, 15, H - 2, 5, T, nx=5, nz=3, lit=((0, 0), (0, 4), (2, 2), (4, 1), (4, 3))); roof(M, W, D, H, T)
    M.b(-10.5, 10.5, 20, 35, -D - 1.8, -D, '10172b'); M.b(-9.8, 9.8, 20.7, 34.3, -D - 2, -D, '2a86e8', mat='N'); M.text(-9, 9, 26, 33, -D - 2.1, 'LIVE', WHITE); M.b(-9.8, 9.8, 21.2, 24.2, -D - 2.1, -D, 'e8343c', mat='N'); M.text(-9.4, 9.4, 21.4, 24, -D - 2.2, 'GOOSE STEALS MICROPHONE', WHITE)
    M.b(-1, 1, H + 1, H + 9, -1, 1, IRON); M.joint('Dish', (0, H + 11, 0), rx=30); M.cyl('z', (0, H + 11, 0), .8, 13, WHITE, 'Dish'); M.cyl('z', (0, H + 11, -.5), .5, 10, 'b9c4d6', 'Dish'); M.b(-.25, .25, H + 10.75, H + 11.25, -5, 0, IRON, 'Dish'); M.b(-.7, .7, H + 10.3, H + 11.7, -6, -4.8, 'e8343c', 'Dish'); return M


def bank():
    M = new('Bank'); W, D, H = 15, 12, 20; S = 'efe8d8'; ring(M, W, D, 0, 1.4, shade(S, .7), 2.6); ring(M, W, D, 1.3, 2.2, shade(S, .85), 1.8); M.b(-W, W, 2, H, -D + 3, D, S)
    for i in range(6): x = -W + 1.5 + i * (2 * W - 3) / 5; M.cyl('y', (x, 10, -D + .6), 15, 2.2, WHITE, mat='P'); M.b(x - 1.5, x + 1.5, 2.1, 3, -D - .9, -D + 2.1, S); M.b(x - 1.5, x + 1.5, 16.6, 17.6, -D - .9, -D + 2.1, S)
    M.b(-W - 1, W + 1, 17.5, 20.6, -D - 1.4, D + .8, S); M.text(-W + 1, W - 1, 18, 20.2, -D - 1.5, 'BANK OF CLICKS', '8a6a1c')
    for i in range(5): w = W + 1.6 - i * 3; M.b(-w, w, 20.6 + i * 1.2, 21.85 + i * 1.2, -D - 1.8, D + 1.2, S if i % 2 else shade(S, .92))
    M.cyl('z', (0, 22.8, -D - 1.8), .5, 3.4, GOLD); M.text(-1.4, 1.4, 21.4, 24.2, -D - 2.15, '$', '8a5a12'); M.b(-3, 3, 2.2, 13, -D + 2.5, -D + 3.1, '6b4226'); M.b(-.15, .15, 2.2, 13, -D + 2.3, -D + 3, INK); M.m(.5, .9, 7, 8.4, -D + 2.2, -D + 3, GOLD, mat='S')
    for x in (-10, 10): win(M, x, 6, -D + 3, 4, 7, WHITE, True)
    return M


def town_hall():
    M = new('TownHall'); W, D, H = 26, 13, 26; B, T, R = 'd9705a', 'fff4e0', '3f8f7a'; M.b(-W, W, 0, H, -D, D, B); ring(M, W, D, 0, 2, shade(T, .75), .6); ring(M, W, D, 12.8, 13.8, T, .6); floors(M, W, D, 14, H - 1.5, 1, T, nx=8, nz=3, lit=((0, 1), (0, 6)), pier=.7, h=.6)
    for x in (-21, -14.5, 14.5, 21): win(M, x, 4.5, -D, 3.6, 6.4, T, x > 0)
    ring(M, W, D, H - 1, H + 1, T, 1.2)
    for i in range(4): M.b(-W - .6 + i * 2.4, W + .6 - i * 2.4, H + 1 + i * 1.5, H + 2.52 + i * 1.5, -D - .6 + i * 2.4, D + .6 - i * 2.4, R if i % 2 else shade(R, .85))
    M.b(-9, 9, 0, 30, -D - 4, 0, B); M.b(-9.6, 9.6, 29, 31, -D - 4.6, .6, T); M.m(8, 9.4, 0, 29, -D - 4.4, -D - 3, T)
    for i in range(3): M.b(-7 + i, 7 - i, 0 + i * .5, .5 + i * .5, -D - 9 + i * 1.6, -D - 4, STONE)
    M.b(-4, 4, 1.4, 12, -D - 4.3, -D - 4, T); M.b(-3.2, 3.2, 1.4, 11, -D - 4.5, -D - 4, '6b4226'); M.b(-.14, .14, 1.4, 11, -D - 4.7, -D - 4, INK); M.m(4.8, 6.2, 1.4, 13, -D - 6.4, -D - 5, WHITE); M.b(-7, 7, 13, 14.6, -D - 6.8, -D - 4, T); M.text(-7, 7, 15.4, 18, -D - 4.2, 'TOWN HALL', T)
    M.b(-6, 6, 31, 48, -D - 1, D - 15, T); M.b(-6.6, 6.6, 47, 49, -D - 1.6, -.0 + 0, B); M.cyl('z', (0, 40, -D - 1.1), .5, 9, INK); M.cyl('z', (0, 40, -D - 1.3), .4, 8, WHITE); M.b(-.25, .25, 40, 43.4, -D - 1.7, -D - 1.4, INK); M.b(-2.6, 0, 39.75, 40.25, -D - 1.7, -D - 1.4, INK)
    for i in range(5): w = 6.8 - i * 1.4; M.b(-w, w, 49 + i * 2.2, 51.25 + i * 2.2, -D + 5 - w, -D + 5 + w, R if i % 2 else shade(R, .85))
    M.b(-.3, .3, 60, 68, -D + 4.7, -D + 5.3, GOLD); M.b(-4.6, -.2, 64, 67.4, -D + 4.9, -D + 5.1, 'ffd23c', mat='S'); return M


def flats():
    M = new('Flats'); W, D, H = 13, 10, 44; B, T = 'b5523c', 'f4e6cc'; M.b(-W, W, 0, H, -D, D, B); shop(M, W, -D, 'LAUNDRY', B, '2f6b8a', '3fa0e8')
    from town import back; back(M, W, D, [4] + [16 + f * 6.8 for f in range(4)], T, 4)
    for f in range(4):
        y = 16 + f * 6.8; ring(M, W, D, y - 1.6, y - 1.1, T, .3)
        for i, x in enumerate((-9, -3, 3, 9)): win(M, x, y, -D, 3, 4, T, (f + i) % 3 == 0)
        M.b(1, 11, y - 1.2, y - .7, -D - 3.4, -D, IRON); M.b(1, 11, y + 1.2, y + 1.5, -D - 3.4, -D - 3.1, IRON)
        for x in (1.2, 10.8): M.b(x - .15, x + .15, y - .8, y + 1.4, -D - 3.35, -D - 3.1, IRON)
        for s in (1, -1): M.b(W * s, (W + .15) * s, y, y + 4, -6, 6, GLS, mat='S')
        if f < 3: M.joint('L%d' % f, (6, y + 2.6, -D - 2), rz=(52 if f % 2 else -52)); M.b(1.6, 10.4, y + 2.4, y + 2.8, -D - 2.6, -D - 1.6, IRON, 'L%d' % f)
    roof(M, W, D, H, T, tank=True); return M


def flats_tall():
    M = new('FlatsTall'); W, D, H = 12, 11, 66; B, T = 'f2c078', 'fffaf0'; M.b(-W, W, 0, H, -D, D, B); shop(M, W, -D, 'MINI MART', B, '2f8f5c', '4fbf6a')
    floors(M, W, D, 15, H - 2, 8, T, nx=4, nz=3, lit=((0, 2), (1, 0), (3, 3), (4, 1), (6, 2)))
    for f in range(8):
        y = 15.6 + f * 6.1; s = 1 if f % 2 else -1; M.b(1 * s, 10 * s, y, y + .5, -D - 3, -D, T); M.b(1 * s, 10 * s, y + .5, y + 2.2, -D - 3, -D - 2.7, ('ff8f6b', '6fc4d8', 'ffd23c')[f % 3])
    roof(M, W, D, H, T, tank=True); return M


def diner():
    M = new('Diner'); W, D = 15, 9; C, R = 'dfe7f0', 'e8343c'; M.b(-W, W, 0, 11, -D, D, C); ring(M, W, D, 0, 1.6, '3a3f4d', .4); ring(M, W, D, 2.8, 8.4, '9fe0f5', .2, mat='S'); ring(M, W, D, 2, 2.9, R, .4); ring(M, W, D, 8.3, 9.2, R, .4); ring(M, W, D, 10.6, 12, C, 1); ring(M, W, D, 12, 12.4, 'ff5d6a', 1.2, mat='N')
    for x in (-10, -5, 5, 10): M.b(x - .3, x + .3, 2, 9, -D - .4, D + .4, C)
    M.b(-3, 3, 0, 10.4, -D - 1.6, -D, R); M.b(-2.2, 2.2, .3, 8.8, -D - 1.8, -D, C); M.b(-1.7, 1.7, 3, 8.2, -D - 1.9, -D, GLS, mat='S'); M.b(-9, 9, 12, 19, -2, -1, '1b2138'); M.b(-9.4, 9.4, 18.8, 19.4, -2.2, -.8, CY, mat='N'); M.b(-9.4, 9.4, 11.8, 12.4, -2.2, -.8, CY, mat='N'); M.text(-8.6, 8.6, 12.8, 18.4, -2.1, 'DINER', 'ff8fb0')
    M.b(10, 14, 12, 14.4, 3, 7, 'b9bfc9'); return M


def arcade():
    M = new('Arcade'); W, D, H = 13, 11, 24; M.b(-W, W, 0, H, -D, D, '2b2350'); shop(M, W, -D, 'ARCADE', '2b2350', '7a3ff0', None, sign='1b1438', font=13, col='5ff0ff')
    M.b(-9, 9, 15, 23, -D - 1, -D, '120d28'); P = ('.XX.....XX.', '..XX...XX..', '.XXXXXXXXX.', 'XX.XXXXX.XX', 'XXXXXXXXXXX', 'X.X.....X.X')                      # own pixel monster
    for r, row in enumerate(P):
        i = 0
        while i < 11:
            j = i
            while j < 11 and row[j] == 'X': j += 1
            if j > i: M.b(5.5 - i, 5.5 - j, 21.6 - r, 22.6 - r, -D - 1.25, -D - .9, 'ff5fd0', mat='N')
            i = max(j, i + 1)
    M.m(W - .4, W + .3, 0, H, -D - .5, -D + .3, CY, mat='N'); ring(M, W, D, H - .4, H + .3, 'ff5fd0', .5, mat='N'); roof(M, W, D, H + .4, '3b3068', e=.2); return M


def subway():
    M = new('Subway'); G = '2f7a5c'; M.b(-6, 6, 0, .4, -5, 9, STONE)
    for i in range(5): M.b(-3.4, 3.4, .42, .44 + (4 - i) * .001, -4 + i * 1.6, -2.4 + i * 1.6, ('8a8f9c', '6b6f7a', '4d515c', '343845', '1f222b')[i], mat='S')
    M.m(3.4, 4.2, .4, 4.4, -4, 8, G); M.b(-4.2, 4.2, .4, 4.4, 7.2, 8, G); M.m(3.2, 4.4, 4.4, 4.9, -4.2, 8.2, shade(G, .75)); M.m(3.3, 4.3, .4, 10, -4.4, -3.4, G); M.b(-5, 5, 9, 12, -4.4, -3.4, '1b2138'); M.text(-4.8, 4.8, 9.3, 11.7, -4.5, 'SUBWAY', WHITE); M.m(5.1, 6.1, 9.4, 11.6, -4.6, -3.2, IRON); M.m(5.25, 5.95, 9.8, 11.2, -4.75, -3.05, '4fe07a', mat='N'); return M


# ---- street furniture
def hydrant():
    M = new('Hydrant', True); R = 'e8343c'; octo(M, .8, 0, .3, shade(R, .7)); octo(M, .55, .3, 1.9, R); octo(M, .7, 1.5, 1.7, shade(R, .8)); octo(M, .45, 1.9, 2.4, R); M.b(-.16, .16, 2.4, 2.65, -.16, .16, GOLD); M.m(.5, .95, 1.0, 1.45, -.25, .25, GOLD); M.b(-.3, .3, .9, 1.5, -.95, -.5, GOLD); return M
def trash_can():
    M = new('TrashCan', True); G = '3f7a5c'; octo(M, .95, .1, 2.6, G); octo(M, 1.05, 2.5, 2.9, shade(G, .7)); octo(M, .7, 2.9, 3.2, G); M.b(-.6, .6, 1.8, 2.3, -1, -.9, INK, mat='S'); octo(M, 1, 0, .2, IRON); M.b(-.4, .4, .7, 1.5, -1, -.92, WHITE, mat='S'); return M
def postbox():
    M = new('Postbox', True); B = '2f63c8'; four(M, .6, .9, 0, .7, .5, .8, IRON); M.b(-1, 1, .6, 3.4, -.9, .9, B); M.b(-.85, .85, 3.4, 3.8, -.9, .9, B); M.b(-.6, .6, 3.8, 4, -.9, .9, shade(B, 1.2)); M.b(-.7, .7, 2.8, 3.1, -1, -.85, INK, mat='S'); M.b(-.9, .9, 3.12, 3.3, -1.15, -.85, shade(B, .7)); M.text(-.8, .8, 1.5, 2.3, -.95, 'MAIL', WHITE); return M
def traffic_light():
    M = new('TrafficLight'); octo(M, .7, 0, .6, IRON); M.b(-.25, .25, .5, 14, -.25, .25, IRON); M.b(-9, .25, 13.4, 13.9, -.2, .2, IRON)
    for x in (-8, -3): M.b(x - .8, x + .8, 9.6, 13.6, -.7, .5, INK); [M.cyl('z', (x, y, -.75), .2, 1, c, mat='N') for y, c in ((12.8, 'ff3b30'), (11.6, '6b5a1c'), (10.4, '1f5c34'))]
    M.b(-.7, .7, 5, 7.4, -.6, .3, INK); M.b(-.45, .45, 5.3, 6.1, -.7, -.5, '4fe07a', mat='N'); return M
def billboard():
    M = new('Billboard'); M.m(5, 6, 0, 13, -.5, .5, IRON); M.b(-11, 11, 12, 24, -.7, .7, '2b2f3a'); M.b(-10.4, 10.4, 12.6, 23.4, -.9, -.6, 'ffd23c', mat='S'); M.b(-10.4, 10.4, 12.6, 14.4, -1, -.6, 'e8343c', mat='S'); M.text(-10, 10, 18.4, 23, -1.05, 'FILM IT!', '3a1f6b', 32); M.text(-10, 10, 14.8, 18, -1.05, 'POST IT!', 'e8343c', 32); M.b(-11, 11, 11.4, 11.7, -2.6, 0, IRON)
    for x in (-7, 0, 7): M.b(x - .15, x + .15, 11.6, 12, -3.4, -.7, IRON); M.b(x - .6, x + .6, 11.8, 12.3, -3.9, -3.2, 'fff2b0', mat='N')
    M.b(-10.4, 10.4, 12.6, 23.4, .6, .9, '3fa0e8', mat='S'); M.text(-10, 10, 14, 22, .95, 'GOLDEN PLAY BUTTON', WHITE, 32, back=True); return M
def bus_stop():
    M = new('BusStop'); C = '2f7de0'; M.b(-6, 6, 0, .3, -2, 2.4, STONE); M.m(5.4, 5.8, .3, 9, 1.6, 2, C); M.m(5.4, 5.8, .3, 9, -1.4, -1, C); M.b(-6.2, 6.2, 9, 9.6, -2.4, 2.6, C); M.b(-5.4, 5.4, 1.4, 8.6, 1.75, 1.85, 'a9e3f5', mat='G', tr=.45); M.b(-4.6, 2, 1.9, 2.3, .2, 1.6, WOOD); M.b(-4, -3.6, .3, 1.9, .5, 1.3, IRON); M.b(1, 1.4, .3, 1.9, .5, 1.3, IRON); M.b(3, 5.2, 1.6, 8, 1.5, 1.75, 'ff6f9f', mat='S'); M.b(5.4, 5.8, 9.6, 12, -1.4, -1, C); M.b(4.4, 6.8, 11.4, 13.4, -1.5, -1.1, 'ffd23c'); M.text(4.5, 6.7, 11.6, 13.2, -1.6, 'BUS', INK); return M
def planter():
    M = new('Planter', True); M.b(-2.4, 2.4, 0, 1.5, -1.2, 1.2, STONE); M.b(-2.6, 2.6, 1.4, 1.75, -1.4, 1.4, WHITE); M.b(-2.2, 2.2, 1.7, 2.3, -1, 1, '3fa546')
    for i, (x, z, c) in enumerate(((-1.7, -.4, 'ff5d8f'), (-.9, .4, 'ffd23c'), (0, -.5, 'ff5d8f'), (.9, .3, 'ffffff'), (1.7, -.3, 'ffd23c'))): M.b(x - .35, x + .35, 2.2, 2.9 + .2 * (i % 2), z - .35, z + .35, c)
    return M
def cafe_table():
    M = new('CafeTable', True); octo(M, 1.5, 2.6, 2.8, WHITE); M.b(-.15, .15, .1, 7, -.15, .15, IRON); octo(M, .7, 0, .2, IRON); octo(M, 3, 7, 7.4, 'e8453c'); octo(M, 2.2, 7.4, 7.9, WHITE); octo(M, 1.2, 7.9, 8.4, 'e8453c'); M.b(-.2, .2, 8.4, 8.8, -.2, .2, GOLD)
    for s in (1, -1): M.b(2 * s, 3.2 * s, 1.4, 1.65, -.6, .6, WOOD); M.b(3 * s, 3.2 * s, 1.6, 3.2, -.6, .6, WOOD); [M.b(x * s, (x + .15) * s, 0, 1.4, z, z + .15, IRON) for x in (2.1, 3) for z in (-.55, .4)]
    M.b(.4, .8, 2.8, 3.3, -.4, 0, WHITE); return M
def dumpster():
    M = new('Dumpster'); G = '3f8f5c'; M.b(-3.4, 3.4, .5, 4, -2, 2, G); M.b(-3.7, 3.7, 3.6, 4.1, -2.2, 2.2, shade(G, .75)); M.joint('Lid', (0, 4.1, 2), rx=14); M.b(-3.5, 3.5, 4.1, 4.4, -2.2, 2, '2b2f3a', 'Lid'); four(M, 2.6, 3.2, 0, .5, 1.2, 1.8, INK)
    for x in (-2, 0, 2): M.b(x - .2, x + .2, .8, 3.6, -2.15, -2, shade(G, .75))
    M.b(3.6, 5, 0, 1.4, -1, .4, '23262e'); M.b(4, 4.6, 1.4, 1.9, -.6, 0, '3a3f4d'); return M
def news_stand():
    M = new('NewsStand', True); G = '2f6b52'; M.b(-3.4, 3.4, 0, 3, -1.4, 2, G); M.b(-3.2, 3.2, 3, 8, 1.4, 2, G); M.m(3, 3.4, 3, 8, -1.2, 2, G); M.b(-4, 4, 8, 8.6, -2.6, 2.4, shade(G, .7)); M.b(-3.6, 3.6, 8.6, 9.6, -1.6, 2, G); M.text(-3.4, 3.4, 8.65, 9.55, -1.7, 'NEWS', 'ffd23c')
    for i in range(6): x = -2.7 + i * 1.08; M.b(x - .42, x + .42, 3, 4.3, -1.2 + .5, -.5, ('ff6f9f', '3fa0e8', 'ffd23c', 'ffffff', '7ed348', 'ff8a1f')[i], mat='S'); M.b(x - .42, x + .42, 5, 6.4, 1.2, 1.4, ('ffd23c', 'ffffff', '7ed348', 'ff6f9f', 'ff8a1f', '3fa0e8')[i], mat='S')
    return M
def stop_sign():
    M = new('StopSign', True); M.b(-.14, .14, 0, 7, -.14, .14, 'b9bfc9'); M.b(-1.1, 1.1, 6.4, 8.6, -.3, -.12, 'e8343c'); M.b(-1.4, 1.4, 6.8, 8.2, -.29, -.13, 'e8343c'); M.b(-.7, .7, 6.1, 8.9, -.28, -.14, 'e8343c'); M.text(-1.2, 1.2, 7, 8, -.34, 'STOP', WHITE); return M
def fence():
    M = new('Fence', True); [M.b(x - .35, x + .35, 0, 3, -.15, .15, WHITE) for x in (-4.2, -3, -1.8, -.6, .6, 1.8, 3, 4.2)]; M.b(-5, 5, .8, 1.15, .1, .3, 'dfe3ea'); M.b(-5, 5, 2, 2.35, .1, .3, 'dfe3ea'); return M
def hedge():
    M = new('Hedge'); M.b(-5, 5, 0, 3, -1.1, 1.1, '3f9a45'); M.b(-4.8, 4.8, 3, 3.5, -.9, .9, '62c452'); [M.b(x - .7, x + .7, .8, 2.4, -1.3, 1.3, '55b84c') for x in (-3.4, 0, 3.1)]; return M
def bush():
    M = new('Bush'); M.b(-1.8, 1.8, 0, 2, -1.4, 1.4, '3f9a45'); M.b(-1.3, 1.3, 0, 2.2, -1.8, 1.8, '3f9a45'); M.b(-1.2, 1.2, 2, 2.9, -1.1, 1.1, '62c452'); M.b(.6, 1.1, 2.3, 2.8, -1.4, -.9, 'ff8fb0'); M.b(-1.3, -.8, 1.4, 1.9, -1.9, -1.4, 'ff8fb0'); return M
def pine():
    M = new('Pine'); M.b(-.7, .7, 0, 3.5, -.7, .7, DARKW)
    for i, (r, y, h) in enumerate(((4, 3, 2.4), (3.2, 5.4, 2.4), (2.5, 7.8, 2.2), (1.7, 10, 2), (.8, 12, 2))): c = ('24703c', '2b8045', '33914e', '3fa55b', '55bf70')[i]; M.b(-r, r, y, y + h, -r * .7, r * .7, c); M.b(-r * .7, r * .7, y + .05, y + h - .05, -r, r, c)
    return M
def rock():
    M = new('Rock'); M.b(-2, 2, 0, 1.8, -1.5, 1.6, '8f94a0'); M.b(-1.3, 1.6, 1.8, 2.8, -1, 1.2, 'a5aab5'); M.b(1.4, 2.8, 0, 1.1, -1, .6, '7a7f8c'); M.b(-1, .4, 2.75, 2.95, -.6, .6, '62c452'); return M
def flower_bed():
    M = new('FlowerBed', True); M.b(-4, 4, 0, .5, -2, 2, STONE); M.b(-3.6, 3.6, .4, .8, -1.6, 1.6, '4faf4a')
    for i in range(12): x, z = -3.1 + (i % 6) * 1.24, -.8 + (i // 6) * 1.6; M.b(x - .32, x + .32, .7, 1.5, z - .32, z + .32, ('ff5d8f', 'ffd23c', 'ffffff', 'ff8a1f', '9b6bff')[i * 2 % 5])
    return M
def picnic():
    M = new('PicnicTable', True); M.b(-3, 3, 2.6, 2.9, -1.2, 1.2, WOOD); [M.b(-3, 3, 1.4, 1.7, 1.9 * s, 2.9 * s, shade(WOOD, .9)) for s in (1, -1)]; M.m(1.8, 2.2, 0, 2.6, -.3, .3, DARKW); M.m(1.8, 2.2, 1, 1.4, -2.8, 2.8, DARKW); M.b(-1.2, 1.2, 2.9, 2.96, -1.2, 1.2, 'e8453c', mat='S'); return M
def playground():
    M = new('Playground'); octo(M, 11, 0, .3, 'f0d9a0'); four(M, 2.2, 2.8, .3, 9, 2.2, 2.8, 'ff8a1f') ; M.b(-3, 3, 5, 5.5, -3, 3, 'ffd23c')
    for i in range(4): w = 3.8 - i; M.b(-w, w, 9 + i, 10.02 + i, -w, w, 'e8343c' if i % 2 else '2f7de0')
    M.joint('Sl', (3, 5.4, 0), rz=-38); M.b(3, 11, 5.1, 5.4, -1.2, 1.2, 'ff5d8f', 'Sl'); M.b(3, 11, 5.4, 6.1, -1.4, -1.2, 'd93a6e', 'Sl'); M.b(3, 11, 5.4, 6.1, 1.2, 1.4, 'd93a6e', 'Sl')
    [M.b(-1.3, 1.3, .9 + i * 1, 1.2 + i * 1, -3.3, -3, '2f7de0') for i in range(4)]; M.m(1.3, 1.6, .3, 5, -3.4, -3, '2f7de0')
    M.b(-9.6, -9.1, .3, 8, -4, -3.5, '2f7de0'); M.b(-9.6, -9.1, .3, 8, 3.5, 4, '2f7de0'); M.b(-9.6, -9.1, 7.6, 8.1, -4, 4, '2f7de0')
    for z in (-1.8, 1.8): M.b(-9.4, -9.3, 2.2, 7.6, z - .9, z - .8, IRON); M.b(-9.4, -9.3, 2.2, 7.6, z + .8, z + .9, IRON); M.b(-9.9, -8.8, 1.9, 2.2, z - 1, z + 1, 'e8343c')
    return M
def gazebo():
    M = new('Gazebo'); octo(M, 8, 0, 1, STONE); octo(M, 7.4, 1, 1.3, WOOD)
    for x, z in ((6, 2.6), (6, -2.6), (2.6, 6), (-2.6, 6), (-6, 2.6), (-6, -2.6), (2.6, -6), (-2.6, -6)): M.b(x - .35, x + .35, 1.2, 9, z - .35, z + .35, WHITE)
    for i in range(5): octo(M, 8.4 - i * 1.7, 9 + i * 1.1, 10.12 + i * 1.1, '3f8f7a' if i % 2 else '4fb096')
    M.b(-.4, .4, 14.4, 16, -.4, .4, GOLD); return M
def pond():
    M = new('Pond'); octo(M, 17, 0, .5, 'a59c8a'); octo(M, 16, .3, .62, '45b8f0', mat='S'); octo(M, 9, .4, .66, '6fcdf7', mat='S')
    for x, z, r in ((-6, 3, 1.4), (4, -7, 1.2), (8, 4, 1.5), (-9, -4, 1.1)): M.b(x - r, x + r, .6, .8, z - r * .6, z + r * .6, '4faf4a'); M.b(x - r * .6, x + r * .6, .6, .82, z - r, z + r, '4faf4a'); M.b(x - .3, x + .3, .8, 1.2, z - .3, z + .3, 'ff8fb0')
    for a, (x, z) in enumerate(((15, 5), (-15, -4), (5, 15.4), (-6, 15), (12, -10), (-12, 10))): M.b(x - 1.5, x + 1.5, 0, 1.6 + a % 2 * .7, z - 1.3, z + 1.3, ('8f94a0', 'a5aab5')[a % 2])
    return M
def basketball():
    M = new('BasketCourt'); M.b(-22, 22, 0, .12, -13, 13, 'd9744a'); M.b(-21, 21, .1, .16, -12, 12, '3f8fc9', mat='P')
    for a in ((-.2, .2, -12, 12), (-21, 21, 11.6, 12), (-21, 21, -12, -11.6), (-21, -20.6, -12, 12), (20.6, 21, -12, 12), (-14, -13.6, -4, 4), (13.6, 14, -4, 4)): M.b(a[0], a[1], .15, .2, a[2], a[3], WHITE, mat='S')
    for s in (1, -1): M.b(20 * s, 20.6 * s, 0, 11, -.3, .3, IRON); M.b(18.4 * s, 20 * s, 10, 10.5, -.2, .2, IRON); M.b(18 * s, 18.4 * s, 8.6, 13, -3, 3, WHITE); M.b(17.9 * s, 18 * s, 9.6, 11.4, -1, 1, 'e8343c', mat='S'); M.b(16 * s, 18 * s, 9.3, 9.6, -1, 1, 'ff8a1f')
    return M
def taxi():
    M = new('Taxi'); from vehicles import wheels, plate, BLK, CHR; Y = 'ffc42e'; M.b(-2.8, 2.8, 1, 2.7, -5, 5, Y); M.b(-2.6, 2.6, .8, 1.3, -5.2, 5.2, BLK); M.b(-2.4, 2.4, 2.7, 4.3, -2, 3, '9fdcf5', mat='S'); M.b(-2.5, 2.5, 4.3, 4.7, -1.7, 2.8, Y); M.b(-2.5, 2.5, 2.7, 4.4, .4, .7, Y)
    [M.m(2.78, 2.86, 1.9 + (i % 2) * .3, 2.2 + (i % 2) * .3, -4 + i, -3 + i, INK, mat='S') for i in range(8)]; M.b(-1, 1, 4.7, 5.4, 0, .8, WHITE); M.text(-1, 1, 4.75, 5.35, -.05, 'TAXI', INK); M.m(1.5, 2.5, 1.7, 2.3, -5.1, -4.9, 'fff6c8', mat='N'); M.m(1.5, 2.5, 1.7, 2.3, 4.9, 5.1, 'ff3b30', mat='N'); wheels(M, 1.8, CHR, (-3.3, 3.3)); return M


ALL = [office_tower, deco_tower, glass_tower, hotel, cinema, news_house, bank, town_hall, flats, flats_tall, diner, arcade, subway, hydrant, trash_can, postbox, traffic_light, billboard, bus_stop, planter, cafe_table, dumpster, news_stand, stop_sign, fence, hedge, bush, pine, rock, flower_bed, picnic, playground, gazebo, pond, basketball, taxi]
