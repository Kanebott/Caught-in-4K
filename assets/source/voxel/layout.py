"""The whole city. Writes assets/models/City.luau (data + small builder that clones the sibling templates) and out/city.json for render_city().
Heights: grass -.5, district ground -.35, road -.2, sidewalk and plaza 0. x = east, z = south."""
import json, math, os, random, re
from kit import HERE, MODELS, ASSETS, shade
from kit import calm
R = random.Random(4000); REC = {r['name']: r for r in json.load(open(os.path.join(HERE, 'out', 'models.json')))}
RAW, PUT, MARK, RECTS, CIRC, ROADS = [], [], [], [], [], []
GRASS, ROAD, WALK, LINE, WATER = '6fb85a', '5a5e6b', 'cfcdc6', 'eef0ea', '3f9fdc'


def raw(x0, x1, y0, y1, z0, z1, col, mat='P', solid=True, tr=0, big=True): RAW.append((min(x0, x1), max(x0, x1), y0, y1, min(z0, z1), max(z0, z1), col, mat, solid, tr))
def tiled(x0, x1, y0, y1, z0, z1, col, mat='P', solid=True, tr=0, n=1000):       # parts can be 2048 long at most, smaller pieces stream better
    nx, nz = math.ceil((x1 - x0) / n), math.ceil((z1 - z0) / n)
    for i in range(nx):
        for k in range(nz): raw(x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, y0, y1, z0 + (z1 - z0) * k / nz, z0 + (z1 - z0) * (k + 1) / nz, col, mat, solid, tr)
def height(x, z):
    h = -.5
    for x0, x1, y0, y1, z0, z1, c, m, s, t in RAW:
        if s and t == 0 and x0 <= x <= x1 and z0 <= z <= z1 and y1 < 3: h = max(h, y1)
    return h


# ------------------------------------------------------------------ ground, coast and roads
def road(x0, x1, z0, z1, col=ROAD, walk=True): ROADS.append((x0, x1, z0, z1, col, walk))
def cut(lo, hi, holes):
    out = [(lo, hi)]
    for a, b in holes: out = [q for p, r in out for q in ((p, min(r, a)), (max(p, b), r)) if q[1] - q[0] > .5]
    return out
