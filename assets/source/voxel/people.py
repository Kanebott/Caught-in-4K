"""Townspeople: one rigged body, then hair, clothes, face and clips per person. Shared clips for everybody in SHARED."""
import math, zlib
from kit import Model, shade, track, add, lerp_pose, ease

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
SIT = {**both(Arm=(30, 0, 4), Fore=(30, 0, 0), Leg=(88, 0, 4), Shin=(-84, 0, 0)), 'Hip': (0, 0, 0, 0, -.16, .3)}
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


# ------------------------------------------------------------------ body and face
def person(name, skin='ffcfa0', shirt='2f7de0', pants='3a3f4d', shoes='2a1d1a', sleeve=None, short=False, skirt=None, glove=None, buff=1.0, bones=(), plain=False):
    M = Model(name); M.whole = .0005; M.skin = skin; sleeve = sleeve or shirt; w = buff
    M.bone('Hip', (0, 1.6, 0)); M.bone('Torso', (0, 1.65, 0), 'Hip'); M.bone('Head', (0, 3.2, 0), 'Torso')
    for s, n in ((1, 'R'), (-1, 'L')):
        ax = (.8 * w + .22) * s; M.bone('Arm' + n, (ax, 3.0, 0), 'Torso'); M.bone('Fore' + n, (ax, 2.34, 0), 'Arm' + n)
        M.bone('Leg' + n, (.4 * s, 1.6, 0), 'Hip'); M.bone('Shin' + n, (.4 * s, .92, 0), 'Leg' + n)
        lc, lw, ld = (skin, (.16, .6), .24) if skirt else (pants, (.06, .72), .36)
        M.b(lw[0] * s, lw[1] * s, .84, 1.7, -ld, ld, lc, 'Leg' + n); M.b((lw[0] + .015) * s, (lw[1] - .015) * s, .3, .98, -ld + .02, ld - .02, lc, 'Shin' + n)
        M.b(.04 * s, .74 * s, .08, .36, -.62, .4, shoes, 'Shin' + n); M.b(.03 * s, .75 * s, 0, .1, -.66, .42, 'c9ced8' if shoes == WHITE else shade(shoes, .55), 'Shin' + n)
        a, b = .8 * w * s, (.8 * w + .44) * s; d = .02 * s
        M.b(a, b, 2.22, 3.12, -.25 * w, .25 * w, sleeve, 'Arm' + n); M.b(a + d, b - d, 1.82, 2.42, -.22 * w, .22 * w, skin if short else sleeve, 'Fore' + n)
        M.b(a, b, 1.48, 1.88, -.25, .25, glove or skin, 'Fore' + n)
    M.b(-.76, .76, 1.45, 1.78, -.42, .42, skirt or pants, 'Hip'); M.b(-.8 * w, .8 * w, 1.72, 3.2, -.44 * w, .44 * w, shirt, 'Torso'); M.b(-.3, .3, 3.1, 3.35, -.28, .28, shade(skin, .88), 'Torso')
    M.b(-.74, .74, 3.28, 4.6, -.66, .62, skin, 'Head'); M.m(.74, .84, 3.72, 4.02, -.12, .16, shade(skin, .92), on='Head'); wear(M, skin, shirt, pants, shoes, sleeve, short, skirt, glove, w, plain)
    M.clips.update(idle=(6, True, idle)); M.aw = .8 * w; return M


