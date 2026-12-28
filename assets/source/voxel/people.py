"""Townspeople: one rigged body, then hair, clothes, face and clips per person. Shared clips for everybody in SHARED."""
import math, zlib
from kit import Model, shade, track, add, lerp_pose, ease
from avatar import *
from avatar import top, low, put, pair

INK, WHITE, MOUTH, TONGUE, BLUSH, GOLD = '1c1a22', 'ffffff', '7a1f2a', 'ff7d8a', 'ff9a8f', 'ffcf3d'
S, C, TAU = math.sin, math.cos, math.tau


# ------------------------------------------------------------------ poses (degrees; +rx on arm / leg = forward, -rx on Hip / Torso = lean forward)
def both(**k):
    """pose with '%' mirrored: both(Arm=(rx, ry, rz)) -> right as given (+rz = outward), left mirrored"""
    out = {}
    for n, v in k.items():
        if n in ('Arm', 'Fore', 'Leg', 'Shin'): out[n + 'R'] = v; out[n + 'L'] = (v[0], -v[1], -v[2])
        else: out[n] = v
    return out


STAND = both(Arm=(0, 0, 4), Fore=(8, 0, 0))
KNEEL = {**both(Arm=(62, 0, -16), Fore=(28, 0, 0)), 'Hip': (0, 0, 0, 0, -.76, 0), 'LegR': (88, 0, 0), 'ShinR': (-88, 0, 0), 'LegL': (-8, 0, 0), 'ShinL': (-80, 0, 0), 'Head': (10, 0, 0)}
SIT = {**both(Arm=(30, 0, 4), Fore=(30, 0, 0), Leg=(88, 0, 4), Shin=(-84, 0, 0)), 'Hip': (0, 0, 0, 0, -.26, .3)}
FLOOR = {**both(Arm=(-22, 0, 16), Fore=(10, 0, 0), Leg=(84, 0, 14), Shin=(-6, 0, 0)), 'Hip': (0, 0, 0, 0, -1.22, .3), 'Torso': (8, 0, 0)}
CRAWL = {**both(Arm=(86, 0, 6), Fore=(8, 0, 0), Leg=(66, 0, 6), Shin=(-92, 0, 0)), 'Hip': (-66, 0, 0, 0, -.72, .5), 'Head': (48, 0, 0)}
PLANK = {**both(Arm=(150, 0, 30), Fore=(10, 0, 0), Leg=(-4, 0, 10), Shin=(0, 0, 0)), 'Hip': (-88, 0, 0, 0, -1.12, .4), 'Head': (22, 24, 0)}
CHEEKS = {**both(Arm=(58, 0, -14), Fore=(112, 0, 0)), 'Torso': (4, 0, 0), 'Head': (4, 0, 0)}
HUG = {**both(Arm=(74, 0, -20), Fore=(26, 0, 0)), 'Head': (0, 0, 14), 'Torso': (-4, 0, 0)}
FLY = {**both(Leg=(-10, 0, 4), Shin=(-6, 0, 0)), 'ArmR': (176, 0, 0), 'ForeR': (0, 0, 0), 'ArmL': (-10, 0, -8), 'ForeL': (0, 0, 0), 'Hip': (-12, 0, 0), 'Head': (14, 0, 0)}


def walk(t, f=1.7, a=30, arm=26):
    p = TAU * f * t; s = S(p)
    return {'LegR': (a * s, 0, 0), 'LegL': (-a * s, 0, 0), 'ShinR': (-a * 1.1 * max(0, C(p)) - 4, 0, 0), 'ShinL': (-a * 1.1 * max(0, -C(p)) - 4, 0, 0), 'ArmR': (-arm * s, 0, 5), 'ArmL': (arm * s, 0, -5),
            'ForeR': (18, 0, 0), 'ForeL': (18, 0, 0), 'Hip': (0, 4 * s, 0, 0, .07 * abs(C(p)) - .03, 0), 'Torso': (-3, -7 * s, 0), 'Head': (0, 3 * s, 0)}
