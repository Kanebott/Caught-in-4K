"""Actors of the announced moments (src/shared/Config/WildMoments.luau), one model per role, named <MomentId>_<Actor> so ActorModels finds them first.
role() reuses a model under a new name, size and colours; the rest is built here."""
import importlib
import insane
from insane import *
from insane import cottage
ALL = []
def prop(name):
    def deco(fn): insane.prop(name)(fn); ALL.append(insane.ALL.pop()); return ALL[-1]
    return deco
def who(name, use, build, k=1): insane.who(name, use, build, k); ALL.append(insane.ALL.pop())
FOUND = {}
def find(mod, name):
    if (mod, name) not in FOUND:
        fs = importlib.import_module(mod).ALL
        FOUND[mod, name] = next((f for f in fs if f.__name__ == name), None) or next(f for f in fs if f().name == name)
    return FOUND[mod, name]()
def role(name, base, k=1, mod='insane', swap=None, use=None, then=None, turn=0):
    def make():
        M = find(mod, base); M.name = name; M.k = M.k * k
        for p in M.parts: p['col'] = (swap or {}).get(p['col'].lower(), p['col'])
        if turn:
            for p in M.parts: p['c'] = rot(ry=turn) @ np.array(p['c']); p['R'] = rot(ry=turn) @ np.array(p['R'])
        if use:
            M.use = dict(zip(('idle', 'action', 'payoffA', 'payoffB'), use.split())); M.rest = {b: v for b, v in LIB[M.use['action']][2](.13).items() if b in M.bones}
        if k != 1 and M.clips:                                  # own clips move in studs: grow with the model
            g = lambda f: (lambda t: {b: tuple(v[:3]) + tuple(x * M.k for x in v[3:6]) for b, v in f(t).items()}); M.clips = {n: (a, b, g(f)) for n, (a, b, f) in M.clips.items()}
        if then: then(M)
        return M
    make.__name__ = name; ALL.append(make)
def flat(M, *f): loops(M, *f)
def rnd(n): return __import__('random').Random(n)
STEEL = '5a6684'

# ---- UfoAbduction
role('UfoAbduction_Ship', 'MotherShip', .8); role('UfoAbduction_Ray', 'BigBeam', .86); role('UfoAbduction_Kid', 'AbductKid'); role('UfoAbduction_Parent', 'AbductDad'); role('UfoAbduction_House', 'PunchHouse', .95, swap={'f2c078': 'f0d8b0', 'c2453c': '5a7fb0', 'b03e37': '4f709b'}, turn=180)

# ---- WallPunch: the hole is always there, a loose piece of wall hides it until he arrives
def punch_house(M):
    cottage(M, True); M.b(-9, 9, 1, 12, 6.2, 6.9, 'e8b068'); M.b(-5, 5, 1.3, 1.5, -5, 5, '4f8fd0', mat='S'); M.b(5.6, 6.2, 1.3, 7, 2, 2.6, INK, mat='S'); M.b(4.9, 6.9, 6.6, 8.6, 1.3, 3.3, 'fff3c8', mat='N'); M.b(-3, 3, 6, 9.4, 5.9, 6.2, '8a5228'); M.b(-2.6, 2.6, 6.4, 9, 5.7, 5.95, '8fd8c0', mat='S')
prop('WallPunch_House')(lambda M: (punch_house(M), setattr(M, 'k', .9))[0])
@prop('WallPunch_Wall')
def panel(M):
    for y, q in enumerate((3.6, 4.2, 4.7, 4.4, 3.7, 2.8)): M.b(-q, q, y * 1.62, 1.62 + y * 1.62, -.35, .35, 'f2c078')
    M.b(-1.8, 1.8, 0, 6.6, -.6, -.3, '3f7fc9'); M.b(-1.2, 1.2, 3.6, 5.8, -.7, -.55, '6fa8e8', mat='S'); M.b(1, 1.4, 2.8, 3.2, -.8, -.6, GOLD, mat='S'); [M.b(x, x + 1.4, y, y + .7, -.45, -.34, 'd8a058') for x, y in ((-4, 4.4), (2.8, 2.6), (2.4, 7), (-3.4, 7.4))]
@prop('WallPunch_Hole')
def cracks(M):
    for i in range(14): a = TAU * i / 14; L = 1.6 + 1.3 * (i % 3); M._add(((4.4 + L / 2) * C(a), 4.8 + (4.6 + L / 2) * S(a) * .95, -.45), (L, .34, .12), rot(rz=math.degrees(a) + (14 if i % 2 else -12)), '4a3428', None, 'S', 'box', 0)
    [M._add((x, y, -.5), (1.5, .9, .5), rot(0, 0, r), 'd8a058', None, 'P', 'box', 0) for x, y, r in ((-4.6, 3, 20), (4.8, 6.6, -30), (-3.4, 8.8, 40), (3, 9.6, 10))]
role('WallPunch_Rubble', 'HouseRubble', .62); role('WallPunch_Puncher', 'Puncher', 1.3); role('WallPunch_Owner', 'HouseOwner'); role('WallPunch_Sofa', 'Furniture_Sofa', 1, 'gear')

# ---- HouseLiftoff
@prop('HouseLiftoff_House')
def lift_house(M):
    cottage(M)
    for p in M.parts: p['col'] = {'f2c078': '9fc4f0', 'c2453c': 'f07a3c', '3f7fc9': 'ffd23c'}.get(p['col'], 'd86c34' if p['col'] == shade('c2453c', .9) else p['col']); p['c'] = rot(ry=180) @ np.array(p['c']); p['R'] = rot(ry=180) @ np.array(p['R'])
    for s in (1, -1):
        for z in (-4, 4):
            M.cyl('y', (10.4 * s, 7, z), 12, 3, 'f4f6fa'); M.cyl('y', (10.4 * s, 13.6, z), 1.4, 2.2, 'e8343c'); M.cyl('y', (10.4 * s, 14.8, z), 1.2, 1.2, 'e8343c'); M.cyl('y', (10.4 * s, 9.4, z), 1.2, 3.1, 'e8343c'); M.cyl('y', (10.4 * s, .7, z), 1.4, 2.4, INK); M.b(11.6 * s, 13.2 * s, .8, 4.4, z - .25, z + .25, 'e8343c')
        [M.b(8.8 * s, 9.15 * s, y, y + .8, -6.6, 6.6, 'c9d0da', mat='S') for y in (4, 9.8)]
