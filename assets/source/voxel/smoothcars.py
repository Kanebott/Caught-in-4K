"""Smooth street cars from assets/source/mesh: 18 original designs, 10 parts each (body colour, trim, glass, four wheels, two invisible boxes to bump into).
Parked<Name> = one model, other colours come from the tint in City.luau. Drive<Name>, Drive<Name>2, ... = own colour and a driver. Tiers follow what such a car costs in real life."""
import json, os
import numpy as np
from kit import Model, rot, HERE, MESH, shade
from avatar import INFO, HAIR
D = json.load(open(os.path.join(HERE, '..', 'mesh', 'cars.json'))); CARS, PAINT = D['info'], dict(D['paint'], taxiyellow='f6b81c'); SC = .92; I3 = np.eye(3)
TIER = {n: c['tier'] for n, c in CARS.items()}; ODDS = dict(Common=60, Uncommon=25, Rare=12, Exotic=3); TIERS = {}       # filled below: drive model -> tier
LOOKS = [('ffcfa0', '3f8fe0', 'Tee', 'Tousle', '7a4a2a', 0), ('9a6340', 'f4f6fa', 'Shirt', 'Curly', '3a2418', 9), ('eda277', 'c8332f', 'Flannel', 'Short', '2b2522', 17), ('ffe0c4', 'ff8fb8', 'Knit', 'Long', 'e8b95a', 3), ('6b4128', '2f8f6a', 'Varsity', 'Afro', '2b2522', 1),
         ('ffcfa0', '3a4460', 'Suit', 'Side', '4a2c1b', 16), ('c98d5e', 'ffc42e', 'Puffer', 'Bob', '2b2522', 21), ('ffcfa0', '8a5ac8', 'Hoodie', 'Fringe', 'c4602b', 19), ('6b4128', 'e84a8f', 'Track', 'Pony', '2b2522', 21), ('eda277', '4a5568', 'Leather', 'Spiky', '2b2522', 16), ('ffe0c4', 'b98a58', 'Vest', 'Balding', 'c9ced8', 0)]


def mesh(M, name, c, s, R, col, tex=None, tr=0, tag=None, shine=0):
    M.tag = tag; M._add(c, s, R, col, None, 'S', 'mesh', tr); M.tag = None; M.parts[-1].update(mesh=name, tex=tex, shine=shine)
def body(M, name, colour, k=SC, at=(0, 0, 0)):
    """the car itself, moved by at"""
    q = CARS[name]; T = lambda p: np.array(p, float) * k + at
    for n, col, tex, tr, sh in (('Paint', colour, None, 0, .10), ('Trim', 'ffffff', 'Palette', 0, 0), ('Glass', '10161e', None, .38, .18)): i = MESH['Car_%s_%s' % (name, n)]; mesh(M, 'Car_%s_%s' % (name, n), T(i['c']), np.array(i['s']) * k, I3, col, tex, tr, n, sh)
    for w, n in zip(q['wheels'], ('WheelFR', 'WheelFL', 'WheelRR', 'WheelRL')): mesh(M, 'Wheel_' + q['rim'], T(w), np.array((q['tw'], 2 * q['R'], 2 * q['R'])) * k, I3 if w[0] > 0 else rot(ry=180), 'ffffff', 'Palette', 0, n)
def hull(M, name, k=SC):
    i = MESH['Car_%s_Paint' % name]; c, s = np.array(i['c']) * k, np.array(i['s']) * k; w = s[0] * .88
    for y0, y1, z in ((.5, s[1] * .55, .97), (s[1] * .5, s[1] * .93, .42)): M.tag = 'Hull'; M._add((0, (y0 + y1) / 2, c[2] + (.4 if z < .5 else 0)), (w, y1 - y0, s[2] * z), I3, 'ffffff', None, 'S', 'box', 1); M.tag = None; M.parts[-1].update(hull=1, spot=1)
