"""The whole city. Writes assets/models/City.luau (data + small builder that clones the sibling templates) and out/city.json for render_city().
Heights: grass -.5, district ground -.35, road -.2, sidewalk and plaza 0. x = east, z = south."""
import json, math, os, random, re
from kit import HERE, MODELS, ASSETS, shade
from kit import calm, IDS
import smoothcars
import streets
R = random.Random(4000); ALLREC = json.load(open(os.path.join(HERE, 'out', 'models.json'))); REC = {r['name']: r for r in ALLREC}; HAVE = {}; OLD = {}
for r in ALLREC: HAVE.setdefault(r['name'], set()).update(p['col'] for p in r['parts']); OLD.setdefault(r['name'], r)       # a model that waits for its upload is listed twice: the old boxes and the realistic one
SMOOTH = '_turn' in IDS; Q = random.Random(77)              # smooth cars and avatar walkers once their meshes are uploaded
RAW, PUT, MARK, RECTS, CIRC = [], [], [], [], []
GRASS, ROAD, WALK, LINE, WATER, SAND, SNOW, DUNE = '7a9650', 'b9b6b8' if 'City_Asphalt_C' in IDS else '55565b', 'd2c8ba', 'eef0ea', '3f9fdc', 'ecd9a0', 'eef4fb', 'e0b070'


K, HALF, CURB = streets.K, streets.HALF, streets.HALF + streets.WALK; at = streets.to       # at(x, z): a place given in the first map's numbers -> where it is now
def raw(x0, x1, y0, y1, z0, z1, col, mat='S', solid=True, tr=0):                         # old numbers
    mx, mz = (x0 + x1) / 2, (z0 + z1) / 2; new(at(x0, mz)[0], at(x1, mz)[0], y0, y1, at(mx, z0)[1], at(mx, z1)[1], col, mat, solid, tr)
GM = {'7a9650': 'Grass', 'c9b79a': 'Pavement', 'e0d6c2': 'Pavement', 'a8a49c': 'Pavement', 'bdb8ae': 'Pavement', '6fb85a': 'Grass', '8be05f': 'Grass', '4a9a48': 'Grass', '6d7a62': 'Ground', '7fcf62': 'Grass', 'ecd9a0': 'Sand', 'd9c58f': 'Sand', 'e0b070': 'Sand', 'eef4fb': 'Snow', 'b8b2a4': 'Concrete', 'c4b8a4': 'Cobblestone', 'c99a62': 'WoodPlanks', 'aebde0': 'Pavement', 'b9b4aa': 'Pavement', 'dcd6c8': 'Pavement', 'c9a58a': 'Brick', 'e6e1d5': 'Pavement', 'd6cfc0': 'Pavement', 'cfc6b4': 'Grass', '8a6a45': 'Ground', '6f5638': 'Ground', 'd8cdb8': 'WoodPlanks', 'b3a68f': 'WoodPlanks', 'e3c48f': 'WoodPlanks', '9d9a94': 'Concrete', '7d8088': 'Asphalt', 'a9a69e': 'Pavement', '8a8498': 'Slate'}
LAWN = {'4f8f45': '6b8446', '6aa83c': '74904a', '7fbf4a': '809a54', '8fdc6c': '86a05c', '4a9a48': '6b8446'}      # real lawns are olive, not neon
def new(x0, x1, y0, y1, z0, z1, col, mat='S', solid=True, tr=0):
    if col == 'cfc6b4': col = '86c46a'                                                    # corner gardens are green now
    if mat == 'S' and tr == 0: mat = GM.get(col, 'S')
    col = LAWN.get(col, col) if mat == 'Grass' else col
    RAW.append((min(x0, x1), max(x0, x1), y0, y1, min(z0, z1), max(z0, z1), col, mat, solid, tr))
def tiled(x0, x1, y0, y1, z0, z1, col, mat='S', solid=True, tr=0, n=1000):       # parts can be 2048 long at most, smaller pieces stream better
    nx, nz = math.ceil((x1 - x0) / n), math.ceil((z1 - z0) / n)
    for i in range(nx):
        for k in range(nz): raw(x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, y0, y1, z0 + (z1 - z0) * k / nz, z0 + (z1 - z0) * (k + 1) / nz, col, mat, solid, tr)
def height(x, z):
    h = -.5
    for x0, x1, y0, y1, z0, z1, c, m, s, t in RAW:
        if s and t == 0 and x0 <= x <= x1 and z0 <= z <= z1 and y1 < 3: h = max(h, y1)
    return h


# ------------------------------------------------------------------ ground, coast and roads
def rect(*a): RECTS.append(a)
def keep(x0, x1, z0, z1): mx, mz = (x0 + x1) / 2, (z0 + z1) / 2; RECTS.append((at(x0, mz)[0], at(x1, mz)[0], at(mx, z0)[1], at(mx, z1)[1]))
def pin(n, x, y, z, yaw=0, s=1, tint=None): X, Z = at(x, z); PUT.append((n, X, y, Z, yaw % 360, s, tint))
def style(x, z):
    x, z = x / K, z / K
    if abs(x) > 900: return ('5a5650', 'c9a56a', 'f3e3b0') if x > 0 else ('5c626c', 'e4ecf4', LINE)
                                                                        # road, pavement, line colour by district
    if x < -395 and abs(z) <= 230: return ROAD, 'd8cbb8', LINE
    if x > 395 and abs(z) <= 230: return ROAD, 'cac6be', LINE
    if x < -450 and z < -450: return ROAD, 'a8a19e', LINE
    if x > 450 and z < -450: return ROAD, 'a6a8ae', LINE
    if x < -430 and z > 395: return ROAD, 'd8cdbb', LINE
    return ROAD, WALK, LINE
def ground():
    tiled(-1060, 1060, -14, -.5, -1060, 760, GRASS, n=530)
    tiled(EAST * -1 - 70, EAST + 70, -26, -22, 760, 1230, 'd9c58f', n=850)                                              # sea bed; the water itself is Terrain (city_tail.luau)
    tiled(-440, 1060, -14, .6, 754, 760, 'b8b2a4', n=500)              # quay wall, open at the beach
    for i in range(1, 6): raw(-790, -440, -24, -.5 - i * 1.1, 760 + (i - 1) * 9, 760 + i * 9, 'ecd9a0')                        # beach down into the water
    raw(-790, -440, -14, -.45, 728, 761, 'ecd9a0')
    P = lambda x0, x1, z0, z1, c, y=-.35: tiled(x0, x1, -1.3, y, z0, z1, c, n=500)
    P(-215, 215, -215, 215, 'b9b4aa'); P(-440, 375, 500, 754, 'c4b8a4'); P(400, 900, -250, 250, 'bdb8ae'); P(-900, -400, -250, 250, '7a9650'); P(-300, 300, -850, -450, '4a9a48'); P(-850, -450, -850, -450, '6d7a62'); P(450, 850, -850, -450, '343a5c'); P(375, 625, 500, 752, 'c99a62'); P(-775, -440, 395, 728, '7a9650')
    raw(-69, 69, -1.2, .02, -69, 69, 'dcd6c8'); raw(-69, 69, -1.1, .04, -2, 2, 'c9a58a'); raw(-2, 2, -1.1, .04, -69, 69, 'c9a58a')
    for i in range(6): raw(-69 + i * 26, -57 + i * 26, -1.1, .035, -69, 69, 'e6e1d5') if i % 2 else None
    raw(614, 686, -1.2, .02, -36, 36, 'f0f4fb'); raw(622, 678, -1.1, .05, -28, 28, 'a8a49c'); raw(631, 669, -1.1, .07, -19, 19, 'f0f4fb')
    for i in range(6):
        for k in range(6): raw(-686 + i * 12, -674 + i * 12, -1.2, .02, -36 + k * 12, -24 + k * 12, 'c9b79a' if (i + k) % 2 else 'e0d6c2')
    raw(-676, -624, -1.2, .02, -676, -624, '8a8498'); raw(620, 680, -1.2, .02, -680, -620, '232846'); raw(624, 676, -1.1, .04, -676, -624, '3fe8ff', 'N'); raw(626, 674, -1.1, .06, -674, -626, '2a305a')
    for k in range(8): x = 519 + k * 9 if k < 4 else 740 + (k - 4) * 9; [raw(x - .4, x + .4, -.6, -.3, a, b, ('3fe8ff', 'ff4fd0')[k % 2], 'N', False) for a, b in ((-768, -532),)]
    # squares of the core blocks: light paving where people gather, grass where they rest
    for x0, x1, z0, z1, c in ((-192, -115, -69, 69, 'd6cfc0'), (115, 192, -69, 69, 'd6cfc0'), (-69, 69, -192, -115, 'd6cfc0'), (-69, 69, 115, 192, 'd6cfc0'), (-192, -115, -192, -115, 'cfc6b4'), (115, 192, -192, -115, 'cfc6b4'), (-192, -115, 115, 192, 'cfc6b4'), (115, 192, 115, 192, 'cfc6b4'),
                              (-69, 69, 238, 357, 'a9a69e'), (-192, -115, 238, 357, 'd6cfc0'), (115, 192, 238, 357, 'd6cfc0'), (115, 192, -357, -238, '9d9a94'), (-192, -115, -357, -238, '7d8088'), (-69, 69, -357, -238, 'd6cfc0')): raw(x0, x1, -1.2, -.05, z0, z1, c); None
    for i in range(7): raw(-186 + i * 10.4, -185.5 + i * 10.4, -.4, -.03, -261, -240, 'f4f4f0', 'S', False)                             # parking bays
    # dirt trail through the wilds: straight in, then a loop
    for x0, x1, z0, z1 in ((-13, 13, -556, -470), (-143, 143, -582, -556), (-143, 143, -813, -787), (-143, -117, -787, -582), (117, 143, -787, -582)): raw(x0, x1, -1.2, -.2, z0, z1, '8a6a45'); keep(x0 - 2, x1 + 2, z0 - 2, z1 + 2); [raw(*((a, a + 1.6, -1.2, -.1, z0, z1) if z1 - z0 > x1 - x0 else (x0, x1, -1.2, -.1, a, a + 1.6)), '6f5638') for a in ((x0, x1 - 1.6) if z1 - z0 > x1 - x0 else (z0, z1 - 1.6))] if x1 - x0 != 26 or z1 - z0 > 100 else None
    for x, z, w, d in ((-205, -560, 80, 60), (215, -745, 100, 70), (215, -540, 70, 50)):                                  # swamp ponds
        for a, b in ((1, .62), (.62, 1), (.84, .84)): raw(x - w / 2 * a, x + w / 2 * a, -1.2, -.2, z - d / 2 * b, z + d / 2 * b, '5a8f4a', 'S'); raw(x - w / 2 * a + 3, x + w / 2 * a - 3, -1.1, -.12, z - d / 2 * b + 3, z + d / 2 * b - 3, '4fb58a', 'S')
        keep(x - w / 2, x + w / 2, z - d / 2, z + d / 2)
FLOOR = []


# ------------------------------------------------------------------ placing
def size(name, yaw, s): w, h, d = REC[name]['size']; return ((w, d) if int(round(yaw)) % 180 == 0 else (d, w) if int(round(yaw)) % 90 == 0 else (max(w, d) * 1.1,) * 2), h
def blocked(x, z, w, d, pad=.5):
    a, b, c, e = x - w / 2 - pad, x + w / 2 + pad, z - d / 2 - pad, z + d / 2 + pad
    if any(p < b and q > a and r < e and s > c for p, q, r, s in RECTS): return True
    return any(math.hypot(max(a - cx, 0, cx - b), max(c - cz, 0, cz - e)) < cr for cx, cz, cr in CIRC)