def flames(name, spots, d):                                       # hangs under the engines, flickers
    @prop(name)
    def f(M):
        M.bone('Body', (0, 0, 0)); M.bone('In', (0, 0, 0), 'Body')
        for x, z in spots: M.cyl('y', (x, 3 - d * .9, z), d * 2.2, d * 1.1, 'ff8a2c', 'Body', 'N', .15); M.cyl('y', (x, 2.4 - d * 2.3, z), d * 1.6, d * .7, 'ffb52e', 'Body', 'N', .25); M.cyl('y', (x, 2.6 - d * 1.2, z), d * 2.6, d * .55, 'fff3c8', 'In', 'N')
        loops(M, lambda t: {'Body': (0, 0, 0, .25 * w(7, t), .6 * w(9, t), .25 * w(6, t, 1)), 'In': (0, 0, 0, 0, .8 * w(11, t), 0)}, L=1)
flames('HouseLiftoff_Thrust', [(x, z) for x in (-10.4, 10.4) for z in (-4, 4)], 2.6)
who('HouseLiftoff_Inventor', 'Hammer Cheer Cheer Scared', P_(PEACH, 'f4f6fa', '4a5568', '2a1d1a', ('spiky', 'f4f6fa'), ('c9ced8', 'wow', 'grin'), [coat('f4f6fa'), goggles('ffb52e'), lambda M: mustache(M, 'f4f6fa')]))

# ---- MeteorStrike
@prop('MeteorStrike_Meteor')
def comet(M):
    M.bone('Body', (0, 0, 0)); lump(M, 0, 5, 0, 5, 4, 5, '4a4252', 'Body'); [M.b(x - .8, x + .8, y - .55, y + .55, z - .7, z + .7, c, 'Body', 'N') for x, y, z, c in ((2, 7, -4.6, 'ff8a2c'), (-2.6, 3.6, -4.4, 'ffb52e'), (.4, 5, -5, 'ff6a1c'), (4.9, 4.4, 1, 'ff8a2c'), (-4.9, 6, .6, 'ffb52e'), (1, 5.4, 4.9, 'ff8a2c'), (-2, 7.4, 3.8, 'ff6a1c'))]
    for r, x, c, tr in ((5.6, 1.4, 'ff8a2c', .35), (4.6, 5, 'ffb52e', .45), (3.2, 8.4, 'ffe07a', .55)): M._add((x * .5, 5 + x * .9, x * .25), (r * 1.7, r * 1.9, r * 1.7), rot(20, 20, -28), c, 'Body', 'N', 'box', tr)
    loops(M, lambda t: {'Body': (0, 0, 3 * w(5, t))}, L=1)
role('MeteorStrike_Crater', 'CraterRing', 1, swap={'b8743a': '6b6472', '9c5f30': '575060', 'd09050': '807888'}); role('MeteorStrike_Baby', 'BabyDino', .9)
@prop('MeteorStrike_Egg')
def space_egg(M): M.bone('Body', (0, 0, 0)); lump(M, 0, 3, 0, 2.3, 2.5, 2.3, '7ff0c0', 'Body'); M.b(-1.2, 1.2, 5.9, 6.8, -1.2, 1.2, 'a8ffdc', 'Body'); [M.b(x - .5, x + .5, y - .5, y + .5, z - .3, z + .3, 'b08aff', 'Body', 'N') for x, y, z in ((-1, 4, -2.3), (.9, 2.6, -2.3), (0, 1.4, -2.3), (1, 4.6, 2.2), (-.9, 2.4, 2.2))]; loops(M, lambda t: {'Body': (0, 0, 7 * w(3, t))})

# ---- TRexShopping
def money(name, gold=False):
    @prop(name)
    def f(M):
        R_ = rnd(3)
        for i in range(34): a, d = R_.uniform(0, TAU), R_.uniform(0, 3); y = max(.1, (3 - d) * .8 * R_.uniform(.4, 1)); M._add((d * C(a), y, d * S(a)), (.9, .22, .9) if gold or i % 3 == 0 else (1.7, .14, .9), rot(R_.uniform(-24, 24), R_.uniform(0, 180), R_.uniform(-24, 24)), R_.choice((GOLD, 'ffe07a', 'ffb52e')) if gold or i % 3 == 0 else R_.choice(('5cc46a', '7fe08a')), None, 'S', 'box', 0)
        if gold: [M.b(x - .3, x + .3, y, y + .5, z - .3, z + .3, c, mat='N') for x, y, z, c in ((-1, 1.6, -.6, 'ff5a8a'), (1.2, 1.2, -1, '4fd8ff'), (.2, 2.5, .2, '7ee070'))]
money('TRexShopping_Loot'); role('TRexShopping_Rex', 'Rex', .62); role('TRexShopping_Vendor', 'BurgerBoss', use='Wave Scared Cheer Run')

# ---- GiantBaby
def tot_head(M):
    F = 'ffcfa8'; M.b(-1.15, 1.15, 3.35, 5.2, -1.05, 1.0, F, H); M.b(-.95, .95, 5.1, 5.6, -.85, .8, F, H); M.b(-.95, .95, 3.15, 3.5, -.85, .8, F, H); M.m(1.1, 1.4, 4.0, 4.5, -.2, .3, F, on=H); eye(M, .5, 4.4, -1.08, .34, H); M.m(.62, 1.02, 3.75, 4.0, -1.1, -1.0, 'ff9eae', on=H, mat='S')
    M.b(-.42, .42, 3.55, 3.95, -1.25, -1.02, '4fb8ff', H, 'S'); M.b(-.16, .16, 3.64, 3.86, -1.5, -1.2, 'ffd23c', H, 'S'); M.b(-.14, .18, 5.5, 6.2, -.3, .1, 'a8683a', H); M.b(.1, .5, 6.0, 6.3, -.35, .05, 'a8683a', H); M.b(-.12, .12, 4.02, 4.2, -1.16, -1.0, 'f0b490', H)