def wear(M, skin, shirt, pants, shoes, sleeve, short, skirt, glove, w, plain):
    """what clothes and hands are made of: fingers, cuffs, collar, seams, pockets, knees, hems, laces, toe caps, soles"""
    dk = lambda c, k=.8: shade(c, k) if c != WHITE else 'dfe3ea'; hand = glove or skin
    for s, n in ((1, 'R'), (-1, 'L')):
        a, b = .8 * w * s, (.8 * w + .44) * s; m = (a + b) / 2; F, A, S, G = 'Fore' + n, 'Arm' + n, 'Shin' + n, 'Leg' + n
        M.b(a - .08 * s, a + .06 * s, 1.56, 1.8, -.36, -.12, hand, F)                                                      # thumb
        for z in (-.1, .06, .2): M.b(a - .005 * s, b + .012 * s, 1.47, 1.64, z - .018, z + .018, dk(hand, .72), F, 'S')      # gaps between the fingers
        c = skin if short else sleeve
        if short: M.b(a - .03 * s, b + .03 * s, 2.36, 2.5, -.25 * w - .03, .25 * w + .03, dk(sleeve), A)
        elif not glove: M.b(a - .03 * s, b + .03 * s, 1.84, 1.98, -.25 * w - .02, .25 * w + .02, dk(sleeve), F); M.b(b, b + .05 * s, 1.88, 1.94, -.04, .06, WHITE if sleeve != WHITE else 'b9bfc9', F, 'S')
        M.b(a, b + .02 * s, 2.98, 3.15, -.25 * w - .015, .25 * w + .015, shade(sleeve, 1.12) if sleeve != WHITE else WHITE, A)     # shoulder seam
        if not skirt:
            M.b(.05 * s, .735 * s, .34, .46, -.375, .375, dk(pants), S); M.b(.16 * s, .62 * s, .92, 1.16, -.39, -.35, shade(pants, 1.14), G); M.b(.72 * s, .75 * s, .5, 1.5, -.05, .05, dk(pants), G) if not plain else None; M.b(.42 * s, .7 * s, 1.38, 1.44, -.385, -.35, dk(pants, .7), G, 'S')      # hem, knee, side seam, pocket
        else: M.b(.15 * s, .61 * s, .42, .62, -.25, .25, WHITE, S)                                                       # socks
        M.b(.06 * s, .72 * s, .1, .24, -.66, -.44, shade(shoes, 1.3) if shoes != WHITE else 'e4e8ef', S); [M.b(.2 * s, .58 * s, y, y + .045, z, z + .07, WHITE if shoes != WHITE else '8f97a5', S, 'S') for y, z in ((.35, -.42), (.36, -.28))]; M.b(.2 * s, .58 * s, .2, .42, .38, .43, dk(shoes, .7), S)      # toe cap, laces, heel
    if plain: return
    z = -.44 * w; M.b(-.81 * w, .81 * w, 1.72, 1.84, -.455 * w, .455 * w, dk(shirt), 'Torso')                               # shirt hem
    M.m(.06, .4, 3.04, 3.24, z - .05, z + .1, shade(shirt, 1.16) if shirt != WHITE else 'eef1f6', on='Torso'); M.b(-.42, .42, 3.12, 3.28, .2, .47 * w, dk(shirt), 'Torso')                            # collar
    M.b(-.02, .02, 1.86, 3.06, z - .015, z + .02, dk(shirt, .74), 'Torso', 'S'); [M.b(.05, .13, y, y + .08, z - .035, z + .02, WHITE if shirt != WHITE else 'aab2c0', 'Torso', 'S') for y in (2.0, 2.32, 2.64, 2.92)]          # buttons
    M.b(-.62, -.26, 2.44, 2.8, z - .025, z + .02, dk(shirt, .9), 'Torso'); M.b(-.64, -.24, 2.7, 2.82, z - .045, z + .02, dk(shirt), 'Torso'); M.b(-.05, .05, 1.9, 3.0, -z - .02, -z + .015, dk(shirt, .86), 'Torso', 'S')      # chest pocket, back seam


