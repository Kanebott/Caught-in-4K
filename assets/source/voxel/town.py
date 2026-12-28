"""Town square set: three building types, fountain, bench, Wi-Fi spot, food cart, tree, street lamp, and the creator camera."""
from kit import Model, shade
import fine
WHITE, INK, IRON, GLS, LIT = 'ffffff', '1c1a22', '2f3440', '8fd0ea', 'ffdf8a'
CY = '3fe8ff'


def octo(M, r, y0, y1, col, cut=.42, **k):                      # stepped round slab: three crossed boxes
    a = r * (1 - cut * .5); c = r * (1 - cut)
    M.b(-r, r, y0, y1, -c, c, col, **k); M.b(-c, c, y0, y1, -r, r, col, **k); M.b(-a, a, y0, y1, -a, a, col, **k)


def fountain():
    M = Model('Fountain', 'big', solid=True); S, D, L, W = 'cfc8b8', 'a59c8a', 'e9e3d4', '45b8f0'
    octo(M, 6, 0, .45, D); octo(M, 5.5, .45, .7, S); octo(M, 4.7, .7, 1.25, W, mat='S')
    for s in (1, -1):                                             # basin wall as eight blocks, light coping on top
        for f in (lambda *a, **k: M.b(*a, **k), lambda x0, x1, y0, y1, z0, z1, *a, **k: M.b(z0, z1, y0, y1, x0, x1, *a, **k)):
            f(-2.9, 2.9, .6, 1.5, 4.7 * s, 5.4 * s, S); f(-3.0, 3.0, 1.5, 1.72, 4.6 * s, 5.5 * s, L)
        for t in (1, -1): M.b(2.9 * s, 4.8 * s, .6, 1.5, 2.9 * t, 4.8 * t, S); M.b(2.8 * s, 4.95 * s, 1.5, 1.7, 2.8 * t, 4.95 * t, L); M.b(2.6 * s, 4.1 * s, .7, 1.27, 2.6 * t, 4.1 * t, W, mat='S')
    octo(M, 1.5, 1.2, 1.7, D); octo(M, .95, 1.7, 2.7, S); octo(M, 2.1, 2.7, 3.0, L); octo(M, 1.7, 2.95, 3.12, W, mat='S')
    for s in (1, -1): M.b(2.0 * s, 2.25 * s, 1.25, 2.95, -.5, .5, '8fdcff', mat='S', tr=.25); M.b(-.5, .5, 1.25, 2.95, 2.0 * s, 2.25 * s, '8fdcff', mat='S', tr=.25)
    G, GD, GL = 'ffc42e', 'd8901a', 'ffe27a'                      # the golden play button: the prize everybody films for
    M.b(-.6, .6, 3.0, 3.45, -.5, .5, D); M.b(-1.35, 1.35, 3.6, 5.5, -.3, .3, G); M.b(-1.15, 1.15, 3.42, 5.68, -.3, .3, G); M.b(-1.42, 1.42, 3.75, 5.35, -.22, .22, GD); M.b(-1.1, 1.1, 5.64, 5.74, -.2, .2, GL)
    for s in (1, -1):
        for x, h in ((-.42, .62), (-.18, .48), (.06, .33), (.3, .18), (.5, .08)): M.b(x * s - .13, x * s + .13, 4.55 - h, 4.55 + h, .3 * s, .4 * s, WHITE, mat='S')      # from the front (-Z) right is -x
    return M