brute('GiantBaby_Tot', 'ffcfa8', 4.6, 'Walk Lift Sit Cheer', tot_head, 'ffd8b8', 'f0b490', .95, 1.05, 'ffcfa8', lambda M: [M.b(-1.0, 1.0, 2.35, 3.2, -.98, -.85, '8fd8ff', T_), M.b(-.5, .5, 2.55, 3.0, -1.04, -.95, 'ffd23c', T_, 'S')], 'fbfbff'); ALL.append(insane.ALL.pop())
role('GiantBaby_Toycar', 'DriveKivo', 1, 'smoothcars'); role('GiantBaby_Driver', 'LateMan', use='Angry Scared Cheer Run')
@prop('GiantBaby_Bottle')
def bottle(M): M.cyl('y', (0, 4, 0), 8, 5, 'e8f6ff', tr=.35); M.cyl('y', (0, 3, 0), 5.6, 4.5, 'fffdf4'); M.cyl('y', (0, 8.7, 0), 1.6, 5.4, '4fb8ff'); M.cyl('y', (0, 9.9, 0), 1, 3.4, 'ffc890'); M.cyl('y', (0, 10.9, 0), 1.4, 1.7, 'ffc890'); [M.b(-1.4, 1.4 - i % 2, 1.6 + i * 1.3, 1.85 + i * 1.3, -2.62, -2.4, '4fb8ff', mat='S') for i in range(4)]

# ---- TornadoCow
role('TornadoCow_Twister', 'DustTornado', .75, swap={'c9a878': 'aab4c8', 'b8946a': '94a0b8', 'd8bc90': 'c4ccdc'}); role('TornadoCow_Cow', 'Cow', .85); role('TornadoCow_Stuff', 'DriveMarlo', 1, 'smoothcars')

# ---- KrakenAttack
for n, b in (('Arm', 'TentacleA'), ('Arm2', 'TentacleB'), ('Arm3', 'TentacleC')): role('KrakenAttack_' + n, b, .8)
role('KrakenAttack_Captain', 'JetPilot', use='Salute Scared Cheer Run', then=lambda M: beard('f4f6fa')(M))

# ---- SharkBite
@prop('SharkBite_Shark')
def big_shark(M):
    G, L_ = '5f7ea6', 'eef4fb'; B = 'Body'; M.bone(B, (0, 3, 0)); M.bone(H, (0, 4, -4), B); M.bone('Jaw', (0, 2.6, -4.5), H); M.bone('Tail', (0, 3, 5), B)
    lump(M, 0, 3.4, 0, 3, 2.3, 6, G, B); M.b(-2.4, 2.4, .5, 2, -5, 5, L_, B); M.b(-.35, .35, 6, 9.4, -.4, 2, G, B); M.b(-.35, .35, 6, 7.6, -1.4, 2.6, G, B); [M.m(2.95, 3.1, 3, 5, z, z + .3, shade(G, .7), on=B, mat='S') for z in (-3.4, -2.6, -1.8)]
    M.b(-2.7, 2.7, 3.2, 6, -8, -3.4, G, H); M.b(-2.1, 2.1, 3.6, 5.6, -10, -7.8, G, H); M.b(-2.5, 2.5, 2.9, 3.3, -8, -4, 'ff7d8a', H, 'S'); [M.b(x - .28, x + .28, 2.2, 3.2, -9.4 if abs(x) < 1.6 else -7.8, -9 if abs(x) < 1.6 else -7.3, WHITE, H, 'S') for x in (-2.2, -1.4, -.5, .5, 1.4, 2.2)]; eye(M, 2.1, 5.1, -8.1, .7, H); M.m(1.3, 2.7, 5.7, 6.15, -8.4, -7.6, shade(G, .8), on=H)
    M.b(-2.3, 2.3, 1.2, 2.4, -8.2, -3.6, L_, 'Jaw'); M.b(-1.9, 1.9, 2.35, 2.6, -7.8, -4, 'ff7d8a', 'Jaw', 'S'); [M.b(x - .25, x + .25, 2.4, 3.1, -8.2, -7.8, WHITE, 'Jaw', 'S') for x in (-1.8, -.9, 0, .9, 1.8)]
    M.b(-1.6, 1.6, 2, 5, 5, 8, G, 'Tail'); M.b(-.35, .35, 3.4, 8, 7.4, 9.6, G, 'Tail'); M.b(-.35, .35, .4, 3.6, 7.4, 9, G, 'Tail')
    for s, n in ((1, 'R'), (-1, 'L')): M.bone('Fin' + n, (2.6 * s, 2.4, -1), B); M.b(2.6 * s, 6 * s, 2, 2.6, -2, .8, G, 'Fin' + n)
    sw = lambda t, j=0: {'Tail': (0, 26 * w(1.5, t), 0), H: (0, -7 * w(1.5, t), 0), 'Jaw': (-j, 0, 0), 'FinR': (0, 0, -10 + 8 * w(1, t)), 'FinL': (0, 0, 10 - 8 * w(1, t))}
    loops(M, lambda t: sw(t, 6), lambda t: sw(t, 30 + 6 * w(3, t)), lambda t: sw(t, 14 + 12 * w(2, t)), lambda t: sw(t, 34 * abs(w(3, t))))
@prop('SharkBite_Stand')
def ice_stand(M):
    M.b(-2.8, 2.8, 0, 3.4, -1.8, 1.8, 'ff8ab8'); M.b(-3.1, 3.1, 3.4, 3.8, -2.1, 2.1, WHITE); [M.b(-2.8 + i * 1.6, -2 + i * 1.6, .2, 3.3, -1.9, -1.7, WHITE, mat='S') for i in range(4)]; [M.b(x - .15, x + .15, 3.6, 8, z - .15, z + .15, WHITE) for x in (-2.6, 2.6) for z in (-1.6, 1.6)]
    [M.b(-3.5 + i, -2.5 + i, 8, 8.8, -2.6, 2.6, 'ff8ab8' if i % 2 else WHITE) for i in range(7)]; [M.b(-.9 + i * .22, .9 - i * .22, 10.9 - i * .5, 11.4 - i * .5, -.9 + i * .22, .9 - i * .22, 'e0a050') for i in range(5)]; [ball(M, (x, y, 0), d, c) for x, y, d, c in ((0, 12.2, 2.4, 'fff3c8'), (0, 13.8, 2, 'ff9ec0'), (0, 15, .8, 'e8343c'))]; [ball(M, (x, 4.3, -.4), 1, c) for x, c in ((-1.8, 'ff9ec0'), (-.6, 'fff3c8'), (.6, '9a6340'), (1.8, '8fe0c0'))]