def face(M, brow='2b1a14', mood='happy', mouth='smile', blush=True, eye=INK, nose=None):
    z = -.66; tilt = dict(angry=22, happy=-8, worry=-22, sly=14, wow=-12)[mood]; up = dict(angry=-.05, happy=.05, worry=.04, sly=-.04, wow=.14)[mood]
    sk = getattr(M, 'skin', 'ffcfa0'); H = dict(on='Head', mat='S')
    if eye == INK:                                                          # white, iris in two tones, pupil, two shines, lash line, lid
        ir = ('5a8fd0', '6b4226', '4f9a5a', '7a5230', '3f7f9a')[zlib.crc32(M.name.encode()) % 5]
        M.m(.14, .54, 3.77, 4.21, z - .025, z + .02, WHITE, **H); M.m(.17, .45, 3.79, 4.19, z - .04, z, ir, **H); M.m(.17, .45, 3.79, 3.9, z - .045, z, shade(ir, 1.35), **H); M.m(.22, .4, 3.86, 4.14, z - .055, z, INK, **H)
        [M.b(.31 * s - .11, .31 * s + .03, 4.02, 4.15, z - .07, z - .03, WHITE, 'Head', 'S') or M.b(.31 * s + .04, .31 * s + .1, 3.85, 3.91, z - .07, z - .03, WHITE, 'Head', 'S') for s in (1, -1)]
        M.m(.12, .57, 4.18, 4.25, z - .06, z + .02, INK, **H); M.m(.53, .61, 4.1, 4.2, z - .05, z + .02, INK, **H); M.m(.14, .54, 4.24, 4.29, z - .035, z + .02, shade(sk, .86), **H)
    elif eye: M.m(.18, .46, 3.8, 4.2, z - .04, z + .02, eye, **H); [M.b(.32 * s - .1, .32 * s + .06, 4.02, 4.15, z - .07, z - .03, WHITE, 'Head', 'S') for s in (1, -1)]
    if not nose: M.b(-.08, .08, 3.74, 3.92, z - .1, z + .02, shade(sk, .95), 'Head'); M.b(-.1, .1, 3.7, 3.76, z - .08, z + .02, shade(sk, .82), 'Head', 'S')
    M.m(.83, .87, 3.78, 3.95, -.05, .09, shade(sk, .72), **H); M.b(-.16, .16, 3.38 if mouth in ('smile', 'sad') else 3.3, 3.42 if mouth in ('smile', 'sad') else 3.33, z - .02, z + .02, shade(sk, .84), **H); M.b(-.7, .7, 3.27, 3.33, -.64, .5, shade(sk, .88), 'Head')
    for s, n in ((1, 'R'), (-1, 'L')):
        M.joint('Brow' + n, (.33 * s, 4.32 + up, z), rz=tilt * s, parent='Head'); M.b(.13 * s, .53 * s, 4.27 + up, 4.38 + up, z - .08, z + .02, brow, 'Brow' + n, 'S')
    if blush: M.m(.44, .66, 3.6, 3.74, z - .025, z + .02, BLUSH, on='Head', mat='S')
    if nose: M.b(-.13, .13, 3.74, 3.98, -.84, -.64, nose, 'Head')
    if mouth == 'smile': M.b(-.2, .2, 3.5, 3.58, z - .03, z + .02, MOUTH, **H); M.m(.2, .28, 3.55, 3.66, z - .03, z + .02, MOUTH, **H)
    elif mouth == 'sad': M.b(-.18, .18, 3.54, 3.62, z - .03, z + .02, MOUTH, **H); M.m(.18, .26, 3.46, 3.57, z - .03, z + .02, MOUTH, **H)
    elif mouth == 'grin': M.b(-.3, .3, 3.4, 3.66, z - .03, z + .02, MOUTH, **H); M.b(-.26, .26, 3.56, 3.66, z - .05, z, WHITE, **H)
    elif mouth == 'open': M.b(-.25, .25, 3.34, 3.7, z - .03, z + .02, MOUTH, **H); M.b(-.2, .2, 3.62, 3.7, z - .05, z, WHITE, **H); M.b(-.15, .15, 3.34, 3.44, z - .05, z, TONGUE, **H)
    elif mouth == 'wow': M.b(-.14, .14, 3.36, 3.68, z - .03, z + .02, MOUTH, **H)
    elif mouth == 'grit':
        M.b(-.3, .3, 3.42, 3.64, z - .03, z + .02, INK, **H)
        for x in (-.26, -.08, .1): M.b(x, x + .16, 3.45, 3.61, z - .05, z, WHITE, **H)


def locks(M, style, c, d, l):
    """single strands in two tones over the big hair shapes"""
    H = 'Head'
    if style in ('short', 'side'):
        M.b(.3, .81, 4.4, 4.72, -.74, -.5, c, H)
        [M.b(x - .06, x + .06, 4.9 + q, 5.0 + q, -.55, .6, k, H) for x, q, k in ((.62, -.06, d), (.42, -.04, l), (-.1, .08, c), (-.35, .08, d), (-.58, .08, shade(l, 1.1)))]; [M.b(x - .09, x + .09, y, 4.5, -.82, -.62, k, H) for x, y, k in ((-.7, 4.3, l), (-.42, 4.38, c), (-.15, 4.34, l), (.12, 4.4, c), (.5, 4.36, c), (.7, 4.24, d))]
        [M.b(x - .1, x + .1, y, 3.8, .55, .73, k, H) for x, y, k in ((-.55, 3.56, d), (-.2, 3.62, c), (.2, 3.55, d), (.55, 3.6, c))]; M.m(.76, .85, 3.86, 4.05, -.16, 0, d, on=H)
    elif style in ('long', 'pony', 'bun'):
        [M.b(x - .08, x + .08, y, 4.5, -.82, -.62, k, H) for x, y, k in ((-.72, 4.1, d), (-.5, 4.24, l), (-.24, 4.3, c), (.02, 4.36, l), (.3, 4.34, d), (.56, 4.28, l), (.74, 4.1, c))]; [M.b(x - .07, x + .07, 4.96, 5.13, -.6, .62, k, H) for x, k in ((-.45, d), (-.15, shade(l, 1.1)), (.2, d), (.5, c))]
        if style == 'long': [M.b(x - .09, x + .09, y, 4.6, .8, .88, k, H) for x, y, k in ((-.68, 2.6, d), (-.4, 2.3, l), (-.12, 2.42, d), (.18, 2.3, l), (.44, 2.45, d), (.7, 2.6, l))]; M.m(.84, .92, 3.3, 4.2, -.4, -.25, l, on=H); M.m(.84, .92, 3.0, 4.2, .1, .3, d, on=H)
        else: M.m(.72, .8, 3.5, 4.0, -.45, -.3, c, on=H)
        if style == 'pony': [M.b(x - .05, x + .05, 2.8, 4.3, 1.36, 1.44, k, H) for x, k in ((-.12, l), (.12, d))]
        if style == 'bun': M.b(-.41, .41, 5.05, 5.15, -.13, .63, d, H); M.b(-.41, .41, 5.3, 5.36, -.13, .63, l, H)
    elif style == 'spiky': [M.b(x - .1, x + .1, y, 4.5, -.8, -.62, k, H) for x, y, k in ((-.6, 4.2, c), (-.3, 4.3, l), (.05, 4.24, c), (.35, 4.32, l), (.62, 4.18, d))]; [M.b(x - .12, x + .12, 5.0, 5.0 + h, z - .1, z + .14, shade(l, 1.12), H) for x, h, z in ((-.2, .36, -.6), (.24, .28, -.5), (.1, .32, .2), (-.42, .28, .1))]
    elif style == 'curly': [M.b(x - .16, x + .16, y - .15, y + .16, z - .16, z + .16, k, H) for x, y, z, k in ((-.3, 5.05, -.7, l), (.35, 5.05, -.65, d), (-.75, 4.95, -.1, d), (.8, 4.9, 0, l), (0, 5.25, 0, l), (-.95, 4.4, .3, l), (.95, 4.4, .3, d), (0, 4.5, .85, d), (-.55, 4.5, .8, l), (.6, 4.5, .8, l))]
    elif style == 'balding': M.m(.74, .88, 4.0, 4.08, 0, .6, d, on=H); [M.b(x - .04, x + .04, 4.58, 4.64, -.4, .5, c, H) for x in (-.3, 0, .3)]
    elif style == 'cap': M.b(-.82, .82, 4.38, 4.5, -.74, .7, d, H); M.b(-.09, .09, 5.02, 5.12, -.09, .09, d, H); [M.b(x - .02, x + .02, 4.5, 5.05, -.74, .7, d, H, 'S') for x in (-.4, .4)]; M.b(-.2, .2, 4.56, 4.82, -.77, -.7, WHITE, H, 'S')