def bench():
    M = Model('Bench', solid=True); W, WD = 'b9763c', '8a5228'
    for i, z in enumerate((-.75, -.28, .19)): M.b(-2.9, 2.9, 1.25, 1.42, z, z + .4, W if i % 2 == 0 else shade(W, .92))
    M.joint('Back', (0, 1.4, .7), rx=-12)
    for i, y in enumerate((1.7, 2.18, 2.66)): M.b(-2.9, 2.9, y, y + .38, .62, .8, W if i % 2 == 0 else shade(W, .92), 'Back')
    for x in (-2.3, 2.3):
        M.b(x - .16, x + .16, 1.05, 1.27, -.8, .75, IRON); M.b(x - .14, x + .14, 0, 1.1, -.72, -.46, IRON); M.b(x - .14, x + .14, 0, 1.1, .4, .68, IRON); M.b(x - .12, x + .12, 1.2, 3.1, .78, .92, IRON, 'Back')
        M.b(x - .2, x + .2, 0, .12, -.95, .85, IRON); M.b(x - .16, x + .16, 1.9, 2.05, -.75, .75, IRON); M.b(x - .12, x + .12, 1.4, 1.95, -.7, -.5, IRON)
    return M


def wifi_spot():                                               # the race goal: glowing pad, big phone with an upload arrow, wifi arcs on top
    M = Model('WifiSpot', 'big', solid=True); N, ND, P = '2b3350', '1b2138', 'ffcd50'; CY = 'ffcd50'                    # gold = 'look here', used by nothing else in the city
    octo(M, 3, 0, .25, ND); octo(M, 2.75, .25, .4, CY, mat='N'); octo(M, 2.5, .3, .5, N)
    M.b(-.75, .75, .5, 1.1, .3, 1.5, ND); M.b(-.45, .45, 1.0, 1.8, .55, 1.25, N)
    M.b(-1.55, 1.55, 1.7, 6.4, .45, 1.2, ND); M.b(-1.7, 1.7, 1.9, 6.2, .5, 1.15, ND); M.b(-1.42, 1.42, 1.98, 6.12, .36, .5, '1a2444', mat='S'); M.b(-1.42, 1.42, 1.98, 3.3, .34, .5, '26345e', mat='S')
    M.b(-.4, .4, 6.14, 6.24, .4, .5, INK, mat='S')
    M.b(-.32, .32, 2.7, 4.3, .24, .36, WHITE, mat='N')          # arrow shaft, head in four steps
    for i, w in enumerate((1.05, .78, .5, .22)): M.b(-w, w, 4.25 + i * .28, 4.55 + i * .28, .24, .36, WHITE, mat='N')
    M.b(-1.05, 1.05, 2.25, 2.45, .26, .36, CY, mat='N')
    M.m(1.7, 1.82, 2.3, 5.8, .7, .95, P, mat='N')
    M.b(-.22, .22, 6.3, 7.3, .6, 1.0, ND); M.b(-.3, .3, 7.2, 7.6, .55, 1.05, CY, mat='N')
    for r, y in ((.95, 7.75), (1.7, 8.4), (2.45, 9.05)):          # wifi arcs in stepped bricks
        M.b(-r * .45, r * .45, y + r * .32, y + r * .32 + .3, .65, .95, CY, mat='N')
        for s in (1, -1): M.b(r * .4 * s, r * .78 * s, y + r * .12, y + r * .12 + .3, .65, .95, CY, mat='N'); M.b(r * .72 * s, r * s, y - r * .12, y - r * .12 + .3, .65, .95, CY, mat='N')
    for s in (1, -1):                                             # cable + bollards
        M.b(2.0 * s, 2.4 * s, .5, 1.5, -1.6, -1.2, N); M.b(1.95 * s, 2.45 * s, 1.5, 1.7, -1.65, -1.15, CY, mat='N')
    M.b(1.0, 1.9, .5, 1.5, 1.5, 2.2, N); M.b(1.1, 1.8, .8, 1.2, 1.44, 1.5, INK, mat='S'); return M