role('SharkBite_Seller', 'IceCreamMan', use='Wave Scared Hug Wail')

# ---- ColossusWades
def old_head(M):
    F, D = '8fa0a8', '6f808a'; M.b(-.75, .75, 3.35, 5.0, -.75, .6, F, H); M.b(-.95, .95, 4.75, 5.1, -.9, .7, D, H); M.b(-.5, .5, 5.05, 5.4, -.55, .4, '6fae5a', H); M.b(-.28, .28, 3.9, 4.55, -1.1, -.7, F, H); M.b(-.8, .8, 4.5, 4.75, -.95, -.7, D, H); M.m(.28, .58, 4.2, 4.42, -.8, -.7, 'ffe07a', on=H, mat='N'); M.b(-.45, .45, 3.6, 3.74, -.8, -.7, INK, H, 'S'); M.b(-.6, .6, 2.9, 3.5, -.85, -.5, '6fae5a', H)
def moss(M):
    [M.b(x0, x1, y0, y1, z0, z1, '6fae5a', o) for x0, x1, y0, y1, z0, z1, o in ((.6, 1.5, 3.3, 3.55, -.7, .8, T_), (-1.6, -.9, 3.3, 3.5, -.5, .7, T_), (-.6, .5, 1.9, 2.1, -.95, -.8, T_))]; M.b(1.0, 1.12, 3.5, 4.2, 0, .12, '7a5230', T_); lump(M, 1.06, 4.4, .06, .36, .28, .36, '4f9a4a', T_); M.b(-1.3, -1.2, 3.5, 3.9, .1, .2, '7a5230', T_); lump(M, -1.25, 4.1, .15, .26, .22, .26, '7ec45a', T_)
brute('ColossusWades_Giant', '8fa0a8', 11, 'Walk Walk Wave Lift', old_head, 'a4b4ba', '6f808a', 1.05, 1.05, '6f808a', moss); ALL.append(insane.ALL.pop())
role('ColossusWades_Watcher', 'Tourist', use='Film Scared Wave Run')

# ---- ApeVsHelicopter
role('ApeVsHelicopter_Ape', 'Gorilla', .95, use='Angry Hammer Proud Hammer')
@prop('ApeVsHelicopter_Chopper')
def chopper(M):
    R_, D = 'e8453c', '3a4258'; B = 'Body'; M.bone(B, (0, 3, 0)); M.bone('Rotor', (0, 7.6, 0), B); M.bone('TailRotor', (.8, 5.4, 12.6), B); lump(M, 0, 3.9, 0, 2.7, 2, 4.6, R_, B); M.b(-2.2, 2.2, 3.3, 5.8, -5, -3, '8fdcff', B, 'S'); M.b(-2.3, 2.3, 5.6, 6.2, -4.6, -1, WHITE, B, 'S'); M.m(2.65, 2.8, 3, 5.2, -1.4, 1.8, '8fdcff', on=B, mat='S'); M.b(-2.75, 2.75, 2.3, 2.8, -3, 3.2, WHITE, B, 'S')
    M.b(-.8, .8, 4, 5.4, 4, 9, R_, B); M.b(-.5, .5, 4.4, 5.4, 9, 13, WHITE, B); M.b(-.25, .25, 5, 8, 11.6, 13.4, R_, B); M.b(-1.8, 1.8, 5, 5.3, 11, 12.2, R_, B); M.b(-.4, .4, 6, 7.6, -.4, .4, D, B, 'S'); M.m(1.9, 2.3, .1, .5, -4, 4, D, on=B, mat='S'); [M.m(1.9, 2.2, .4, 2, z, z + .3, D, on=B, mat='S') for z in (-2, 2)]
    M.b(-9.5, 9.5, 7.5, 7.75, -.55, .55, D, 'Rotor', 'S'); M.b(-.55, .55, 7.5, 7.75, -9.5, 9.5, D, 'Rotor', 'S'); M.m(8.6, 9.6, 7.48, 7.78, -.57, .57, 'ffd23c', on='Rotor', mat='S'); M.b(.7, .9, 4, 6.8, 12.4, 12.8, D, 'TailRotor', 'S'); M.b(-.5, .5, 1.5, 2, -4.4, -3.4, 'fff3c8', B, 'N')
    f = lambda t, a=1: {'Rotor': (0, 1440 * t, 0), 'TailRotor': (1440 * t, 0, 0), B: (5 * a, 0, 5 * a * w(1, t))}; loops(M, f, lambda t: f(t, 2), f, lambda t: f(t, 4), L=1)
who('ApeVsHelicopter_Ranger', 'Point Scared Cheer Facepalm', P_(TAN, '6f9a4a', '8a7a50', '5a3a20', ('short', '3a2418'), ('2b1a14', 'wow', 'open'), [cap_('6f9a4a'), belt, pack('8a5228')], boots=True))

# ---- HeroThroughWall
@prop('HeroThroughWall_Tower')
def hero_tower(M):
    A, G, D = '6f92cc', '9fdcff', '46639a'; M.b(-13, 13, 0, 2, -10.4, 9, D); M.b(-12.4, 12.4, 2, 44, -9.4, 8.4, A)
    for y in range(6): [M.b(x - 1.7, x + 1.7, 4 + y * 6.6, 8.2 + y * 6.6, -9.6, -9.3, G if (x + y) % 3 else 'fff0b8', mat='S') for x in (-9.6, -4.8, 0, 4.8, 9.6) if not (y < 2 and abs(x) < 6)]; M.b(-12.8, 12.8, 9 + y * 6.6, 9.8 + y * 6.6, -9.9, 8.8, D); [M.b(x - .25 if x < 0 else x, x if x < 0 else x + .25, 4 + y * 6.6, 8.2 + y * 6.6, -6, 5, G, mat='S') for x in (-12.4, 12.4)]
    M.b(-13, 13, 44, 45.6, -10, 9, D); M.b(-5, 5, 45, 50, -3, 5, A); M.b(-.4, .4, 50, 60, 0, .8, 'f4f6fa'); ball(M, (0, 60, .4), 2, 'ff4a4a', None, 'N')
