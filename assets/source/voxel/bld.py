"""Building helpers. W, D are half sizes. One wide band = one part, piers run right through the house (one part = front and back)."""
from kit import Model, shade
import fine
from town import octo, front, WHITE, INK, IRON, GLS, LIT, CY
GOLD, STONE, DARKW, WOOD = 'ffc42e', 'cfc8b8', '5c3519', 'a8703f'


def new(name, fine=False): return Model(name, 'fine' if fine else 'big', solid=True)
def four(M, x0, x1, y0, y1, z0, z1, col, **k):
    for s in (1, -1): M.m(x0, x1, y0, y1, z0 * s, z1 * s, col, **k)
def ring(M, W, D, y0, y1, col, e=.4, **k): M.b(-W - e, W + e, y0, y1, -D - e, D + e, col, **k)


def floors(M, W, D, y0, y1, n, trim, glass=GLS, nx=4, nz=3, pier=.45, sill=True, lit=((0, 1), (2, 0)), h=.62, mat='S'):
    p = (y1 - y0) / n
    for i in range(n):
        y = y0 + i * p + p * .22; ring(M, W, D, y, y + p * h, glass, .12, mat=mat)
        if sill: ring(M, W, D, y - .5, y, trim, .55)
    for f, b in lit:
        if f < n and b < nx: w = 2 * W / nx; y = y0 + f * p + p * .22; x = W - (b + .5) * w; M.b(x - w / 2 + .3, x + w / 2 - .3, y, y + p * h, -D - .22, -D - .1, LIT, mat='N')
    if pier:
        four(M, W - pier * 2, W + .4, y0, y1, D - pier * 2, D + .4, trim)
        for i in range(1, nx): x = -W + i * 2 * W / nx; M.b(x - pier, x + pier, y0, y1, -D - .4, D + .4, trim)
        for i in range(1, nz): z = -D + i * 2 * D / nz; M.b(-W - .4, W + .4, y0, y1, z - pier, z + pier, trim)
    fine.storeys(M, W, D, y0, y1, n, trim, nx, nz, h, lit)


def roof(M, W, D, y, trim, deck='6b6f7a', ac=True, tank=False, e=.9):
    ring(M, W, D, y - .3, y + 1.1, trim, e); ring(M, W, D, y + 1.1, y + 1.25, deck, -.5)
    if ac: M.b(W * .25, W * .75, y + 1.2, y + 3.6, D * .1, D * .65, 'b9bfc9'); M.b(W * .32, W * .68, y + 3.6, y + 3.9, D * .2, D * .55, '3a3f4d')
    if tank:
        x, z = -W * .45, D * .3; M.b(x - 2.2, x + 2.2, y + 1.2, y + 3.4, z - 2.2, z + 2.2, IRON); M.cyl('y', (x, y + 5.6, z), 4.4, 5, WOOD, mat='P'); M.cyl('y', (x, y + 8, z), .8, 5.6, DARKW, mat='P'); M.cyl('y', (x, y + 5.4, z), .4, 5.2, IRON)
    fine.rooftop(M, W, D, y, trim, deck, tank, ac)