def food_cart():
    M = Model('FoodCart', solid=True); R, C, W = 'e8453c', 'fff1d6', 'b9763c'
    M.b(-2.6, 2.6, 1.0, 2.9, -1.3, 1.3, R); M.b(-2.66, 2.66, 1.0, 1.25, -1.36, 1.36, C); M.b(-2.66, 2.66, 1.95, 2.15, -1.36, 1.36, C); M.b(-2.9, 2.9, 2.9, 3.12, -1.75, 1.5, W); M.b(-2.95, 2.95, 2.84, 2.94, -1.8, 1.55, shade(W, .7))
    for x in (-1.6, -.3): M.b(x, x + 1.0, 1.35, 1.85, -1.42, -1.3, 'ffd23c')
    for s in (1, -1): M.cyl('x', (2.75 * s, .85, .3), .3, 1.7, '3a2a20'); M.cyl('x', (2.92 * s, .85, .3), .12, 1.1, C); M.cyl('x', (2.98 * s, .85, .3), .12, .35, 'ffc42e')
    M.m(2.1, 2.35, 0, 1.05, -1.1, -.85, IRON)
    for x in (-2.6, 2.4): M.b(x, x + .2, 3.1, 5.5, -1.3, -1.1, C); M.b(x, x + .2, 3.1, 5.9, 1.1, 1.3, C)
    M.joint('Awning', (0, 5.7, 0), rx=-9)
    for i in range(9): M.b(-2.97 + i * .66, -2.31 + i * .66, 5.6, 5.85, -2.0, 1.7, R if i % 2 == 0 else C, 'Awning'); M.b(-2.97 + i * .66, -2.31 + i * .66, 5.25 + (i % 2) * .08, 5.62, -2.05, -1.9, R if i % 2 == 0 else C, 'Awning')
    M.b(-.95, .95, 5.95, 6.12, -.7, .5, 'e0a04a'); M.b(-1.05, 1.05, 6.1, 6.24, -.8, .6, '7ed348'); M.b(-.98, .98, 6.22, 6.34, -.74, .54, 'ffd23c'); M.b(-.95, .95, 6.33, 6.45, -.7, .5, 'e8453c'); M.b(-.98, .98, 6.44, 6.8, -.72, .52, 'f0b35a'); M.b(-.75, .75, 6.8, 7.0, -.52, .32, 'ffca78')
    M.cyl('y', (1.9, 3.42, -1.1), .6, .34, 'e8453c'); M.cyl('y', (1.9, 3.78, -1.1), .16, .14, WHITE); M.cyl('y', (2.35, 3.42, -1.1), .6, .34, 'ffd23c'); M.cyl('y', (2.35, 3.78, -1.1), .16, .14, WHITE)
    for x in (-2.0, -1.2, -.4): M.b(x - .3, x + .3, 3.12, 3.24, -1.35, -.8, C); M.b(x - .25, x + .25, 3.24, 3.34, -1.3, -.85, '7ed348'); M.b(x - .28, x + .28, 3.32, 3.5, -1.33, -.82, 'f0b35a')
    M.b(.4, 1.5, 3.1, 4.0, -.2, .7, 'c9d0da', mat='S'); M.b(.5, 1.4, 3.3, 3.85, -.26, -.18, LIT, mat='N'); return M