ROOM = dict(Toroza=1.9, Orsena=1.95, Nebulon=2.05, Vantello=2.2, Zeffen=2.05)         # low roofs: studs between seat and roof
def driver(M, name, look, k=SC):
    """somebody at the wheel: the same avatar parts, a little smaller, hands on the steering wheel"""
    skin, shirt, top, hair, hc, f = LOOKS[look % len(LOOKS)]; q = CARS[name]; room = min(1, ROOM.get(name, 2.4) / 2.4); g = .74 * k * max(.86, room); seat = np.array(q['driver']) * k + (0, (.30 - max(0, .9 - room) * 2.0) * k, .06); lean = rot(rx=8 + (1 - room) * 60); H = np.array((0, 1.75, 0))
    def put(n, col, tex=None, side=1, chain=()):
        i = INFO['Av_' + n]; c = np.array(i['c']) * (side, 1, 1); R = I3
        for piv, r in chain: c = r @ (c - piv) + piv; R = r @ R
        mesh(M, 'Av_' + n, lean @ (c - H) * g + seat, np.array(i['s']) * g, lean @ R, col, tex, tag='Driver')
    put('Torso', shirt, 'Top_' + top); put('Head%d' % (f % 4), skin, 'Face_%d' % (f // 4)); put('Hair' + hair, hc, 'Strands')
    for s in (1, -1):
        sh = np.array((1.2 * s, 2.95, 0)); el = np.array((1.2 * s, 2.38, 0)); up = (sh, rot(rx=42, rz=-16 * s)); lo = (el, rot(rx=46)); short = top == 'Tee'
        put('ArmU', shirt, 'Top_' + top, s, (up,)); put('ArmL', skin if short else shirt, None if short else 'Top_' + top, s, (lo, up)); put('Hand' + ('' if s > 0 else 'L'), skin, None, 1, (lo, up))
        put('LegU', '3a4460', 'Low_Slacks', s, ((np.array((.4 * s, 1.6, 0)), rot(rx=82)),))


def parked(name):
    def make(): M = Model('Parked' + name); M.whole = .0002; body(M, name, PAINT[CARS[name]['paints'][0]]); hull(M, name); return M
    make.__name__ = 'Parked' + name; return make
def drive(name, i, n):
    full = 'Drive' + name + (str(i + 1) if i else ''); TIERS[full] = TIER[name]
    def make(): M = Model(full); M.whole = .0002; body(M, name, PAINT[CARS[name]['paints'][i]]); driver(M, name, n); return M
    make.__name__ = full; return make
def tints(name): p = [PAINT[c] for c in CARS[name]['paints']]; return [None] + [{p[0]: c} for c in p[1:]]
def car_red(): M = Model('CarRed'); M.whole = .0002; body(M, 'Stallord', 'd3202a'); return M
def car_blue(): M = Model('CarBlue'); M.whole = .0002; body(M, 'Brickton', '2f7de0'); i = INFO['Av_Surfboard']; mesh(M, 'Av_Surfboard', (-.6, 5.99 * SC + .08, .9), np.array(i['s']) * 1.05, I3, 'ffffff', 'Palette', tag='Surfboard'); return M
ALL = [parked(n) for n in CARS] + [drive(n, i, a * 3 + i) for a, n in enumerate(CARS) for i in range(min(3 if TIER[n] == 'Common' else 2, len(CARS[n]['paints'])))] + [car_red, car_blue]


def seats(M, name, k, at=(0, 0, 0), rows=1):
    """invisible spots for the game: where the driver and the passengers sit (top of the cushion, looking forward)"""
    x, y, z = np.array(CARS[name]['driver']) * k + at; M.spot('DriverSeat', x, y, z); M.spot('PassengerSeat1', -x, y, z)
    if rows > 1: M.spot('PassengerSeat2', x, y, z + 3.4 * k); M.spot('PassengerSeat3', -x, y, z + 3.4 * k)
def own_car(): M = Model('Vehicle_Car'); M.whole = .0002; body(M, 'Miravo', PAINT['red'], 1.1); seats(M, 'Miravo', 1.1); return M
def news_van():
    k = 1.08; M = Model('Vehicle_NewsVan', 'big'); M.whole = .0002; body(M, 'Bulko', 'f4f6fb', k); seats(M, 'Bulko', k, rows=2)
    i = INFO['Av_Dish']; s = np.array(i['s']); top = MESH['Car_Bulko_Paint']['s'][1] * k + (MESH['Car_Bulko_Paint']['c'][1] - MESH['Car_Bulko_Paint']['s'][1] / 2) * k; mesh(M, 'Av_Dish', np.array(i['c']) + (0, top - .06, 3.2), s, I3, 'ffffff', 'Palette', tag='Dish')
    for sd in (1, -1):                                            # signs lie flat on the leaning side wall, over the van's own lettering
        M.joint('side%d' % sd, (0, 0, 0), ry=90 * sd); w = 2.80 * k; j = M.joint('news%d' % sd, (0, 3.95 * k, -w), rx=4.5, parent='side%d' % sd); a, b = (.15, 5.5) if sd < 0 else (-5.5, -.15)
        M.b(a - .1, b + .1, 3.9 * k, 5.6 * k, -w - .03, -w + .12, 'd3202a', j, 'S'); M.text(a + .3, b - .3, 4.0 * k, 5.5 * k, -w - .05, 'NEWS', 'ffffff', 32, on=j)
    return M
ALL += [own_car, news_van]