def run(t, f=2.7):
    p = TAU * f * t; s = S(p)
    return {'LegR': (56 * s + 8, 0, 0), 'LegL': (-56 * s + 8, 0, 0), 'ShinR': (-70 * max(0, C(p)) - 12, 0, 0), 'ShinL': (-70 * max(0, -C(p)) - 12, 0, 0), 'ArmR': (-60 * s, 0, 6), 'ArmL': (60 * s, 0, -6),
            'ForeR': (84, 0, 0), 'ForeL': (84, 0, 0), 'Hip': (-12, 6 * s, 0, 0, .16 * abs(C(p)) - .05, 0), 'Torso': (-4, -10 * s, 0), 'Head': (8, 4 * s, 0)}
def idle(t):
    return add(STAND, {'Torso': (1.6 * S(TAU * t / 3), 0, 0), 'Head': (0, 12 * S(TAU * t / 6), 0), 'ArmR': (3 * S(TAU * t / 3), 0, 1.5), 'ArmL': (-3 * S(TAU * t / 3), 0, -1.5), 'Hip': (0, 0, 1.2 * S(TAU * t / 6))})
def wave(t): return add(idle(t), {'ArmR': (0, 0, 146), 'ForeR': (0, 0, 24 * S(TAU * 2 * t) + 10), 'Head': (0, 0, -7), 'Torso': (0, 0, -3)})
def cheer(t):
    j = abs(S(TAU * 1.1 * t)); k = 1 - j
    return {**both(Arm=(168, 0, 22 + 10 * S(TAU * 2.2 * t)), Fore=(12, 0, 0), Leg=(20 * k, 0, 4 + 8 * j), Shin=(-40 * k, 0, 0)), 'Hip': (0, 0, 0, 0, .75 * j - .1 * k, 0), 'Head': (12, 0, 6 * S(TAU * 1.1 * t)), 'Torso': (4 * j, 0, 0)}
def dance(t):
    p = TAU * 1.0 * t; s = S(p); d = S(2 * p)
    return {'Hip': (0, 14 * s, 9 * s, .16 * s, -.1 * abs(d), 0), 'Torso': (0, -20 * s, -12 * s), 'Head': (6 * d, 14 * s, 8 * s), 'ArmR': (70 + 50 * s, 0, 30), 'ArmL': (70 - 50 * s, 0, -30), 'ForeR': (60 + 30 * d, 0, 0), 'ForeL': (60 - 30 * d, 0, 0),
            'LegR': (18 * max(0, s), 0, 8), 'LegL': (18 * max(0, -s), 0, -8), 'ShinR': (-50 * max(0, s), 0, 0), 'ShinL': (-50 * max(0, -s), 0, 0)}
def cry(t):
    s = S(TAU * 1.8 * t); return {**both(Arm=(52, 0, -16), Fore=(118, 0, 0), Leg=(4, 0, 3), Shin=(-8, 0, 0)), 'Torso': (-12 + 2 * s, 0, 0), 'Head': (-18 + 3 * s, 0, 0), 'Hip': (0, 0, 0, 0, -.04, 0)}
def angry(t):
    s = S(TAU * 2.4 * t); return {'ArmR': (104 + 14 * s, 0, 6), 'ForeR': (12, 0, 0), 'ArmL': (6, 0, -36), 'ForeL': (74, 0, 0), 'Torso': (-9 + 3 * s, 8, 0), 'Head': (4 + 5 * s, -6, 0), 'LegR': (10, 0, 5), 'LegL': (-12, 0, -5), 'Hip': (0, 0, 0, 0, -.03, 0)}
def scared(t):
    s = S(TAU * 7 * t); return {**both(Arm=(66, 0, -20), Fore=(100, 0, 0), Leg=(14, 0, -3), Shin=(-28, 0, 0)), 'Hip': (0, 0, 1.2 * s, .02 * s, -.1, 0), 'Torso': (8, 0, 1.5 * s), 'Head': (6, 0, 2.5 * s)}