def tree():
    M = Model('Tree', 'big', solid=True); B, BD = '7a4a28', '5c3519'; G = ('2f8a3a', '3fa546', '62c452', '8fe06a')
    M.b(-1.7, 1.7, 0, .5, -1.7, 1.7, 'a59c8a'); M.b(-1.4, 1.4, .4, .62, -1.4, 1.4, '6b4226'); M.b(-.7, .7, .5, 1.3, -.7, .7, BD); M.b(-.5, .5, 1.2, 5.4, -.5, .5, B)
    M.joint('Br', (.3, 4.2, 0), rz=-42); M.b(.0, .5, 4.2, 6.2, -.25, .25, B, 'Br'); M.joint('Bl', (-.3, 3.6, 0), rz=40); M.b(-.5, 0, 3.6, 5.6, -.25, .25, B, 'Bl')
    for x, y, z, r, h, t in ((0, 5.2, 0, 2.3, 1.5, 0), (0, 6.6, 0, 3.0, 2.0, 1), (0, 8.4, 0, 2.5, 1.7, 2), (.1, 10.0, 0, 1.6, 1.3, 2), (0, 11.2, 0, .9, .8, 3), (-1.6, 4.9, .8, 1.3, 1.5, 0), (1.6, 5.8, -.9, 1.3, 1.6, 1), (.9, 9.2, 1.4, 1.2, 1.3, 3), (-1.3, 8.8, -1.2, 1.3, 1.3, 3)):
        M.b(x - r, x + r, y, y + h, z - r * .72, z + r * .72, G[t]); M.b(x - r * .72, x + r * .72, y + .08, y + h - .08, z - r, z + r, G[t]); M.b(x - r * .7, x + r * .7, y + h - .1, y + h + .22, z - r * .7, z + r * .7, G[min(3, t + 1)])
    for x, y, z in ((2.7, 7.4, -1.2), (-2.6, 7.0, -1.6), (1.0, 6.2, -2.7), (-1.2, 9.4, -2.3), (.8, 8.0, -2.5)): M.b(x - .22, x + .22, y - .22, y + .22, z - .22, z + .22, 'ff5a4a')
    return M


def street_lamp():
    M = Model('StreetLamp', 'big', solid=True)
    octo(M, .9, 0, .4, IRON); octo(M, .6, .4, .9, IRON); M.b(-.2, .2, .8, 8.6, -.2, .2, IRON); M.b(-.34, .34, 3.0, 3.25, -.34, .34, 'ffc42e'); M.b(-.32, .32, 8.0, 8.2, -.32, .32, 'ffc42e')
    M.b(-.7, .7, 8.5, 8.7, -.7, .7, IRON); M.b(-.5, .5, 8.7, 9.9, -.5, .5, LIT, mat='N')
    for s in (1, -1):
        for t in (1, -1): M.b(.5 * s, .66 * s, 8.65, 10, .5 * t, .66 * t, IRON)
    M.b(-.85, .85, 9.9, 10.1, -.85, .85, IRON); M.b(-.55, .55, 10.1, 10.4, -.55, .55, IRON); M.b(-.18, .18, 10.4, 10.8, -.18, .18, 'ffc42e')
    M.b(-1.5, 1.5, 6.6, 6.75, -.1, .1, IRON); M.m(.35, 1.4, 4.4, 6.6, -.06, .06, '3fa0e8'); M.m(.35, 1.4, 5.2, 5.6, -.09, .09, WHITE); return M


def window(M, x, y, z, w, h, frame, lit=False, sill=True, box=None, s=-1):                 # frame slab, pane in front, one mullion, sill
    M.b(x - w / 2 - .28, x + w / 2 + .28, y - .1, y + h + .3, z, z + .2 * s, frame); M.b(x - w / 2, x + w / 2, y + .1, y + h, z, z + .28 * s, LIT if lit else GLS, mat='N' if lit else 'S'); M.b(x - .1, x + .1, y, y + h, z, z + .36 * s, frame)
    if sill: M.b(x - w / 2 - .35, x + w / 2 + .35, y - .3, y + .05, z, z + .6 * s, frame)
    fine.windowplus(M, x, y + .1, z, w, h - .1, frame, lit, s=s)
    if box: M.b(x - w / 2, x + w / 2, y - .1, y + .45, z + .2 * s, z + .8 * s, '8a5228'); M.b(x - w / 2 + .1, x + w / 2 - .1, y + .4, y + .8, z + .25 * s, z + .75 * s, box)


def back(M, W, D, ys, trim, h=4.4):                                # the courtyard side: one framed window band per floor
    for y in ys: M.b(-W + 1.6, W - 1.6, y - .3, y + h + .3, D, D + .2, trim); M.b(-W + 2, W - 2, y, y + h, D, D + .3, GLS, mat='S'); [M.b(x - .7, x + .7, y - .1, y + h + .1, D, D + .36, trim) for x in (-W / 3, W / 3)]