def put(name, x, z, *a, **k): return putn(name, *at(x, z), *a, **k)
def putn(name, x, z, yaw=0, s=1, tint=None, y=None, force=False, block=True, pad=.5):
    (w, d), _ = size(name, yaw, s); w *= s; d *= s
    if not force and blocked(x, z, w, d, pad): return False
    if block: RECTS.append((x - w / 2, x + w / 2, z - d / 2, z + d / 2))
    PUT.append((name, x, (height(x, z) if y is None else y) - REC[name].get('sink', 0) * s, z, yaw % 360, s, tint)); return True
def near(name, x, z, yaw=0, s=1):                                                   # closest free place to a wish
    x, z = at(x, z)
    for r in range(0, 90, 5):
        for k in range(1 if r == 0 else 16):
            if putn(name, x + r * math.cos(k * math.tau / 16), z + r * math.sin(k * math.tau / 16), yaw, s): return True
    print('no room for', name, x, z)
def row(names, axis, line, side, a, b, gap=3, back=8, tints=None, step=5):
    """buildings along a street: axis 'x' = street runs along x at z = line; side +1 = on the +z / +x side, fronts face the street"""
    c, i, miss = a, 0, 0; yaw = {('x', 1): 0, ('x', -1): 180, ('z', 1): 90, ('z', -1): -90}[axis, side]
    while c < b:
        ok = False
        for k in range(len(names)):
            n = names[(i + k) % len(names)]; w, h, d = REC[n]['size']
            if c + w > b: continue
            m = c + w / 2; o = line + side * (HALF + 1 + back + d / 2); t = tints[n][R.randrange(len(tints[n]))] if tints and n in tints else None; q = REALT.get(n); t = {**(t or {}), **(q[RT.randrange(len(q))] or {})} or None if q else t
            if putn(n, *((m, o) if axis == 'x' else (o, m)), yaw, tint=t): c += w + gap; i += k + 1; ok = True; break
        if not ok: c += step
RT = random.Random(12); B3 = ('8a4534', 'b8876a', '9c5a3c', '6d3d33', 'c49a72', 'a89a86'); S3 = ('e6d9bd', 'c9a679', 'b9c0b4', 'd8b8a0', 'a9b4bd', 'cdb0a0')      # wall colours of the realistic houses: brick and plaster tones of an old town
def walls(c, L): return [None] + [{c: t} for t in L if t != c]
REALT = {n: walls(c, L) for n, c, L in (('BuildingB', 'a8553c', B3), ('BuildingC', '4a484b', ('6d3d33', '8a4534', '55606a', '7a6a5c')), ('Flats', 'cfae82', S3), ('Building', '96503c', B3), ('FlatsTall', 'b8876a', B3), ('Cottage', '96634a', ('7a4f3b', 'b08a68', 'c9b28e', '8f8478', '6e5a52')), ('ToonHouseA', 'e8a0a8', ('b9d3c0', 'f0d9b0', 'b4c6dc')), ('ToonHouseB', '8fb8b4', ('d99a7c', 'c98ab0', 'a9b87c')), ('ToonHouseC', 'ecd08a', ('e6b0a0', 'b9cfe0', 'd4c0dc')), ('ToonHouseD', 'c98ab0', ('8fb0c4', 'd9a05c', '9cb088')),
         ('CrookedHouse', '5d5a63', ('4e4a4c', '6b625c', '54606a')), ('OfficeTower', 'c9b08a', ('b59a7c', 'c4bcae', 'a88468')), ('DecoTower', 'a86a4c', ('c0a484', '8a5444')), ('CapeBlock', 'c3a27c', ('b0b6bc', 'a88a70')), ('CapeBlockB', '9c4f3c', B3), ('GlassTower', '8d9aa8', ('a89c8c', '75808c')), ('FishMarket', '7f8f98', ('a8553c', 'b8a688')), ('NeonTowerB', '5a4a56', ('6d3d33', '4c5664')), ('LoftHome', '8a4534', ('a87a5c', '6a5248')), ('DesertHouse', 'd9a878', ('e6c8a0', 'c98f68')))}
def rowk(names, axis, line, side, a, b, *r_): row(names, axis, line * K, side, a * K, b * K, *r_)
def line_of(names, axis, line, a, b, step, yaw=0, s=1, tints=None):
    n = max(1, int((b - a) / step)); 
    for k in range(n + 1): m = a + (b - a) * k / n; nm = names[k % len(names)]; put(nm, *((m, line) if axis == 'x' else (line, m)), yaw, s=s, pad=0, tint=tints and tints[k % len(tints)])
def scatter(names, x0, x1, z0, z1, n, smin=.85, smax=1.2, pad=1.5, tints=None, tries=4, turn=True):
    done = 0
    for _ in range(n * tries):
        if done >= n: break
        nm = R.choice(names); done += bool(put(nm, R.uniform(x0, x1), R.uniform(z0, z1), R.randrange(24) * 15 if turn else R.randrange(4) * 90, R.uniform(smin, smax), pad=pad, tint=tints and R.choice(tints)))
def mark(name, x, z, *a, **k): markn(name, *at(x, z), *a, **k)
def markn(name, x, z, yaw=0, y=None, size=None): MARK.append((name, x, height(x, z) if y is None else y, z, yaw, *(size or ())))
def spot(p, name, lx, ly, lz, size=None, turn=0):
    """marker at a place given in the own space of a model that was put at p = (x, z, yaw); size = exact part (a screen), centre given"""
    x, z, yaw = p; a = math.radians(yaw); markn(name, x + lx * math.cos(a) + lz * math.sin(a), z - lx * math.sin(a) + lz * math.cos(a), yaw + turn, ly, size)
SCREENS = [((-104, -104), 180), ((-560, 26), 90), ((560, -26), -90), ((-90, 600), 0), ((560, -540), 180)]                     # street billboards: old place, facing
def landmarks():
    """what the master plan adds to the city: Newsroom, mechanic, homes to buy, big screens. Placed first, everything else keeps its distance."""
    F = dict(force=True); putn('Newsroom', 0, 217, 0, **F); p = (0, 217, 0); spot(p, 'Newsroom', 0, .6, -2); spot(p, 'Billboard_1', 0, 47, -12.7, (38.4, 24.4, .2))
    putn('MechanicShop', -200, -431, 180, **F); spot((-200, -431, 180), 'Mechanic', 0, .4, -19)
    for n, x, z, yaw, dz in (('Studio', 224, -346, 180, -16), ('Beach', -960 * K, at(-960, 700)[1], 180, -33), ('Chalet', -1500 * K, -78, 180, -18), ('Bunker', 1560 * K, 92, 0, -36)):
        putn('Property_' + n, x, z, yaw, **F); spot((x, z, yaw), 'Property_' + n, dict(Studio=9, Beach=2.4, Chalet=9, Bunker=10)[n], .4, dz)
    putn('SkyLift', 395, 0, 90, **F); markn('Property_SkyVilla', 395, 0, 90, 1.5); PUT.append(('Property_SkyVilla', 395, 300, 0, 90, 1.6, None))
    for i, ((x, z), yaw) in enumerate(SCREENS): n = len(PUT); near('BigScreen', x, z, yaw); assert len(PUT) > n, x; q = PUT[-1]; spot((q[1], q[3], yaw), 'Billboard_%d' % (i + 2), 0, 26.2, -.95, (30.8, 17.8, .2))


# ------------------------------------------------------------------ moments: default spots come from the config; every one has a square, court or park of its own, never the road
DOWN = dict(ExamPass=(-50, 50), TwoCoffees=(50, 50), LiveMicFail=(-24, -54), WrongWave=(50, -50), RaccoonCake=(-50, -22),
            BinBagSplit=(-275, -42), UmbrellaShare=(-275, 42), LedgeCat=(-141, -42), ParkingFight=(-141, 42), FallingTray=(141, -42), IceCreamKarma=(141, 42), UfoHello=(275, 42), PuppyParade=(275, -42),
            WindowCleaner=(-139, -139), HeroRevolvingDoor=(-42, -141), RobotPortal=(42, -141), VendingJackpot=(139, -139), ArcadeChampion=(-139, 139), KnightAtTheATM=(-42, 141), FrozenMascot=(42, 141), LotteryWin=(139, 139), JanitorPiano=(275, 153),
            ChessRage=(-297, -297), BrakesGone=(-150, -290), SewerBurp=(141, -285), LostBalloon=(297, -297), OldSongDance=(-297, 297), FlashMob=(-141, 285), BrokenBus=(0, 285), HatDog=(141, 285), RobotWrongGuest=(297, 297),
            BridgeClash=(215, 862), ElevatorDrones=(541, -652), VillainHelps=(650, 0), FirstFlight=(600, -130), WrongStatue=(705, -115), HeroLanding=(712, 118), RetiredHero=(575, 125), PianoRope=(-545, -110), RabbitShow=(-575, 118), Treehouse=(-712, 120), DominoRun=(-800, 110), PieContest=(-712, -120), CopySteps=(-755, -580), PeekingPumpkin=(-545, -700),
            HarborRainbow=(-60, 705), FireworkShow=(-190, 705), GoosePhotobomb=(-150, 570), MeltedSculpture=(-60, 570), UmbrellaTakeoff=(60, 570), SeagullMob=(150, 570), SoldierHome=(-600, 692), FirstSprout=(-690, 692), IceCreamTruck=(-510, 692))
def moments():
    from moments import load
    spots = {k: (m['spot']['x'], m['spot']['z'], m['spot'].get('yaw', 0)) for k, m in load().items() if not m.get('tool') and not m.get('share') and not m.get('site') and not m.get('wild')}
    for k, v in DOWN.items(): assert k in spots, k; spots[k] = (*v, 90 if k == 'BridgeClash' else spots[k][2])
    spots = {k: (*at(x, z), yaw) for k, (x, z, yaw) in spots.items()}
    from insane_plan import SPOT
    for k, (x, z, r) in SPOT.items(): spots[k] = (x, z, 0); CIRC.append((x, z, r))
    for k, (x, z, yaw) in spots.items(): CIRC.append((x, z, 26 if k in ('SlimeSneeze', 'BrokenBus', 'BrakesGone') else 20))
    return spots


ISLAND = []
BRICK = {'Building': [None, {'c4573c': '8a6a9c', '2f6b52': '3a3352'}, {'c4573c': '5b8f7a'}, {'c4573c': 'd98a4a'}], 'BuildingB': [None, {'ffc65c': '9fd8c0', '3f7fc9': 'c2553f', '2f5f9c': '9c3f2f'}, {'ffc65c': 'f2a0a8', '3f7fc9': '6a4f8f', '2f5f9c': '53407a'}], 'Flats': [None, {'b5523c': '7a6a9c'}, {'b5523c': 'c98a4a'}],
         'FlatsTall': [None, {'f2c078': '9fc8d8'}, {'f2c078': 'e89a8a'}], 'OfficeTower': [None, {'3f6fb5': '5a8f7f', '8fd8ff': 'a8ecd8'}, {'3f6fb5': 'c2604a', '8fd8ff': 'ffd9b0'}], 'BuildingC': [None, {'4a5f9e': '3f7a74'}],
         'Cottage': [None, {'ffe0b0': 'b8dcf0', 'd9574a': '3f6f9c'}, {'ffe0b0': 'd0e8b8', 'd9574a': '4f8a5c'}, {'ffe0b0': 'f5c0c8', 'd9574a': '7a4f8f'}], 'CapeBlock': [None, {'5fa0e8': 'e8eef8'}, {'5fa0e8': 'd8555a'}], 'Taxi': [None]}