def shop(M, W, z, words, wall, accent, a1=None, a2=WHITE, sign=None, h=11, font=26, col=WHITE):
    """shop floor: plinth, lit windows, door 5 x 8.5, sign board with lettering, striped awning"""
    M.b(-W, W, 0, 1.2, z, z - .45, shade(wall, .55)); d = -W * .5 if W > 7 else 0
    M.b(d - 3.1, d + 3.1, 0, 9.3, z, z - .35, accent); M.b(d - 2.4, d + 2.4, .3, 8.6, z, z - .5, shade(accent, .65)); M.b(d - 1.8, d + 1.8, 3.2, 8, z, z - .58, GLS, mat='S'); M.b(d + 1.5, d + 1.9, 3.6, 5, z, z - .8, GOLD, mat='S'); M.b(d - 3.4, d + 3.4, 0, .35, z, z - 1.5, STONE)
    if W > 7: a, b = d + 4, W - 1.1; M.b(a - .4, b + .4, 1.6, 8.9, z, z - .3, accent); M.b(a, b, 2.2, 8.3, z, z - .42, LIT, mat='N'); M.b((a + b) / 2 - .2, (a + b) / 2 + .2, 2.2, 8.3, z, z - .55, accent)
    if a1:
        n = max(3, int(W * 2 / 3)); w = 2 * W / n; M.joint('Aw', (0, 9.7, z), rx=-20); M.b(-W, W, 9.4, 9.7, z, z - 3.3, a2, 'Aw')
        for i in range(0, n, 2): M.b(-W + i * w, -W + (i + 1) * w, 9.1, 9.78, z, z - 3.45, a1, 'Aw')
    s = sign or shade(accent, .5); M.b(-W + .8, W - .8, h - .6, h + 2.2, z, z - .6, s); M.b(-W + .6, W - .6, h + 2.1, h + 2.5, z, z - .8, accent)
    if words: M.text(-W + 1.2, W - 1.2, h - .3, h + 2, z - .7, words, col, font)
    fine.shopfront(M, W, z, wall, accent, d, d + 4 if W > 7 else 0, W - 1.1 if W > 7 else 0, kind_of(words), h, bool(a1)); fine_wall(M, W, z, wall)


def gable(M, W, D, y, col, wall, n=6, over=1.0, step=1.2, cap=None):
    """stepped gable roof, ridge along z"""
    k = (W + over) / n
    for i in range(n):
        w = W + over - i * k; c = col if i % 2 else shade(col, .86); M.b(-w, w, y + i * step, y + (i + 1) * step + .02, -D - over, D + over, c)
        if i < n - 1: M.b(-w + k + .1, w - k - .1, y + i * step - .02, y + (i + 1) * step + .04, -D - over - .06, D + over + .06, wall)
    M.b(-.6, .6, y + n * step, y + n * step + .6, -D - over - .2, D + over + .2, cap or shade(col, .7))
    fine.shingles(M, W, D, y, col, n, over, step)


def win(M, x, y, z, w, h, frame, lit=False, s=-1):
    """plain framed window: 4 parts"""
    M.b(x - w / 2 - .3, x + w / 2 + .3, y - .3, y + h + .3, z, z + .22 * s, frame); M.b(x - w / 2, x + w / 2, y, y + h, z, z + .32 * s, LIT if lit else GLS, mat='N' if lit else 'S')
    M.b(x - .12, x + .12, y, y + h, z, z + .42 * s, frame); M.b(x - w / 2 - .5, x + w / 2 + .5, y - .6, y - .3, z, z + .7 * s, frame)
    if M.base is None: fine.windowplus(M, x, y, z, w, h, frame, lit, s=s)


def star(M, x, y, z, r, col, s=-1, mat='S'):
    """five-point star in stepped rows"""
    for y0, y1, a, b in ((.62, 1, 0, .15), (.3, .64, 0, .32), (.02, .32, 0, 1), (-.22, .04, 0, .72), (-.5, -.2, 0, .56)): M.b(x - b * r, x + b * r, y + y0 * r, y + y1 * r, z, z + .3 * s, col, mat=mat)
    for t in (1, -1): M.b(x + .22 * r * t, x + .68 * r * t, y - .74 * r, y - .48 * r, z, z + .3 * s, col, mat=mat); M.b(x + .46 * r * t, x + .8 * r * t, y - .96 * r, y - .72 * r, z, z + .3 * s, col, mat=mat)


def kind_of(words):
    w = (words or '').upper(); return 'food' if any(k in w for k in ('FISH', 'MART', 'DINER', 'CAFE', 'RAMEN', 'BAK')) else 'cloth' if any(k in w for k in ('LAUNDRY', 'CAPES', 'SKIN')) else 'tech' if any(k in w for k in ('ARCADE', 'PIXEL', 'NEWS', 'BANK')) else 'all'
def fine_wall(M, W, z, wall):
    with M.fine(): fine.bricks(M, W, -z, 1.4, 13, wall, 26)