def front(M, W, z, wall, trim, accent, a1, a2, sign):           # shop floor 0..10.5: plinth, glass, door 5 x 8.5, awning, sign board
    M.b(-W, W, 0, 1.2, z, z - .45, shade(wall, .5)); d = -W * .42                                                       # door on the -x side
    M.b(d - 3.1, d + 3.1, 0, 9.3, z, z - .3, accent); M.b(d - 2.5, d + 2.5, .3, 8.7, z, z - .5, shade(accent, .7)); M.b(d - 1.9, d + 1.9, 3.2, 8.1, z, z - .56, GLS, mat='S'); M.b(d + 1.5, d + 1.9, 3.6, 5.0, z, z - .8, 'ffc42e', mat='S')
    M.b(d - 3.4, d + 3.4, 0, .35, z, z - 1.5, 'cfc8b8'); a, b = d + 4.1, W - 1.2
    M.b(a - .4, b + .4, 1.6, 8.9, z, z - .3, accent); M.b(a, b, 2.2, 8.3, z, z - .42, LIT, mat='N'); n = max(1, round((b - a) / 4))
    for i in range(1, n): x = a + (b - a) * i / n; M.b(x - .14, x + .14, 2.2, 8.3, z, z - .55, accent)
    M.b(a - .5, b + .5, 1.3, 1.7, z, z - .9, trim)
    n = int(round(2 * W / 2.4)) // 2 * 2 + 1; w = 2 * W / n; M.joint('Awning', (0, 10, z), rx=-20); M.b(-W, W, 9.7, 10.0, z, z - 3.35, a2, 'Awning')
    for i in range(0, n, 2): M.b(-W + i * w, -W + (i + 1) * w, 9.15, 10.06, z, z - 3.5, a1, 'Awning')
    M.b(-W + 1, W - 1, 10.3, 12.3, z, z - .5, sign); M.b(-W + 1.3, W - 1.3, 10.6, 12.0, z, z - .62, shade(sign, .75)); fine.shopfront(M, W, z, wall, accent, d, a, b, 'food' if M.name != 'BuildingC' else 'tech', 10.9, True, div=max(1, round((b - a) / 4)))
    with M.fine(): fine.bricks(M, W, -z, 1.4, 14, wall, 30); fine.bricks(M, W, -z, 14, 20 if M.name == 'BuildingB' else 27, wall, 14 if M.name == 'BuildingB' else 34)
    return a, b