def hair(M, style, c):
    H = 'Head'; d = shade(c, .78); l = shade(c, 1.25); locks(M, style, c, d, l)
    if style in ('short', 'side'):
        M.b(-.8, .8, 4.34, 4.9, -.62, .7, c, H); M.b(-.8, .8, 3.7, 4.4, .3, .7, d, H); M.b(-.8, .35, 4.46, 5.04, -.78, -.3, l, H); M.m(.72, .82, 4.0, 4.4, -.2, .4, c, on=H)
    elif style in ('long', 'pony', 'bun'):
        M.b(-.84, .84, 4.32, 4.98, -.72, .74, c, H); M.b(-.6, .6, 4.98, 5.1, -.5, .5, l, H); M.m(.7, .88, 3.2 if style == 'long' else 3.9, 4.4, -.5, .4, c, on=H); M.b(-.84, -.1, 4.2, 4.42, -.78, -.6, d, H)
        if style == 'long': M.b(-.84, .84, 2.5, 4.4, .36, .82, c, H); M.b(-.66, .66, 2.2, 2.55, .42, .78, d, H)
        else: M.b(-.82, .82, 3.7, 4.4, .36, .74, d, H)
        if style == 'pony': M.b(-.26, .26, 4.2, 4.7, .74, 1.15, d, H); M.b(-.22, .22, 2.9, 4.4, 1.0, 1.4, c, H); M.b(-.3, .3, 4.3, 4.6, .8, .95, 'ff6f9f', H)
        if style == 'bun': M.b(-.38, .38, 4.9, 5.5, -.1, .6, c, H); M.b(-.26, .26, 5.45, 5.6, 0, .5, l, H)
    elif style == 'spiky':
        M.b(-.8, .8, 4.36, 4.78, -.7, .7, c, H); M.b(-.78, .78, 3.8, 4.4, .36, .7, d, H)
        for x, h, z in ((-.62, .34, -.5), (-.2, .5, -.6), (.24, .42, -.5), (.58, .3, -.3), (-.42, .42, .1), (.1, .46, .2)): M.b(x - .2, x + .2, 4.72, 4.72 + h, z - .2, z + .24, l, H)
    elif style == 'curly':
        for x, y, z in ((-.5, 4.75, -.4), (.05, 4.85, -.5), (.55, 4.75, -.35), (-.6, 4.7, .3), (0, 4.95, .15), (.6, 4.7, .35), (-.72, 4.2, .35), (.72, 4.2, .35), (-.3, 4.2, .62), (.35, 4.2, .62)): M.b(x - .34, x + .34, y - .34, y + .32, z - .32, z + .32, c if (x * 7 + z * 3) % 2 < 1 else l, H)
    elif style == 'balding': M.m(.7, .84, 3.8, 4.3, -.02, .6, c, on=H); M.b(-.74, .74, 3.75, 4.28, .5, .72, c, H)
    elif style == 'cap':
        M.b(-.8, .8, 4.38, 4.9, -.72, .68, c, H); M.b(-.6, .6, 4.9, 5.04, -.5, .5, l, H); M.b(-.62, .62, 4.38, 4.52, -1.2, -.7, d, H)