@prop('HeroThroughWall_Hole')
def hero_hole(M):                                              # somebody with a cape was here
    I = '141822'; [M.b(x0, x1, y0, y1, -.2, .2, I, mat='S') for x0, x1, y0, y1 in ((-1.4, 1.4, 6, 9), (-2.4, 2.4, 2.6, 6.4), (-5, -2, 4.6, 7.8), (2, 5, 4.6, 7.8), (-3.4, 3.4, -.6, 3), (-3.8, -.6, -3, 0), (.6, 3.8, -3, 0))]
    for i in range(12): a = TAU * i / 12; L = 2 + 1.6 * (i % 3); M._add(((5 + L / 2) * C(a), 3 + (6 + L / 2) * S(a), -.25), (L, .4, .15), rot(rz=math.degrees(a) + (14 if i % 2 else -14)), '2b3a5a', None, 'S', 'box', 0)
role('HeroThroughWall_Rubble', 'HouseRubble', .75, swap={'f2c078': '6f92cc', 'c2453c': '46639a', 'a87848': '9fdcff', 'd8a860': '8aa8d8'}); role('HeroThroughWall_Cape', 'PlaneHero', 1, swap={'2fae9c': 'e8453c'}, use='Angry Fly Proud Fly')
who('HeroThroughWall_Rival', 'Proud Hammer Dizzy Laugh', P_('b8a0e0', '5a2f9c', '3a1f6a', INK, ('spiky', '1c120c'), ('1c120c', 'angry', 'grin', False), [chest('7ee070', .5), belt, cape('2f8f3f', '1f5f2a')], glove='7ee070', buff=1.5), 1.45)

# ---- AnvilDrop
@prop('AnvilDrop_Anvil')
def anvil(M): A, L_ = '4a5068', '6a728e'; M.b(-5, 5, 0, 1.6, -3.4, 3.4, A); M.b(-4, 4, 1.6, 2.4, -2.8, 2.8, A); M.b(-2.4, 2.4, 2.2, 5.2, -2, 2, A); M.b(-6.4, 6.4, 5, 8.8, -3, 3, A); M.b(-6.5, 6.5, 8.4, 9, -3.1, 3.1, L_); M.b(-8.6, -6.2, 5.8, 8.6, -2.2, 2.2, A); M.b(-10.4, -8.4, 6.8, 8.4, -1.3, 1.3, A); M.b(-12, -10.2, 7.6, 8.3, -.6, .6, L_); M.text(-4.6, 4.6, 5.4, 8.2, -3.15, '10 TONS', 'ffffff')
role('AnvilDrop_Toon', 'Gunner', 1.4, use='Wave Shrug Cheer Dizzy'); role('AnvilDrop_Pal', 'ToonFlyer', 1.05, use='Laugh Laugh Cheer Dizzy')

# ---- HouseStandsUp
def no_legs(M): keep = [p for p in M.parts if not (p['on'] or '').startswith(('Leg', 'Shin'))]; M.parts = [dict(p, c=np.array(p['c']) - (0, 14, 0)) for p in keep]; M.bones = {'Body': (np.array((0, 0, 0.)), None), 'Door': (np.array((-1.6, 2, -7.2)), 'Body')}; M.clips = {}; sway = lambda t, a=2: {'Body': (0, 0, a * w(.5, t)), 'Door': (0, 30 + 26 * w(1, t), 0)}; loops(M, lambda t: {'Door': (0, 0, 0)}, sway, lambda t: sway(t, 7), sway); M.parts = [dict(p, c=np.array(p['c']) * (-1, 1, -1), R=rot(ry=180) @ np.array(p['R'])) for p in M.parts]; M.bones['Door'] = (np.array((1.6, 2, 7.2)), 'Body')
role('HouseStandsUp_Manor', 'WalkingHouse', 1.35, then=no_legs)
def leg(name):
    @prop(name)
    def f(M): Y, O = 'ffb52e', 'ff9a1f'; M.b(-2, 2, 8.6, 16, -1.6, 2.6, Y); M.b(-2.4, 2.4, 7.4, 9.4, -2.6, 1.6, O); M.b(-1.4, 1.4, 1, 8, -1.6, 1, O); [M.b(x - .8, x + .8, 0, 1.6, a, b, O) for x, a, b in ((-2.2, -3, 5), (0, -2, 6.4), (2.2, -3, 5))]; [M.b(x - .5, x + .5, 0, 1, z, z + 1.2, WHITE, mat='S') for x, z in ((-2.2, 5), (0, 6.4), (2.2, 5))]; M.b(-.9, .9, 0, 1.4, -5, -2, O)
leg('HouseStandsUp_LegL'); leg('HouseStandsUp_LegR')
@prop('HouseStandsUp_Ghost')
def ghost(M):
    W_ = 'dcecff'; B = 'Body'; M.bone(B, (0, 2, 0)); lump(M, 0, 3, 0, 1.7, 1.6, 1.6, W_, B, mat='S', tr=.2); [M.b(x - .45, x + .45, .2 + .4 * (i % 2), 1.6, -1.1, 1.1, W_, B, 'S', tr=.2) for i, x in enumerate((-1.2, 0, 1.2))]; M.m(.35, .9, 3, 3.9, -1.75, -1.55, INK, on=B, mat='S'); M.b(-.35, .35, 1.9, 2.6, -1.75, -1.55, INK, B, 'S')
    for s, n in ((1, 'R'), (-1, 'L')): M.bone('Arm' + n, (1.6 * s, 3, 0), B); M.b(1.5 * s, 2.9 * s, 2.6, 3.3, -.5, .3, W_, 'Arm' + n, 'S', tr=.2)
    loops(M, lambda t: {B: (0, 0, 6 * w(.5, t), 0, .5 * w(1, t), 0), 'ArmR': (0, 0, 24 * w(1, t)), 'ArmL': (0, 0, -24 * w(1, t))})