def sit(t): return add(SIT, {'Torso': (1.5 * S(TAU * t / 3), 0, 0), 'Head': (0, 10 * S(TAU * t / 6), 0)})
def hug(t): s = S(TAU * t / 1.5); return add(HUG, {'Hip': (0, 0, 4 * s), 'Head': (0, 0, 3 * s)})
def film(t): return {'ArmR': (78, 0, -8), 'ForeR': (38, 0, 0), 'ArmL': (74, 0, 14), 'ForeL': (52, 0, 0), 'Torso': (-3, 6 * S(TAU * t / 4), 0), 'Head': (-2, 0, 0), 'LegR': (10, 0, 3), 'LegL': (-8, 0, -3)}
def clap(t): s = S(TAU * 2.5 * t); return {**both(Arm=(62, 0, -10 - 12 * s), Fore=(44, 0, 0)), 'Head': (4, 0, 3 * S(TAU * 1.25 * t)), 'Hip': (0, 0, 0, 0, .04 * abs(s), 0)}


SHARED = dict(Idle=(6, True, idle), Walk=(1 / 1.7, True, walk), Run=(1 / 2.7, True, run), Wave=(6, True, wave), Cheer=(1 / 1.1, True, cheer), Dance=(1, True, dance), Cry=(5 / 1.8, True, cry), Angry=(1 / 2.4, True, angry),
              Scared=(1 / 7 * 7, True, scared), Sit=(6, True, sit), Hug=(1.5, True, hug), Film=(4, True, film), Clap=(.8, True, clap))


# bodies, clothes, faces and hair: avatar.py (smooth Roblox avatar look)


# ------------------------------------------------------------------ stage 1 cast, clips timed to src/shared/Config/Moments.luau
def office_worker():
    M = person('OfficeWorker', 'f2b98c', 'bfe0ff', '3a4a78', '2a1d1a'); low(M, 'Slacks'); belt(M); tie(M, 'e8453c'); hair(M, 'side', '6b3f22'); glasses(M); face(M, '4a2c1b', 'happy', 'open')
    hold = {**both(Arm=(80, 0, -20), Fore=(10, 0, 0))}
    seat = {**SIT, **hold}
    M.rest = seat
    bite = lambda t: add(seat, {'Head': (-8 * max(0, S(TAU * t / 2)), 0, 0), 'Torso': (-3 * max(0, S(TAU * t / 2)), 0, 0)})
    tug = lambda t: add({**hold, **both(Leg=(16, 0, 6), Shin=(-22, 0, 0))}, {'Torso': (10 + 12 * S(TAU * 1.3 * t), 8 * S(TAU * .65 * t), 0), 'Head': (-10, 0, 6 * S(TAU * 2.6 * t)), 'Hip': (6 * S(TAU * 1.3 * t), 0, 0, 0, -.12, 0)})
    chase = lambda t: add(run(t), {'ArmR': (150, 0, 0), 'ForeR': (-40 + 30 * S(TAU * 3 * t), 0, 0)})
    look = lambda t: {**STAND, 'Head': (26, 0, 0), 'Torso': (6, 0, 0), 'ArmR': (4, 0, 10), 'ArmL': (4, 0, -10)}
    stunned = lambda t: {**STAND, 'Head': (0, 0, 4 * S(TAU * .5 * t)), 'Torso': (-4, 0, 0), 'ArmR': (6 * S(TAU * .5 * t), 0, 8), 'Hip': (0, 0, 0, 0, -.05, 0)}
    M.clips = dict(idle=(6, True, track((0, bite), (5.2, bite), (5.6, add(seat, {'Head': (18, 0, 0)})), (6, bite))), action=(5, False, track((0, bite), (.6, tug), (5, tug))), payoffA=(9, False, track((0, tug), (.6, cheer(0.2)), (1.2, chase), (9, chase))), payoffB=(9, False, track((0, tug), (.8, look), (2.3, look), (2.6, add(stunned(0), {'Hip': (0, 0, 0, 0, -.3, 0)})), (3, stunned), (9, stunned))))
    return M