def mustache(M, c): M.b(-.3, .3, 3.66, 3.82, -.8, -.64, c, 'Head'); M.m(.28, .5, 3.58 + .08, 3.86, -.79, -.64, c, on='Head')
def glasses(M, c='4a5a78'): M.m(.1, .58, 4.24, 4.31, -.76, -.68, c, on='Head', mat='S'); M.m(.1, .58, 3.66, 3.73, -.76, -.68, c, on='Head', mat='S'); M.m(.52, .59, 3.66, 4.31, -.76, -.68, c, on='Head', mat='S'); M.m(.09, .15, 3.66, 4.31, -.76, -.68, c, on='Head', mat='S'); M.b(-.12, .12, 3.98, 4.05, -.76, -.7, c, 'Head', 'S')
def tie(M, c): M.b(-.12, .12, 2.1, 3.0, -.52, -.42, c, 'Torso'); M.b(-.16, .16, 2.94, 3.14, -.54, -.42, shade(c, .8), 'Torso')
def lapels(M, c, inner=WHITE): M.b(-.28, .28, 1.9, 3.19, -.48, -.4, inner, 'Torso'); M.m(.24, .48, 2.2, 3.2, -.52, -.42, c, on='Torso')
def belt(M, c='6b4226', b=GOLD): M.b(-.82, .82, 1.62, 1.8, -.47, .47, c, 'Hip'); M.b(-.14, .14, 1.62, 1.8, -.52, -.46, b, 'Hip', 'S')


# ------------------------------------------------------------------ stage 1 cast, clips timed to src/shared/Config/Moments.luau
def office_worker():
    M = person('OfficeWorker', 'f2b98c', 'bfe0ff', '3a4a78', '2a1d1a'); belt(M); tie(M, 'e8453c'); M.b(.3, .66, 2.55, 2.75, -.48, -.42, WHITE, 'Torso', 'S'); hair(M, 'side', '6b3f22'); glasses(M); face(M, '4a2c1b', 'happy', 'open')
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
    M = person('Proposer', 'c98a5e', '1f7a86', '17505c', '2a1d1a'); lapels(M, '2b98a6'); M.m(.06, .3, 2.9, 3.12, -.56, -.46, 'ff5d8f', on='Torso'); M.b(-.08, .08, 2.94, 3.08, -.58, -.46, 'd93a6e', 'Torso'); M.b(-.7, -.5, 2.6, 2.85, -.5, -.42, 'ff5d8f', 'Torso')
    hair(M, 'side', '2b1a14'); face(M, '2b1a14', 'worry', 'smile'); M.rest = KNEEL
    pat = lambda t: add(idle(t), {'ArmR': (18 + 14 * S(TAU * 2.5 * t), 0, -6), 'ForeR': (24, 0, 0), 'Head': (-12, -20, 0)})
    back = lambda t: walk(-t, 1.7); kneel = lambda t: add(KNEEL, {'ArmR': (1.6 * S(TAU * 6 * t), 0, 0), 'ArmL': (1.6 * S(TAU * 6 * t), 0, 0), 'Head': (0, 0, 2 * S(TAU * t / 2))}); crawl = lambda t: add(CRAWL, {'ArmR': (22 * S(TAU * 1.8 * t), 0, 0), 'ArmL': (-22 * S(TAU * 1.8 * t), 0, 0), 'LegR': (-14 * S(TAU * 1.8 * t), 0, 0), 'LegL': (14 * S(TAU * 1.8 * t), 0, 0)})
    M.clips = dict(idle=(7, False, track((0, walk), (3.8, walk), (4.2, back), (4.9, back), (5.2, pat), (5.9, pat), (6.3, walk), (7, KNEEL))), action=(5, False, kneel), payoffA=(10, False, track((0, kneel), (.8, kneel), (2, {**HUG, **both(Arm=(84, 0, 14))}), (2.9, hug), (6, hug), (6.6, cheer), (10, cheer))), payoffB=(10, False, track((0, kneel), (.9, kneel), (1.6, crawl), (10, crawl))))
    return M