# ---- MechThrowsCar
role('MechThrowsCar_Titan', 'Mech', 1, 'actors'); role('MechThrowsCar_Taxi1', 'DriveTaxi', 1, 'smoothcars'); role('MechThrowsCar_Taxi2', 'DriveVoltera', 1, 'smoothcars')
who('MechThrowsCar_Cop', 'Point Scared Clap Run', P_(DARK, '3f6b8a', '2b3550', '1c1a22', None, ('1c120c', 'wow', 'open'), [cap_('2b3550'), belt, badge], boots=True)) if False else role('MechThrowsCar_Cop', 'CashGuard', use='Point Scared Clap Run')

# ---- SeaSerpent
@prop('SeaSerpent_Serpent')
def serpent(M):
    G, L_, F = '35b894', 'c8f4d8', 'ff6a8a'; M.bone('Body', (0, 0, 0)); prev = 'Body'; lump(M, 0, -1, 3, 3, 1.6, 3, G, 'Body')
    for i in range(4): n = 'N%d' % i; M.bone(n, (0, i * 4, 3 - i * 1.2), prev); prev = n; r = 3 - i * .2; z = 3 - i * 1.2; lump(M, 0, i * 4 + 2.2, z, r, 2, r, G if i % 2 else shade(G, .92), n); M.b(-r * .6, r * .6, i * 4, i * 4 + 4.2, z - r - .35, z - r + .5, L_, n); M.b(-.4, .4, i * 4 + 1, i * 4 + 3.6, z + r - .2, z + r + 1.5, F, n)
    M.bone(H, (0, 16, -1), prev); M.bone('Jaw', (0, 16.4, -3), H); M.b(-3, 3, 16.4, 20.4, -5, 2, G, H); M.b(-2.5, 2.5, 16.6, 19, -10, -4.8, shade(G, 1.08), H); M.m(.7, 1.4, 18.9, 19.4, -9.6, -8.6, INK, on=H, mat='S'); eye(M, 2, 19.6, -5.2, 1, H); [M.m(1.6, 2.2, 15.8, 16.7, -9.6 + i * 1.5, -9 + i * 1.5, WHITE, on=H, mat='S') for i in range(3)]; M.b(-2.2, 2.2, 15, 16.3, -9.4, -2, G, 'Jaw'); M.b(-1.6, 1.6, 16.2, 16.5, -8.8, -3, 'ff7d8a', 'Jaw', 'S'); [M.b(-.4, .4, 20 + (1 - abs(i)), 22.6 - abs(i), i * 1.8 - 1.8, i * 1.8 - .4, F, H) for i in (-1, 0, 1)]
    for s, n in ((1, 'R'), (-1, 'L')): M.bone('Ear' + n, (2.8 * s, 18.4, 0), H); [M.b((2.8 + i * 1.1) * s, (3.9 + i * 1.1) * s, 17 + i * .5, 20.4 + i * .5, -.6 + i * .4, .4 + i * .4, F if i % 2 else 'ff8fa8', 'Ear' + n) for i in range(3)]
    for i in range(4):                                         # humps behind it
        n = 'H%d' % i; r = 2.9 - i * .4; z = 10 + i * 7.4; M.bone(n, (0, 0, z), 'Body')
        for q in range(5): a = math.pi * q / 4; M._add((0, 4.6 * S(a) * (1 - i * .12), z - 3.4 * C(a)), (r * 1.8, 3, r * 1.5), rot(rx=90 - math.degrees(a)), G if (q + i) % 2 else shade(G, .92), n, 'P', 'box', 0)
        M.b(-.4, .4, 5.4 - i * .6, 7.4 - i * .7, z - 1.2, z + 1.4, F, n)
    M.b(-.5, .5, 1, 7, 37, 39, F, 'H3'); M.b(-3.4, 3.4, 5.6, 7, 36.6, 39.6, F, 'H3')
    f = lambda t, a=1, j=8: {**{'N%d' % i: (3 * a * w(.5, t, -i), 0, 4 * a * w(.5, t, -.7 * i)) for i in range(1, 4)}, **{'H%d' % i: (0, 0, 0, 0, 1.4 * w(.5, t, -1.2 * i), 0) for i in range(4)}, H: (4 * w(.5, t), 8 * a * w(.25, t), 0), 'Jaw': (-j, 0, 0), 'EarR': (0, -14 * w(1, t), 0), 'EarL': (0, 14 * w(1, t), 0)}
    loops(M, f, lambda t: f(t, 1.4, 26 + 6 * w(2, t)), lambda t: f(t, 1, 14), lambda t: f(t, 1.8, 20), L=4)
who('SeaSerpent_Surfer', 'Proud Scared Surf Cheer', P_(TAN, TAN, 'ff7a3c', TAN, ('long', 'e8c060'), ('6b4a20', 'wow', 'open'), [stripes('ff7a3c', 1)], plain=True))
@prop('SeaSerpent_Board')
def board(M): [M.b(-a, a, 0, .35, z0, z1, 'fff04a', mat='S') for a, z0, z1 in ((.5, -4.2, -3.6), (.9, -3.6, -2.4), (1.15, -2.4, 2.4), (.9, 2.4, 3.6))]; M.b(-.2, .2, .3, .42, -4, 3.5, 'ff5a5a', mat='S'); M.b(-1.16, 1.16, .3, .43, -1, -.4, '2f9fe0', mat='S')