def building():                                                # cafe: brick, three floors, cornice, rooftop water tank
    M = Model('Building', 'big', solid=True); W, D, H = 11, 8, 30; B, T = 'c4573c', 'f4e6cc'
    M.b(-W, W, 0, H, -D, D, B); front(M, W, -D, B, T, '2f6b52', WHITE, '2fa36b', '2b2f3a')
    for x, y in ((-1.2, 10.9), (-.4, 10.8), (.4, 10.9)): M.b(x - .3, x + .3, y, y + .7, -D - .5, -D - .75, 'ffc42e', mat='S')
    M.b(-1.6, 1.1, 11.55, 11.8, -D - .5, -D - .75, 'ffc42e', mat='S')
    M.b(-W - .3, W + .3, 12.6, 13.3, -D - .5, D + .3, T); M.b(-W - .5, W + .5, H - 1.4, H - .7, -D - .7, D + .5, T); M.b(-W - 1, W + 1, H - .7, H + .5, -D - 1.1, D + 1, shade(T, .92)); M.b(-W + .2, W - .2, H + .5, H + .7, -D + .2, D - .2, '6b6f7a')
    for i in range(6): x = -W + 1.2 + i * (2 * W - 2.4) / 5; M.b(x - .35, x + .35, H - 2.3, H - 1.3, -D, -D - .6, T)
    for y in range(3):                                           # quoins
        for k in range(4): h = 13.6 + k * 4; M.m(W - (1.6 if k % 2 else 1.1), W + .12, h, h + 1.6, -D - .14, -D + 1, T) if y == 0 else None
    for f, y in enumerate((15, 22)):
        for i, x in enumerate((-7.2, 0, 7.2)): window(M, x, y, -D, 3.4, 4.6, T, lit=(f, i) in ((0, 2), (1, 0)), box=('ff6f9f', None, 'ffd23c')[i] if f == 0 else None)
    for s in (1, -1):
        for y in (15, 22): M.b(W * s, (W + .12) * s, y, y + 4.6, -2, 2, GLS, mat='S'); M.b(W * s, (W + .5) * s, y - .3, y, -2.5, 2.5, T); M.b(W * s, (W + .35) * s, y + 4.6, y + 4.95, -2.4, 2.4, T)
    back(M, W, D, (4, 15, 22), T)
    for x in (3.5, 7.5):                                         # water tank on legs
        for z in (0, 4): M.b(x - .2, x + .2, H, H + 2.6, z - .2, z + .2, IRON)
    M.b(2.8, 8.2, H + 2.5, H + 2.9, -.7, 4.7, '6b4226'); M.cyl('y', (5.5, H + 5, 2), 4.4, 5, 'a8703f', mat='P'); M.cyl('y', (5.5, H + 4, 2), .3, 5.15, IRON); M.cyl('y', (5.5, H + 6, 2), .3, 5.15, IRON); M.cyl('y', (5.5, H + 7.5, 2), .8, 5.6, '5c3519', mat='P'); M.cyl('y', (5.5, H + 8.1, 2), .7, 3, '5c3519', mat='P')
    fine.rooftop(M, W, D, H - .6, shade(T, .92), '6b6f7a', fan=False); fine.sides(M, W, (15, 22), 4.6, 2, T)
    M.b(-8, -4, H + .6, H + 2.2, 1, 4.5, 'b9bfc9'); M.b(-7.4, -4.6, H + 2.2, H + 2.4, 1.6, 3.9, '3a3f4d'); M.b(-1.4, -.4, H, H + 3.5, 5, 6, shade(B, .8)); return M


def building_b():                                              # bakery house: stepped gable, warm yellow, attic window
    M = Model('BuildingB', 'big', solid=True); W, D, H = 9, 8, 21; B, T = 'ffc65c', 'fff4e0'; R, RD = '3f7fc9', '2f5f9c'
    M.b(-W, W, 0, H, -D, D, B); front(M, W, -D, B, T, 'b0482f', 'fff4e0', 'ff6f9f', 'b0482f'); M.b(-W - .3, W + .3, 12.6, 13.2, -D - .5, D + .3, T)
    M.b(-1.5, 1.5, 10.9, 11.7, -D - .5, -D - .8, 'f0b35a', mat='S'); M.b(-1.1, 1.1, 11.6, 11.95, -D - .5, -D - .8, 'ffca78', mat='S')
    for i, x in enumerate((-5.6, 0, 5.6)): window(M, x, 14.6, -D, 3, 4.6, T, lit=i == 1, box=('ff5a4a', 'ff5a4a', 'ff5a4a')[i])
    back(M, W, D, (4, 14.6), T)
    n = 9
    for i in range(n):                                           # stepped gable + roof shell
        w = W + .9 - i * 1.1; y = H + i * 1.1; M.b(-w, w, y, y + 1.12, -D + .8, D + .8, R if i % 2 else RD); M.b(-w - .1, w + .1, y, y + 1.12, -D - .5, -D + .9, T if i % 1 == 0 else B)
        if i < n - 1: M.b(-w + .9, w - .9, y - .05, y + 1.16, -D - .62, -D, B)
    M.b(-1.2, 1.2, H + n * 1.1, H + n * 1.1 + .8, -D - .7, D + 1, RD); window(M, 0, H + 2.2, -D - .6, 2.6, 3.4, T, lit=True)
    fine.sides(M, W, (14.6,), 4.6, 2, T); fine.shingles(M, W, D - .4, H, R, 8, .9, 1.1)
    M.b(4.2, 6.6, H + 1, H + 10, 2, 4.4, 'b0482f'); M.b(3.9, 6.9, H + 9.6, H + 10.4, 1.7, 4.7, T); M.b(4.7, 6.1, H + 10.4, H + 11, 2.5, 3.9, '3a3f4d')
    for s in (1, -1): M.b(W * s, (W + .12) * s, 14.6, 19.2, -2, 2, GLS, mat='S'); M.b(W * s, (W + .5) * s, 14.3, 14.6, -2.5, 2.5, T); M.b(W * s, (W + .35) * s, 19.2, 19.5, -2.4, 2.4, T)
    return M