CARS = ['ParkedSedan', 'ParkedVan', 'ParkedPickup', 'ParkedTaxi', 'ParkedHatch', 'ParkedSedan']; CT = [None, {'e8534a': 'f0f0f4', '3f8fd0': 'ff9a3c', '4fae6a': '4a5568', '8a6ad8': 'e8453c'}, {'e8534a': '2f7de0', '3f8fd0': 'f5e6c8', '4fae6a': 'c2453c', '8a6ad8': 'f0f0f4'}, {'e8534a': '3f4658', '3f8fd0': '7a5cd8', '4fae6a': 'e8b23a', '8a6ad8': '4fb8c8'}]
def smooth_car(room=99):
    """a random parked car: tier by the street odds, then model and colour; room = studs of space along the street"""
    t = Q.choices(list(smoothcars.ODDS), list(smoothcars.ODDS.values()))[0]; n = Q.choice([k for k, v in smoothcars.TIER.items() if v == t and REC['Parked' + k]['size'][2] <= room] or ['Kivo']); return 'Parked' + n, Q.choice(smoothcars.tints(n))
PLOTS = [(x * K + (CURB + 29) * s, 380 * K + CURB + 44 + i * 88, 90 * s) for x, s in ((-760, 1), (-600, -1), (-600, 1), (-440, -1)) for i in range(3)]             # twelve building plots; yaw 90 looks west, -90 east


def block(x0, x1, z0, z1, names, gap=.6, back=8, tints=BRICK, sides='NSWE', open_=()):
    """buildings all round a block, fronts to the street. x0..z1 are street centre lines. open_: (side, from, to) stays free as an entrance"""
    x0, x1, z0, z1 = x0 * K, x1 * K, z0 * K, z1 * K; open_ = [(s, a * K, b * K) for s, a, b in open_]
    for s, a, b in open_: RECTS.append({'N': (a, b, z0 + CURB, z0 + CURB + 27), 'S': (a, b, z1 - CURB - 27, z1 - CURB), 'W': (x0 + CURB, x0 + CURB + 27, a, b), 'E': (x1 - CURB - 27, x1 - CURB, a, b)}[s])
    for s in sides:
        n = names[R.randrange(len(names)):] + names
        if s == 'N': row(n, 'x', z0, 1, x0 + CURB, x1 - CURB, gap, back, tints)
        if s == 'S': row(n, 'x', z1, -1, x0 + CURB, x1 - CURB, gap, back, tints)
        if s == 'W': row(n, 'z', x0, 1, z0 + CURB, z1 - CURB, gap, back, tints)
        if s == 'E': row(n, 'z', x1, -1, z0 + CURB, z1 - CURB, gap, back, tints)
    for s, a, b in open_: RECTS.pop(next(i for i in range(len(RECTS) - 1, -1, -1) if RECTS[i] == {'N': (a, b, z0 + CURB, z0 + CURB + 27), 'S': (a, b, z1 - CURB - 27, z1 - CURB), 'W': (x0 + CURB, x0 + CURB + 27, a, b), 'E': (x1 - CURB - 27, x1 - CURB, a, b)}[s]))
def fill(names, x0, x1, z0, z1, n, step=13, **k):
    """courts and gardens are laid out in rows round the middle, not thrown in: each ring has its own rhythm of things"""
    x0, x1, z0, z1 = x0 * K + CURB + 5, x1 * K - CURB - 5, z0 * K + CURB + 5, z1 * K - CURB - 5; step *= 1.15; done = 0; ring = 0
    while x1 - x0 > 8 and z1 - z0 > 8 and done < n * 2:
        nx, nz = max(1, round((x1 - x0) / step)), max(1, round((z1 - z0) / step)); P = [(x0 + (x1 - x0) * i / nx, z, y) for i in range(nx + 1) for z, y in ((z0, 180), (z1, 0))] + [(x, z0 + (z1 - z0) * i / nz, y) for i in range(1, nz) for x, y in ((x0, -90), (x1, 90))]
        P.sort(key=lambda p: math.atan2(p[1] - (z0 + z1) / 2, p[0] - (x0 + x1) / 2)); two = [names[ring * 2 % len(names)], names[(ring * 2 + 1) % len(names)]]
        for i, (x, z, y) in enumerate(P): done += bool(putn(two[i % 2], x, z, y, pad=.8))
        x0 += step; x1 -= step; z0 += step; z1 -= step; ring += 1
def paths(x0, x1, z0, z1, c='d9cbaa'):
    """park block: a cross of paths from street to street, trees keep off it"""
    x0, x1, z0, z1 = x0 * K, x1 * K, z0 * K, z1 * K; mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
    for a, b, d, e in ((mx - 4, mx + 4, z0 + CURB, z1 - CURB), (x0 + CURB, x1 - CURB, mz - 4, mz + 4)): new(a, b, -1.2, -.06, d, e, c, 'Cobblestone'); new(a - .8, b + .8, -1.2, -.1, d, e, shade(c, .82)) if b - a < 10 else new(a, b, -1.2, -.1, d - .8, e + .8, shade(c, .82)); RECTS.append((a, b, d, e))


EAST, WEST, NORTH = 1700, -1700, -1060                          # old numbers: how far the land reaches now
def outland_ground():
    tiled(1060, EAST + 60, -14, -.45, -700, 760, DUNE, n=640); tiled(WEST - 60, -1060, -14, -.45, -700, 760, SNOW, n=640)
    for i in range(1, 6): raw(-1400, -790, -14, -.5 - i * 1.1, 760 + (i - 1) * 9, 760 + i * 9, SAND)                    # the beach runs on to the west
    raw(-1400, -790, -14, -.42, 690, 761, SAND); tiled(1060, EAST + 60, -14, .6, 754, 760, 'b8b2a4', n=640); tiled(-1760, -1400, -14, .6, 754, 760, 'b8b2a4', n=400)
    new(*AIR[:2], -1.2, -.2, *AIR[2:], '55585f', 'Asphalt'); x0, x1, z0, z1 = AIR; m = (x0 + x1) / 2; RECTS.append((x0 - 8, x1 + 8, z0 - 8, z1 + 8))
    for i in range(11): z = z0 + 40 + i * (z1 - z0 - 80) / 10; new(m - 1, m + 1, -.3, -.14, z - 12, z + 12, 'f4f4f0', 'S', False)
    for z in (z0 + 8, z1 - 32): [new(m - 25 + i * 7.4, m - 21 + i * 7.4, -.3, -.14, z, z + 24, 'f4f4f0', 'S', False) for i in range(7)]
    for s in (1, -1): new(m + 33 * s - .5, m + 33 * s + .5, -.3, -.14, z0 + 4, z1 - 4, 'ffc42e', 'S', False); [new(m + 35 * s - .5, m + 35 * s + .5, -.3, .5, z0 + 20 + i * 45 - .5, z0 + 20 + i * 45 + .5, '8fe6ff', 'N', False) for i in range(int((z1 - z0) / 45))]
    new(x1, x1 + 130, -1.2, -.22, z0 + 170, z0 + 330, '9a9ea6', 'Concrete'); RECTS.append((x1, x1 + 130, z0 + 170, z0 + 330))
    for a, b, c, d in ((-1560, -1500, 60, 130), (1500, 1560, -340, -280)): pass
AIR = (1290 * K, 1290 * K + 80, -350 * K + 28, -350 * K + 28 + 390)                                                      # runway in the desert block north of the main road


LAND = []                                                      # (kind, x, z, w, d) of what countryside() placed
def countryside(part):
    """fields, lakes, woods and an oasis: from the map and from every tower the land round the city is worked land, not lawn"""
    C = random.Random({'green': 21, 'snow': 5, 'desert': 8}[part])
    def blob(x, z, w, d, y, col, mat='S', solid=True, steps=((1, .5), (.84, .8), (.5, 1))): [new(x - w / 2 * a, x + w / 2 * a, -1.2, y + i * .012, z - d / 2 * b, z + d / 2 * b, col, mat, solid) for i, (a, b) in enumerate(steps)]
    def free(x, z, w, d, pad): return not blocked(x, z, w, d, pad)
    def field(x, z, w, d):
        soil, a, b, m = C.choice((('8a6242', '7fbf4a', '6aa83c', 'Grass'), ('b98a4a', 'f0c95a', 'e2b548', 'S'), ('7a5638', 'a5744a', '94663f', 'Ground'), ('8a6242', 'e88a3c', '6aa83c', 'S'), ('6f9a48', 'c79be8', 'a77ad4', 'S'), ('6f9a48', 'f2708a', 'f6f0e0', 'S')))
        new(x - w / 2, x + w / 2, -1.2, -.4, z - d / 2, z + d / 2, soil, 'Ground'); n = 9; q = (d - 8) / n
        for i in range(n): zz = z - d / 2 + 4 + q * i; new(x - w / 2 + 4, x + w / 2 - 4, -.6, .15 if m == 'Ground' else .7, zz + q * .16, zz + q * .84, a if i % 2 else b, m, False)
    def lake(x, z, w, d, shore, wat): blob(x, z, w, d, -.42, shore, GM.get(shore, 'S')); blob(x, z, w - 12, d - 12, -.34, wat, 'S'); blob(x + w * .05, z - d * .04, w * .6, d * .5, -.29, shade(wat, .86), 'S')
    def wood(x, z, w, d, names, floor, mat, k=1.):
        blob(x, z, w, d, -.44, floor, mat); LAND.append(('wood', x, z, w, d))
        for _ in range(int(w * d / 330)):
            a, q = C.uniform(0, math.tau), math.sqrt(C.random()) * .46; putn(C.choice(names), x + w * q * math.cos(a), z + d * q * math.sin(a), C.randrange(24) * 15, C.uniform(.9, 1.7) * k, pad=.2)
    def place(kind, n, zones, w, d, pad, fn):
        done = 0
        for _ in range(n * 60):
            if done >= n: break
            x0, x1, z0, z1 = C.choice(zones); a, b = C.uniform(*w), C.uniform(*d)
            if x1 - x0 < a or z1 - z0 < b: continue
            x, z = C.uniform(x0 + a / 2, x1 - a / 2), C.uniform(z0 + b / 2, z1 - b / 2)
            if not free(x, z, a, b, pad): continue
            fn(x, z, a, b); done += 1
            if kind != 'wood': LAND.append((kind, x, z, a, b)); RECTS.append((x - a / 2, x + a / 2, z - b / 2, z + b / 2))
        print(kind, done, 'of', n)
    green = [(-1330, 1330, -1310, -1130), (-560, -405, -1110, -590), (405, 560, -1110, -590), (-1360, -1130, -1130, -600), (1130, 1360, -1130, -600), (-1365, -1215, -500, 830), (1215, 1365, -500, 830), (840, 1365, 570, 965)]
    snow, desert = [(-2170, -1450, -860, 870)], [(1450, 2170, -860, 940)]
    farm = green[:1] * 3 + green[3:5] + green[7:] * 2
    if part == 'green':
        for x, z, yaw in ((-900, -1215, 0), (150, -1215, 0), (950, -1215, 0), (1080, 760, 90)):
            if putn('Barn', x, z, yaw): [near('Haybale', (x + dx) / K, (z + 24) / K, C.randrange(24) * 15) for dx in (-16, 14, 20)]
            else: print('no room for a barn', x, z)
        place('lake', 7, green, (90, 170), (70, 120), 6, lambda *a: lake(*a, 'd9c58f', '4aa8dc')); place('field', 26, farm, (90, 170), (64, 100), 6, field)
        place('wood', 30, green, (70, 150), (60, 110), 0, lambda *a: wood(*a, ['Pine', 'Pine', 'TreeRound', 'Pine'], '4f8f45', 'Grass', 1.25))
    if part == 'snow':
        place('ice', 5, snow, (80, 150), (60, 110), 8, lambda *a: lake(*a, 'd4e4f2', 'a5dcf4')); place('wood', 16, snow, (90, 170), (70, 130), 0, lambda *a: wood(*a, ['SnowPine'], 'c9dcea', 'Snow'))
    if part == 'desert':
        place('oasis', 2, desert, (110, 150), (90, 120), 8, lambda *a: lake(*a, '7fbf4a', '46b8c8'))
        for k, x, z, w, d in [q for q in LAND if q[0] == 'oasis']: [putn('PalmTree', x + (w / 2 + 5) * math.cos(a), z + (d / 2 + 5) * math.sin(a), C.randrange(24) * 15, C.uniform(1, 1.5), pad=0) for a in [i * math.tau / 11 for i in range(11)]]
        place('dry', 9, desert, (90, 190), (50, 90), 0, lambda x, z, w, d: (blob(x, z, w, d, -.4, 'c9824e', 'Sand'), blob(x, z, w * .7, d * .6, -.36, 'b56f40', 'Sand')))