# ---- snow
role('YetiSkiLift_Yeti', 'Yeti', .82, use='Walk Run Clap Lift'); role('YetiSkiLift_Skier', 'SkiGuy', use='Wave Air Hug Air')
who('YetiSkiLift_Friend', 'Film Scared Cheer Run', P_(BROWN, '3fa0e8', '2b3550', 'ffd23c', None, ('1c120c', 'wow', 'open'), [beanie('ffd23c'), goggles('ff8a3c'), jacket('3fa0e8'), scarf('ffd23c')], boots=True))
SNOW = {'f2c078': 'f4faff', 'c2453c': 'dcecf8', 'a87848': 'c8dff0', '8b8f9c': 'ffffff', 'd8a860': 'e6f2fb'}; role('YetiSkiLift_Snow', 'HouseRubble', .7, swap=SNOW)
@prop('SnowballDoom_Ball')
def doom(M): ball(M, (0, 8, 0), 16, 'f4faff'); [ball(M, (x, y, z), 5, 'dcebf8') for x, y, z in ((5, 11, -3.6), (-5.4, 6, -3), (1, 3.6, -5.6), (-1.6, 13, 3.6), (4, 5, 5))]; [M._add((x, y, z), s, rot(*r), c, None, 'S', 'box', 0) for x, y, z, s, r, c in ((-6.6, 11, -2, (.5, 7, 1.2), (10, 0, 50), 'e8343c'), (-5.8, 10, -4, (.5, 7, 1.2), (30, 0, 40), 'e8343c'), (7.6, 6, 0, (3, .8, .8), (0, 20, 10), '8a5a34'), (0, 8, -8.2, (2.2, 1.6, 1.2), (0, 0, 20), 'ffd23c'), (2, 15.6, 1, (2.4, 1.4, 2.4), (0, 0, -20), '3f7fc9'), (-3, 2, 6, (1, 3, 1), (40, 0, 20), '4f9a4a'))]
who('SnowballDoom_Picnic', 'Eat Scared Cheer Air', P_(PEACH, 'ffaa28', '4a5568', '8a5228', ('pony', 'c4552b'), ('9c3f1f', 'wow', 'open'), [beanie('e8343c'), scarf('4fc3ff'), jacket('ffaa28')], boots=True)); role('SnowballDoom_Cabin', 'LogCabin', .62, 'wild')
@prop('SnowmanRevenge_Throw')
def throw(M): ball(M, (0, 1, 0), 2, WHITE); ball(M, (.5, 1.5, -.4), .8, 'dcebf8')
role('IceFishingSurprise_Angler', 'Fisherman', use='Hold Hold Cheer Run'); role('IceFishingSurprise_Fish', 'SharkBite_Shark', .55, 'roles', swap={'5f7ea6': 'ff9a4a', shade('5f7ea6', .7): 'c2602a', shade('5f7ea6', .8): 'd8743a', 'eef4fb': 'fff0d0'})

# ---- desert
def upright(M):                                                # straight out of the sand, mouth to the sky
    sway = lambda t, a=4: {**{'S%d' % i: (a * w(.5, t, -.5 * i), 0, a * w(.25, t, -.5 * i)) for i in range(1, 7)}, H: (0, 60 * w(.25, t), 5 * w(.5, t, -3))}; loops(M, sway, sway, lambda t: sway(t, 6), lambda t: sway(t, 2), L=4)
role('SandwormGulp_Worm', 'SandWorm', .84, then=upright); role('SandwormGulp_Rig', 'DriveRidgeway', 1, 'smoothcars')
who('SandwormGulp_Trucker', 'Phone Scared Shrug Wail', P_(TAN, 'b4502f', '3a4a78', '5a3a20', None, ('2b1a14', 'wow', 'open'), [cap_('ffd23c'), wears('Flannel', 'b4502f', True), beard('4a2c1b')], buff=1.2))
@prop('RocketSideways_Rocket')
def big_rocket(M):
    W_, R_ = 'f4f6fa', 'e8453c'; [M.cyl('y', (0, y0 + h / 2, 0), h, d, c) for y0, h, d, c in ((0, 1.8, 4.6, INK), (1.6, 1.4, 6.4, 'c9d0da'), (3, 15, 7.4, W_), (6, 1.4, 7.6, R_), (17, 1.2, 7.6, R_), (18, 2.4, 6.4, W_), (20.2, 2, 5, R_), (22, 1.8, 3.4, R_), (23.6, 1.6, 1.8, R_), (25, 2, .6, GOLD))]
    for i in range(4): M.joint('F%d' % i, (0, 0, 0), ry=45 + 90 * i); M.b(-.4, .4, .4, 5, -7, -3.4, R_, 'F%d' % i); M.b(-.4, .4, 5, 8, -5.4, -3.4, R_, 'F%d' % i); M.b(-.45, .45, 0, 1.6, -7.4, -6, INK, 'F%d' % i)
    for y in (10, 14.4): M.cyl('z', (0, y, -3.7), .4, 3, '4a5568'); M.cyl('z', (0, y, -3.9), .3, 2.2, '8fdcff')
flames('RocketSideways_Thrust', [(0, 0)], 5); role('RocketSideways_Boss', 'MeteorDoc', use='Tada Cheer Cheer Run')
who('CactusHug_Walker', 'Dizzy Dizzy Air Wail', P_('f08a6a', 'f0c890', 'c8a878', '8a5228', None, ('8a3f2a', 'dizzy' if 'dizzy' in cast.FACES else 'wow', 'open'), [strawhat]))
who('BuriedTreasure_Digger', 'Sweep Kneel Cheer Facepalm', P_(TAN, 'b48c5a', '6b5a3a', '5a3a20', ('short', '3a2418'), ('2b1a14', 'wow', 'open'), [bucket('d8c08a'), wears('Overall', 'b48c5a', False), pack('8a5228')], boots=True))
@prop('BuriedTreasure_Chest')
def chest_(M):
    W_, D = 'a8682f', '7a4a20'; M.b(-2.4, 2.4, 0, 2.2, -1.5, 1.5, W_); M.m(1.9, 2.5, 0, 2.3, -1.6, 1.6, GOLD, mat='S'); M.b(-2.5, 2.5, 1.9, 2.3, -1.6, 1.6, D); M.joint('Lid', (0, 2.2, 1.5), rx=62); M.b(-2.4, 2.4, 2.2, 3.4, -1.5, 1.5, W_, 'Lid'); M.b(-2.2, 2.2, 3.4, 3.9, -1, 1, W_, 'Lid'); M.m(1.9, 2.5, 2.2, 3.5, -1.6, 1.6, GOLD, on='Lid', mat='S'); M.b(-.5, .5, 1.3, 2.3, -1.8, -1.5, GOLD, mat='S'); M.b(-1.8, 1.8, 1.7, 2.2, -1.2, 1.2, '4a2f18', mat='S')