def partner():
    M = person('Partner', 'ffd2ad', 'ff6f9f', 'ff6f9f', 'ffd84a', sleeve='ffd2ad', short=True, skirt='ff6f9f')
    M.b(-.86, .86, 1.35, 1.75, -.56, .56, 'ff6f9f', 'Hip'); M.b(-1.0, 1.0, .95, 1.4, -.7, .7, 'f2558a', 'Hip'); M.b(-1.02, 1.02, .86, .98, -.72, .72, WHITE, 'Hip'); M.b(-.83, .83, 1.72, 1.92, -.48, .48, GOLD, 'Torso'); M.m(.3, .56, 3.0, 3.24, -.47, .47, 'f2558a', on='Torso')
    hair(M, 'long', 'c4552b'); M.b(.42, .84, 4.62, 5.0, -.82, -.66, GOLD, 'Head'); M.b(.55, .7, 4.73, 4.88, -.88, -.8, WHITE, 'Head'); face(M, '9c3f1f', 'wow', 'wow'); M.rest = CHEEKS
    gasp = lambda t: add(CHEEKS, {'Hip': (0, 0, 2 * S(TAU * 3 * t), 0, .05 * abs(S(TAU * 3 * t)), 0)}); crawl = lambda t: add(CRAWL, {'ArmR': (-22 * S(TAU * 1.6 * t), 0, 0), 'ArmL': (22 * S(TAU * 1.6 * t), 0, 0)})
    M.clips = dict(idle=(7, False, track((0, wave), (2.5, wave), (3, idle), (6.4, idle), (7, CHEEKS))), action=(5, True, gasp), payoffA=(10, False, track((0, gasp), (.4, cheer), (1.8, cheer), (2.8, hug), (6, hug), (6.6, cheer), (10, cheer))), payoffB=(10, False, track((0, gasp), (1, gasp), (2.4, crawl), (10, crawl))))
    return M


def hero():                                                    # Captain Oops: big chest, small mask, very long cape, one boot untied
    M = person('Hero', 'f2b98c', '2f63e8', '2f63e8', 'e8342f', glove='e8342f', buff=1.22, plain=True); Y = GOLD
    M.b(-.8, .8, 1.5, 1.8, -.5, .5, 'e8342f', 'Hip'); M.b(-.84, .84, 1.74, 1.92, -.53, .53, Y, 'Hip'); M.b(-.2, .2, 1.7, 1.96, -.6, -.5, 'fff0a8', 'Hip', 'S')
    for w, y in ((.52, 2.92), (.42, 2.72), (.28, 2.52), (.14, 2.34)): M.b(-w, w, y - .1, y + .11, -.62, -.52, Y, 'Torso')           # badge with an exclamation mark (oops)
    M.b(-.07, .07, 2.68, 2.98, -.68, -.6, 'e8342f', 'Torso', 'S'); M.b(-.07, .07, 2.5, 2.6, -.68, -.6, 'e8342f', 'Torso', 'S')
    M.m(M.aw - .02, M.aw + .47, 1.86, 2.05, -.3, .3, Y, on='Fore%'); M.m(.02, .76, .62, .86, -.4, .4, Y, on='Shin%'); M.m(.6, 1.0, 3.05, 3.3, -.5, .5, 'e8342f', on='Torso')
    M.bone('Cape', (0, 3.2, .56), 'Torso'); M.bone('Cape2', (0, 1.8, .7), 'Cape'); M.b(-.95, .95, 1.75, 3.28, .56, .7, 'e8342f', 'Cape'); M.b(-1.1, 1.1, .7, 1.85, .6, .74, 'c22824', 'Cape2'); M.b(-1.2, 1.2, .35, .75, .62, .76, 'c22824', 'Cape2'); M.b(-1.2, 1.2, .3, .42, .61, .77, Y, 'Cape2')
    hair(M, 'side', '1f1a2e'); M.b(-.2, .1, 4.95, 5.25, -.8, -.45, '34304a', 'Head'); M.b(-.78, .78, 3.74, 4.28, -.7, .3, 'e8342f', 'Head', 'S'); face(M, '1f1a2e', 'happy', 'grin', blush=False, eye=None)
    M.m(.18, .46, 3.82, 4.18, -.74, -.68, WHITE, on='Head', mat='S'); M.m(.2, .34, 3.86, 4.1, -.77, -.72, INK, on='Head', mat='S'); M.b(-.5, .5, 3.28, 3.36, -.74, -.6, shade('f2b98c', .85), 'Head')
    fists = {**both(Arm=(0, 0, 34), Fore=(0, 0, -62), Leg=(0, 0, 8)), 'Torso': (5, 0, 0), 'Head': (6, 0, 0), 'Cape': (-8, 0, 0), 'Cape2': (-8, 0, 0)}; M.rest = fists
    flut = lambda t, a=30: {'Cape': (-a + 6 * S(TAU * 2 * t), 0, 4 * S(TAU * t)), 'Cape2': (-a * .5 + 14 * S(TAU * 2 * t - 1), 0, 0)}
    dash = lambda t: add(run(t), flut(t, 48)); squash = lambda t: add({**both(Arm=(158, 0, 34), Fore=(0, 0, 0))}, {k: v for k, v in run(t, 3).items() if k[:3] in ('Leg', 'Shi')}, {'Hip': (0, 0, 5 * S(TAU * 3 * t)), 'Head': (0, 40, 8 * S(TAU * 2 * t))}, flut(t, 20))
    dizzy = lambda t: {**STAND, 'Hip': (6 * S(TAU * .8 * t), 0, 10 * C(TAU * .8 * t)), 'Head': (8 * C(TAU * .8 * t), 0, 14 * S(TAU * .8 * t)), 'ArmR': (0, 0, 50), 'ArmL': (0, 0, -50), **flut(t, 10)}
    fly = lambda t: add(FLY, flut(t, 26)); plank = lambda t: add(PLANK, {'LegR': (14 * S(TAU * 1.5 * t), 0, 0), 'LegL': (-14 * S(TAU * 1.5 * t), 0, 0), 'Cape': (-4, 0, 0), 'ForeR': (0, 0, 0)})
    M.clips = dict(idle=(5, False, track((0, dash), (5, dash))), action=(7, False, track((0, dash), (.8, squash), (7, squash))), payoffA=(9, False, track((0, squash), (.7, dizzy), (1.3, fists), (1.9, fly), (9, fly))), payoffB=(9, False, track((0, squash), (1.2, FLY), (2, PLANK), (3.2, plank), (9, plank))), Idle=(3, True, lambda t: add(fists, {'Torso': (2 * S(TAU * t / 3), 0, 0), 'Cape2': (5 * S(TAU * t / 1.5), 0, 0)})))
    return M