def outland():
    R2 = random.Random(9); E, W = EAST * K, WEST * K; far = lambda x, z: not blocked(x, z, 1, 1)
    # ---- desert: canyon on the main road, airfield, bunker, a few houses
    for x in (930, 1080): putn('MesaArch', x * K, 0, 90, force=True)
    for x, z, n in ((985, 62, 'MesaB'), (1090, 68, 'MesaB'), (985, -66, 'MesaB'), (1095, -70, 'MesaB')): putn(n, x * K, z * K + (20 if z > 0 else -20), R2.randrange(4) * 90)
    x0, x1, z0, z1 = AIR; putn('Hangar', x1 + 88, z0 + 215, 90, force=True); putn('Hangar', x1 + 88, z0 + 286, 90, force=True); putn('ControlTower', x1 + 30, z0 + 350, 90, force=True); PUT.append(('PrivateJet', x1 + 28, -.22, z0 + 214, 90, 1, None)); PUT.append(('PrivateJet', (x0 + x1) / 2, -.2, z1 - 60, 0, 1, None)); putn('FuelTank', x1 + 24, z0 + 144, 0, force=True); putn('FuelTank', x1 + 48, z0 + 144, 0, force=True); putn('Windsock', x0 - 14, z0 + 60, 0, force=True)
    rowk(['DesertHouse'], 'x', 330, 1, 1200, 1640, 46, 14); rowk(['DesertHouse', 'DesertHouse'], 'z', 1180, -1, 60, 300, 60, 14); near('DesertGas', 1208, 40, 0); near('DesertGas', 1630, 292, 180)
    for n, x, z, k in (('MesaA', 1560, -520, 1.3), ('MesaA', 1330, -540, 1.1), ('MesaA', 1120, -560, 1.2), ('MesaA', 1790, -430, 1.3), ('MesaA', 1790, -200, 1.1), ('MesaA', 1800, 60, 1.4), ('MesaA', 1790, 280, 1.1), ('MesaA', 1770, 520, 1.3), ('MesaA', 1560, 660, 1.1), ('MesaB', 1400, 520, 1), ('MesaB', 1230, 620, 1.2), ('MesaA', 1330, 160, .8), ('MesaB', 1540, 180, 1)): putn(n, x * K, z * K, R2.randrange(4) * 90, k)
    countryside('desert')
    for _ in range(330): x, z = R2.uniform(1075, EAST - 10) * K, R2.uniform(-660, 720) * K; putn(R2.choice(['Cactus', 'Cactus', 'DesertRock']), x, z, R2.randrange(24) * 15, R2.uniform(.8, 1.6), pad=2)
    for _ in range(26): x, z = R2.uniform(1090, EAST - 30) * K, R2.uniform(-640, 700) * K; w, d = R2.uniform(26, 60), R2.uniform(14, 34); blocked(x, z, 2 * w, 2 * d) or [new(x - w * a, x + w * a, -1, -.3 + i * .9, z - d * b, z + d * b, shade(DUNE, 1 + i * .03), 'Sand') for i, (a, b) in enumerate(((1, .7), (.8, 1), (.6, .55)))]
    # ---- snow: peaks round a valley, ski slope with a lift, frozen lake, cabins
    for n, x, z, k in (('SnowPeakA', -1560, -560, 1.35), ('SnowPeakA', -1320, -570, 1.2), ('SnowPeakA', -1110, -560, 1.1), ('SnowPeakA', -1800, -420, 1.3), ('SnowPeakA', -1810, -170, 1.5), ('SnowPeakA', -1800, 110, 1.3), ('SnowPeakA', -1800, 370, 1.4), ('SnowPeakB', -1770, 590, 1.3), ('SnowPeakB', -1590, 560, 1.2), ('SnowPeakB', -1330, 520, 1.1), ('SnowPeakB', -960, -110, .8), ('SnowPeakB', -960, 120, .8), ('SnowPeakB', -1300, -290, .8)): putn(n, x * K, z * K, R2.randrange(4) * 90, k)
    x, z = -1540 * K, -190 * K; putn('FrozenLake', x, z, 0); RECTS.append((x - 26, x + 26, z - 150, z + 150)) if 0 else None
    for i in range(5): PUT.append(('SkiLift', -1290 * K, -.45, 60 * K + i * 60, 0, 1, None)); RECTS.append((-1290 * K - 12, -1290 * K + 12, 60 * K + i * 60 - 30, 60 * K + i * 60 + 30))
    rowk(['LogCabin'], 'x', 330, 1, -1640, -1200, 40, 12); rowk(['LogCabin'], 'z', -1180, 1, 40, 300, 46, 12); near('Snowman', -1215, 36, 90); near('Snowman', -1500, -60, 0); near('Snowman', -1600, 290, 0)
    countryside('snow')
    for _ in range(420): x, z = R2.uniform(-1690, -1075) * K, R2.uniform(-660, 680) * K; putn(R2.choice(['SnowPine', 'SnowPine', 'SnowPine', 'IceRock']), x, z, R2.randrange(24) * 15, R2.uniform(.8, 1.7), pad=1.5)
    for _ in range(26): x, z = R2.uniform(-1680, -1090) * K, R2.uniform(-640, 660) * K; w, d = R2.uniform(20, 50), R2.uniform(14, 34); blocked(x, z, 2 * w, 2 * d) or [new(x - w * a, x + w * a, -1, -.3 + i * 1.1, z - d * b, z + d * b, shade(SNOW, 1 + i * .02), 'Snow') for i, (a, b) in enumerate(((1, .7), (.8, 1), (.6, .55)))]
    # ---- beach
    for _ in range(70): putn(R2.choice(['PalmTree', 'BeachUmbrella', 'PalmTree']), R2.uniform(-1390, -450) * K, at(-1000, 742)[1] - R2.uniform(-14, 70), R2.randrange(24) * 15, R2.uniform(.9, 1.3), pad=2)
    for x in (-1150, -880, -520): near('LifeguardTower', x, 752, 180)
    # ---- the rim: cliffs in the north and where no country follows, an invisible wall round everything
    n0, s0 = NORTH * K, 760 * K; k = 80
    for i in range(int(2 * 1060 * K / k) + 1): PUT.append(('Cliff', -1060 * K + 40 + i * k, -.6, n0 + 24, 180, 1, None))
    for s in (1, -1):
        for i in range(int((1060 - 700) * K / k) + 1): PUT.append(('Cliff', 1060 * K * s + 10 * s, -.6, n0 + 30 + i * k, 90 * s % 360, 1, None))
        for i in range(8): putn('MesaA' if s > 0 else 'SnowPeakB', (1130 + i * 90) * K * s, -690 * K, (i % 4) * 90, 1.15 if s > 0 else 1.3, force=True)
    for x0, x1, z0, z1 in ((W - 90, E + 90, 1560, 1564), (W - 84, W - 80, n0, 1564), (E + 80, E + 84, n0, 1564), (W - 90, E + 90, n0 - 4, n0)): new(x0, x1, -14, 260, z0, z1, 'ffffff', 'S', True, 1)


def borders():
    """no ruler lines between city green, desert and snow: patches reach over the edge both ways"""
    R3 = random.Random(31); e = 1060 * K
    for s, c, m in ((1, DUNE, 'Sand'), (-1, SNOW, 'Snow')):
        z = -700 * K; end = (740 if s > 0 else 640) * K
        while z < end:
            d = R3.uniform(26, 90); a, b = R3.uniform(14, 90), R3.uniform(10, 60)
            for x0, x1, col, mat, y in ((e - a, e + 4, c, m, .06), (e - 4, e + b, GRASS, 'Grass', .03)):
                zz = z + (d * .5 if col == GRASS else 0); X0, X1 = sorted((x0 * s, x1 * s))
                if not any(X0 < r[1] and X1 > r[0] and zz < r[3] and zz + d > r[2] for r in RECTS if r[1] - r[0] > 25 and r[3] - r[2] > 25): new(X0, X1, -1, -.45 + y + R3.uniform(0, .03), zz, zz + d, col, mat)
            z += d