money('BuriedTreasure_Gold', True)

# ---- coast
@prop('SandCastleWave_Castle')
def sand(M):
    A, D = 'f0d090', 'd8b06a'; M.b(-3.2, 3.2, 0, .6, -2.8, 2.8, D); M.b(-2.4, 2.4, .6, 2.4, -2, 2, A); M.b(-1.1, 1.1, 2.2, 4.4, -1, 1, A); M.b(-.7, .7, .6, 1.8, -2.15, -1.9, '8a6234', mat='S')
    for x in (-2.4, 2.4):
        for z in (-2, 2): M.b(x - .7, x + .7, .4, 3.2, z - .7, z + .7, A); [M.b(x + a - .2, x + a + .2, 3.2, 3.6, z + b - .2, z + b + .2, D) for a in (-.45, .45) for b in (-.45, .45)]
    [M.b(x - .25, x + .25, 4.4, 4.9, z - .25, z + .25, D) for x in (-.8, .8) for z in (-.7, .7)]; M.b(-.06, .06, 4.4, 7, -.06, .06, '8a5228', mat='S'); M.b(.06, 1.3, 6.1, 7, -.04, .04, 'e8343c', mat='S'); [M.b(x - .3, x + .3, 2.3, 2.7, -2.1, -1.8, c, mat='S') for x, c in ((-1.4, 'ff9ec0'), (1.4, '8fd8ff'))]
@prop('SandCastleWave_Wave')
def wave_(M):
    M.bone('Body', (0, 0, 0)); A, W_ = '3fb0e8', 'f0fbff'
    for i, (y0, y1, z0, z1, tr) in enumerate(((0, 2.6, -2.2, 3, .12), (2.4, 4.8, -1.2, 2.6, .15), (4.6, 6.6, -2, 1.6, .18), (6.4, 7.8, -3.6, .6, .2))): M.b(-9 + i * .6, 9 - i * .6, y0, y1, z0, z1, shade(A, 1 + .07 * i), 'Body', 'S', tr=tr)
    [M.b(-8 + i * 2, -6.2 + i * 2, 7 + .3 * (i % 2), 8.2 + .4 * (i % 2), -4.6, -3 + .5 * (i % 2), W_, 'Body', 'S') for i in range(8)]; [M.b(-8.6 + i * 2.2, -6.8 + i * 2.2, 0, .7 + .3 * (i % 2), -3.2, -2, W_, 'Body', 'S') for i in range(8)]; loops(M, lambda t: {'Body': (3 * w(1, t), 0, 0, 0, .3 * w(1, t), 0)})
role('SandCastleWave_Builder', 'Kid1', 1, 'cast', use='Kneel Scared Cry Cheer')
@prop('CrabChase_Crab')
def crab(M):
    R_, D = 'f0533c', 'c23a2a'; B = 'Body'; M.bone(B, (0, .8, 0)); M.b(-1.3, 1.3, .6, 1.7, -.9, .9, R_, B); M.b(-1, 1, 1.6, 1.95, -.6, .6, R_, B); M.b(-1.1, 1.1, .4, .7, -.7, .7, 'ffd0a8', B); [M.b(x - .09, x + .09, 1.8, 2.4, -.65, -.47, R_, B) or ball(M, (x, 2.5, -.6), .5, WHITE, B) or M.b(x - .11, x + .11, 2.4, 2.64, -.88, -.78, INK, B, 'S') for x in (-.5, .5)]; M.b(-.4, .4, 2, 2.1, -.2, 1.2, INK, B, 'S'); M.b(-.36, .36, 2.1, 2.14, -.14, 1.1, '8fdcff', B, 'N')
    for s, n in ((1, 'R'), (-1, 'L')):
        M.bone('Claw' + n, (1.3 * s, 1.2, -.5), B); M.b(1.2 * s, 1.8 * s, .9, 1.4, -1.2, -.4, R_, 'Claw' + n); M.b(1.2 * s, 2.3 * s, .8, 1.8, -2.1, -1.1, D, 'Claw' + n); M.b(1.2 * s, 1.6 * s, 1, 1.6, -2.6, -2, D, 'Claw' + n); M.b(1.9 * s, 2.3 * s, 1, 1.6, -2.6, -2, D, 'Claw' + n)
        for i in range(3): j = 'Leg%d' % i + n; M.bone(j, (1.2 * s, .9, -.4 + i * .5), B); M.b(1.2 * s, 2.1 * s, .7, 1, -.5 + i * .5, -.25 + i * .5, R_, j); M.b(1.9 * s, 2.15 * s, 0, .9, -.5 + i * .5, -.25 + i * .5, D, j)
    f = lambda t, a=1: {**{'Leg%d' % i + n: (0, 26 * a * w(3, t, i * 2 + (n == 'R')), 0) for i in range(3) for n in 'RL'}, 'ClawR': (20 + 14 * w(2, t), 0, 0), 'ClawL': (20 - 14 * w(2, t), 0, 0), B: (0, 0, 3 * w(3, t))}; loops(M, lambda t: f(t, .3), f); M.k = 1.15

# ---- actors of assets/InsaneMoments.luau that need a body of their own
role('CatZilla_CatCar', 'DriveSorano', 1, 'smoothcars'); role('BabyMech_ToyTaxi', 'DriveTaxi', 1, 'smoothcars')
@prop('StatueAlive_StatuePlinth')
def plinth(M): M.b(-9, 9, 0, 1.4, -8, 8, 'b8b2a4'); M.b(-7.6, 7.6, 1.4, 7, -6.6, 6.6, 'd6cfc0'); M.b(-8.4, 8.4, 7, 8, -7.4, 7.4, 'b8b2a4'); M.b(-5, 5, 2.6, 5.6, -6.8, -6.5, GOLD, mat='S'); M.text(-4.6, 4.6, 3, 5.2, -6.85, 'OUR FOUNDER', '4a3a14')
role('MammothIce_Mammoth', 'Mammoth', .82)
for n, u in (('A', 'Sneak Dance Dance Air'), ('B', 'Sneak Dance Dance Dizzy'), ('C', 'Sneak Dance Dance Air')): role('SkeletonRave_Skeleton' + n, 'Skeleton' + n, 1.6)