def chef():
    M = person('Chef', 'ffc99b', 'fbfbf6', '4a5568', '2a1d1a'); M.b(-.62, .62, 1.2, 2.9, -.54, -.44, 'e8453c', 'Torso'); M.b(-.84, .84, 1.9, 2.05, -.5, .5, 'c2322b', 'Torso'); M.m(.2, .32, 2.95, 3.02, -.5, -.42, INK, on='Torso', mat='S'); M.b(-.5, .5, 3.08, 3.3, -.5, .4, 'e8453c', 'Torso')
    M.bone('Hat', (0, 4.5, 0), 'Head'); M.b(-.8, .8, 4.4, 4.8, -.72, .68, WHITE, 'Hat'); M.b(-.92, .92, 4.8, 5.5, -.84, .8, 'f6f4ee', 'Hat'); M.b(-.7, .7, 5.45, 5.72, -.6, .56, WHITE, 'Hat'); M.m(.5, 1.02, 4.95, 5.35, -.5, .5, 'ebe8df', on='Hat')
    M.b(-.76, .76, 3.75, 4.42, .4, .68, '3a251c', 'Head'); face(M, '3a251c', 'angry', 'open', nose='f0a878'); mustache(M, '3a251c'); M.m(.46, .6, 3.76, 4.0, -.78, -.66, '3a251c', on='Head')
    x = 1.02; M.b(x - .13, x + .13, .95, 1.55, -.13, .13, 'e0b070', 'ForeR'); M.b(x - .22, x + .22, -.2, 1.0, -.22, .22, 'f0c890', 'ForeR'); M.b(x - .11, x + .11, -.55, -.18, -.11, .11, 'e0b070', 'ForeR')          # rolling pin
    M.rest = {**STAND, 'ArmR': (150, 0, 10), 'ForeR': (24, 0, 0), 'ArmL': (30, 0, -30), 'ForeL': (70, 0, 0)}
    ice = lambda t: add({**both(Arm=(58, 0, -6), Fore=(34, 0, 0))}, {'ArmR': (8 * S(TAU * .8 * t), 0, 8 * C(TAU * .8 * t)), 'Head': (-10, 8 * S(TAU * .4 * t), 5 * S(TAU * .8 * t)), 'Hip': (0, 0, 3 * S(TAU * .8 * t))})
    rage = lambda t: add(angry(t), {'ArmR': (50 + 26 * S(TAU * 2.4 * t), 0, 6), 'Hat': (0, 0, 6 * S(TAU * 4.8 * t), 0, .08 * abs(S(TAU * 4.8 * t)), 0)}); chase = lambda t: add(run(t), {'ArmR': (170, 0, 0), 'ForeR': (-50 + 30 * S(TAU * 3 * t), 0, 0)})
    caked = lambda t: {**both(Arm=(30, 0, 52), Fore=(10, 0, 0), Leg=(18, 0, 6), Shin=(-30, 0, 0)), 'Hip': (0, 0, 3 * S(TAU * 1.5 * t), 0, -.12, 0), 'Hat': (0, 0, 0, 0, -1.1, 0), 'ForeR': (20 * S(TAU * 1.5 * t), 0, 0)}
    M.clips = dict(idle=(5, True, ice), action=(5, False, track((0, ice), (.5, cheer(.23)), (1, rage), (5, rage))), payoffA=(10, False, track((0, rage), (1, rage), (1.5, chase), (10, chase))), payoffB=(10, False, track((0, rage), (1.2, {**STAND, 'Head': (30, 0, 0)}), (1.9, {**STAND, 'Head': (30, 0, 0)}), (2.15, caked), (10, caked))))
    return M