def proposer():
    M = person('Proposer', 'c98a5e', '1f7a86', '17505c', '2a1d1a'); lapels(M, '2b98a6'); low(M, 'Slacks'); bow('ff5d8f')(M)
    hair(M, 'side', '2b1a14'); face(M, '2b1a14', 'worry', 'smile'); M.rest = KNEEL
    pat = lambda t: add(idle(t), {'ArmR': (18 + 14 * S(TAU * 2.5 * t), 0, -6), 'ForeR': (24, 0, 0), 'Head': (-12, -20, 0)})
    back = lambda t: walk(-t, 1.7); kneel = lambda t: add(KNEEL, {'ArmR': (1.6 * S(TAU * 6 * t), 0, 0), 'ArmL': (1.6 * S(TAU * 6 * t), 0, 0), 'Head': (0, 0, 2 * S(TAU * t / 2))}); crawl = lambda t: add(CRAWL, {'ArmR': (22 * S(TAU * 1.8 * t), 0, 0), 'ArmL': (-22 * S(TAU * 1.8 * t), 0, 0), 'LegR': (-14 * S(TAU * 1.8 * t), 0, 0), 'LegL': (14 * S(TAU * 1.8 * t), 0, 0)})
    M.clips = dict(idle=(7, False, track((0, walk), (3.8, walk), (4.2, back), (4.9, back), (5.2, pat), (5.9, pat), (6.3, walk), (7, KNEEL))), action=(5, False, kneel), payoffA=(10, False, track((0, kneel), (.8, kneel), (2, {**HUG, **both(Arm=(84, 0, 14))}), (2.9, hug), (6, hug), (6.6, cheer), (10, cheer))), payoffB=(10, False, track((0, kneel), (.9, kneel), (1.6, crawl), (10, crawl))))
    return M


def partner():
    M = person('Partner', 'ffd2ad', 'ff6f9f', 'ff6f9f', 'ffd84a', sleeve='ffd2ad', short=True, skirt='ff6f9f')
    dress('ff6f9f')(M); top(M, 'Blouse', short=True); put(M, 'Belt', GOLD, 'Hip')
    hair(M, 'long', 'c4552b'); face(M, '9c3f1f', 'wow', 'wow'); M.rest = CHEEKS
    gasp = lambda t: add(CHEEKS, {'Hip': (0, 0, 2 * S(TAU * 3 * t), 0, .05 * abs(S(TAU * 3 * t)), 0)}); crawl = lambda t: add(CRAWL, {'ArmR': (-22 * S(TAU * 1.6 * t), 0, 0), 'ArmL': (22 * S(TAU * 1.6 * t), 0, 0)})
    M.clips = dict(idle=(7, False, track((0, wave), (2.5, wave), (3, idle), (6.4, idle), (7, CHEEKS))), action=(5, True, gasp), payoffA=(10, False, track((0, gasp), (.4, cheer), (1.8, cheer), (2.8, hug), (6, hug), (6.6, cheer), (10, cheer))), payoffB=(10, False, track((0, gasp), (1, gasp), (2.4, crawl), (10, crawl))))
    return M


