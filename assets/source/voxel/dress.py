"""Surfaces without studs: every plastic box gets the Roblox material its colour, size and place ask for. Small pieces stay smooth and clean, so the voxel shapes read sharply."""
import colorsys, re
CODE = dict(Wood=512, WoodPlanks=528, Marble=784, Basalt=788, Slate=800, CrackedLava=804, Concrete=816, Limestone=820, Pavement=836, Brick=848, Cobblestone=880, Rock=896, Sandstone=912, CorrodedMetal=1040, DiamondPlate=1056, Metal=1088, Grass=1280, LeafyGrass=1284, Sand=1296,
            Fabric=1312, Snow=1328, Mud=1344, Ground=1360, Asphalt=1376, Ice=1536, Carpet=2305, CeramicTiles=2306, ClayRoofTiles=2307, RoofShingles=2308, Leather=2309, Plaster=2310, Rubber=2311)
CITY = ('town', 'downtown', 'universe', 'harbor', 'homes', 'lite', 'estate', 'wild')
PLANT = re.compile('Tree|Pine|Bush|Hedge|Fern|Flower|Planter|Cactus|Palm|Garden'); ROCK = re.compile('Rock|Cliff|Volcano|Ruin|Tomb|Totem|Cave|Mesa|Peak'); SMOOTH = re.compile('Neon|Holo|Hover|Toon|Lolly|Cupcake|IceCream|Vehicle|Drive|Parked|Wifi|Gate|Stall|Carousel|Ferris|Balloon|Chunk|Glow|Portal|Boat')
def hsv(c): h, s, v = colorsys.rgb_to_hsv(*(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))); return h * 360, s, v


def dress(M, mod):
    """M.parts with mat 'P' -> a real material code, or 'S'. A model can fix its own with mat='Brick' and so on."""
    if mod in CITY and not M.name.startswith('Interior_'):                                             # lit windows, signs and lamps: the game turns them on at dusk
        for p in M.parts:
            if p['mat'] == 'N' and not p.get('name') and not p.get('on'): p['name'] = 'NightLight'
    box = [p for p in M.parts if p['mat'] == 'P']
    if not box: return
    H = max(p['c'][1] + p['s'][1] / 2 for p in M.parts); area = lambda p: sorted(p['s'])[1] * sorted(p['s'])[2]; city = mod in CITY and not M.bones
    walls = {}
    for p in box: walls[p['col']] = walls.get(p['col'], 0) + area(p) * (p['s'][1] > 3)
    wall = max(walls, key=walls.get); big = city and H > 12 and not PLANT.search(M.name) and not ROCK.search(M.name)
    for p in box:
        h, s, v = hsv(p['col']); a = area(p); m = 'S'; y = p['c'][1] + p['s'][1] / 2; wood = 14 <= h <= 44 and .3 < s < .8 and .2 < v < .72
        if not city: pass
        elif M.name.startswith('Bridge'): m = 'Metal' if a > 6 and s > .3 else 'Asphalt' if a > 400 and v < .5 else 'S'
        elif PLANT.search(M.name) and not SMOOTH.search(M.name): m = 'Wood' if wood and p['s'][1] > 1 else 'LeafyGrass' if (60 < h < 175 and s > .2 and a > .8) or ('Blossom' in M.name and a > 2 and not wood) else 'S'
        elif ROCK.search(M.name): m = 'Rock' if a > 3 and s < .45 and not 60 < h < 160 else 'LeafyGrass' if 60 < h < 160 and a > 3 else 'S'
        elif SMOOTH.search(M.name): pass
        elif big and a > 14:
            if p['col'] != wall and y > .72 * H and p['s'][1] < 3 and a > 24 and s > .25: m = 'ClayRoofTiles' if h < 28 or h > 340 else 'RoofShingles'
            elif wood: m = 'WoodPlanks'
            elif (h < 24 or h > 345) and .35 < s < .85 and .3 < v < .9: m = 'Brick'
            elif s < .16 and v < .82: m = 'Concrete'
            elif 70 < h < 150 and p['s'][1] < 2.5: m = 'Grass'
            else: m = 'Plaster'
        elif wood and a > 1.2: m = 'WoodPlanks'
        elif s < .14 and .3 < v < .82 and a > 9: m = 'Concrete'
        p['mat'] = m