# ------------------------------------------------------------------ the other moments: drivers, magician and the wider cast
def loops(M, idle_=None, action=None, **k):
    M.clips = dict(idle=idle_ or SHARED['Idle'], action=action or SHARED['Cheer'], **k); M.rest = M.clips['action'][2](.13) if not getattr(M, 'keep', None) else M.keep; return M


def driver_red():
    M = person('DriverRed', 'eda277', 'c8332f', '3a3f4d', '2a1d1a'); lapels(M, '9c2422', 'f4efe2'); M.b(-.82, .82, 1.68, 1.86, -.47, .47, '9c2422', 'Torso')
    M.b(-.8, .8, 4.36, 4.72, -.74, .7, '6e6a66', 'Head'); M.b(-.72, .72, 4.72, 4.88, -.6, .6, '86817b', 'Head'); M.b(-.74, .74, 4.36, 4.48, -1.08, -.7, '55514e', 'Head'); M.b(-.78, .78, 3.75, 4.4, .36, .68, '4a2c1b', 'Head')
    face(M, '4a2c1b', 'angry', 'grit', False, nose='e08f64'); mustache(M, '4a2c1b'); return loops(M, SHARED['Angry'], SHARED['Angry'])


def driver_blue():
    M = person('DriverBlue', 'ffcfa0', '2f7de0', '2356a8', WHITE, plain=True); M.b(-.05, .05, 1.8, 3.2, -.47, -.4, WHITE, 'Torso'); M.b(-.82, .82, 2.55, 2.75, -.46, .46, WHITE, 'Torso'); M.m(.72, .75, .9, 1.6, -.12, .12, WHITE, on='Leg%'); M.m(1.24, 1.27, 2.3, 3.1, -.12, .12, WHITE, on='Arm%')
    hair(M, 'spiky', 'f0b92e'); M.m(.72, 1.0, 3.6, 4.15, -.28, .3, 'ff4d5e', on='Head'); M.b(-.94, .94, 4.8, 4.94, -.1, .14, '2b2f3a', 'Head'); M.m(.82, .94, 4.1, 4.9, -.1, .14, '2b2f3a', on='Head'); face(M, 'b9821a', 'angry', 'open', False)
    fists = lambda t: {'ArmR': (70 + 18 * S(TAU * 2 * t), 0, -6), 'ForeR': (68, 0, 0), 'ArmL': (128 - 18 * S(TAU * 2 * t), 0, 6), 'ForeL': (40, 0, 0), 'Torso': (-6, 0, 0), 'LegR': (-10, 0, 0), 'LegL': (12, 0, 0)}
    return loops(M, (.5, True, fists), (.5, True, fists))


def performer():
    M = person('Performer', 'ffc99b', 'f7f3ea', '2b2440', '2a1d1a', glove=WHITE)
    for y in (1.95, 2.35, 2.75): M.b(-.82, .82, y, y + .18, -.45, .45, 'd8343c', 'Torso')
    M.m(.4, .84, 1.74, 3.22, -.52, .5, '6a35b8', on='Torso'); M.m(.36, .42, 1.74, 3.0, -.55, -.42, GOLD, on='Torso'); M.m(.06, .34, 2.92, 3.2, -.6, -.46, GOLD, on='Torso'); M.b(-.08, .08, 2.98, 3.14, -.64, -.46, 'd89a1c', 'Torso'); belt(M, GOLD, 'd89a1c')
    for y in (2.0, 2.24): M.m(.81, 1.23, y, y + .1, -.24, .24, 'd8343c', on='Fore%')
    M.b(.97, 1.07, .55, 1.6, -.05, .05, INK, 'ForeR', 'S'); M.b(.95, 1.09, .38, .56, -.07, .07, WHITE, 'ForeR', 'S')
    hair(M, 'balding', '3a251c'); M.b(-.12, .12, 4.6, 4.82, -.2, .1, '3a251c', 'Head'); M.b(-.04, .2, 4.8, 4.98, -.24, .02, '3a251c', 'Head'); face(M, '3a251c', 'happy', 'grin'); mustache(M, '3a251c')
    tada = lambda t: {'ArmR': (20, 0, 118 + 6 * S(TAU * t)), 'ArmL': (20, 0, -118 - 6 * S(TAU * t)), 'LegR': (0, 0, 10), 'LegL': (0, 0, -10), 'Torso': (6, 0, 0), 'Head': (6, 0, 6 * S(TAU * t))}
    M.keep = tada(0); return loops(M, (1, True, tada), SHARED['Run'])


ALL = [office_worker, proposer, partner, hero, chef, driver_red, driver_blue, performer]