def building_c():                                              # creator tower: teal, five floors, giant screen, dish and antenna
    M = Model('BuildingC', 'big', solid=True); W, D, H = 10, 8, 42; B, T = '4a5f9e', 'dfe7f5'
    M.b(-W, W, 0, H, -D, D, B); front(M, W, -D, B, T, '7a5cff', '7a5cff', WHITE, '1b2138')
    for x in (-3, -1, 1, 3): M.b(x - .35, x + .35, 11, 11.7, -D - .5, -D - .8, CY, mat='N')
    M.m(W - 1.4, W + .25, 0, H, -D - .4, -D + 1.2, T); M.m(W - 1.4, W + .25, 0, H, D - 1.2, D + .4, T)
    M.b(-7.6, 7.6, 15, 25.5, -D, -D - .9, '1b2138'); M.b(-7, 7, 15.6, 24.9, -D - .8, -D - 1.05, 'ff3b5c', mat='N')      # giant screen with a play button
    for x, h in ((-2.2, 2.9), (-1.2, 2.3), (-.2, 1.7), (.8, 1.1), (1.8, .5)): M.b(-x - .52, -x + .5, 20.4 - h, 20.4 + h, -D - 1, -D - 1.25, WHITE, mat='N')
    M.b(-6.5, 6.5, 16.2, 16.6, -D - 1, -D - 1.2, 'ffd9e0', mat='N'); M.b(1, 6.5, 16.15, 16.65, -D - 1, -D - 1.25, 'ffc42e', mat='N')
    for f in range(3):
        y = 27.5 + f * 4.7; M.b(-W + 1.4, W - 1.4, y, y + 3.2, -D, -D - .15, GLS, mat='S'); M.b(-W + 1, W - 1, y - .5, y, -D, -D - .6, T)
        for x in (-4.3, 0, 4.3): M.b(x - .2, x + .2, y, y + 3.2, -D, -D - .35, T)
        if f != 1: M.b((-4.1, 0, .2)[f], (-.2, 0, 4.1)[f], y, y + 3.2, -D - .1, -D - .2, LIT, mat='N')
    for s in (1, -1):
        for y in (15, 20.5, 27.5, 32.2, 36.9): M.b(W * s, (W + .12) * s, y, y + 3.2, -4.5, 4.5, GLS, mat='S'); M.b(W * s, (W + .45) * s, y - .5, y, -5, 5, T)
    fine.sides(M, W, (15, 20.5, 27.5, 32.2, 36.9), 3.2, 4.5, T)
    with M.fine(): [M.b(x - .8, x + .8, 29 + f * 4.7, 29.12 + f * 4.7, -D - .1, -D - .3, T) or M.b(x - 1.9, x - .9, 27.6 + f * 4.7, 30.6 + f * 4.7, -D - .1, -D - .24, fine.CLOTH[(f + int(x)) % 6], mat='S') for f in range(3) for x in (-6, -2, 2.2, 6.4)]
    M.b(-W - .6, W + .6, H - .4, H + .8, -D - .7, D + .6, T); M.b(-W + .4, W - .4, H + .8, H + 1, -D + .4, D - .4, '6b6f7a'); M.b(-6, 1, H + .8, H + 4.5, 0, 6, T); M.b(-6.4, 1.4, H + 4.5, H + 5, -.4, 6.4, '7a5cff')
    M.b(5.2, 5.8, H + .8, H + 9, 1.7, 2.3, IRON); M.b(4, 7, H + 6, H + 6.3, 1.8, 2.2, IRON); M.b(4.5, 6.5, H + 7.6, H + 7.9, 1.8, 2.2, IRON); M.b(5.1, 5.9, H + 9, H + 9.8, 1.6, 2.4, 'ff3b30', mat='N')
    M.joint('Dish', (-2.5, H + 7, 2), rx=32); M.b(-2.8, -2.2, H + 5, H + 6.6, 2.7, 3.3, IRON); M.cyl('z', (-2.5, H + 7, 2.2), .4, 4.6, WHITE, 'Dish'); M.cyl('z', (-2.5, H + 7, 1.95), .3, 3.6, 'b9c4d6', 'Dish'); M.b(-2.6, -2.4, H + 6.9, H + 7.1, .4, 2, IRON, 'Dish'); M.b(-2.75, -2.25, H + 6.75, H + 7.25, .1, .6, 'ffc42e', 'Dish'); return M