def build_roads():
    for i, (x0, x1, z0, z1, col, walk) in enumerate(ROADS):
        tiled(x0, x1, -1.4, -.2, z0, z1, col, n=600); RECTS.append((x0, x1, z0, z1)); vert = (z1 - z0) > (x1 - x0)
        others = [r for j, r in enumerate(ROADS) if j != i]
        if walk:
            for s in (0, 1):
                if vert: a, b = ((x0 - 6, x0), (x1, x1 + 6))[s]; segs = cut(z0, z1, [(r[2] - (6 if r[1] - r[0] > 40 else 0) * 0, r[3]) for r in others if r[0] < b and r[1] > a])
                else: a, b = ((z0 - 6, z0), (z1, z1 + 6))[s]; segs = cut(x0, x1, [(r[0], r[1]) for r in others if r[2] < b and r[3] > a])
                for p, q in segs:
                    w = (a, b, p, q) if vert else (p, q, a, b); raw(w[0], w[1], -1.2, 0, w[2], w[3], WALK if walk is True else walk); RECTS.append(w)
        c = (x0 + x1) / 2 if vert else (z0 + z1) / 2
        holes = [((r[2], r[3]) if vert else (r[0], r[1])) for r in others if (r[0] < x1 and r[1] > x0 and r[2] < z1 and r[3] > z0)] + [((z - ra, z + ra) if vert else (x - ra, x + ra)) for x, z, ra in PLAZAS if abs((x if vert else z) - c) < ra]
        if walk is True or walk == 'c3cdf0' or walk == 'f4efe2':
            for p, q in cut(*((z0, z1) if vert else (x0, x1)), holes):
                n = int((q - p) // 44)
                for k in range(n): m = p + (k + .5) * (q - p) / n; raw(*((c - .5, c + .5, -.3, -.16, m - 7, m + 7) if vert else (m - 7, m + 7, -.3, -.16, c - .5, c + .5)), LINE, 'S', False)
def zebra(x, z, vert):
    for i in range(6): o = -12 + i * 4.8; raw(*((x - 4, x + 4, -.3, -.15, z + o - 1.2, z + o + 1.2) if vert else (x + o - 1.2, x + o + 1.2, -.3, -.15, z - 4, z + 4)), 'f4f4f0', 'S', False)
PLAZAS = [(650, 0, 44), (-650, 0, 44), (0, -650, 0), (-650, -650, 34), (650, -650, 38), (-600, 600, 34)]


def ground():
    tiled(-1060, 1060, -14, -.5, -1060, 760, GRASS, n=530)
    tiled(-1500, 1500, -20, -14, 760, 1300, 'd9c58f', n=750); tiled(-1500, 1500, -6.4, -6, 760, 1300, WATER, 'S', False, .12, n=750)
    tiled(-1060, 1060, -14, .6, 754, 760, 'b8b2a4', n=500)                                                                  # quay wall
    for i in range(1, 6):
        for x0, x1 in ((-900, -640), (-560, -360)): raw(x0, x1, -14, -.5 - i * 1.1, 760 + (i - 1) * 9, 760 + i * 9, 'ecd9a0')                        # beaches down into the water
    raw(-900, -640, -14, -.45, 735, 761, 'ecd9a0'); raw(-560, -360, -14, -.45, 735, 761, 'ecd9a0')
    P = lambda x, z, w, d, c, y=-.35: tiled(x - w / 2, x + w / 2, -1.3, y, z - d / 2, z + d / 2, c, n=500)
    P(0, 0, 400, 400, 'b9b4aa'); P(0, 640, 700, 236, 'c4b8a4'); P(650, 0, 500, 500, 'aebde0'); P(-650, 0, 500, 500, '8be05f'); P(0, -650, 600, 400, '4a9a48'); P(-650, -650, 400, 400, '6d7a62'); P(650, -650, 400, 400, '343a5c'); P(500, 612, 250, 280, 'c99a62'); P(-600, 575, 350, 350, '7fcf62')
    raw(-71, 71, -1.2, 0, -76, 76, 'dcd6c8'); raw(-71, 71, -1.1, .02, -2, 2, 'c9a58a'); raw(-2, 2, -1.1, .02, -76, 76, 'c9a58a')
    for i in range(6): raw(-71 + i * 26, -59 + i * 26, -1.1, .015, -76, 76, 'e6e1d5') if i % 2 else None
    raw(606, 694, -1.2, 0, -44, 44, 'f0f4fb'); raw(620, 680, -1.1, .03, -30, 30, '4a7fe0'); raw(630, 670, -1.1, .05, -20, 20, 'f0f4fb')
    for i in range(6):
        for k in range(6): raw(-694 + i * 14.67, -679.4 + i * 14.67, -1.2, .0, -44 + k * 14.67, -29.4 + k * 14.67, 'ffd84a' if (i + k) % 2 else 'fff4e0')
    raw(-684, -616, -1.2, 0, -684, -616, '8a8498'); raw(612, 688, -1.2, 0, -688, -612, '232846'); raw(618, 682, -1.1, .02, -682, -618, '3fe8ff', 'N'); raw(620, 680, -1.1, .04, -680, -620, '2a305a')
    raw(-634, -566, -1.2, 0, 566, 634, 'e9dcc0')
    for k in range(9): x = 470 + k * 45; [raw(x - .4, x + .4, -.6, -.3, a, b, ('3fe8ff', 'ff4fd0')[k % 2], 'N', False) for a, b in ((-845, -690), (-610, -455))] if not 625 < x < 675 else None
    for x, z, w, d in ((-190, -560, 80, 60), (190, -760, 100, 70), (210, -540, 70, 50)):                                  # swamp ponds
        for a, b in ((1, .62), (.62, 1), (.84, .84)): raw(x - w / 2 * a, x + w / 2 * a, -1.2, -.2, z - d / 2 * b, z + d / 2 * b, '5a8f4a', 'S'); raw(x - w / 2 * a + 3, x + w / 2 * a - 3, -1.1, -.12, z - d / 2 * b + 3, z + d / 2 * b - 3, '4fb58a', 'S')
        RECTS.append((x - w / 2, x + w / 2, z - d / 2, z + d / 2))


def roads():
    for s in (1, -1): road(77 * s if s > 0 else -107, 107 if s > 0 else -77, -112, 112); road(-107, 107, 82 if s > 0 else -112, 112 if s > 0 else -82)
    for s in (1, -1): a, b = sorted((200 * s, 230 * s)); road(a, b, -230, 230); road(-230, 230, a, b)
    for s in (1, -1): a, b = sorted((365 * s, 395 * s)); road(a, b, -395, 515 if s else 0); road(-880, 880, a, b)
    road(-15, 15, -450, -112); road(-15, 15, -850, -450, '8a6a45', '6f5638'); road(-15, 15, 112, 680); road(107, 880, -15, 15); road(-880, -107, -15, 15)
    for x in (650, -650): road(x - 15, x + 15, -365, 365, ROAD if x > 0 else 'ff9ec4', 'c3cdf0' if x > 0 else 'fff4e0')
    road(-665, -635, -850, -395, '6a6478', '8f88a0'); road(635, 665, -850, -395, '262b48', '4a5388'); road(-615, -585, 395, 752, ROAD, 'f4efe2'); road(485, 515, 395, 720); road(-395, 515, 485, 515); road(185, 215, 515, 762)
    for x0, x1, z0, z1, c, w in ((430, 870, 185, 215, ROAD, 'c3cdf0'), (430, 870, -215, -185, ROAD, 'c3cdf0'), (-870, -430, 185, 215, 'ff9ec4', 'fff4e0'), (-870, -430, -215, -185, 'ff9ec4', 'fff4e0'), (-840, -460, -545, -515, '6a6478', '8f88a0'), (460, 840, -545, -515, '262b48', '4a5388'), (460, 840, -785, -755, '262b48', '4a5388'), (-840, -460, -785, -755, '6a6478', '8f88a0'), (-775, -425, 675, 705, ROAD, 'f4efe2')): road(x0, x1, z0, z1, c, w)
    build_roads()
    for x, z, v in ((0, 97, False), (0, -97, False), (92, 0, True), (-92, 0, True)): zebra(x + (0 if v else 24), z, not v) if False else zebra(x, z, v)


# ------------------------------------------------------------------ placing
def size(name, yaw, s): w, h, d = REC[name]['size']; return ((w, d) if int(round(yaw)) % 180 == 0 else (d, w) if int(round(yaw)) % 90 == 0 else (max(w, d) * 1.1,) * 2), h
def blocked(x, z, w, d, pad=.5):
    a, b, c, e = x - w / 2 - pad, x + w / 2 + pad, z - d / 2 - pad, z + d / 2 + pad
    if any(p < b and q > a and r < e and s > c for p, q, r, s in RECTS): return True
    return any(math.hypot(max(a - cx, 0, cx - b), max(c - cz, 0, cz - e)) < cr for cx, cz, cr in CIRC)
def put(name, x, z, yaw=0, s=1, tint=None, y=None, force=False, block=True, pad=.5):
    (w, d), _ = size(name, yaw, s); w *= s; d *= s
    if not force and blocked(x, z, w, d, pad): return False
    if block: RECTS.append((x - w / 2, x + w / 2, z - d / 2, z + d / 2))
    PUT.append((name, x, (height(x, z) if y is None else y) - REC[name].get('sink', 0) * s, z, yaw % 360, s, tint)); return True
def near(name, x, z, yaw=0, s=1):                                                   # closest free place to a wish
    for r in range(0, 90, 5):
        for k in range(1 if r == 0 else 16):
            if put(name, x + r * math.cos(k * math.tau / 16), z + r * math.sin(k * math.tau / 16), yaw, s): return True
    print('no room for', name, x, z)
def row(names, axis, line, side, a, b, gap=3, back=8, tints=None, step=5):
    """buildings along a street: axis 'x' = street runs along x at z = line; side +1 = on the +z / +x side, fronts face the street"""
    c, i, miss = a, 0, 0; yaw = {('x', 1): 0, ('x', -1): 180, ('z', 1): 90, ('z', -1): -90}[axis, side]
    while c < b:
        ok = False
        for k in range(len(names)):
            n = names[(i + k) % len(names)]; w, h, d = REC[n]['size']
            if c + w > b: continue
            m = c + w / 2; o = line + side * (15 + back + d / 2); t = tints[n][R.randrange(len(tints[n]))] if tints and n in tints else None
            if put(n, *((m, o) if axis == 'x' else (o, m)), yaw, tint=t): c += w + gap; i += k + 1; ok = True; break
        if not ok: c += step
def line_of(names, axis, line, a, b, step, yaw=0, s=1, tints=None):
    n = max(1, int((b - a) / step)); 
    for k in range(n + 1): m = a + (b - a) * k / n; nm = names[k % len(names)]; put(nm, *((m, line) if axis == 'x' else (line, m)), yaw, s=s, pad=0, tint=tints and tints[k % len(tints)])
def walk_line(names, axis, line, a, b, step, yaw):                                                                                # furniture on the sidewalk: ignore the walk itself, keep off the road
    n = max(1, int((b - a) / step))
    for k in range(n + 1):
        m = a + (b - a) * k / n; nm = names[k % len(names)]; x, z = (m, line) if axis == 'x' else (line, m); (w, d), _ = size(nm, yaw, 1)
        if any(r[0] - 2 < x < r[1] + 2 and r[2] - 2 < z < r[3] + 2 for r in ROADS) or any(math.hypot(x - cx, z - cz) < cr - 4 for cx, cz, cr in CIRC): continue
        PUT.append((nm, x, height(x, z) - REC[nm].get('sink', 0), z, yaw % 360, 1, None))
def scatter(names, x0, x1, z0, z1, n, smin=.85, smax=1.2, pad=1.5, tints=None, tries=4, turn=True):
    done = 0
    for _ in range(n * tries):
        if done >= n: break
        nm = R.choice(names); done += bool(put(nm, R.uniform(x0, x1), R.uniform(z0, z1), R.randrange(24) * 15 if turn else R.randrange(4) * 90, R.uniform(smin, smax), pad=pad, tint=tints and R.choice(tints)))
def mark(name, x, z, yaw=0, y=None): MARK.append((name, x, height(x, z) if y is None else y, z, yaw))


# ------------------------------------------------------------------ moments: default spots come from the config, downtown ones are spread over squares, courts and parks
DOWN = dict(ExamPass=(-52, 66), TwoCoffees=(58, 60), LiveMicFail=(-24, -58), FrozenMascot=(48, 156), BrokenBus=(0, 215), SewerBurp=(0, -97), BrakesGone=(-20, 380), ParkingFight=(-156, 48), IceCreamKarma=(156, 48), FallingTray=(156, -48), HatDog=(150, 300), FlashMob=(-150, 300), RobotPortal=(48, -156), HeroRevolvingDoor=(-48, -156), RaccoonCake=(-54, -26),
            JanitorPiano=(300, 230), VendingJackpot=(156, -156), WrongWave=(58, -62), WindowCleaner=(-156, -156), LedgeCat=(-156, -48), KnightAtTheATM=(-48, 156), ArcadeChampion=(-156, 156), LotteryWin=(156, 156), UfoHello=(290, 40), LostBalloon=(300, -290), PuppyParade=(290, -80), ChessRage=(-300, -290), OldSongDance=(-300, 300),
            UmbrellaShare=(-290, 60), RobotWrongGuest=(290, 290), BinBagSplit=(-290, -80), BridgeClash=(200, 862), ElevatorDrones=(560, -652))
def moments():
    from moments import load
    spots = {k: (m['spot']['x'], m['spot']['z'], m['spot'].get('yaw', 0)) for k, m in load().items() if not m.get('tool')}
    for k, v in DOWN.items(): assert k in spots, k; spots[k] = (*v, 90 if k == 'BridgeClash' else spots[k][2])
    for k, (x, z, yaw) in spots.items(): CIRC.append((x, z, 30 if k in ('SlimeSneeze', 'BrokenBus', 'BrakesGone') else 20))
    return spots


BRICK = {'Building': [None, {'c4573c': '8a6a9c', '2f6b52': '3a3352'}, {'c4573c': '5b8f7a'}, {'c4573c': 'd98a4a'}], 'BuildingB': [None, {'ffc65c': '9fd8c0', '3f7fc9': 'c2553f', '2f5f9c': '9c3f2f'}, {'ffc65c': 'f2a0a8', '3f7fc9': '6a4f8f', '2f5f9c': '53407a'}], 'Flats': [None, {'b5523c': '7a6a9c'}, {'b5523c': 'c98a4a'}],
         'FlatsTall': [None, {'f2c078': '9fc8d8'}, {'f2c078': 'e89a8a'}], 'OfficeTower': [None, {'3f6fb5': '5a8f7f', '8fd8ff': 'a8ecd8'}, {'3f6fb5': 'c2604a', '8fd8ff': 'ffd9b0'}], 'BuildingC': [None, {'4a5f9e': '3f7a74'}],
         'Cottage': [None, {'ffe0b0': 'b8dcf0', 'd9574a': '3f6f9c'}, {'ffe0b0': 'd0e8b8', 'd9574a': '4f8a5c'}, {'ffe0b0': 'f5c0c8', 'd9574a': '7a4f8f'}], 'CapeBlock': [None, {'5fa0e8': 'e8eef8'}, {'5fa0e8': 'd8555a'}], 'Taxi': [None]}
CARS = ['ParkedSedan', 'ParkedVan', 'ParkedPickup', 'ParkedTaxi', 'ParkedSedan']; CT = [None, {'e8534a': 'f0f0f4', '3f8fd0': 'ff9a3c', '4fae6a': '4a5568'}, {'e8534a': '2f7de0', '3f8fd0': 'f5e6c8', '4fae6a': 'c2453c'}, {'e8534a': '3f4658', '3f8fd0': '7a5cd8', '4fae6a': 'e8b23a'}]


def build():
    spots = moments(); ground(); roads()
    for c in ((275, 0), (-275, 0), (0, -200), (-438, -438), (438, -438), (0, 55), (-52, 42), (30, 75), (-560, 455), (500, 540)): CIRC.append((*c, 12))
    uploads = dict(Plaza=(-52, 42), DowntownEast=(118, 156), Harbor=(40, 540), Cape=(560, 80), Toon=(-560, 80), Wilds=(60, -540), Haunted=(-580, -590), Neon=(580, -610), Market=(560, 560), Homes=(-520, 560), Midtown=(-300, 180), Uptown=(120, -300), Cape2=(760, -120), Toon2=(-770, -120), Island=(250, 1050))
    for k, (x, z) in uploads.items(): CIRC.append((x, z, 6))
    # ---- seats for moments whose actors sit down
    for m, dx, dz, n in (('ChessRage', 3, 0, 'Stool'), ('ChessRage', -3, 0, 'Stool'), ('JanitorPiano', 0, 1.5, 'Stool'), ('TwoCoffees', 1.5, 0, 'Bench')): x, z, a = spots[m]; assert a == 0; put(n, x + dx, z + dz, 0, force=True)
    # ---- downtown square
    F = dict(force=True); put('Fountain', 0, 14, **F)
    for x, z, y in ((20, 14, 90), (-20, 14, -90), (0, 34, 0), (-22, -44, 0), (30, -8, 0)): put('Bench', x, z, y, **F)
    for x, z in ((64, 8), (64, -14), (-64, 14), (-40, 4), (-26, 66), (24, 68), (30, -70), (-64, -56)): put('Tree', x, z, R.randrange(4) * 90, **F)
    for x, z in ((16, 30), (-16, 30), (18, -4), (-18, -4), (66, 70), (-66, 70), (66, -70), (-66, -70)): put('StreetLamp', x, z, **F)
    for x, z, y in ((-34, 58, 0), (40, 66, 180), (22, -48, 0), (-66, 24, 90)): put('Planter', x, z, y, **F)
    put('FoodCart', 64, 30, 90, **F); put('NewsStand', -66, 4, -90, **F); put('Subway', 40, 2, 90, **F); put('Postbox', 12, 72, 0, **F); put('TrashCan', -12, 40, 0, **F); put('TrashCan', 26, -22, 0, **F)
    # ---- downtown blocks: landmark fronts look at the square, open squares hold the moments
    T = BRICK
    for n, x, z, y in (('Cinema', -46, 186, 0), ('Hotel', 184, -44, 90), ('NewsHouse', -184, 44, -90), ('Bank', 46, 186, 0), ('Arcade', -184, 156, -90), ('DecoTower', 186, 186, 0), ('GlassTower', -184, -184, 180), ('OfficeTower', 184, -184, 180), ('Diner', 184, 46, 90)): near(n, x, z, y)
    for ax, ln, sd, a, b in (('x', 97, 1, 112, 196), ('x', 97, 1, -196, -112), ('x', -97, -1, 112, 196), ('x', -97, -1, -196, -112), ('z', 92, 1, -78, -18), ('z', 92, 1, 18, 78), ('z', -92, -1, -78, -18), ('z', -92, -1, 18, 78), ('x', -215, 1, -76, -18), ('x', -215, 1, 18, 76), ('x', 215, -1, -76, -18), ('x', 215, -1, 18, 76), ('z', 215, -1, -196, 196), ('z', -215, 1, -196, 196), ('x', -97, -1, -76, -18), ('x', -97, -1, 18, 76), ('x', 97, 1, -76, 76)): row(['Building', 'BuildingB', 'BuildingC', 'Flats', 'FlatsTall'], ax, ln, sd, a, b, 1.5, 7, T)
    scatter(['CafeTable', 'Planter', 'TreeTall', 'Bench', 'PicnicTable', 'FlowerBed', 'CafeTable'], -70, 70, -74, 74, 12, 1, 1, turn=False)
    for sx in (1, -1):
        for x0, x1, z0, z1 in ((108, 199, 16, 80), (108, 199, -80, -16), (16, 199, 114, 199), (16, 199, -199, -114)): scatter(['CafeTable', 'Planter', 'TreeRound', 'Bench', 'Dumpster', 'FlowerBed', 'TreeBlossom', 'NewsStand', 'TrashCan'], *sorted((x0 * sx, x1 * sx)), z0, z1, 14, 1, 1, turn=False)
    # ---- midtown belt: fronts towards both ring roads, parks in the middle
    big = ['OfficeTower', 'Building', 'FlatsTall', 'BuildingC', 'Flats', 'BuildingB', 'DecoTower', 'Building', 'GlassTower', 'BuildingB']
    near('TownHall', -80, 272, 0); near('TownHall', 80, -272, 180); near('BasketCourt', -300, -120, 0); near('BasketCourt', 300, 130, 0); near('BasketCourt', -262, 130, 0)
    for ax in 'xz':
        for s in (1, -1): row(big, ax, 215 * s, s, -228, -18, 2, 7, T); row(big, ax, 215 * s, s, 18, 228, 2, 7, T); row(['Flats', 'Cottage', 'BuildingB', 'FlatsTall', 'Cottage', 'Building'], ax, 380 * s, -s, -362, 362, 5, 7, T)
    for x, z in ((-300, 262), (300, -262), (-300, -262), (300, 262)): put('Gazebo', x + 24, z - 18); put('Pond', x - 26, z + 10); put('Playground', x + 6, z + 24); scatter(['TreeRound', 'Bench', 'FlowerBed', 'Bush', 'PicnicTable', 'TreeBlossom'], x - 62, x + 62, z - 62, z + 62, 18, 1, 1.15)
    scatter(['TreeRound', 'Bush', 'TreeTall', 'Planter'], -360, 360, -360, 360, 70, .9, 1.2)
    # ---- cape city
    for n, x, z, y in (('CapeTower', 740, 70, 90), ('CapeHQ', 566, -72, -90), ('HeroStatue', 672, 30, 0), ('HeroStatue', 628, -30, 180), ('CapeTower', 540, 110, -90), ('GlassTower', 750, -70, 90), ('DecoTower', 780, 130, 0), ('CapeTower', 560, -300, 0), ('CapeTower', 740, 300, 180)): near(n, x, z, y)
    C = ['CapeBlock', 'CapeBlockB', 'CapeBlock', 'OfficeTower', 'CapeBlockB']
    for ln, sd, a, b in ((650, 1, -178, -20), (650, 1, 20, 178), (650, -1, -178, -20), (650, -1, 20, 178), (650, 1, 218, 340), (650, -1, 218, 340), (650, 1, -340, -218), (650, -1, -340, -218)): row(C, 'z', ln, sd, a, b, 5, 8, T)
    for ln in (0, 200, -200):
        for sd in (1, -1): row(C, 'x', ln, sd, 440, 628, 6, 8, T); row(C, 'x', ln, sd, 672, 866, 6, 8, T)
    scatter(['HeroBeacon', 'FlowerBed', 'TreeRound', 'Bench', 'Planter', 'HeroStatue'], 410, 890, -245, 245, 46, 1, 1, turn=False)
    # ---- toon town
    for n, x, z, y in (('CupcakeShop', -606, -52, 90), ('ToonTheater', -706, 60, -90), ('GiantIceCream', -604, 36, 0), ('GiantIceCream', -800, -40, 0), ('CupcakeShop', -470, 150, 0)): put(n, x, z, y)
    H = ['ToonHouseA', 'ToonHouseB', 'ToonHouseC', 'ToonHouseD']; HT = {'ToonHouseA': [None, {'ffd84a': '9be86a', 'ff5d8f': '6a5cff'}], 'ToonHouseD': [None, {'ff9ec4': 'ffb35a', '3fa0e8': 'e8453c'}], 'ToonHouseB': [None, {'6fd6e8': 'ff8f8f', 'ff8a1f': '2f9fb8'}]}
    for ln, sd, a, b in ((-650, 1, -360, -50), (-650, 1, 50, 360), (-650, -1, -360, -50), (-650, -1, 50, 360)): row(H, 'z', ln, sd, a, b, 9, 9, HT)
    for ln in (0, 200, -200):
        for sd in (1, -1): row(H, 'x', ln, sd, -866, -700, 9, 9, HT); row(H, 'x', ln, sd, -600, -440, 9, 9, HT)
    scatter(['LollyTree', 'ToonTree', 'Mushroom', 'ToonTree', 'FlowerBed'], -890, -405, -248, 248, 80, .9, 1.35); scatter(['ToonCar'], -880, -420, -245, 245, 8, 1, 1, turn=False)
    # ---- monster wilds
    for n, x, z, y in (('Volcano', -215, -770, 180), ('RibCage', 90, -720, 200), ('MonsterNest', -60, -580, 0), ('RangerHut', 70, -500, 180), ('RuinArch', 0, -560, 180), ('RuinArch', 230, -660, 90), ('Totem', 34, -604, 180), ('Totem', -34, -604, 180), ('MonsterNest', 250, -600, 0), ('RangerHut', -250, -500, 180)): put(n, x, z, y, force=n == 'RuinArch' and x == 0)
    scatter(['GiantTree'], -290, 290, -840, -460, 26, .8, 1.25, pad=0); scatter(['JungleTree', 'GlowShrooms', 'JungleTree', 'Fern', 'Rock', 'Fern'], -295, 295, -845, -455, 120, .8, 1.3)
    # ---- haunted side
    for n, x, z, y in (('HauntedMansion', -650, -822, 180), ('ClockSpire', -706, -650, -90), ('HauntedMansion', -770, -690, -90)): put(n, x, z, y, force=n == 'HauntedMansion' and x == -650)
    HA = {'CrookedHouse': [None, {'6f8a7a': '8a6f7f'}, {'6f8a7a': '7a7f9c'}, {'6f8a7a': '9c8a6a'}]}
    for ln, sd, a, b in ((-650, 1, -840, -410), (-650, -1, -840, -410)): row(['CrookedHouse'], 'z', ln, sd, a, b, 14, 9, HA)
    for ln in (-530, -770):
        for sd in (1, -1): row(['CrookedHouse', 'CrookedHouse', 'ClockSpire'], 'x', ln, sd, -836, -690, 14, 9, HA); row(['CrookedHouse'], 'x', ln, sd, -610, -470, 14, 9, HA)
    for z in (-600, -632, -664): line_of(['Tombstones'], 'x', z, -835, -740, 18, 0)
    line_of(['IronFence'], 'x', -585, -840, -735, 10.6); line_of(['IronFence'], 'z', -724, -680, -590, 10.6, 90); scatter(['DeadTree', 'PumpkinLamp', 'Tombstones', 'DeadTree', 'PumpkinLamp'], -845, -455, -845, -455, 70, .85, 1.3)
    # ---- neon future
    N = ['NeonTowerA', 'NeonTowerB', 'NeonTowerC', 'NoodleBar']; NT = {'NeonTowerA': [None, {'3fe8ff': 'ff8a3c', 'ff4fd0': '3fe8ff'}], 'NeonTowerC': [None, {'7dff6a': 'b07cff'}]}
    for ln, sd, a, b in ((650, 1, -845, -690), (650, 1, -610, -410), (650, -1, -845, -690), (650, -1, -610, -410)): row(N, 'z', ln, sd, a, b, 6, 9, NT)
    for ln in (-530, -770):
        for sd in (1, -1): row(N, 'x', ln, sd, 466, 622, 8, 9, NT); row(N, 'x', ln, sd, 680, 836, 8, 9, NT)
    for i in range(7): PUT.append(('HoverRail', 500 + i * 50, -.35, -588, 0, 1, None)); RECTS.append((496 + i * 50, 504 + i * 50, -592, -584))
    REC and PUT.append(('HoverTrain', 560, 29 - .4, -588, 0, 1, None)); PUT.append(('HoverTrain', 760, 29 - .4, -588, 0, 1, None)); scatter(['HoloTree', 'HoloBoard', 'ChargePad', 'HoloTree'], 455, 845, -845, -455, 44, .9, 1.25, turn=False)
    # ---- harbor, bridge, island
    for i in range(4): PUT.append(('BridgeSpan', 200, -REC['BridgeSpan']['sink'], 790 + i * 60, 0, 1, None))
    for z in (830, 930): PUT.append(('BridgeTower', 200, -REC['BridgeTower']['sink'], z, 0, 1, None))
    raw(90, 330, -14, -.5, 1010, 1150, '6fb85a'); raw(100, 300, -14, -.2, 1005, 1060, 'ecd9a0'); raw(80, 340, -14, -3, 1000, 1160, 'ecd9a0'); raw(185, 215, -1, -.15, 1005, 1062, ROAD); put('Lighthouse', 200, 1100, 0); put('Cottage', 130, 1090, 0); scatter(['JungleTree', 'Rock', 'Bush'], 95, 325, 1016, 1145, 16)
    RECTS.append((180, 220, 700, 1010)); put('FerrisWheel', -290, 640, 0); PUT.append(('FerrisRotor', *PUT[-1][1:])); put('HarborCrane', -20, 722, 180) if False else None
    for n, x, z, y in (('Warehouse', 290, 560, 0), ('Warehouse', 290, 640, 0), ('Containers', 260, 700, 0), ('Containers', 300, 700, 90), ('Containers', 330, 672, 0), ('HarborCrane', 310, 742, 180), ('FishMarket', 150, 585, 90), ('Billboard', -330, 540, 0)): put(n, x, z, y, force=n == 'HarborCrane')
    near('Carousel', -200, 640); near('Carousel', 80, 680); near('Windmill', 960, 560, -30); near('Windmill', -950, 640, 30); near('Windmill', 930, -300, 60); near('Windmill', -930, -320, -60)
    for p in [p for p in PUT if p[0] == 'Windmill']: PUT.append(('WindmillSails', *p[1:]))
    row(['Cottage', 'FishMarket', 'BuildingB', 'Cottage', 'FishMarket'], 'x', 757, -1, -345, -30, 7, 0, T); row(['Warehouse', 'Containers', 'FishMarket'], 'z', 200, 1, 525, 720, 8, 8); row(['FishMarket', 'BuildingB', 'Cottage', 'Building'], 'z', 200, -1, 525, 735, 7, 8, T); row(['BuildingB', 'Building', 'FishMarket'], 'z', 0, -1, 575, 690, 7, 8, T)
    line_of(['StallRare', 'StallSkins', 'StallLenses'], 'x', 668, -340, -245, 17); line_of(['StallSkins', 'StallRare', 'StallLenses'], 'x', 588, -340, -150, 19, 180)
    for x, z, y in ((-80, 640, 150), (160, 560, 170), (-420, 300, 190), (420, 480, 160), (-250, -470, 180), (260, 620, 210), (-600, 260, 170)): PUT.append(('HotAirBalloon', x, y, z, 0, 1.3, None))
    row(['FishMarket', 'Building', 'BuildingB', 'Diner', 'Flats'], 'x', 500, 1, -340, 180, 6, 8, T); row(['Building', 'BuildingB', 'Flats', 'Cottage'], 'x', 500, -1, -340, 360, 7, 8, T)
    for x in (-250, -90, 90): [PUT.append(('Pier', x, -REC['Pier']['sink'], 780 + i * 40, 0, 1, None)) for i in range(3)]
    for n, x, z, y in (('FishingBoat', -226, 800, 0), ('FishingBoat', -66, 830, 180), ('SailBoat', -112, 806, 20), ('FishingBoat', 116, 804, 0), ('SailBoat', 66, 850, -15), ('SailBoat', -330, 900, 60), ('SailBoat', 420, 930, -60), ('SailBoat', -520, 980, 100), ('FishingBoat', 330, 850, 80), ('SailBoat', 20, 1010, 40), ('FishingBoat', -180, 960, 120)): PUT.append((n, x, -6 - REC[n]['sink'], z, y % 360, 1, None))
    line_of(['LampPost', 'Bench', 'Planter', 'Bench'], 'x', 744, -340, 160, 18, 180); scatter(['Barrels', 'Crates', 'CafeTable', 'JungleTree', 'JungleTree', 'PicnicTable', 'Bench', 'Planter'], -345, 345, 525, 748, 70, 1, 1, turn=False)
    # ---- trade dock
    put('TradeHall', 500, 650, 0, force=True); RECTS.append((478, 522, 628, 672))
    for x, sd in ((440, -90), (560, 90)):
        for i, z in enumerate((590, 612, 634, 656, 678, 700)): put(('StallLenses', 'StallSkins', 'StallRare')[i % 3], x, z, sd, tint=(None, {'3f7fe8': '4fae6a', 'ff5d8f': '9b6bff', 'ffb52e': 'e8453c'})[i // 3])
    for x in (420, 580): [PUT.append(('Pier', x, -REC['Pier']['sink'], 780 + i * 40, 0, 1, None)) for i in range(2)]
    for n, x, z, y in (('SailBoat', 444, 800, 0), ('FishingBoat', 556, 800, 180), ('SailBoat', 604, 812, 0)): PUT.append((n, x, -6 - REC[n]['sink'], z, y, 1, None))
    scatter(['Crates', 'Barrels', 'Containers', 'Crates'], 385, 620, 520, 745, 26, 1, 1, turn=False)
    # ---- homes
    for n, x, z, y in (('MansionHome', -686, 640, -90), ('ApartmentHome', -548, 468, 90), ('LoftHome', -552, 736, 0)): put(n, x, z, y)
    put('SkyMansion', -760, 560, 0, y=0, force=True, block=False)
    HO = ['Cottage', 'Cottage', 'LoftHome', 'Cottage', 'ApartmentHome']
    for sd in (1, -1): row(HO, 'z', -600, sd, 400, 670, 12, 14, T); row(HO, 'x', 690, sd, -772, -630, 12, 10, T); row(HO, 'x', 690, sd, -570, -430, 12, 10, T)
    scatter(['Pool', 'Garage', 'Playground', 'Hedge', 'Fence', 'TreeBlossom', 'TreeRound', 'Bush', 'FlowerBed', 'PicnicTable'], -772, -428, 402, 748, 60, 1, 1, turn=False)
    # ---- the land between the districts
    for s in (1, -1):
        for a, b in ((410, 628), (672, 870)): row(['Cottage', 'Flats', 'Cottage', 'BuildingB'], 'x', 380 * s, -s, *sorted((a, b)), 12, 12, T); row(['Cottage', 'Flats', 'Cottage', 'BuildingB'], 'x', 380 * s, -s, *sorted((-a, -b)), 12, 12, T)
    row(['Cottage', 'BuildingB', 'Flats', 'Cottage'], 'x', 380, 1, -340, 470, 10, 10, T); row(['Cottage', 'BuildingB', 'Cottage'], 'x', -380, -1, -340, 340, 10, 10, T)
    for x0, x1, z0, z1, n in ((-990, 990, -990, -860, 130), (-990, -880, -850, 740, 100), (880, 990, -850, 740, 100), (640, 880, 400, 745, 60), (-440, -310, -850, -400, 34), (310, 440, -850, -400, 34), (-420, -355, 400, 740, 14), (390, 890, 220, 420, 40), (-890, -390, 220, 420, 40), (390, 890, -450, -220, 40), (-890, -390, -450, -220, 40), (-890, -780, 400, 740, 20)): scatter(['Pine', 'TreeTall', 'Pine', 'Bush', 'Rock', 'Pine'], x0, x1, z0, z1, n, .9, 1.7)
    for x, z, y in ((260, 24, -90), (-260, -24, 90), (24, 330, 0), (-24, -330, 180), (430, 24, 90), (-430, 24, -90), (26, -430, 0), (600, 410, 0), (-560, 410, 0)): put('Billboard', x, z, y)
    # ---- gates across the roads
    for n, x, z, y, m in (('GateCape', 412, 0, -90, 'CapeCity'), ('GateToon', -412, 0, 90, 'ToonTown'), ('GateWilds', 0, -436, 0, 'MonsterWilds'), ('GateHaunted', -650, -430, 0, 'HauntedSide'), ('GateNeon', 650, -430, 0, 'NeonFuture'), ('GateHarbor', 0, 470, 180, 'Harbor'), ('GateHomes', -600, 430, 180, 'Homes'), ('GateDock', 500, 540, 180, 'MarketDock')): put(n, x, z, {180: 0, 0: 180, -90: 90, 90: -90}[y], force=True, y=-.2); mark('Gate_' + m, x, z, y)
    # ---- street life on the sidewalks
    for ln in (92, -92):
        s = 1 if ln > 0 else -1; walk_line(['LampPost', 'TreeRound', 'Hydrant', 'LampPost', 'TrashCan', 'Postbox'], 'z', ln + 18 * s, -110, 110, 16, 90 * s); walk_line(['LampPost', 'TreeBlossom', 'TrashCan', 'LampPost', 'Hydrant', 'TreeRound'], 'x', ln + (5 * s) + 18 * s, -105, 105, 16, 0)
    for ln in (215, 380):
        for s in (1, -1):
            for o in (18, -18): walk_line(['LampPost', 'TreeTall', 'TreeRound'], 'x', ln * s + o, -ln, ln, 30 if ln < 300 else 44, 0); walk_line(['LampPost', 'TreeBlossom', 'Hydrant'], 'z', ln * s + o, -ln, ln, 30 if ln < 300 else 44, 90)
    for a, b, l, ax, names in ((125, 360, 0, 'x', ['LampPost', 'TreeRound']), (-360, -125, 0, 'x', ['LampPost', 'TreeTall']), (430, 860, 0, 'x', ['LampPost', 'TreeRound']), (-860, -430, 0, 'x', ['LollyTree', 'LampPost']), (125, 480, 0, 'z', ['LampPost', 'TreeBlossom']), (-430, -125, 0, 'z', ['LampPost', 'TreeRound']), (-845, -410, -650, 'z', ['GhostLamp']), (-845, -410, 650, 'z', ['HoloTree', 'LampPost']), (-350, 350, 650, 'z', ['LampPost', 'TreeTall']), (-350, 350, -650, 'z', ['LollyTree', 'LampPost']), (400, 745, -600, 'z', ['LampPost', 'TreeRound'])):
        for o in (18, -18): walk_line(names, ax, l + o, a, b, 34, 0)
    for x, z, y in ((74, 79, 0), (-74, -79, 180), (74, -79, 90), (-74, 79, -90), (197, 197, 0), (-197, 197, -90), (197, -197, 90), (-197, -197, 180), (362, 362, 0), (-362, -362, 180)): PUT.append(('TrafficLight', x, 0, z, y % 360, 1, None))
    for x, z, y in ((112, 60, 90), (-112, -60, -90), (-40, 234, 180), (40, -234, 0), (236, -60, 90), (-236, 60, -90), (384 + 18, 60, 90), (-60, 401, 180)): PUT.append(('BusStop', x, 0, z, (y + 180) % 360, 1, None))
    # parked cars in the gutters
    for ax, ln, a, b in (('z', 82.5, -76, 76), ('z', -82.5, -76, 76), ('x', 206, -180, 180), ('x', -206, -180, 180), ('z', 206, -180, 180), ('z', -206, -180, 180), ('x', 371, -340, 340), ('x', -371, -340, 340), ('z', 371, -340, 340), ('z', -371, -340, 340), ('z', 641, -340, 340), ('z', -591, 440, 660), ('x', 491, -330, 330)):
        m = a + R.uniform(4, 30)
        while m < b:
            x, z = (m, ln) if ax == 'x' else (ln, m)
            if not any(math.hypot(x - cx, z - cz) < cr + 6 for cx, cz, cr in CIRC) and not any(((r[2] < z < r[3]) if (r[3] - r[2]) < 40 else False) and r[0] - 9 < x < r[1] + 9 if ax == 'x' and False else (r[0] - 9 < x < r[1] + 9 and r[2] - 9 < z < r[3] + 9) and ((r[3] - r[2] > r[1] - r[0]) if ax == 'x' else (r[1] - r[0] > r[3] - r[2])) for r in ROADS): PUT.append((R.choice(CARS), x, -.2, z, (90 if ax == 'x' else 0) + R.choice((0, 180)), 1, R.choice(CT)))
            m += R.uniform(26, 80)
    # ---- pieces of other universes hanging in the sky, cliffs round the land, invisible sea wall
    for i, (x, z, y, s) in enumerate(((330, -70, 78, 1), (-330, 90, 84, 1), (120, -330, 90, 1.1), (-140, 330, 88, 1), (430, -330, 110, 1.4), (-450, -300, 104, 1.3), (330, 330, 100, 1.2), (-330, 420, 96, 1), (0, -480, 120, 1.2), (520, 330, 90, 1), (-520, 320, 100, 1.2), (60, 720, 130, 1.3), (-840, -330, 90, 1.2), (850, 330, 96, 1.2))): PUT.append((('ChunkToon', 'ChunkNeon', 'ChunkWild', 'ChunkHaunt')[i % 4], x, y, z, i * 50 % 360, s, None))
    for i in range(27): PUT.append(('Cliff', -1040 + i * 80, -.6, -1036, 180, 1, None))
    for i in range(23): z = -960 + i * 80; PUT.append(('Cliff', -1036, -.6, z, -90 % 360, 1, None)); PUT.append(('Cliff', 1036, -.6, z, 90, 1, None))
    for x0, x1, z0, z1 in ((-1500, 1500, 1200, 1204), (-1004, -1000, 700, 1204), (1000, 1004, 700, 1204)): raw(x0, x1, -14, 120, z0, z1, 'ffffff', 'S', True, 1)
    # ---- markers
    for k, (x, z, yaw) in spots.items(): mark('Moment_' + k, x, z, yaw, 0 if k == 'BridgeClash' else None)
    mark('PlayerSpawn', 0, 55, 0); mark('HomeDoor', -560, 455, 90); mark('TradeDock', 500, 600, 0)
    for k, (x, z) in uploads.items(): mark('Upload_' + k, x, z); PUT.append(('WifiSpot', x, height(x, z), z + (0 if k != 'Plaza' else 0), 0, 1, None))
    for i, (x, z, y) in enumerate(((30, 75, 90), (-92, 60, 0), (222, 40, 0), (-222, -40, 180), (8, 440, 180), (560, 8, 90), (-560, -8, -90), (8, -520, 0), (-642, -560, 0), (642, -560, 0), (508, 480, 180), (-592, 520, 180), (150, 508, 90), (372, -200, 0), (-372, 200, 0))): mark('Vehicle_%d' % (i + 1), x, z, y)


def spread(name, tint):                                       # a tint names base colours; carry it over to the lighter and darker tones made from them
    if not tint: return None
    have = {p['col'] for p in REC[name]['parts']}; out = {}; f = REC[name].get('calm', 1)
    for b, t in tint.items():
        for k in [1] + [i / 100 for i in range(40, 140)]:
            c = calm(shade(b, k), f)
            if c in have and c not in out: out[c] = calm(shade(t, k), f)
    return out or None
def life():                                                    # assets/models/CityLife.luau: where things move and smoke, for the client
    P = lambda n: [p for p in PUT if p[0] == n]; v = lambda *a: 'Vector3.new(%s)' % ', '.join(('%.1f' % q).rstrip('0').rstrip('.') for q in a)
    def at(p, x, y, z): a = math.radians(p[4]); s = p[5]; return p[1] + (x * math.cos(a) + z * math.sin(a)) * s, p[2] + y * s, p[3] + (-x * math.sin(a) + z * math.cos(a)) * s
    ring = lambda x, z: [v(-x, 0, -z), v(-x, 0, z), v(x, 0, z), v(x, 0, -z)]          # counterclockwise from above: right-hand traffic in the outer lane
    E = []; add = lambda n, *q: E.append('{ "AMB_%s", %s },' % (n, v(*q)))
    for n, q in (('Cottage', (6.2, 25, 3.2)), ('ToonHouseA', (8.1, 25.6, 2.2))): [add('Chimney', *at(p, *q)) for p in P(n)[::2]]
    [add('Embers', *at(p, 0, 58, 0)) for p in P('Volcano')]; [add('Steam', *at(p, 0, 1, 4)) for p in P('Subway')]; [add('WifiSpot', p[1], p[2] + .8, p[3]) for p in P('WifiSpot')]
    [add('Portal', *at(p, 0, 13, 0)) for g in ('GateCape', 'GateToon', 'GateWilds', 'GateHaunted', 'GateNeon') for p in P(g)]
    [add('Petals', p[1], p[2] + 11, p[3]) for p in P('TreeBlossom')[::3]]; [add('Leaves', p[1], p[2] + 12, p[3]) for p in P('TreeRound')[::6]]; [add('Leaves', p[1], p[2] + 40, p[3]) for p in P('GiantTree')[::3]]
    [add('Fireflies', p[1], p[2] + 4, p[3]) for n in ('GlowShroom', 'Tomb') for p in P(n)[::3]]
    L = ['-- Generated by assets/source/voxel/layout.py. Data for the living city; the client moves only what is close.', 'return {', '\t-- models that turn around the hub (offset in the model): axis z, degrees per second', '\tRollers = { WindmillSails = { hub = Vector3.new(0, 28, -8), speed = 24 }, FerrisRotor = { hub = Vector3.new(0, 30, 0), speed = 8 } },',
         '\t-- cabins keep upright: cabin i hangs at hub + 23 studs, angle i * 30 + the rotor angle; the model origin is 5 below that point', '\tFerris = { cabin = "FerrisCabin", count = 12, radius = 23, drop = 5 },',
         '\t-- cars drive these closed loops in the outer lane; front is -Z', '\tCars = { "ParkedSedan", "ParkedVan", "ParkedPickup", "ParkedTaxi" },', '\tTraffic = {'] + ['\t\t{ y = -0.2, speed = %d, cars = %d, points = { %s } },' % (s, n, ', '.join(ring(x, z))) for x, z, s, n in ((97, 102, 16, 4), (220, 220, 20, 7), (385, 385, 22, 10))] + ['\t},',
         '\t-- people stroll along the pavements; they turn and wave when a player comes close', '\tWalkers = {'] + ['\t\t{ speed = 5, people = %d, cast = { "Npc_Townie", "Npc_Kid", "Npc_Janitor", "Npc_Busker" }, points = { %s } },' % (n, ', '.join(ring(x, z))) for x, z, n in WALKS] + ['\t},', '\t-- always running emitters: only the 8 closest should be on', '\tEmitters = {'] + ['\t\t' + e for e in E] + ['\t},', '}', '']
    open(os.path.join(MODELS, 'CityLife.luau'), 'w', encoding='utf8', newline='\n').write('\n'.join(L)); print(len(E), 'ambient emitters')
WALKS = ((70.5, 75.5, 8), (108, 113, 8), (194, 194, 10), (396, 396, 10))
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
    L = ['--!nocheck', '-- Generated by assets/source/voxel/layout.py. Returns function(): Model, cloning the templates next to this module.', 'local M = {P = Enum.Material.Plastic, S = Enum.Material.SmoothPlastic, N = Enum.Material.Neon, G = Enum.Material.Glass}',
         '-- ground pieces: centre x, y, z, size x, y, z, colour, material, collides, transparency', 'local Ground = {']
    L += ['\t{%s,"%s","%s",%s,%s},' % (','.join(n1(v) for v in ((a + b) / 2, (c + d) / 2, (e + f) / 2, b - a, d - c, f - e)), col, m, 'true' if so else 'false', n1(tr)) for a, b, c, d, e, f, col, m, so, tr in RAW]
    L += ['}', '-- template = { x, y, z, yaw, scale, tint }', 'local Places = {'] + ['\t%s = {%s},' % (k, ','.join(v)) for k, v in rows.items()] + ['}', 'local Tints = {'] + ['\t{%s},' % ', '.join('["%s"] = "%s"' % kv for kv in t.items()) for t in tints] + ['}', 'local Markers = {'] + ['\t%s = {%s},' % (n, ','.join(map(n1, v))) for n, *v in MARK] + ['}', open(os.path.join(HERE, 'city_tail.luau'), encoding='utf8').read()]
    open(os.path.join(MODELS, 'City.luau'), 'w', encoding='utf8', newline='\n').write('\n'.join(L)); json.dump(dict(raw=RAW, put=PUT, mark=MARK), open(os.path.join(HERE, 'out', 'city.json'), 'w'))
    parts = sum(len(REC[p[0]]['parts']) for p in PUT); use = {}
    for p in PUT: use[p[0]] = use.get(p[0], 0) + 1
    print(len(PUT), 'models,', parts, 'parts,', len(RAW), 'ground,', len(MARK), 'markers'); print(sorted(((c * len(REC[k]['parts']), k, c) for k, c in use.items()), reverse=True)[:22]); print('unused', [k for k in REC if k not in use][:80])


if __name__ == '__main__': build(); write()