def hero():                                                    # Captain Oops: big chest, small mask, very long cape, one boot untied
    M = person('Hero', 'f2b98c', '2f63e8', '2f63e8', 'e8342f', glove='e8342f', buff=1.22, plain=True, boots=True); Y = GOLD
    [p.update(col='e8342f') for p in M.slot['low'][:1]]; belt(M, Y, 'fff0a8'); put(M, 'Star', Y, 'Torso', dz=-.03); w = M.w; M.b(-.05, .05, 2.66, 2.86, -.62, -.5, 'e8342f', 'Torso', 'S'); M.b(-.05, .05, 2.53, 2.61, -.62, -.5, 'e8342f', 'Torso', 'S'); pair(M, 'Bangle', Y, 'Fore%')      # badge with an exclamation mark (oops)
    M.bone('Cape', (0, 3.2, .46), 'Torso'); M.bone('Cape2', (0, 1.78, .64), 'Cape'); put(M, 'CapeA', 'e8342f', 'Cape', 'Cloth'); put(M, 'CapeB', 'e8342f', 'Cape2', 'Cloth'); put(M, 'CapeCollar', 'c22824', 'Torso')
    hair(M, 'side', '2b2540'); face(M, '1f1a2e', 'happy', 'grin'); mask('e8342f')(M); eyes_white(M)
    fists = {**both(Arm=(0, 0, 34), Fore=(0, 0, -62), Leg=(0, 0, 8)), 'Torso': (5, 0, 0), 'Head': (6, 0, 0), 'Cape': (-8, 0, 0), 'Cape2': (-8, 0, 0)}; M.rest = fists
    flut = lambda t, a=30: {'Cape': (-a + 6 * S(TAU * 2 * t), 0, 4 * S(TAU * t)), 'Cape2': (-a * .5 + 14 * S(TAU * 2 * t - 1), 0, 0)}
    dash = lambda t: add(run(t), flut(t, 48)); squash = lambda t: add({**both(Arm=(158, 0, 34), Fore=(0, 0, 0))}, {k: v for k, v in run(t, 3).items() if k[:3] in ('Leg', 'Shi')}, {'Hip': (0, 0, 5 * S(TAU * 3 * t)), 'Head': (0, 40, 8 * S(TAU * 2 * t))}, flut(t, 20))
    dizzy = lambda t: {**STAND, 'Hip': (6 * S(TAU * .8 * t), 0, 10 * C(TAU * .8 * t)), 'Head': (8 * C(TAU * .8 * t), 0, 14 * S(TAU * .8 * t)), 'ArmR': (0, 0, 50), 'ArmL': (0, 0, -50), **flut(t, 10)}
    fly = lambda t: add(FLY, flut(t, 26)); plank = lambda t: add(PLANK, {'LegR': (14 * S(TAU * 1.5 * t), 0, 0), 'LegL': (-14 * S(TAU * 1.5 * t), 0, 0), 'Cape': (-4, 0, 0), 'ForeR': (0, 0, 0)})
    M.clips = dict(idle=(5, False, track((0, dash), (5, dash))), action=(7, False, track((0, dash), (.8, squash), (7, squash))), payoffA=(9, False, track((0, squash), (.7, dizzy), (1.3, fists), (1.9, fly), (9, fly))), payoffB=(9, False, track((0, squash), (1.2, FLY), (2, PLANK), (3.2, plank), (9, plank))), Idle=(3, True, lambda t: add(fists, {'Torso': (2 * S(TAU * t / 3), 0, 0), 'Cape2': (5 * S(TAU * t / 1.5), 0, 0)})))
    return M


def chef():
    M = person('Chef', 'ffc99b', 'fbfbf6', '4a5568', '2a1d1a'); top(M, 'Chef', short=False); put(M, 'Apron', 'e8453c', 'Torso'); bow('e8453c')(M)
    hair(M, 'short', '3a251c'); face(M, '3a251c', 'angry', 'open'); mustache(M, '3a251c'); M.bone('Hat', (0, 4.1, 0), 'Head'); chefhat(M, 'Hat')
    x = 1.2; M.b(x - .13, x + .13, .95, 1.55, -.13, .13, 'e0b070', 'ForeR'); M.b(x - .22, x + .22, -.2, 1.0, -.22, .22, 'f0c890', 'ForeR'); M.b(x - .11, x + .11, -.55, -.18, -.11, .11, 'e0b070', 'ForeR')          # rolling pin
    M.rest = {**STAND, 'ArmR': (150, 0, 10), 'ForeR': (24, 0, 0), 'ArmL': (30, 0, -30), 'ForeL': (70, 0, 0)}
    ice = lambda t: add({**both(Arm=(58, 0, -6), Fore=(34, 0, 0))}, {'ArmR': (8 * S(TAU * .8 * t), 0, 8 * C(TAU * .8 * t)), 'Head': (-10, 8 * S(TAU * .4 * t), 5 * S(TAU * .8 * t)), 'Hip': (0, 0, 3 * S(TAU * .8 * t))})
    rage = lambda t: add(angry(t), {'ArmR': (50 + 26 * S(TAU * 2.4 * t), 0, 6), 'Hat': (0, 0, 6 * S(TAU * 4.8 * t), 0, .08 * abs(S(TAU * 4.8 * t)), 0)}); chase = lambda t: add(run(t), {'ArmR': (170, 0, 0), 'ForeR': (-50 + 30 * S(TAU * 3 * t), 0, 0)})
    caked = lambda t: {**both(Arm=(30, 0, 52), Fore=(10, 0, 0), Leg=(18, 0, 6), Shin=(-30, 0, 0)), 'Hip': (0, 0, 3 * S(TAU * 1.5 * t), 0, -.12, 0), 'Hat': (0, 0, 0, 0, -.5, 0), 'ForeR': (20 * S(TAU * 1.5 * t), 0, 0)}
    M.clips = dict(idle=(5, True, ice), action=(5, False, track((0, ice), (.5, cheer(.23)), (1, rage), (5, rage))), payoffA=(10, False, track((0, rage), (1, rage), (1.5, chase), (10, chase))), payoffB=(10, False, track((0, rage), (1.2, {**STAND, 'Head': (30, 0, 0)}), (1.9, {**STAND, 'Head': (30, 0, 0)}), (2.15, caked), (10, caked))))
    return M