def build():
    spots = moments(); ground(); outland_ground()
    corners = streets.build(new, rect, style); spots_out(); landmarks()
    for c in ((412, 0), (-412, 0), (0, -436)): CIRC.append((*at(*c), 10))
    uploads = dict(Plaza=(-46, 14), DowntownEast=(121, 121), Harbor=(100, 602), Cape=(560, 64), Toon=(-560, 64), Wilds=(60, -540), Haunted=(-560, -560), Neon=(560, -570), Market=(560, 610), Homes=(-645, 672), Midtown=(-297, 153), Uptown=(121, -250), Cape2=(745, -60), Toon2=(-745, -60), Island=(265, 1050))
    for k, (x, z) in uploads.items(): CIRC.append((*at(x, z), 7))
    countryside('green')
    # ---- seats for moments whose actors sit down
    for m, dx, dz, n in (('ChessRage', 3, 0, 'Stool'), ('ChessRage', -3, 0, 'Stool'), ('JanitorPiano', 0, 1.5, 'Stool'), ('TwoCoffees', 1.5, 0, 'Bench')): x, z, a = spots[m]; assert a == 0; putn(n, x + dx, z + dz, 0, force=True)
    # ---- downtown square: symmetric like a planned square, fountain in the middle, trees along the edge
    F = dict(force=True); put('Fountain', 0, 14, **F)
    for x, z, y in ((20, 14, 90), (-20, 14, -90), (0, 34, 0), (12, -8, 180), (-12, -8, 180)): put('Bench', x, z, y, **F)
    for i in range(5):
        for s in (1, -1): a = (-62, -31, 0, 31, 62)[i]; [put('Tree', x, z, i * 90 % 360, **F) for x, z in ((a, 65 * s), (65 * s, a)) if a and abs(a) < 60 and not (x == -31 and z == -65)]
    for x, z in ((16, 30), (-16, 30), (18, -4), (-18, -4), (64, 64), (-64, 64), (64, -64), (-64, -64)): put('StreetLamp', x, z, **F)
    for x, z, y in ((-10, 62, 0), (10, 62, 0), (10, -62, 0), (62, 10, 90), (62, -10, 90), (-62, 10, 90)): put('Planter', x, z, y, **F)
    put('FoodCart', 60, 24, 90, **F); put('NewsStand', -62, -4, -90, **F); put('Postbox', 20, 64, 0, **F); put('TrashCan', -12, 40, 0, **F); put('TrashCan', 26, -22, 0, **F)
    # ---- downtown: landmarks look at the square, closed street fronts behind, open squares hold the moments
    T = BRICK; small = ['Building', 'BuildingB', 'Flats', 'BuildingC', 'FlatsTall']; big = ['OfficeTower', 'Building', 'FlatsTall', 'BuildingC', 'Flats', 'BuildingB', 'DecoTower', 'GlassTower']
    for n, x, z, y in (('NewsHouse', -150, 0, 90), ('Diner', 150, 0, -90), ('Arcade', 0, -157, 180)): put(n, x, z, y, force=True)
    for n, x, z, y in (('Cinema', -178, 20, 0), ): pass
    for (x0, x1), a in (((-215, -92), 'W'), ((92, 215), 'E')):
        for (z0, z1), b in (((-215, -92), 'N'), ((92, 215), 'S')): block(x0, x1, z0, z1, small, sides=a + b)
        block(x0, x1, -92, 92, small, sides=a)
    for (z0, z1), b in (((-215, -92), 'N'), ((92, 215), 'S')): block(-92, 92, z0, z1, small, sides=b)
    keep(-190, -115, -264, -236)
    for x0, x1, z0, z1 in ((-215, -92, -215, -92), (92, 215, -215, -92), (-215, -92, 92, 215), (92, 215, 92, 215), (-215, -92, -92, 92), (92, 215, -92, 92), (-92, 92, -215, -92), (-92, 92, 92, 215)): fill(['CafeTable', 'Planter', 'TreeRound', 'Bench', 'FlowerBed', 'TreeBlossom', 'TrashCan', 'CafeTable'], x0, x1, z0, z1, 16)
    # ---- the ring of blocks round it: higher houses, courtyards with parks, one opening to the inside
    put('TownHall', 0, -318, 180, force=True); put('Cinema', -178, 285, 90, force=True); put('Bank', 178, 285, -90, force=True)
    for s, a in ((-1, 'E'), (1, 'W')):
        x0, x1 = sorted((215 * s, 380 * s)); m = (x0 + x1) / 2
        for z0, z1, c in ((-380, -215, 'S'), (215, 380, 'N')): block(x0, x1, z0, z1, big, open_=((a, (z0 + z1) / 2 - 14, (z0 + z1) / 2 + 14), (c, m - 14, m + 14)))
        for z0, z1 in ((-215, -92), (92, 215)): block(x0, x1, z0, z1, big, sides={-1: 'W', 1: 'E'}[s] + 'NS'[z0 > 0]); 
        block(x0, x1, -92, 92, big, sides={-1: 'W', 1: 'E'}[s])
    for s, a in ((-1, 'N'), (1, 'S')):
        z0, z1 = sorted((215 * s, 380 * s)); block(-215, -92, z0, z1, big, sides=a + 'W'); block(92, 215, z0, z1, big, sides=a + 'E'); block(-92, 92, z0, z1, big, sides=a) if s > 0 else block(-92, 92, z0, z1, small, sides='WE')
    near('BasketCourt', -285, -139, 0); near('BasketCourt', 285, -139, 0); near('Playground', -262, 128, 0); near('Pond', -330, 0, 0)
    for x, z in ((-297, 297), (297, -297), (-297, -297), (297, 297)): near('Gazebo', x + 24, z - 22)
    for x0 in (-380, 215): [paths(x0, x0 + 165, z0, z1) for z0, z1 in ((-380, -215), (-215, -92), (-92, 92), (92, 215), (215, 380))]
    for x0 in (-380, 215):
        for z0, z1 in ((-380, -215), (-215, -92), (-92, 92), (92, 215), (215, 380)): fill(['TreeRound', 'FlowerBed', 'TreeBlossom', 'Bench', 'TreeRound', 'PicnicTable'], x0, x0 + 165, z0, z1, 24)
    for x0, x1 in ((-215, -92), (-92, 92), (92, 215)):
        for z0, z1 in ((-380, -215), (215, 380)): fill(['CafeTable', 'Planter', 'TreeRound', 'Bench', 'TrashCan', 'FlowerBed'], x0, x1, z0, z1, 16) if (x0, z0) != (-215, -380) else None
    for i in range(6):
        if i != 2: n, t = smooth_car() if SMOOTH else (CARS[i % 5], CT[i % 4]); pin(n, -180.6 + i * 10.4, -.05, -250, 180 * (i % 2), 1, t)
    for x, z in ((-30, 330), (30, 330)): near('BusStop', x, z, 180)
    # ---- cape city: avenue with towers, squares behind
    put('HeroStatue', 672, 26, 0, **F); put('HeroStatue', 628, -26, 180, **F)
    for n, x, z, y in (('CapeHQ', 480, -160, 180), ('CapeTower', 540, 45, 180), ('CapeTower', 800, -45, 0), ('CapeTower', 540, -45, 0), ('CapeTower', 800, 45, 180), ('CapeTower', 690, 260, 180), ('CapeTower', 690, -262, 0)): near(n, x, z, y)
    C = ['CapeBlock', 'CapeBlockB', 'CapeBlock', 'OfficeTower', 'CapeBlockB', 'GlassTower']; CS = ['CapeBlock', 'CapeBlockB', 'BuildingC', 'CapeBlockB', 'FlatsTall']
    for x0, x1 in ((380, 650), (650, 870)):
        for z0, z1 in ((-215, 0), (0, 215)): block(x0, x1, z0, z1, C, gap=2, sides='NSWE')
        for z0, z1 in ((-380, -215), (215, 380)): block(x0, x1, z0, z1, CS, gap=3, sides='NSWE')
    for z0, z1 in ((-380, -215), (-215, 0), (0, 215), (215, 380)):
        for x0, x1 in ((380, 650), (650, 870)): fill(['TreeRound', 'FlowerBed', 'TreeRound', 'Bench', 'Planter', 'TreeRound'], x0, x1, z0, z1, 16)
    # ---- toon town: garden streets, every house looks at a road
    for n, x, z, y in (('CupcakeShop', -528, -42, 0), ('ToonTheater', -770, 44, 180), ('GiantIceCream', -480, 150, 0), ('GiantIceCream', -770, -150, 0), ('CupcakeShop', -528, 42, 180)): near(n, x, z, y)
    HS = ['ToonHouseA', 'ToonHouseB', 'ToonHouseC', 'ToonHouseD']; HT = {'ToonHouseA': [None, {'ffd84a': '9be86a', 'ff5d8f': '6a5cff'}], 'ToonHouseD': [None, {'ff9ec4': 'ffb35a', '3fa0e8': 'e8453c'}], 'ToonHouseB': [None, {'6fd6e8': 'ff8f8f', 'ff8a1f': '2f9fb8'}]}
    for x0, x1 in ((-870, -650), (-650, -380)):
        for z0, z1 in ((-215, 0), (0, 215)): block(x0, x1, z0, z1, HS, gap=7, back=11, tints=HT)
        for z0, z1 in ((-380, -215), (215, 380)): block(x0, x1, z0, z1, HS if z1 > 0 else ['Cottage', 'ToonHouseB', 'Cottage', 'ToonHouseA'], gap=9, back=11, tints={**HT, 'Cottage': T['Cottage']})
        for z0, z1 in ((-380, -215), (-215, 0), (0, 215), (215, 380)): fill(['LollyTree', 'ToonTree', 'Mushroom', 'ToonTree', 'FlowerBed'], x0, x1, z0, z1, 22)
    # ---- monster wilds
    for n, x, z, y in (('Volcano', -225, -720, 180), ('RibCage', 60, -720, 200), ('MonsterNest', -80, -720, 0), ('RangerHut', 45, -490, 90), ('RuinArch', 0, -520, 180), ('Totem', 24, -545, 180), ('Totem', -24, -545, 180), ('MonsterNest', 250, -620, 0), ('RangerHut', -250, -490, 180)): put(n, x, z, y, force=n in ('RuinArch', 'Totem'))
    scatter(['GiantTree'], -290, 290, -840, -460, 26, .8, 1.25, pad=0); scatter(['JungleTree', 'GlowShrooms', 'JungleTree', 'Fern', 'Rock', 'Fern'], -295, 295, -845, -455, 120, .8, 1.3)
    # ---- haunted side
    for n, x, z, y in (('HauntedMansion', -720, -760, 180), ('HauntedMansion', -560, -835, 0), ('ClockSpire', -770, -640, 90), ('ClockSpire', -530, -640, -90)): near(n, x, z, {180: 180, 0: 0}.get(y, y))
    HA = {'CrookedHouse': [None, {'6f8a7a': '8a6f7f'}, {'6f8a7a': '7a7f9c'}, {'6f8a7a': '9c8a6a'}]}
    for z0, z1, s in ((-795, -505, 1),):
        for x0, x1 in ((-810, -650), (-650, -490)): block(x0, x1, z0, z1, ['CrookedHouse'], gap=9, back=10, tints=HA)
    rowk(['CrookedHouse', 'CrookedHouse', 'ClockSpire'], 'x', -795, -1, -800, -500, 14, 10, HA); rowk(['CrookedHouse'], 'x', -505, 1, -800, -675, 14, 10, HA); rowk(['CrookedHouse'], 'x', -505, 1, -625, -500, 14, 10, HA); rowk(['CrookedHouse'], 'z', -650, 1, -480, -405, 14, 10, HA); rowk(['CrookedHouse'], 'z', -650, -1, -480, -405, 14, 10, HA)
    for z in (-745, -725): line_of(['Tombstones'], 'x', z, -610, -520, 18, 0)
    scatter(['DeadTree', 'PumpkinLamp', 'Tombstones', 'DeadTree', 'PumpkinLamp'], -845, -455, -845, -455, 80, .85, 1.3)
    # ---- neon future
    N = ['NeonTowerA', 'NeonTowerB', 'NeonTowerC', 'NoodleBar']; NT = {'NeonTowerA': [None, {'3fe8ff': 'ff8a3c', 'ff4fd0': '3fe8ff'}], 'NeonTowerC': [None, {'7dff6a': 'b07cff'}]}
    X0, Z0 = 640, at(650, -574)[1]
    for i in range(9): PUT.append(('HoverRail', X0 + i * 50, -.35, Z0, 0, 1, None)); RECTS.append((X0 - 3 + i * 50, X0 + 3 + i * 50, Z0 - 3, Z0 + 3))
    PUT.append(('HoverTrain', 730, 29 - .4, Z0, 0, 1, None)); PUT.append(('HoverTrain', 960, 29 - .4, Z0, 0, 1, None))
    for x0, x1 in ((490, 650), (650, 810)): block(x0, x1, -795, -505, N, gap=3, back=9, tints=NT)
    rowk(N, 'x', -795, -1, 480, 820, 5, 9, NT); rowk(N, 'x', -505, 1, 480, 624, 5, 9, NT); rowk(N, 'x', -505, 1, 676, 820, 5, 9, NT)
    scatter(['HoloTree', 'HoloBoard', 'ChargePad', 'HoloTree'], 455, 845, -845, -455, 44, .9, 1.25, turn=False)
    # ---- harbor street, promenade, bridge, island
    X, Q = 215 * K, at(215, 760)[1]; S = 1.8; L = 60 * S                    # the bridge is as wide as the road
    for i in range(4): PUT.append(('BridgeSpan', X, -REC['BridgeSpan']['sink'] * S, Q + L * (i + .5), 0, S, None))
    for i in (1, 3): PUT.append(('BridgeTower', X, -REC['BridgeTower']['sink'] * S, Q + L * i, 0, S, None))
    E = Q + 4 * L; new(X - 170, X + 170, -14, -.5, E - 2, E + 230, GRASS); new(X - 150, X + 150, -14, -.2, E - 8, E + 70, SAND); new(X - 185, X + 185, -14, -3, E - 14, E + 244, SAND); new(X - 28, X + 28, -1, -.15, E - 6, E + 80, ROAD, 'Asphalt'); RECTS.append((X - 30, X + 30, E - 12, E + 84)); putn('Lighthouse', X, E + 160, 0); putn('Cottage', X - 110, E + 120, 0)
    ISLAND.append((X, E))
    for _ in range(40): putn(R.choice(['JungleTree', 'PalmTree', 'Rock', 'Bush']), R.uniform(X - 160, X + 160), R.uniform(E + 12, E + 215), R.randrange(24) * 15, R.uniform(.8, 1.2), pad=1.5)
    RECTS.append((X - 30, X + 30, Q - 90, E)); put('FerrisWheel', -300, 708, 0); PUT.append(('FerrisRotor', *PUT[-1][1:]))
    SH = ['BuildingB', 'Cottage', 'FishMarket', 'Building', 'Flats', 'BuildingB']
    for x0, x1 in ((-440, -215), (-215, 0), (0, 215)): block(x0, x1, 380, 500, SH, gap=1.5); 
    block(215, 500, 380, 500, SH, gap=1.5)
    for x0, x1 in ((-440, -215), (-215, 0), (0, 215)): block(x0, x1, 500, 640, SH, gap=1.5, sides='N' if x0 > -440 else 'NSW'); fill(['CafeTable', 'Crates', 'Barrels', 'Bench', 'Planter', 'JungleTree'], x0, x1, 500, 640, 16)
    for n, x, z, y in (('Warehouse', 290, 545, 90), ('Warehouse', 335, 545, 90), ('Warehouse', 290, 595, 90), ('Containers', 260, 700, 0), ('Containers', 300, 700, 90), ('Containers', 330, 672, 0), ('Containers', 262, 660, 0), ('HarborCrane', 310, 742, 180)): put(n, x, z, y, force=n == 'HarborCrane')
    [raw(x, x + 1.4, -1.2, -.27, 660, 752, 'b3a68f') for x in range(-430, 190, 14)]; [raw(-440, 192, -1.2, -.26, z, z + 1.2, 'd8cdb8') for z in (690, 722)]; near('Carousel', 40, 705); near('Carousel', -380, 700); near('Windmill', 960, 560, -30); near('Windmill', -950, 640, 30); near('Windmill', 930, -300, 60); near('Windmill', -930, -320, -60)
    for p in [p for p in PUT if p[0] == 'Windmill']: PUT.append(('WindmillSails', *p[1:]))
    line_of(['StallRare', 'StallSkins', 'StallLenses'], 'x', 672, -240, -110, 19); line_of(['StallSkins', 'StallRare', 'StallLenses'], 'x', 672, 80, 180, 19); put('FishMarket', 130, 715, 180); put('Diner', 170, 712, 180) if False else None
    for x, z, y in ((-80, 640, 150), (160, 560, 170), (-420, 300, 190), (420, 480, 160), (-250, -470, 180), (260, 620, 210), (-600, 260, 170)): pin('HotAirBalloon', x, y, z, 0, 1.3)
    for x in (-250, -120, 90): [PUT.append(('Pier', at(x, 760)[0], -REC['Pier']['sink'], at(x, 760)[1] + 20 + i * 40, 0, 1, None)) for i in range(4)]
    for n, x, z, y in (('FishingBoat', -226, 800, 0), ('FishingBoat', -96, 830, 180), ('SailBoat', -142, 806, 20), ('FishingBoat', 116, 804, 0), ('SailBoat', 66, 850, -15), ('SailBoat', -330, 900, 60), ('SailBoat', 420, 930, -60), ('SailBoat', -520, 980, 100), ('FishingBoat', 330, 850, 80), ('SailBoat', 20, 1010, 40), ('FishingBoat', -180, 960, 120)): pin(n, x, -6 - REC[n]['sink'], z, y)
    line_of(['LampPost', 'Bench', 'Planter', 'Bench'], 'x', 748, -420, 180, 18, 180); scatter(['CafeTable', 'JungleTree', 'JungleTree', 'PicnicTable', 'Bench', 'Planter'], -435, 185, 668, 742, 44, 1, 1, turn=False); scatter(['Barrels', 'Crates', 'Dumpster', 'Crates'], 242, 365, 528, 742, 26, 1, 1, turn=False)
    # ---- trade dock: a market you walk into from the end of the road
    raw(485, 515, -1.1, -.02, 523, 625, 'e3c48f'); put('TradeHall', 500, 655, 0, force=True)
    for x, sd in ((440, -90), (560, 90)):
        for i, z in enumerate((548, 572, 632, 656, 680, 704)): put(('StallLenses', 'StallSkins', 'StallRare')[i % 3], x, z, sd, tint=(None, {'3f7fe8': '4fae6a', 'ff5d8f': '9b6bff', 'ffb52e': 'e8453c'})[i // 3])
    for x in (420, 580): [PUT.append(('Pier', at(x, 760)[0], -REC['Pier']['sink'], at(x, 760)[1] + 20 + i * 40, 0, 1, None)) for i in range(3)]
    for n, x, z, y in (('SailBoat', 444, 800, 0), ('FishingBoat', 556, 800, 180), ('SailBoat', 604, 812, 0)): pin(n, x, -6 - REC[n]['sink'], z, y)
    line_of(['LampPost', 'Planter'], 'z', 480, 535, 620, 14, 90); line_of(['LampPost', 'Planter'], 'z', 520, 535, 620, 14, 90); scatter(['Crates', 'Barrels', 'Crates', 'JungleTree'], 385, 620, 528, 745, 26, 1, 1, turn=False)
    # ---- homes: twelve plots for players, park and beach across the street
    for i, (x, z, yaw) in enumerate(PLOTS): new(x - 28.5, x + 28.5, -1.2, -.12, z - 34.6, z + 34.6, '8fdc6c', 'Grass'); RECTS.append((x - 29, x + 29, z - 36, z + 36)); markn('HomePlot_%d' % (i + 1), x, z, yaw)
    for x in (-680, -520): line_of(['Hedge'], 'z', x, 410, 612, 10.4, 90)
    line_of(['LampPost', 'TreeBlossom', 'Bench', 'TreeBlossom'], 'x', 668, -770, -450, 20, 180); near('Playground', -555, 700); near('Pool', -745, 700); scatter(['JungleTree', 'PicnicTable', 'Bush', 'FlowerBed', 'JungleTree'], -775, -445, 668, 726, 26, 1, 1, turn=False)
    rowk(['Cottage', 'LoftHome', 'Cottage', 'ApartmentHome'], 'z', -760, -1, 400, 640, 12, 12, T); put('MansionHome', -820, 690, 180) 
    # ---- the edges: a last row of houses on the outer side of the ring road, then forest
    for s in (1, -1): rowk(['Cottage', 'BuildingB', 'Flats', 'Cottage'], 'x', 380 * s, s, 520 if s > 0 else 80, 860, 9, 10, T); rowk(['Cottage', 'BuildingB', 'Flats', 'Cottage'], 'x', 380 * s, s, -860 if s < 0 else -870, -80 if s < 0 else -790, 9, 10, T); rowk(['Cottage', 'Cottage', 'LoftHome'], 'z', 870 * s, s, -370, 370, 14, 10, T)
    for x0, x1, z0, z1, n in ((-990, 990, -990, -860, 130), (-990, -910, -850, 740, 100), (910, 990, -850, 740, 100), (640, 900, 430, 745, 70), (-440, -310, -850, -430, 34), (310, 440, -850, -430, 34)): scatter(['Pine', 'TreeTall', 'Pine', 'Bush', 'Rock', 'Pine'], x0, x1, z0, z1, n, .9, 1.7)
    for x, z, y in ((26, -430, 0), (600, 425, 0), (-800, 425, 0), (420, 425, 0)): put('Billboard', x, z, y)
    # ---- gates where the main roads enter the districts
    for n, x, z, y, m in (('GateCape', 412, 0, -90, 'CapeCity'), ('GateToon', -412, 0, 90, 'ToonTown'), ('GateWilds', 0, -436, 0, 'MonsterWilds'), ('GateHaunted', -650, -440, 0, 'HauntedSide'), ('GateNeon', 650, -440, 0, 'NeonFuture'), ('GateHarbor', 0, 440, 180, 'Harbor'), ('GateHomes', -600, 400, 180, 'Homes'), ('GateDock', 500, 528, 180, 'MarketDock')): put(n, x, z, {180: 0, 0: 180, -90: 90, 90: -90}[y], s=GS, force=True, y=-.2); mark('Gate_' + m, x, z, y)
    for s, n in ((1, 'GateCape'), (-1, 'GateToon')):
        for z in (215, -215): put(n, 412 * s, z, 90 * s, GS, force=True, y=-.2)
    # ---- street furniture stands in one line at the kerb, people walk behind it
    for ax, c, p, q, jp, jq in streets.edges(streets.nodes()):
        mid = (p + q) / 2; X, Z = (c / K, mid / K) if ax == 'z' else (mid / K, c / K)
        names = ['Cactus', 'DesertRock', 'LampPost'] if X > 900 else ['SnowPine', 'LampPost', 'SnowPine'] if X < -900 else ['LollyTree', 'LampPost', 'ToonTree', 'TrashCan'] if X < -395 and abs(Z) <= 230 else ['GhostLamp', 'DeadTree'] if X < -450 and Z < -450 else ['HoloTree', 'LampPost'] if X > 450 and Z < -450 else ['LampPost', 'TreeRound', 'LampPost', 'TreeRound', 'Hydrant', 'LampPost', 'TreeBlossom', 'TrashCan']
        a, b = p + (CURB + 7 if jp else 6), q - (CURB + 7 if jq else 6); n = int((b - a) // 34); k0 = R.randrange(len(names))
        for s in (1, -1):
            for i in range(n + 1 if b > a else 0):
                m = a + (b - a) * (i / n if n else .5); nm = names[(i + k0 + (s > 0)) % len(names)]; x, z = (c + (HALF + 1.9) * s, m) if ax == 'z' else (m, c + (HALF + 1.9) * s)
                if any(math.hypot(x - g[0], z - g[1]) < 44 for g in GATES): continue
                PUT.append((nm, x, 0 - REC[nm].get('sink', 0), z, (90 if ax == 'z' else 0) + (0 if s > 0 else 180), .85 if nm in ('TreeRound', 'TreeBlossom', 'ToonTree', 'LollyTree') else 1, None))
    for x, z, arms in corners:
        if x < -515 or z < -515 or abs(x) > 520 or z > 656: continue
        if len(arms) == 4: PUT.append(('TrafficLight', x + HALF + 1.6, 0, z + HALF + 1.6, 0, 1, None)); PUT.append(('TrafficLight', x - HALF - 1.6, 0, z - HALF - 1.6, 180, 1, None))
        elif len(arms) == 3: a = next(k for k, m in dict(N='S', S='N', W='E', E='W').items() if m not in arms); dx, dz, y = dict(N=(-29.8, -30, 180), S=(29.8, 30, 0), W=(-30, 29.8, 90), E=(30, -29.8, -90))[a]; PUT.append(('StopSign', x + dx, 0, z + dz, (y + 180) % 360, 1, None))
    for x, z, y in ((60, 111.4, 0), (-60, -111.4, 180), (111.4, -30, -90), (-111.4, 30, 90), (-60, 399.4, 0), (300, -399.4, 180), (399.4, 120, -90), (-399.4, -120, 90), (-100, 659.4, 0)): PUT.append(('BusStop', *(lambda p: (p[0] + (4 if abs(y) == 90 and x > 0 else 0), 0, p[1]))(at(x, z)), y % 360, 1, None))
    # ---- parked cars stand in the bays, nose in driving direction
    vehicles = ((30, 80, 'x', 92, -1), (-80, 40, 'z', -92, 1), (203, 40, 'z', 215, -1), (-203, -40, 'z', -215, 1), (12, 440, 'z', 0, 1), (560, 12, 'x', 0, 1), (-560, -12, 'x', 0, -1), (12, -455, 'z', 0, 1), (-638, -480, 'z', -650, 1), (662, -480, 'z', 650, 1), (512, 470, 'z', 500, 1), (-588, 520, 'z', -600, 1), (150, 512, 'x', 500, 1), (368, -150, 'z', 380, -1), (-368, 150, 'z', -380, 1))
    VS = [(x, z, {'z': (0 if s > 0 else 180), 'x': (-90 if s > 0 else 90)}[ax]) for x, z, ax, c, s in ((c + streets.PARK * s, z, ax, c, s) if ax == 'z' else (x, c + streets.PARK * s, ax, c, s) for x, z, ax, c, s in ((*at(x, z), ax, c * K, s) for x, z, ax, c, s in vehicles))]
    for ax, c, p, q, jp, jq in streets.edges(streets.nodes()):
        mid = (p + q) / 2; X, Z = (c / K, mid / K) if ax == 'z' else (mid / K, c / K)
        if (abs(X) > 395 and abs(Z) < 200 and X < 0) or Z < -400 or abs(X) > 880: continue
        for s in (1, -1):
            m = p + 46 + R.uniform(0, 24); end = -1e9
            while m < q - 46:
                x, z = (c + streets.PARK * s, m) if ax == 'z' else (m, c + streets.PARK * s); yaw = {'z': (0 if s > 0 else 180), 'x': (-90 if s > 0 else 90)}[ax]
                if not any(math.hypot(x - a, z - b) < 14 for a, b, _ in VS) and not any(math.hypot(x - g[0], z - g[1]) < 34 for g in GATES): 
                    n, t = smooth_car(min(16.5, 2 * (m - end - .7))) if SMOOTH else (R.choice(CARS), R.choice(CT)); PUT.append((n, x, -.2, z, yaw % 360, 1, t)); end = m + REC[n]['size'][2] / 2
                m += R.choice((14, 14, 65, 91, 130) if SMOOTH else (13, 13, 65, 91, 130)) * (1 if abs(X) < 390 and abs(Z) < 390 else 1.8)
    # ---- pieces of other universes hanging in the sky, cliffs round the land, invisible sea wall
    for i, (x, z, y, s) in enumerate(() if 'City_Asphalt_C' in IDS else ((330, -70, 108, 1), (-330, 90, 114, 1), (120, -330, 120, 1.1), (-140, 330, 118, 1), (430, -330, 130, 1.4), (-450, -300, 124, 1.3), (330, 330, 130, 1.2), (-330, 420, 116, 1), (0, -480, 130, 1.2), (520, 330, 120, 1), (-520, 320, 120, 1.2), (60, 720, 140, 1.3), (-840, -330, 110, 1.2), (850, 330, 116, 1.2))): pin(('ChunkToon', 'ChunkNeon', 'ChunkWild', 'ChunkHaunt')[i % 4], x, y + 40, z, i * 50, s * 1.2)
    outland(); borders()
    # ---- markers
    for k, (x, z, yaw) in spots.items(): markn('Moment_' + k, x, z, yaw, 0 if k == 'BridgeClash' else None)
    mark('PlayerSpawn', 0, 55, 0); mark('HomeDoor', -600, 666, 0); mark('TradeDock', 500, 600, 0)
    for k, (x, z) in uploads.items(): mark('Upload_' + k, x, z); pin('WifiSpot', x, height(*at(x, z)), z)
    for i, (x, z, y) in enumerate(VS): markn('Vehicle_%d' % (i + 1), x, z, y)
    services()
DIST = dict(Homes=(-793, 741, 468, 494), CapeCity=(832, 0, 650, 988), ToonTown=(-832, 0, 650, 988), MonsterWilds=(0, -845, 780, 546), HauntedSide=(-845, -845, 546, 546), NeonFuture=(845, -845, 546, 546), Harbor=(0, 832, 1118, 300), MarketDock=(650, 806, 338, 300), SunsetDesert=(1820, 0, 936, 1690), SnowPeaks=(-1820, 0, 936, 1690), Coast=(-1404, 949, 780, 100))      # new coordinates
def services():
    """eggs, fusion machine, boards and subway stations: the game puts the models on these markers (src/server/Services)"""
    for i, k in enumerate(('Street', 'Neon', 'Monster', 'Desert', 'Snow', 'Weekend')): markn('Egg_' + k, -40, -42 + i * 14, -90)
    markn('Fusion', 58, -40, 90); markn('Subway_Downtown', 47, 6, 90)
    for k, x in (('Clicks', -4), ('Rebirths', 15), ('Time', 34)): markn('Board_' + k, x, -60, 180)
    W_, D_, off = 17, 36, 9.5                                          # platform in front, stairs behind it
    for k, (cx, cz, w, d) in DIST.items():
        best = None
        for r in range(54 if min(w, d) > 280 else 0, int(max(w, d) / 2), 6):
            for i in range(1 if r == 0 else 24):
                x, z = cx + r * math.cos(i * math.tau / 24), cz + r * math.sin(i * math.tau / 24)
                if abs(x - cx) > w / 2 - 20 or abs(z - cz) > d / 2 - 20: continue
                for yaw in (180, 0, 90, -90):
                    a = math.radians(yaw); mx, mz = x + off * math.sin(a), z + off * math.cos(a); ww, dd = (W_, D_) if yaw % 180 == 0 else (D_, W_)
                    H = [height(mx + p * ww / 2, mz + q * dd / 2) for p in (-1, 0, 1) for q in (-1, 0, 1)]
                    if max(H) - min(H) > .3 or min(H) < -1.5 or any(math.hypot(m[1] - X, m[3] - Z) < 24 for m in MARK for X, Z in ((x, z), (mx, mz))) or blocked(mx, mz, ww, dd, 1.5): continue
                    best = (x, z, yaw, mx, mz, ww, dd); break
                if best: break
            if best: break
        assert best, k; x, z, yaw, mx, mz, ww, dd = best; markn('Subway_' + k, x, z, yaw); RECTS.append((mx - ww / 2, mx + ww / 2, mz - dd / 2, mz + dd / 2)); print('station', k, round(x), round(z), yaw, 'off the middle by', round(math.hypot(x - cx, z - cz)))
GS = 1.75; GATES = [at(*g) for g in ((412, 0), (-412, 0), (0, -436), (-650, -440), (650, -440), (0, 440), (-600, 400), (500, 528), (412, 215), (412, -215), (-412, 215), (-412, -215))]


def spread(name, tint):                                       # a tint names base colours; carry it over to the lighter and darker tones made from them
    if not tint: return None
    have = HAVE[name]; f = OLD[name].get('calm', 1); real = {b for q in REALT.get(name, ()) if q for b in q}; out = {b: t for b, t in tint.items() if b in real}; tint = {b: t for b, t in tint.items() if b not in real}
    for b, t in tint.items():
        for k in [1] + [i / 100 for i in range(40, 140)]:
            c = calm(shade(b, k), f)
            if c in have and c not in out: out[c] = calm(shade(t, k), f)
    return out or None
def life():                                                    # assets/models/CityLife.luau: where things move and smoke, for the client
    P = lambda n: [p for p in PUT if p[0] == n]; v = lambda *a: 'Vector3.new(%s)' % ', '.join(('%.1f' % q).rstrip('0').rstrip('.') for q in a)
    def at(p, x, y, z): a = math.radians(p[4]); s = p[5]; return p[1] + (x * math.cos(a) + z * math.sin(a)) * s, p[2] + y * s, p[3] + (-x * math.sin(a) + z * math.cos(a)) * s
    E = []; add = lambda n, *q: E.append('{ "AMB_%s", %s },' % (n, v(*q)))
    for n, q in (('Cottage', (6.2, 25, 3.2)), ('ToonHouseA', (8.1, 25.6, 2.2))): [add('Chimney', *at(p, *q)) for p in P(n)[::2]]
    [add('Embers', *at(p, 0, 58, 0)) for p in P('Volcano')]; [add('Steam', *at(p, 0, 1, 4)) for p in P('Subway')]; [add('WifiSpot', p[1], p[2] + .8, p[3]) for p in P('WifiSpot')]
    [add('Portal', *at(p, 0, 13, 0)) for g in ('GateCape', 'GateToon', 'GateWilds', 'GateHaunted', 'GateNeon') for p in P(g)]
    [add('Petals', p[1], p[2] + 11, p[3]) for p in P('TreeBlossom')[::3]]; [add('Leaves', p[1], p[2] + 12, p[3]) for p in P('TreeRound')[::6]]; [add('Leaves', p[1], p[2] + 40, p[3]) for p in P('GiantTree')[::3]]
    [add('Fireflies', p[1], p[2] + 4, p[3]) for n in ('GlowShroom', 'Tomb') for p in P(n)[::3]]
    L = ['-- Generated by assets/source/voxel/layout.py. Data for the living city; the client moves only what is close.', 'return {', '\t-- models that turn around the hub (offset in the model): axis z, degrees per second', '\tRollers = { WindmillSails = { hub = Vector3.new(0, 28, -8), speed = 24 }, FerrisRotor = { hub = Vector3.new(0, 30, 0), speed = 8 } },',
         '\t-- cabins keep upright: cabin i hangs at hub + 23 studs, angle i * 30 + the rotor angle; the model origin is 5 below that point', '\tFerris = { cabin = "FerrisCabin", count = 12, radius = 23, drop = 5 },',
         '\t-- every loop is one block; cars keep it on their right, so loops never cross. front is -Z', *street(), '\tTraffic = {'] + ['\t\t{ y = -0.2, speed = %d, cars = %d, points = { %s } },' % (v_, n, ', '.join(v(x, 0, z) for x, z in streets.soft(streets.inset(f, lane)))) for f, n in loops(300) for lane, v_ in zip(streets.LANES, (34, 26))] + ['\t},',
         '\t-- people stroll round their block on the pavement; they turn and wave when a player comes close', '\tWalkers = {'] + ['\t\t{ speed = 5, people = %d, cast = { %s }, points = { %s } },' % (n, ', '.join('"%s"' % c for c in FOLK[i % len(FOLK)]), ', '.join(v(x, 0, z) for x, z in streets.soft(streets.inset(f, streets.PATH), 4))) for i, (f, n) in enumerate(loops(115))] + ['\t},', '\t-- always running emitters: only the 8 closest should be on', '\tEmitters = {'] + ['\t\t' + e for e in E] + ['\t},', '}', '']
    open(os.path.join(MODELS, 'CityLife.luau'), 'w', encoding='utf8', newline='\n').write('\n'.join(L)); print(len(E), 'ambient emitters')
FOLK = (('Npc_Townie', 'Npc_Kid', 'Npc_Janitor', 'Npc_Busker'), ('Npc_Kid', 'Npc_Townie', 'Npc_Busker'), ('Npc_Busker', 'Npc_Townie', 'Npc_Janitor'))
def street():
    if not SMOOTH: return ['\tCars = { "DriveSedan", "DriveTaxi", "DriveVan", "DriveHatch", "DrivePickup" },']
    T = smoothcars.TIERS; people = sorted(k for k in REC if k.startswith('Person_')); q = lambda l: ', '.join('"%s"' % n for n in l)
    global FOLK; FOLK = [people[i::6] for i in range(6)]
    return ['\tCars = { %s },' % q(T), '\t-- how rare a car is in traffic, like in real life', '\tCarTier = {', *('\t\t%s = "%s",' % kv for kv in T.items()), '\t},', '\tPeople = { %s },' % q(people)]
def loops(space): return [(f, max(1, round(sum(math.dist(p, q) for p, q in zip(f, f[1:] + f[:1])) / space))) for a, f in streets.faces()]
def detail(rows, tints):                                      # assets/models/CityDetail/init.luau: the same places, for the near detail
    has = {k: sum(1 for q in REC[k]['parts'] if q.get('d')) for k in rows}; has = {k: n for k, n in has.items() if n}
    near = lambda k: 150 if max(REC[k]['size']) > 24 else 85 if k.startswith('Parked') else 95 if max(REC[k]['size']) > 14 else 55
    L = ['--!nocheck', '-- Generated by assets/source/voxel/layout.py.', '-- template = { seen from (studs), half width, parts }', 'local Info = {'] + ['\t%s = {%d,%d,%d},' % (k, near(k), max(REC[k]['size'][0], REC[k]['size'][2]) / 2, n) for k, n in has.items()] + ['}', '-- template = { x, y, z, yaw, scale, tint }', 'local Places = {'] + ['\t%s = {%s},' % (k, ','.join(rows[k])) for k in has] + ['}', 'local Tints = {'] + ['\t{%s},' % ', '.join('["%s"] = "%s"' % kv for kv in t.items()) for t in tints] + ['}', open(os.path.join(HERE, 'detail_tail.luau'), encoding='utf8').read()]
    open(os.path.join(MODELS, 'CityDetail', 'init.luau'), 'w', encoding='utf8', newline='\n').write('\n'.join(L)); print('detail for', len(has), 'models,', sum(len(rows[k]) for k in has), 'places')
def write():
    life(); seen = {}
    for i, p in enumerate(PUT):
        k = (p[0], json.dumps(p[6], sort_keys=True))
        if k not in seen: seen[k] = spread(p[0], p[6])
        PUT[i] = (*p[:6], seen[k])
    tints, names = [], []; T = lambda t: 0 if not t else (tints.append(t) or len(tints)) if t not in tints else tints.index(t) + 1
    n1 = lambda v: ('%.2f' % v).rstrip('0').rstrip('.') if abs(v) > .004 else '0'
    rows = {}
    for n, x, y, z, yaw, s, t in PUT: rows.setdefault(n, []).append('{%s}' % ','.join([n1(x), n1(y), n1(z), n1(yaw)] + ([n1(s)] if s != 1 or t else []) + ([str(T(t))] if t else [])))
    L = ['--!nocheck', '-- Generated by assets/source/voxel/layout.py. Returns function(): Model, cloning the templates next to this module.', 'local M = setmetatable({S = Enum.Material.SmoothPlastic, N = Enum.Material.Neon, G = Enum.Material.Glass}, {__index = function(_, k) return (Enum.Material :: any)[k] end})', 'local Sea = {%d, %d, %d, 1560} -- x from, x to, z from, z to' % (-EAST * K - 90, EAST * K + 90, at(0, 760)[1] + 1),
         '-- ground pieces: centre x, y, z, size x, y, z, colour, material, collides, transparency', 'local Ground = {']
    L += ['\t{%s,"%s","%s",%s,%s},' % (','.join(n1(v) for v in ((a + b) / 2, (c + d) / 2, (e + f) / 2, b - a, d - c, f - e)), col, m, 'true' if so else 'false', n1(tr)) for a, b, c, d, e, f, col, m, so, tr in RAW]
    L += ['}', '-- template = { x, y, z, yaw, scale, tint }', 'local Places = {'] + ['\t%s = {%s},' % (k, ','.join(v)) for k, v in rows.items()] + ['}', 'local Tints = {'] + ['\t{%s},' % ', '.join('["%s"] = "%s"' % kv for kv in t.items()) for t in tints] + ['}', 'local Markers = {'] + ['\t%s = {%s},' % (n, ','.join(map(n1, v))) for n, *v in MARK] + ['}', open(os.path.join(HERE, 'city_tail.luau'), encoding='utf8').read()]
    open(os.path.join(MODELS, 'City.luau'), 'w', encoding='utf8', newline='\n').write('\n'.join(L)); detail(rows, tints); H = ['House_Room', 'House_Apartment', 'House_Loft', 'House_Mansion', 'House_SkyMansion', 'HouseForSale']; json.dump(dict(raw=RAW, put=PUT + [(H[i % 6], x, -.12, z, yaw % 360, 1, None) for i, (x, z, yaw) in enumerate(PLOTS)], mark=MARK), open(os.path.join(HERE, 'out', 'city.json'), 'w'))
    N = {k: sum(1 for q in v['parts'] if not q.get('d')) for k, v in REC.items()}; parts = sum(N[p[0]] for p in PUT); use = {}
    for p in PUT: use[p[0]] = use.get(p[0], 0) + 1
    print(len(PUT), 'models,', parts, 'parts,', len(RAW), 'ground,', len(MARK), 'markers'); print(sorted(((c * N[k], k, c) for k, c in use.items()), reverse=True)[:22]); print('unused', [k for k in REC if k not in use][:80])


def info():                                                   # assets/models/CityInfo.luau: numbers the game needs about the map
    D = dict(Downtown=(0, 0, 430, 430), Harbor=(0, 640, 860, 260), MarketDock=(500, 620, 260, 260), Homes=(-610, 570, 360, 380), CapeCity=(640, 0, 500, 760), ToonTown=(-640, 0, 500, 760), MonsterWilds=(0, -650, 600, 420), HauntedSide=(-650, -650, 420, 420), NeonFuture=(650, -650, 420, 420), SunsetDesert=(1400, 0, 720, 1300), SnowPeaks=(-1400, 0, 720, 1300), Coast=(-1080, 730, 600, 90))
    N = streets.nodes(); key = list(N); num = {k: i + 1 for i, k in enumerate(key)}; link = [((c, p), (c, q)) if ax == 'z' else ((p, c), (q, c)) for ax, c, p, q, jp, jq in streets.edges(N)]
    for a, b in link:
        for k in (a, b):
            if k not in num: key.append(k); num[k] = len(key)
    n = lambda v: ('%.1f' % v).rstrip('0').rstrip('.')
    mk = {m[0]: m[1:] for m in MARK}
    L = ['-- Generated by assets/source/voxel/layout.py: where things are on the map. Markers inside City stay the authority for spots.', 'return {', '\tScale = %g,' % K, '\tRoadWidth = %d,' % (2 * HALF), '\tBounds = { x0 = %d, x1 = %d, z0 = %d, z1 = 1560 },' % (WEST * K - 80, EAST * K + 80, NORTH * K), '\tDistricts = {'] + ['\t\t%s = { x = %s, z = %s, w = %s, d = %s },' % (k, *(n(v * K) for v in q)) for k, q in D.items()]
    L += ['\t},', '\t-- sky names: hang the sign at this height', '\tTowns = {'] + ['\t\t{ name = "%s", x = %s, y = %d, z = %s },' % (k, n(q[0] * K), 230 if k in ('CapeCity', 'NeonFuture', 'SnowPeaks', 'SunsetDesert') else 170, n(q[1] * K)) for k, q in D.items()] + ['\t\t{ name = "SkyIsland", x = 395, y = 470, z = 0 },']
    L += ['\t},', '\t-- road graph for routes: nodes { x, z }, links { from, to }', '\tRoads = {', '\t\tnodes = { %s },' % ', '.join('{ %s, %s }' % (n(x), n(z)) for x, z in key), '\t\tlinks = { %s },' % ', '.join('{ %d, %d }' % (num[a], num[b]) for a, b in link), '\t},', '\tProperties = {']
    L += ['\t\t%s = { x = %s, y = %s, z = %s, yaw = %s },' % (k[9:], *(n(v) for v in q[:4])) for k, q in mk.items() if k.startswith('Property_')] + ['\t},', '\t-- free circles (radius 20) for new moments', '\tSpots = {']
    L += ['\t\t%s = { %s },' % (d, ', '.join('{ x = %s, z = %s }' % (n(x), n(z)) for x, z in q)) for d, q in SPOTS.items()] + ['\t},', '\tFlocks = { %s },' % ', '.join('{ x = %s, z = %s }' % tuple(n(v) for v in at(*p)) for p in ((-18, 30), (24, -40), (-110, 120), (30, 520), (-90, 580), (140, 90), (-610, 540), (-1150, 735))), '}', '']
    open(os.path.join(MODELS, 'CityInfo.luau'), 'w', encoding='utf8', newline='\n').write('\n'.join(L)); print(len(key), 'road nodes', len(link), 'links', list(SPOTS))
SPOTS = {}
def spots_out():
    for d, q in dict(SunsetDesert=((1240, 90), (1300, 230), (1480, 80), (1600, 230), (1580, -120), (1230, -200)), SnowPeaks=((-1240, 130), (-1400, 240), (-1480, 90), (-1610, 200), (-1600, -340), (-1240, -120)), Coast=((-1300, 725), (-1180, 725), (-1040, 725), (-930, 725))).items():
        SPOTS[d] = [at(*p) for p in q]; [CIRC.append((*p, 20)) for p in SPOTS[d]]


if __name__ == '__main__': build(); write(); info()