def creator_camera():                                          # handheld creator camera: fluffy mic, flip screen, glowing record light
    M = Model('CreatorCamera'); K, KL, O = '2b2f3a', '454b5c', 'ff8a1f'
    M.b(-.75, .55, .55, 1.55, -.35, .45, K); M.b(.5, .85, .45, 1.6, -.5, .45, KL); M.b(-.78, .58, 1.42, 1.62, -.38, .48, KL); M.b(-.78, .88, .5, .62, -.4, .48, O)
    M.b(-.45, .25, 1.6, 1.85, -.25, .35, K); M.b(.55, .8, 1.6, 1.7, -.4, -.1, 'ff3b30', mat='N'); M.cyl('y', (.05 - .5, 1.68, .4), .14, .3, KL)
    for r, z0, z1, c in ((.98, -.6, -.33, KL), (.86, -1.0, -.58, K), (.9, -.92, -.82, O), (.96, -1.2, -.98, KL)): M.cyl('z', (-.12, 1.03, (z0 + z1) / 2), z1 - z0, r, c)
    M.cyl('z', (-.12, 1.03, -1.21), .06, .74, '16305c'); M.cyl('z', (-.12, 1.03, -1.24), .05, .5, '3f7fe0'); M.b(-.32, -.14, 1.1, 1.26, -1.29, -1.22, WHITE, mat='S')
    M.b(-.2, 0, 1.85, 2.05, -.1, .1, KL); M.b(-.3, .1, 2.02, 2.42, -.75, .5, '8b90a0'); M.b(-.36, .16, 2.08, 2.36, -.65, .4, 'a7adbd'); M.b(-.24, .04, 1.96, 2.48, -.65, .4, '9aa0b0')          # fluffy mic
    M.joint('Flip', (-.78, 1.0, .4), ry=-28); M.b(-1.75, -.78, .62, 1.5, .34, .46, K, 'Flip'); M.b(-1.68, -.85, .7, 1.42, .45, .49, CY, 'Flip', 'N'); M.b(-1.4, -1.12, .95, 1.2, .48, .52, WHITE, 'Flip', 'N')
    M.b(-.3, .06, .0, .55, -.15, .25, K); M.b(-.4, .16, 0, .14, -.25, .35, O); M.b(-.24, .24, .85, 1.25, .44, .52, CY, mat='N'); return M


ALL = [building, building_b, building_c, fountain, bench, wifi_spot, food_cart, tree, street_lamp, creator_camera]