# ------------------------------------------------------------------ the other moments: drivers, magician and the wider cast
def loops(M, idle_=None, action=None, **k):
    M.clips = dict(idle=idle_ or SHARED['Idle'], action=action or SHARED['Cheer'], **k); M.rest = M.clips['action'][2](.13) if not getattr(M, 'keep', None) else M.keep; return M


def driver_red():
    M = person('DriverRed', 'eda277', 'c8332f', '3a3f4d', '2a1d1a'); lapels(M, 'a82a28'); hair(M, 'short', '4a2c1b'); flatcap('6e6a66')(M)
    face(M, '4a2c1b', 'angry', 'grit', False); mustache(M, '4a2c1b'); return loops(M, SHARED['Angry'], SHARED['Angry'])


def driver_blue():
    M = person('DriverBlue', 'ffcfa0', '2f7de0', '2356a8', WHITE, plain=True); top(M, 'Track', short=False); low(M, 'Track')
    hair(M, 'spiky', 'f0b92e'); headset('ff4d5e')(M); face(M, 'b9821a', 'angry', 'open', False)
    fists = lambda t: {'ArmR': (70 + 18 * S(TAU * 2 * t), 0, -6), 'ForeR': (68, 0, 0), 'ArmL': (128 - 18 * S(TAU * 2 * t), 0, 6), 'ForeL': (40, 0, 0), 'Torso': (-6, 0, 0), 'LegR': (-10, 0, 0), 'LegL': (12, 0, 0)}
    return loops(M, (.5, True, fists), (.5, True, fists))


def performer():
    M = person('Performer', 'ffc99b', 'f7f3ea', '2b2440', '2a1d1a', glove=WHITE)
    top(M, 'Vest', '6a35b8', False); low(M, 'Slacks'); belt(M, GOLD, 'd89a1c'); bow(GOLD)(M); [p.update(col='f6f7fa') for p in M.slot['elbow']]
    held(lambda M: (M.b(.97, 1.07, .55, 1.6, -.05, .05, INK, 'ForeR', 'S'), M.b(.95, 1.09, .38, .56, -.07, .07, WHITE, 'ForeR', 'S')))(M)
    hair(M, 'balding', '4a3020'); face(M, '3a251c', 'happy', 'grin'); mustache(M, '3a251c'); tophat('3a2060', GOLD)(M)
    tada = lambda t: {'ArmR': (20, 0, 118 + 6 * S(TAU * t)), 'ArmL': (20, 0, -118 - 6 * S(TAU * t)), 'LegR': (0, 0, 10), 'LegL': (0, 0, -10), 'Torso': (6, 0, 0), 'Head': (6, 0, 6 * S(TAU * t))}
    M.keep = tada(0); return loops(M, (1, True, tada), SHARED['Run'])


ALL = [office_worker, proposer, partner, hero, chef, driver_red, driver_blue, performer]
