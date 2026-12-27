"""Creatures, machines and props of the moments. Boneless props stand on y = 0; props with a bone may reach below it (they rise out of the ground).
Which side faces the actors follows the paths in src/shared/Config (Atm looks to -x, Machine and Cabinet look to +z)."""
from kit import *
from people import INK, WHITE, GOLD, S, C, TAU
from bld import star
from town import octo
import critters, vehicles
from vehicles import wheels
ALL = []
w = lambda f, t, p=0: S(TAU * f * t + p)
def reg(fn): ALL.append(fn); return fn
def prop(name, stud='fine'):
    def deco(fn):
        def make(): M = Model(name, stud); r = fn(M); return M
        make.__name__ = name; ALL.append(make); return make
    return deco
def loops(M, idle, action=None, a=None, b=None, L=2):
    action = action or idle; g = lambda f: f if isinstance(f, tuple) else (L, True, f); M.clips = dict(idle=g(idle), action=g(action), payoffA=g(a or action), payoffB=g(b or idle)); M.rest = g(action)[2](.2)
def recolor(make, name, cols, k=1):
    def build():
        M = make(); M.name = name; M.k = k
        for p in M.parts: p['col'] = cols.get(p['col'].lower(), p['col'])
        return M
    build.__name__ = name; ALL.append(build)
def eye(M, x, y, z, r, on, iris=INK):                          # white block, dark pupil, shine; both sides
    for s in (1, -1): M.b((x - r) * s, (x + r) * s, y - r, y + r, z - .05, z + .05, WHITE, on, 'S'); M.b((x - r * .9) * s, (x + r * .35) * s, y - r * .8, y + r * .7, z - .1, z, iris, on, 'S'); M.b(x * s - r * .45, x * s + r * .05, y + r * .15, y + r * .6, z - .14, z - .08, WHITE, on, 'S')
def lump(M, x, y, z, a, b, c, col, on=None, **k): M.b(x - a, x + a, y - b, y + b, z - c * .7, z + c * .7, col, on, **k); M.b(x - a * .7, x + a * .7, y - b, y + b, z - c, z + c, col, on, **k); M.b(x - a * .72, x + a * .72, y - b * 1.25, y + b * 1.25, z - c * .72, z + c * .72, col, on, **k)


# ------------------------------------------------------------------ four-legged monsters
def beast(name, col, belly, dark, k=1, horn='ffe9c0', spikes='ffb52e', wings=None, big=1.0, moss=None, fang=True, idle=1.2):
    M = Model(name, 'fine' if k < 2 else 'big'); M.k = k; L = shade(col, 1.18)
    M.bone('Body', (0, 1.6, 0)); M.bone('Neck', (0, 2.3, -1.3), 'Body'); M.bone('Head', (0, 3.4, -1.9), 'Neck'); M.bone('Jaw', (0, 3.1, -2.1), 'Head'); M.bone('Tail', (0, 1.8, 1.5), 'Body'); M.bone('Tail2', (0, 1.8, 2.8), 'Tail')
    M.b(-1.0, 1.0, 1.0, 2.6, -1.5, 1.6, col, 'Body'); M.b(-.8, .8, 2.5, 2.85, -1.2, 1.3, L, 'Body'); M.b(-.72, .72, .82, 1.1, -1.4, 1.4, belly, 'Body'); M.b(-.7, .7, 1.1, 2.3, -1.66, -1.45, belly, 'Body')
    for i, z in enumerate((-.9, -.1, .7)): M.b(-.14, .14, 2.8, 3.35 - .08 * i, z - .22, z + .22, spikes, 'Body')
    M.b(-.55, .55, 2.0, 3.5, -2.0, -1.2, col, 'Neck'); M.b(-.4, .4, 2.0, 3.2, -2.12, -1.95, belly, 'Neck'); M.b(-.12, .12, 3.0, 3.5, -1.3, -.95, spikes, 'Neck')
    H = 'Head'; g = big; M.b(-.85 * g, .85 * g, 3.2, 3.2 + 1.3 * g, -2.9, -1.6, col, H); M.b(-.6 * g, .6 * g, 3.1, 3.75, -3.8, -2.8, L, H); M.b(-.7 * g, .7 * g, 3.2 + 1.25 * g, 3.32 + 1.3 * g, -2.7, -1.75, L, H); M.m(.18, .36, 3.62, 3.82, -3.86, -3.76, dark, on=H, mat='S')
    eye(M, .46 * g, 3.95 * 1 + .1 * (g - 1), -2.93, .26 * g, H)
    for s, n in ((1, 'R'), (-1, 'L')):
        M.joint('Bw' + n, (.46 * s, 4.3, -2.95), rz=(18 if fang else -10) * s, parent=H); M.b(.12 * s, .82 * s, 4.26 + .3 * (g - 1), 4.44 + .3 * (g - 1), -3.06, -2.85, dark, 'Bw' + n)
        M.b(.45 * s, .8 * s, 3.2 + 1.25 * g, 3.7 + 1.25 * g, -2.1, -1.75, horn, H); M.b(.55 * s, .8 * s, 3.65 + 1.25 * g, 4.05 + 1.25 * g, -1.95, -1.6, horn, H); M.b(.82 * s * g, 1.2 * s * g, 3.7, 4.05, -2.1, -1.8, dark, H)
        if fang: M.b(.3 * s, .46 * s, 2.85, 3.14, -3.72, -3.56, WHITE, H, 'S')
        for z, f in ((-1.0, 'F'), (1.1, 'B')):
            j = 'Leg' + f + n; M.bone(j, (.85 * s, 1.5, z)); M.b(.55 * s, 1.2 * s, .35, 1.7, z - .42, z + .42, col, j); M.b(.5 * s, 1.26 * s, 0, .45, z - .66, z + .46, dark, j); [M.b((.56 + i * .24) * s, (.7 + i * .24) * s, 0, .2, z - .82, z - .62, horn, j) for i in range(3)]
    M.b(-.55 * g, .55 * g, 2.86, 3.14, -3.66, -2.1, belly, 'Jaw'); M.b(-.4, .4, 3.1, 3.2, -3.5, -2.4, 'e8536a', 'Jaw', 'S')
    M.b(-.55, .55, 1.4, 2.2, 1.4, 2.9, col, 'Tail'); M.b(-.35, .35, 1.55, 2.05, 2.8, 4.2, L, 'Tail2'); M.b(-.12, .12, 2.1, 2.6, 2.0, 2.4, spikes, 'Tail'); M.b(-.5, .5, 1.6, 2.0, 4.1, 4.5, spikes, 'Tail2')
    if moss:
        for x, y, z, a in ((-.5, 2.95, -.6, .4), (.4, 2.98, .3, .5), (-.3, 2.95, 1.1, .35)): M.b(x - a, x + a, y - .12, y + .12, z - a, z + a, moss, 'Body'); 
        for x, z in ((.9, -.4), (-.95, .6), (.8, .9)): M.b(x - .07, x + .07, 1.0, 2.5, z - .3, z + .3, moss, 'Body')
        M.b(-.5, .4, 3.3 + 1.25 * g, 3.55 + 1.25 * g, -2.6, -2.0, moss, H); M.b(-.1, .1, 3.5 + 1.25 * g, 3.9 + 1.25 * g, -2.4, -2.2, 'ff9ed0', H)
    walk = lambda t, f=1.2, a=26: {'LegFR': (a * w(f, t), 0, 0), 'LegBL': (a * w(f, t), 0, 0), 'LegFL': (-a * w(f, t), 0, 0), 'LegBR': (-a * w(f, t), 0, 0), 'Tail': (0, 14 * w(f, t), 0), 'Tail2': (0, 20 * w(f, t, -1), 0), 'Neck': (3 * w(2 * f, t), 0, 0), 'Jaw': (4, 0, 0), 'Body': (0, 0, 2 * w(f, t))}
    if wings:
        for s, n in ((1, 'R'), (-1, 'L')):
            M.bone('Wing' + n, (.9 * s, 2.6, -.4), 'Body'); M.bone('Tip' + n, (3.0 * s, 2.7, -.4), 'Wing' + n)
            M.b(.85 * s, 3.05 * s, 2.55, 2.85, -.75, -.4, col, 'Wing' + n); M.b(3.0 * s, 5.4 * s, 2.58, 2.82, -.7, -.42, col, 'Tip' + n); M.b(2.9 * s, 3.2 * s, 2.7, 3.2, -1.0, -.4, horn, 'Tip' + n)
            for i, d in enumerate((1.9, 2.2, 1.9)): M.b((.9 + i * .7) * s, (1.6 + i * .7) * s, 2.62, 2.74, -.45, d, wings if i % 2 else shade(wings, .9), 'Wing' + n)
            for i, d in enumerate((1.6, 1.1, .5)): M.b((3.05 + i * .76) * s, (3.8 + i * .76) * s, 2.63, 2.73, -.45, d, wings if i % 2 else shade(wings, .9), 'Tip' + n)
        fly = lambda t, f=1.0, a=34: {**{'Wing' + n: (0, 0, s * (6 + a * w(f, t))) for s, n in ((1, 'R'), (-1, 'L'))}, **{'Tip' + n: (0, 0, s * (-8 + a * .9 * w(f, t, -1))) for s, n in ((1, 'R'), (-1, 'L'))}, **{'Leg' + x: (-46, 0, 0) for x in ('FR', 'FL', 'BR', 'BL')}, 'Tail': (8 * w(f, t), 10 * w(f / 2, t), 0), 'Tail2': (12 * w(f, t, -1), 14 * w(f / 2, t, -1), 0), 'Neck': (-10, 0, 0), 'Body': (0, 0, 0, 0, -.25 * w(f, t), 0)}
        roar = lambda t: add(fly(t, 1.5, 26), {'Neck': (16 + 8 * w(.5, t), 0, 0), 'Head': (6, 14 * w(1, t), 0), 'Jaw': (-26 - 6 * w(4, t), 0, 0)}); loops(M, fly, roar, fly, lambda t: add(roar(t), {'Head': (0, 0, 10 * w(1, t))}))
    else:
        sneeze = lambda t: add(walk(t, .5, 6), {'Neck': (22 * w(.5, t), 0, 0), 'Head': (18 * w(.5, t), 0, 3 * w(6, t)), 'Jaw': (-20 - 12 * w(.5, t), 0, 0)}); joy = lambda t: add(walk(t, 1, 14), {'Tail': (0, 24 * w(2, t), 0), 'Head': (10, 0, 12 * w(1, t)), 'Jaw': (-14, 0, 0)})
        loops(M, lambda t: walk(t, idle), sneeze if moss else walk, joy, lambda t: add(joy(t), {'Jaw': (6, 0, 0)}), L=2 if idle == 1 else 1 / idle * 2 if not moss else 2)
    return M
reg(lambda: beast('Dragon', '46a85a', 'ffe08a', '2f7a45', 3.4, wings='ffb052', spikes='ff8a3c', big=1.05))
reg(lambda: beast('SwampBeast', '6a9450', 'c8d890', '4a6b38', 2.5, moss='3f7f4a', spikes='a88a50', idle=1))
reg(lambda: beast('MonsterReunion_Parent', '5aa858', 'd8f0a0', '3a7a44', 2.7, spikes='ffd23c', big=1.1, fang=False, idle=1))
reg(lambda: beast('Baby', '9ae07a', 'f4ffd0', '6ab85a', .62, spikes='ff8ac0', big=1.4, fang=False, idle=2))


@reg
def mech():                                                    # war robot, five storeys: gold visor, shoulder pods, big fists
    M = Model('Mech', 'big'); M.k = 3.9; W, D, K, R, Y = 'd8dfea', '8b97aa', '39415a', 'e8453c', 'ffc42e'
    M.bone('Hip', (0, 2.6, 0)); M.bone('Torso', (0, 2.8, 0), 'Hip'); M.bone('Head', (0, 4.9, 0), 'Torso')
    M.b(-.9, .9, 2.2, 2.9, -.6, .6, K, 'Hip'); M.b(-.35, .35, 1.9, 2.5, -.75, -.5, Y, 'Hip')
    M.b(-1.3, 1.3, 3.2, 4.8, -.85, .8, W, 'Torso'); M.b(-.9, .9, 2.8, 3.3, -.6, .6, K, 'Torso'); M.b(-1.0, 1.0, 3.5, 4.6, -1.05, -.8, 'f2f5fa', 'Torso'); star(M, 0, 4.05, -1.12, .5, R); M.m(1.0, 1.32, 3.3, 4.7, -.95, -.5, R, on='Torso'); M.m(.3, .9, 3.0, 4.6, .8, 1.4, D, on='Torso'); M.m(.4, .8, 2.7, 3.1, .9, 1.3, 'ff9a3c', on='Torso', mat='N')
    M.b(-.55, .55, 4.8, 5.7, -.55, .5, W, 'Head'); M.b(-.45, .45, 5.15, 5.42, -.64, -.5, Y, 'Head', 'N'); M.b(-.3, .3, 4.85, 5.1, -.68, -.5, D, 'Head'); M.b(-.1, .1, 5.6, 6.2, -.6, .3, R, 'Head')
    for s, n in ((1, 'R'), (-1, 'L')):
        M.joint('Hn' + n, (.3 * s, 5.6, -.5), rz=-30 * s, parent='Head'); M.b(.2 * s, .34 * s, 5.5, 6.4, -.62, -.5, Y, 'Hn' + n)
        M.bone('Arm' + n, (1.7 * s, 4.5, 0), 'Torso'); M.bone('Fore' + n, (1.85 * s, 3.4, 0), 'Arm' + n); M.bone('Leg' + n, (.6 * s, 2.4, 0), 'Hip'); M.bone('Shin' + n, (.65 * s, 1.4, 0), 'Leg' + n)
        M.b(1.25 * s, 2.5 * s, 4.1, 5.1, -.75, .75, R, 'Arm' + n); M.b(1.35 * s, 2.4 * s, 5.05, 5.25, -.6, .6, shade(R, 1.15), 'Arm' + n); M.b(1.55 * s, 2.15 * s, 3.2, 4.2, -.35, .35, K, 'Arm' + n)
        M.b(1.35 * s, 2.4 * s, 2.1, 3.5, -.55, .55, W, 'Fore' + n); M.b(1.3 * s, 2.45 * s, 2.7, 2.95, -.6, .6, Y, 'Fore' + n); M.b(1.4 * s, 2.35 * s, 1.3, 2.2, -.6, .5, K, 'Fore' + n); [M.b((1.42 + i * .32) * s, (1.68 + i * .32) * s, 1.3, 1.8, -.74, -.56, D, 'Fore' + n) for i in range(3)]
        M.b(.3 * s, 1.0 * s, 1.2, 2.4, -.4, .4, D, 'Leg' + n); M.b(.2 * s, 1.15 * s, .4, 1.6, -.5, .55, W, 'Shin' + n); M.b(.35 * s, 1.0 * s, 1.2, 1.75, -.66, -.45, Y, 'Shin' + n); M.b(.12 * s, 1.25 * s, 0, .55, -.95, .7, R, 'Shin' + n); M.b(.1 * s, 1.27 * s, 0, .14, -.98, .72, K, 'Shin' + n)
    walk = lambda t: {'LegR': (24 * w(.5, t), 0, 0), 'LegL': (-24 * w(.5, t), 0, 0), 'ShinR': (-20 * max(0, w(.5, t, 1.57)), 0, 0), 'ShinL': (-20 * max(0, w(.5, t, -1.57)), 0, 0), 'ArmR': (-20 * w(.5, t), 0, 6), 'ArmL': (20 * w(.5, t), 0, -6), 'ForeR': (24, 0, 0), 'ForeL': (24, 0, 0), 'Torso': (0, -8 * w(.5, t), 0), 'Hip': (0, 0, 0, 0, .3 * abs(w(.5, t, 1.57)), 0)}
    box = lambda t: {'ArmR': (70 + 34 * w(1, t), 0, 0), 'ForeR': (54 - 50 * w(1, t), 0, 0), 'ArmL': (70 - 34 * w(1, t), 0, 0), 'ForeL': (54 + 50 * w(1, t), 0, 0), 'Torso': (-8, 18 * w(1, t), 0), 'LegR': (18, 0, 6), 'LegL': (-16, 0, -6)}
    win = lambda t: {'ArmR': (165, 0, 16 + 6 * w(1, t)), 'ArmL': (165, 0, -16 - 6 * w(1, t)), 'Head': (8, 10 * w(.5, t), 0), 'LegR': (0, 0, 8), 'LegL': (0, 0, -8)}
    loops(M, walk, box, win, lambda t: {'ArmR': (20, 0, 40), 'ForeR': (80, 0, 0), 'ArmL': (20, 0, -40), 'ForeL': (80, 0, 0), 'Head': (-6, 0, 12 * w(.5, t)), 'Torso': (-6, 0, 0)}); return M


@reg
def whale():
    M = Model('Whale', 'big'); M.k = 3.3; B, D, L, Y = '5a86dc', '3f66b8', 'e4efff', 'ffe58a'
    M.bone('Body', (0, 2.5, 0)); M.bone('Tail', (0, 2.6, 3.2), 'Body'); M.bone('Fluke', (0, 2.8, 5.6), 'Tail')
    for x, y0, y1, z0, z1, c in ((2.2, 1.7, 3.7, -3.2, 1.8, B), (2.0, 1.4, 4.2, -3.7, 2.4, B), (1.7, 1.3, 4.6, -3.2, 1.9, shade(B, 1.08)), (1.2, 1.3, 4.9, -2.6, 1.2, shade(B, 1.16)), (1.75, 1.6, 3.7, -4.3, 3.0, B), (1.3, 1.7, 3.3, -4.7, 3.5, B), (1.95, .9, 1.8, -3.6, 1.9, L), (1.6, .6, 1.6, -4.1, 1.6, L), (1.2, .8, 1.7, -4.6, 2.2, L)): M.b(-x, x, y0, y1, z0, z1, c, 'Body')
    for i in range(5): M.b(-1.4 + i * .62, -1.14 + i * .62, .5, .66, -3.8, 1.4, 'b8cdf0', 'Body')
    M.b(-1.2, 1.2, 1.7, 1.84, -4.78, -4.6, D, 'Body', 'S'); M.m(1.2, 1.7, 1.8, 1.95, -4.4, -4.2, D, on='Body', mat='S')
    for s, n in ((1, 'R'), (-1, 'L')):
        M.b(2.18 * s, 2.3 * s, 2.1, 2.9, -3.3, -2.5, WHITE, 'Body', 'S'); M.b(2.28 * s, 2.36 * s, 2.15, 2.75, -3.25, -2.7, INK, 'Body', 'S'); M.b(2.34 * s, 2.42 * s, 2.5, 2.7, -3.2, -3.0, WHITE, 'Body', 'S'); M.b(2.2 * s, 2.3 * s, 1.7, 1.9, -2.9, -2.3, 'ff9ec0', 'Body', 'S')
        M.bone('Fin' + n, (2.1 * s, 1.6, -1.4), 'Body'); M.b(2.0 * s, 3.4 * s, 1.4, 1.75, -2.0, -.6, D, 'Fin' + n); M.b(3.3 * s, 4.4 * s, 1.42, 1.7, -1.5, 0, D, 'Fin' + n)
        M.b(.2 * s, 1.7 * s, 2.65, 2.95, 5.4, 6.6, D, 'Fluke'); M.b(1.5 * s, 2.7 * s, 2.67, 2.93, 6.0, 7.2, D, 'Fluke')
    for x, y, z in ((1.45, 4.62, -1), (-1.4, 4.62, .4), (.3, 4.92, .8), (-.7, 4.92, -1.6), (1.4, 4.62, 1.3), (-1.85, 4.22, -2.6), (1.8, 4.22, -2.9)): M.b(x - .16, x + .16, y - .1, y + .1, z - .16, z + .16, Y, 'Body', 'N')
    M.b(-1.2, 1.2, 1.7, 3.6, 3.2, 4.6, B, 'Tail'); M.b(-.75, .75, 2.1, 3.3, 4.5, 5.8, D, 'Tail'); M.b(-.45, .45, 2.5, 3.1, 5.6, 6.2, D, 'Fluke')
    M.b(-.4, .4, 4.85, 5.0, -2.2, -1.5, D, 'Body')
    swim = lambda t, a=1: {'Body': (3 * a * w(.25, t), 0, 2 * w(.25, t)), 'Tail': (10 * a * w(.25, t, -.8), 0, 0), 'Fluke': (18 * a * w(.25, t, -1.6), 0, 0), 'FinR': (0, 0, -14 - 14 * w(.25, t)), 'FinL': (0, 0, 14 + 14 * w(.25, t))}
    loops(M, swim, lambda t: swim(t, 1.3), lambda t: swim(t, 2), swim, L=4); return M


def pigeon(name, c, h):
    def make():
        M = Model(name); D = shade(c, .7)
        M.b(-.32, .32, .3, .85, -.5, .5, c); M.b(-.24, .24, .4, .7, .5, .95, D); M.m(.08, .16, 0, .32, -.04, .06, 'ff8a5a'); M.m(.04, .22, 0, .06, -.2, .1, 'ff8a5a')
        M.bone('Head', (0, .8, -.4)); M.b(-.2, .2, .7, 1.05, -.6, -.25, h, 'Head'); M.b(-.25, .25, 1.0, 1.45, -.72, -.22, D, 'Head'); M.b(-.1, .1, 1.1, 1.22, -.95, -.7, 'ffc42e', 'Head'); M.b(-.12, .12, 1.2, 1.28, -.86, -.7, WHITE, 'Head'); M.m(.23, .29, 1.18, 1.36, -.62, -.44, 'ff8a3c', on='Head', mat='S'); M.m(.26, .31, 1.22, 1.32, -.58, -.48, INK, on='Head', mat='S')
        for s, n in ((1, 'R'), (-1, 'L')): M.bone('Wing' + n, (.3 * s, .8, 0)); M.b(.28 * s, .95 * s, .74, .86, -.4, .5, shade(c, 1.15), 'Wing' + n); M.b(.9 * s, 1.35 * s, .75, .85, -.3, .35, D, 'Wing' + n)
        flap = lambda t: {'WingR': (0, 0, 10 + 50 * w(4, t)), 'WingL': (0, 0, -10 - 50 * w(4, t)), 'Head': (6 * w(4, t), 0, 0)}; peck = lambda t: {'WingR': (0, 0, -78), 'WingL': (0, 0, 78), 'Head': (-50 * max(0, w(1.5, t)), 14 * w(.5, t), 0)}
        loops(M, flap, peck, flap, peck); M.clips['Fly'] = (1, True, flap); M.clips['Idle'] = (2, True, peck); M.k = 1.1; return M
    make.__name__ = name; ALL.append(make)
pigeon('Pigeon', '9a9fb5', '5aa890'); pigeon('Pigeon2', '7a7f95', '8a6ab8'); pigeon('Pigeon3', 'c4c8d6', '5aa890')
recolor(critters.seagull, 'GullA', {}); recolor(critters.seagull, 'GullB', {'9aa7b8': 'b8ab98', 'fbfbf6': 'efeadf', 'dfe5ec': 'd8d0c2'})
recolor(critters.dog, 'Puppy', {}, .6); recolor(critters.dog, 'Puppy2', {'fff4e0': '7a5a48', 'f3dfc0': 'd8b898', 'a8622f': '4a3428', 'e8343c': '3fa0e8'}, .6); recolor(critters.dog, 'Puppy3', {'fff4e0': 'f7f7f2', 'a8622f': '3a3f4d', 'e8343c': 'ffc42e'}, .6)
recolor(vehicles.car_blue, 'RunawayCar', {'2f7de0': 'ff8a3c', '6db0ff': 'ffb27a', '1f56a6': 'c25f1c'})


@reg
def goose():
    M = Model('Goose'); W, O = 'fbfaf2', 'ff9a1f'; M.b(-.6, .6, .6, 1.5, -.8, .9, W); M.b(-.45, .45, .45, .65, -.6, .7, 'e6e3d6'); M.b(-.35, .35, 1.0, 1.6, .8, 1.35, W); M.k = 1.15
    M.bone('Neck', (0, 1.4, -.6)); M.bone('Head', (0, 2.8, -.75), 'Neck'); M.bone('Jaw', (0, 2.85, -1.1), 'Head'); M.b(-.24, .24, 1.2, 2.8, -1.0, -.5, W, 'Neck'); M.b(-.36, .36, 2.7, 3.35, -1.2, -.45, W, 'Head'); M.b(-.22, .22, 2.92, 3.12, -1.75, -1.18, O, 'Head'); M.b(-.2, .2, 2.78, 2.92, -1.65, -1.1, 'e07a10', 'Jaw'); M.b(-.12, .12, 3.1, 3.24, -1.35, -1.15, O, 'Head')
    M.m(.34, .4, 3.0, 3.22, -1.05, -.82, INK, on='Head', mat='S'); M.m(.37, .43, 3.12, 3.2, -1.03, -.94, WHITE, on='Head', mat='S')
    for s, n in ((1, 'R'), (-1, 'L')): M.joint('B' + n, (.3 * s, 3.3, -1.1), rz=24 * s, parent='Head'); M.b(.06 * s, .42 * s, 3.26, 3.36, -1.26, -1.1, INK, 'B' + n, 'S'); M.bone('Wing' + n, (.6 * s, 1.4, -.3)); M.b(.56 * s, .76 * s, .75, 1.5, -.55, .8, 'eeeadc', 'Wing' + n); M.b(.58 * s, .74 * s, .8, 1.2, .75, 1.2, 'dad5c4', 'Wing' + n); M.bone('Leg' + n, (.28 * s, .6, 0)); M.b(.2 * s, .36 * s, .1, .62, -.08, .08, O, 'Leg' + n); M.b(.08 * s, .48 * s, 0, .12, -.5, .14, O, 'Leg' + n)
    walk = lambda t: {'LegR': (34 * w(2, t), 0, 0), 'LegL': (-34 * w(2, t), 0, 0), 'Neck': (8 * w(4, t), 0, 0)}; honk = lambda t: {'WingR': (0, 0, 60 + 34 * w(3, t)), 'WingL': (0, 0, -60 - 34 * w(3, t)), 'Neck': (-16 + 6 * w(2, t), 0, 0), 'Jaw': (-20 - 16 * w(2, t), 0, 0), 'Head': (10, 16 * w(.5, t), 0)}
    loops(M, walk, honk, honk, walk); return M


@reg
def rabbit():
    M = Model('Rabbit'); W, P = 'fbfbf7', 'ffb0c4'; M.b(-.5, .5, .1, 1.1, -.4, .5, W); M.b(-.34, .34, .2, .9, -.48, -.38, 'fff1ec'); M.b(-.22, .22, .2, .6, .45, .8, WHITE); M.m(.14, .5, 0, .2, -.7, .3, W); M.b(-.5, .5, .95, 1.1, -.44, .44, 'e8343c')
    M.bone('Head', (0, 1.1, 0)); M.b(-.56, .56, 1.05, 1.95, -.5, .42, W, 'Head'); M.b(-.2, .2, 1.15, 1.42, -.62, -.48, WHITE, 'Head'); M.b(-.08, .08, 1.36, 1.46, -.67, -.6, 'ff7d9a', 'Head', 'S'); M.b(-.1, .1, 1.04, 1.18, -.6, -.52, WHITE, 'Head', 'S'); eye(M, .32, 1.6, -.51, .14, 'Head')
    for s, n in ((1, 'R'), (-1, 'L')): M.bone('Ear' + n, (.28 * s, 1.9, 0), 'Head'); M.b(.12 * s, .44 * s, 1.85, 3.0, -.1, .12, W, 'Ear' + n); M.b(.19 * s, .37 * s, 2.0, 2.85, -.14, -.08, P, 'Ear' + n, 'S'); M.bone('Arm' + n, (.5 * s, .85, -.1)); M.b(.42 * s, .68 * s, .35, .95, -.3, .02, W, 'Arm' + n)
    f = lambda t: {'EarR': (0, 0, -8 + 10 * w(1, t)), 'EarL': (0, 0, 8 + 10 * w(1, t, 1)), 'Head': (0, 10 * w(.5, t), 0), 'ArmR': (30 + 10 * w(2, t), 0, 0), 'ArmL': (30 - 10 * w(2, t), 0, 0)}
    loops(M, f, lambda t: add(f(t), {'EarR': (-40, 0, 0), 'EarL': (-40, 0, 0), 'ArmR': (110, 0, 20), 'ArmL': (110, 0, -20)})); return M


@reg
def slime():
    M = Model('Slime', 'big'); G, D = '7ee858', '52b83a'; M.bone('Body', (0, 0, 0)); M.bone('Top', (0, 2.2, 0), 'Body')
    lump(M, 0, 1.2, 0, 3.0, 1.2, 2.7, G, 'Body', tr=.12); M.b(-3.4, 3.4, 0, .5, -2.4, 2.4, D, 'Body'); M.b(-2.4, 2.4, 0, .5, -3.1, 3.1, D, 'Body'); lump(M, 0, 3.0, 0, 2.3, 1.1, 2.1, G, 'Top', tr=.12); M.b(-1.2, 1.2, 4.3, 4.7, -1.1, 1.1, shade(G, 1.15), 'Top'); M.b(-1.7, -1.0, 3.9, 4.45, -1.6, -.9, 'd8ffc0', 'Top')
    eye(M, .85, 3.0, -2.15, .52, 'Top'); M.b(-.6, .6, 1.95, 2.35, -2.2, -2.05, '2f5a24', 'Top', 'S'); M.b(-.35, .35, 1.95, 2.1, -2.25, -2.1, 'ff7d8a', 'Top', 'S'); M.m(1.45, 1.95, 2.3, 2.5, -2.16, -2.05, 'c8f08a', on='Top', mat='S')
    for x, y, z in ((1.6, 1.0, -2.76), (-1.9, 1.7, -2.0), (-.6, .9, -2.8), (2.2, 2.2, -1.6)): M.b(x - .22, x + .22, y - .22, y + .22, z - .1, z + .1, 'd8ffc0', 'Body', 'S')
    j = lambda t: {'Body': (0, 0, 3 * w(1.5, t)), 'Top': (4 * w(1.5, t, 1), 0, 7 * w(1.5, t, -.8), 0, .3 * w(1.5, t), 0)}; loops(M, j, lambda t: add(j(t), j(t))); return M
@reg
def pumpkin():
    M = Model('Pumpkin'); O, D, Y = 'ff8c1e', 'd96a10', 'ffe066'; M.bone('Body', (0, 0, 0))
    lump(M, 0, 1.6, 0, 1.7, 1.2, 1.6, O, 'Body'); [M.b(x - .12, x + .12, .4, 2.95, -1.66, 1.66, D, 'Body') for x in (-.75, .75)]; M.b(-.25, .25, 3.0, 3.6, -.25, .25, '5a8a3a', 'Body'); M.b(-.1, .6, 3.5, 3.75, -.2, .2, '5a8a3a', 'Body'); M.b(.2, 1.1, 3.02, 3.14, -.5, .3, '6fa845', 'Body')
    for s in (1, -1):
        for i in range(3): M.b((.28 + i * .12) * s, (.95 - i * .0) * s, 1.75 + i * .2, 1.96 + i * .2, -1.76, -1.6, Y, 'Body', 'N')
    for x, y in ((-.95, 1.2), (-.6, .95), (-.2, 1.05), (.2, .85), (.6, 1.05), (.95, 1.25)): M.b(x - .22, x + .22, y - .16, y + .16, -1.76, -1.6, Y, 'Body', 'N')
    M.m(.3, .8, 0, .5, -.9, .3, '5a8a3a', on='Body'); loops(M, lambda t: {}, lambda t: {'Body': (0, 0, 10 * w(1, t))}, lambda t: {'Body': (0, 0, 14 * w(2, t))}); return M
def drone(name, c):
    def make():
        M = Model(name); M.bone('Body', (0, .8, 0)); M.b(-.9, .9, .5, 1.3, -.9, .9, '2f3550', 'Body'); M.b(-.6, .6, 1.25, 1.55, -.6, .6, c, 'Body'); M.b(-.6, .6, .55, 1.2, -1.02, -.85, '14161f', 'Body', 'S'); M.b(-.3, .3, .68, 1.08, -1.1, -.98, 'ff4a5a', 'Body', 'N'); M.b(-.2, .0, .9, 1.04, -1.14, -1.06, WHITE, 'Body', 'S')
        for i, (x, z) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
            M.joint('A%d' % i, (0, 1, 0), ry=45 * x * z * 1, parent='Body'); M.b(min(.9 * x, 1.7 * x), max(.9 * x, 1.7 * x), 1.0, 1.16, z * 1.25 - .1, z * 1.25 + .1, '6b7390', 'Body'); r = 'R%d' % i; M.bone(r, (1.6 * x, 1.4, 1.25 * z), 'Body'); M.b(1.6 * x - .8, 1.6 * x + .8, 1.36, 1.44, 1.25 * z - .1, 1.25 * z + .1, 'c9d0e0', r, 'S'); M.b(1.6 * x - .12, 1.6 * x + .12, 1.1, 1.5, 1.25 * z - .12, 1.25 * z + .12, c, r)
        M.m(.45, .6, .1, .6, -.6, .6, '6b7390', on='Body'); f = lambda t: {**{'R%d' % i: (0, 360 * t * (4 if i % 2 else -4), 0) for i in range(4)}, 'Body': (-8, 0, 5 * w(1, t))}; loops(M, f, L=1); return M
    make.__name__ = name; ALL.append(make)
drone('DroneA', 'e8453c'); drone('DroneB', 'e8453c'); drone('DroneC', 'ffc42e')


# ------------------------------------------------------------------ things that come out of the ground or the sky
@prop('Gunk')
def gunk(M):
    M.bone('Body', (0, 0, 0)); G = '9ccf3f'; lump(M, 0, .8, 0, 1.5, .7, 1.4, G, 'Body'); M.b(-.7, .7, 1.5, 2.1, -.6, .6, shade(G, 1.15), 'Body'); eye(M, .4, 1.15, -1.42, .22, 'Body'); M.b(-.3, .3, .65, .8, -1.46, -1.36, '4a6b1f', 'Body', 'S'); [M.b(x - .16, x + .16, y, y + .3, z - .16, z + .16, 'd8f08a', 'Body') for x, y, z in ((1.2, 1.4, .3), (-1.1, 1.3, -.5), (.4, 2.05, .2))]; M.b(-.9, -.1, 1.9, 2.1, -.2, .4, 'ffe08a', 'Body'); loops(M, lambda t: {'Body': (0, 0, 6 * w(1.5, t))})
@prop('Gas')
def gas(M):
    M.bone('Body', (0, 2, 0)); G = 'b4d85a'
    for x, y, z, r in ((0, 2, 0, 1.7), (-1.6, 1.6, .3, 1.1), (1.6, 1.7, -.1, 1.2), (.6, 3.3, .2, 1.1), (-.8, 3.1, -.2, .9), (0, .7, .2, 1.0)): lump(M, x, y, z, r, r * .75, r, shade(G, .9 + .05 * (y > 2) * 3), 'Body', tr=.25)
    eye(M, .6, 2.2, -1.75, .3, 'Body'); M.b(-.35, .35, 1.4, 1.6, -1.78, -1.68, '5a6b24', 'Body', 'S'); loops(M, lambda t: {'Body': (0, 12 * w(.5, t), 4 * w(1, t))})
@prop('Beam')
def beam(M):
    M.bone('Body', (0, 0, 0)); [M.b(-r, r, -10, 11.9, -r * .7, r * .7, c, 'Body', 'N', tr=t) for r, c, t in ((2.2, '8affdc', .82), (1.6, 'b4ffe8', .8), (.9, 'e4fff6', .75))]; [M.b(-2.5, 2.5, y, y + .2, -2.5, 2.5, '8affdc', 'Body', 'N', tr=.6) for y in (-8, -3, 2, 7)]; loops(M, lambda t: {'Body': (0, 0, 0, 0, 0, 0)})
@prop('Sprout')
def sprout(M):
    M.bone('Body', (0, 0, 0)); G = '5ac84a'; M.b(-.7, .7, -1.4, .15, -.7, .7, '7a5230', 'Body'); M.b(-.16, .16, 0, 3.6, -.16, .16, G, 'Body')
    for s, y in ((1, 1.0), (-1, 1.7), (1, 2.4)): M.b(.1 * s, 1.0 * s, y, y + .14, -.35, .35, G, 'Body'); M.b(.6 * s, 1.35 * s, y + .12, y + .26, -.24, .24, '86e06a', 'Body')
    for a, b in ((.85, .3), (.3, .85)): M.b(-a, a, 3.5, 3.75, -b, b, 'ff8ac0', 'Body'); M.b(-a * .7, a * .7, 3.72, 3.95, -b * .7, b * .7, 'ffb8dc', 'Body')
    M.b(-.3, .3, 3.9, 4.15, -.3, .3, GOLD, 'Body'); loops(M, lambda t: {'Body': (0, 0, 5 * w(.5, t))})
@prop('Puddle')
def puddle(M):
    M.bone('Body', (0, 0, 0)); [M.b(-a, a, 2.9, y, -b, b, c, 'Body', 'S', tr=.2) for a, b, y, c in ((3.0, 1.8, 3.05, 'a8dcff'), (2.0, 2.7, 3.06, 'a8dcff'), (1.5, 1.2, 3.09, 'dcf4ff'))]; M.b(3.2, 3.8, 2.9, 3.06, .8, 1.4, 'a8dcff', 'Body', 'S', tr=.2); loops(M, lambda t: {'Body': (0, 0, 0)})
@prop('Sculpture')
def sculpture(M):                                              # ice swan
    M.bone('Body', (0, 0, 0)); I, L = 'b8e8ff', 'e8faff'; B = dict(on='Body', mat='S', tr=.12); M.b(-1.6, 1.6, 0, .7, -1.6, 1.6, L, **B); M.b(-1.1, 1.1, .7, 2.2, -1.2, 1.6, I, **B); M.b(-.35, .35, 2.0, 4.4, -1.4, -.8, I, **B); M.b(-.45, .45, 4.2, 5.1, -1.9, -.8, L, **B); M.b(-.2, .2, 4.4, 4.7, -2.4, -1.85, 'ffd9a0', **B); M.m(.42, .5, 4.7, 4.9, -1.6, -1.35, '3f7fa8', on='Body', mat='S')
    for i in range(4): M.m(1.05 - i * .1, 1.4 - i * .1, 1.2 + i * .5, 2.4 + i * .55, -.8 + i * .5, 1.0 + i * .4, L if i % 2 else I, **B)
    loops(M, lambda t: {'Body': (0, 0, 0)}, lambda t: {'Body': (0, 0, 4 * w(.5, t))})
@prop('Treehouse')
def treehouse(M):                                              # the tree grows out of the ground with the house on it
    M.bone('Body', (0, 0, 0)); W, D = 'c88a50', '8a5530'; T = 'Body'
    M.b(-1.2, 1.2, -9, .4, -1.2, 1.2, '7a4e2c', T); M.b(-.8, .8, -9, .4, -1.4, 1.4, '6b4226', T); M.b(-3.4, 3.4, 0, .5, -3.0, 2.8, D, T)
    M.b(-2.8, 2.8, .5, 4.6, -2.0, 2.4, W, T); [M.b(-2.84, 2.84, y, y + .12, -2.05, 2.44, D, T) for y in (1.4, 2.3, 3.2, 4.1)]; M.m(2.6, 3.0, .5, 4.8, -2.2, -1.8, D, on=T); M.b(-.9, .5, .5, 3.7, -2.2, -1.95, 'e8453c', T); M.b(.2, .36, 2.0, 2.2, -2.3, -2.15, GOLD, T); M.b(1.0, 2.2, 2.0, 3.4, -2.2, -1.95, WHITE, T); M.b(1.15, 2.05, 2.15, 3.25, -2.26, -2.1, 'ffe79a', T, 'N')
    for i in range(5): M.b(-3.4 + i * .68, 3.4 - i * .68, 4.6 + i * .5, 5.15 + i * .5, -2.6, 2.9, 'e8784a' if i % 2 else 'd8643a', T)
    M.b(-1.8, -1.0, 5.2, 7.4, .4, 1.2, 'b0b8c4', T); [lump(M, x, y, z, r, r * .7, r, c, T) for x, y, z, r, c in ((3.0, 5.6, 1.8, 1.7, '5cb85a'), (-3.2, 4.8, 2.0, 1.6, '4aa54c'), (0, 6.6, 3.2, 1.8, '6fca62'))]; M.b(-3.2, -2.4, -4, 0, -2.9, -2.7, 'e0b070', T); [M.b(-3.3, -2.3, y, y + .16, -3.0, -2.75, 'e0b070', T) for y in (-3.4, -2.5, -1.6, -.7)]; loops(M, lambda t: {'Body': (0, 0, 0)}, lambda t: {'Body': (1.5 * w(1, t), 0, 2 * w(1, t, 1))})
@prop('Mic')
def mic(M):
    M.bone('Body', (0, -3, 0)); K = '2b2f3a'; M.b(-.07, .07, -2.9, .6, -.07, .07, 'c9d0da', 'Body', 'S'); M.b(-.7, .7, -3, -2.8, -.2, .2, K, 'Body'); M.b(-.2, .2, -3, -2.8, -.7, .7, K, 'Body'); M.b(-.1, .1, .5, 1.1, -.1, .1, K, 'Body', 'S'); M.b(-.24, .24, 1.05, 1.6, -.24, .24, 'aeb6c4', 'Body', 'S'); M.b(-.26, .26, 1.0, 1.12, -.26, .26, 'e8343c', 'Body', 'N'); loops(M, lambda t: {'Body': (0, 0, 0)}, lambda t: {'Body': (0, 0, 5 * w(1, t))})
def rocket(name, c, c2, burst):
    def make():                                                # 14 stars ride inside the shell and spread when it pops
        M = Model(name); M.bone('Shell', (0, 1.5, 0)); R = c; M.b(-.5, .5, .8, 3.0, -.5, .5, R, 'Shell'); M.b(-.52, .52, 1.4, 1.8, -.52, .52, WHITE, 'Shell'); [M.b(-.62 + i * .2, .62 - i * .2, 3 + i * .3, 3.32 + i * .3, -.62 + i * .2, .62 - i * .2, c2, 'Shell') for i in range(3)]; M.b(-.08, .08, 0, 1.0, .4, .55, 'e0b070', 'Shell'); M.m(.45, .9, .6, 1.2, -.1, .1, c2, on='Shell')
        dirs = []
        for i in range(14): y = 1 - 2 * (i + .5) / 14; r = math.sqrt(1 - y * y); a = i * 2.4; dirs.append((r * math.cos(a), y, r * math.sin(a))); n = 'S%d' % i; M.bone(n, (0, 1.8, 0), None); s = .3; M.b(-s, s, 1.8 - .12, 1.8 + .12, -.12, .12, (c, c2, 'fff3b0')[i % 3], n, 'N'); M.b(-.12, .12, 1.8 - s, 1.8 + s, -.12, .12, (c, c2, 'fff3b0')[i % 3], n, 'N')
        def pop(t, t0): 
            u = 1 - math.exp(-3 * max(0, t - t0)); q = {'S%d' % i: (0, 0, 60 * t, d[0] * 9 * u, d[1] * 9 * u - .5 * max(0, t - t0), d[2] * 9 * u) for i, d in enumerate(dirs)}
            if t > t0: q['Shell'] = (0, 0, 0, 0, -.5, 0)
            return q
        spin = lambda t: {'S%d' % i: (0, 0, 90 * t, d[0] * (9 + w(.5, t)), d[1] * (9 + w(.5, t)), d[2] * (9 + w(.5, t))) for i, d in enumerate(dirs)}
        M.clips = dict(idle=(1, True, lambda t: {'Shell': (0, 0, 0)}), action=(5, False, lambda t: pop(t, burst)), payoffA=(4, True, spin), payoffB=(4, True, spin)); return M
    make.__name__ = name; ALL.append(make)
import math
rocket('Rocket', 'ff5a5a', 'ffc42e', 3); rocket('Rocket2', '5aaaff', 'ff8ae0', 4.8)
@prop('Dust')
def dust(M):
    M.bone('Body', (0, 0, 0))
    for i in range(12): a = i * TAU / 12; r = 5.6 if i % 2 else 4.4; x, z = r * math.cos(a), r * math.sin(a); s = .9 if i % 2 else 1.2; lump(M, x, .5 + (i % 3) * .2, z, s, s * .6, s, ('d8c8b0', 'c4b298', 'e8dcc8')[i % 3], 'Body', tr=.15)
    for i in range(6): a = i * TAU / 6 + .3; M.joint('k%d' % i, (0, 0, 0), ry=math.degrees(a), parent='Body'); M.b(.6, 4.2, 0, .08, -.16, .16, '4a4048', 'k%d' % i, 'S')
    loops(M, lambda t: {'Body': (0, 0, 0)}, lambda t: {'Body': (0, 10 * w(.25, t), 0)}, L=4)
@prop('Drops')
def drops(M):
    for x, y, z, s in ((0, .5, 0, .3), (.9, 1.3, .3, .24), (-.8, 1.7, -.2, .28), (.4, 2.6, -.5, .24), (-.4, 3.3, .4, .3), (1.0, 3.7, -.1, .22), (-1.1, .3, .5, .22), (.1, 4.4, 0, .26)): M.b(x - s, x + s, y, y + s * 1.6, z - s, z + s, '6cc0ff', mat='S', tr=.1); M.b(x - s * .5, x + s * .5, y + s * 1.6, y + s * 2.6, z - s * .5, z + s * .5, '6cc0ff', mat='S', tr=.1); M.b(x - s * .6, x - s * .1, y + s * .8, y + s * 1.3, z - s - .04, z - s + .04, WHITE, mat='S')
@prop('Rainbow', 'big')
def rainbow(M):
    for i, c in enumerate(('ff5a5a', 'ff9f43', 'ffe066', '6fd66f', '5ab4ff', 'a07af0')):
        r = 46 - i * 2.4
        for k in range(14): a = math.pi * (k + .5) / 14; n = 'r%d_%d' % (i, k); M.joint(n, (r * math.cos(a), r * math.sin(a), 0), rz=math.degrees(a) + 90); L = math.pi * r / 14 / 2 + .5; x, y = r * math.cos(a), r * math.sin(a); M.b(x - L, x + L, y - 1.2, y + 1.2, -.9, .9, c, n, 'S', tr=.18)
    for s in (1, -1): [lump(M, s * x, y, z, r, r * .6, r, WHITE) for x, y, z, r in ((40, 1.5, 0, 5), (45, 2.6, 1, 4), (35.5, 1.8, -.5, 3.6), (41, 4, 0, 3.4))]
@prop('Coins')
def coins(M):
    for i, (x, z) in enumerate(((0, 0), (.9, .3), (-.8, .5), (.3, -.9), (-.6, -.7), (1.3, -.6), (-1.5, 0), (.2, 1.2))):
        for k in range(1 + (i * 5) % 4): M.cyl('y', (x + .05 * k, .12 + k * .22, z), .2, .9, GOLD if k % 2 else 'ffdc6a')
    for x, y, z in ((.4, 1.8, 0), (-.7, 2.3, .3), (1.2, 2.6, -.2), (-.2, 3.1, .1)): M.cyl('z', (x, y, z), .18, .9, GOLD); M.cyl('z', (x, y, z), .22, .5, 'fff0a8')
@prop('Cans')
def cans(M):
    for i, (x, y, z) in enumerate(((0, 0, 0), (.8, 0, .2), (-.8, 0, .3), (.3, 0, -.8), (-.5, 0, -.7), (1.4, 0, -.5), (.1, .9, 0), (-.6, .9, .1), (.6, .9, -.4))): c = ('50c8f0', 'ff6f9f', 'ffc42e', '7ed348')[i % 4]; M.cyl('y', (x, y + .45, z), .7, .62, c); M.cyl('y', (x, y + .45, z), .9, .5, 'dfe5ec'); M.b(x - .33, x + .33, y + .35, y + .55, z - .33, z + .33, WHITE, mat='S')
@prop('Papers')
def papers(M):
    for i, (x, y, z, a) in enumerate(((0, 0, 0, 10), (.7, .5, .3, -20), (-.6, .8, -.2, 30), (.2, 1.3, .4, -40), (-.4, 1.8, .1, 15), (.6, 2.1, -.3, 35))): M.joint('p%d' % i, (x, y + .1, z), rx=a, rz=a * .7, ry=a * 2); M.b(x - .4, x + .4, y + .07, y + .13, z - .55, z + .55, 'fffdf4', 'p%d' % i, 'S'); [M.b(x - .28, x + .24, y + .12, y + .15, z + d, z + d + .07, '8fa0b8', 'p%d' % i, 'S') for d in (-.35, -.1, .15)]


# ------------------------------------------------------------------ machines and stands
def cab(M, W, H, D, c, d): M.b(-W - .15, W + .15, 0, .5, -D - .15, D + .15, d); M.b(-W, W, .4, H, -D, D, c); M.b(-W - .12, W + .12, H - .1, H + .35, -D - .12, D + .12, d)
@prop('Atm')
def atm(M):                                                    # looks to -x
    G, D = '3f9f78', '2b6b52'; cab(M, 1.5, 6.4, 1.6, G, D); M.b(-1.65, -1.45, 3.6, 5.4, -1.2, 1.2, WHITE); M.b(-1.72, -1.6, 3.8, 5.2, -1, 1, '12303a', mat='S'); [M.b(-1.78, -1.7, 4.0 + i * .35, 4.18 + i * .35, -.8, .5 - i * .3, '8affc8', mat='N') for i in range(3)]; M.b(-2.1, -1.4, 2.9, 3.3, -1.2, 1.2, 'c9d0da'); [M.b(-2.05 + i * .2, -1.9 + i * .2, 3.28, 3.4, -.8 + j * .3, -.6 + j * .3, INK, mat='S') for i in range(3) for j in range(3)]; M.b(-1.66, -1.5, 1.8, 2.2, -.8, .8, INK, mat='S'); M.b(-1.95, -1.5, 1.86, 2.1, -.6, .6, 'a8e08a')
    M.b(-1.7, -1.4, 5.6, 6.3, -1.4, 1.4, 'ffc42e'); M.joint('t', (0, 0, 0), ry=90); M.text(-1.3, 1.3, 5.65, 6.25, -1.75, 'CASH', '2b2f3a', 32, on='t')
@prop('Machine')
def machine(M):                                                # vending machine, looks to +z
    R, D = 'e8453c', 'a82a2a'; cab(M, 1.9, 7.6, 1.3, R, D); M.b(-1.65, .75, 1.9, 6.7, 1.25, 1.36, 'dff4ff'); M.b(-1.5, .6, 2.05, 6.55, 1.3, 1.42, '2b3a55', mat='S')
    for r in range(4):
        M.b(-1.5, .6, 2.3 + r * 1.08, 2.4 + r * 1.08, 1.3, 1.55, 'c9d0da')
        for i in range(4): M.b(-1.4 + i * .5, -1.05 + i * .5, 2.4 + r * 1.08, 3.05 + r * 1.08, 1.36, 1.6, ('50c8f0', 'ff6f9f', 'ffc42e', '7ed348')[(i + r) % 4])
    M.b(.95, 1.7, 4.0, 5.6, 1.25, 1.42, '2b2f3a'); M.b(1.05, 1.6, 5.0, 5.45, 1.38, 1.48, '8affc8', mat='N'); [M.b(1.05 + i * .2, 1.2 + i * .2, 4.2 + j * .22, 4.35 + j * .22, 1.4, 1.5, WHITE, mat='S') for i in range(3) for j in range(3)]; M.b(-1.4, 1.4, .7, 1.5, 1.2, 1.4, INK, mat='S'); M.b(-1.4, 1.4, 1.2, 1.55, 1.3, 1.5, 'c9d0da'); M.text(-1.7, 1.7, 6.75, 7.5, 1.4, 'FIZZ POP', WHITE, 32, back=True)
@prop('Cabinet')
def cabinet(M):                                                # arcade, looks to +z
    P, D, Y = '7a46d8', '55309c', 'ffc42e'; M.b(-1.6, 1.6, 0, .5, -1.7, 1.6, D); M.m(1.45, 1.75, 0, 7.2, -1.6, 1.2, D); M.b(-1.5, 1.5, .4, 7.0, -1.6, .2, P); M.b(-1.5, 1.5, .4, 3.0, -1.6, 1.1, P); M.b(-1.5, 1.5, 2.9, 3.3, -.2, 1.7, '2b2f3a'); M.b(-1.3, 1.3, 3.5, 5.6, .15, .3, INK, mat='S'); M.b(-1.1, 1.1, 3.7, 5.4, .25, .36, '16204a', mat='S')
    for x, y, c in ((-.7, 4.9, 'ff5a8a'), (-.2, 4.9, '5ff0ff'), (.3, 4.9, 'ff5a8a'), (.7, 4.5, '5ff0ff'), (0, 3.95, Y)): M.b(x - .16, x + .16, y - .12, y + .12, .3, .42, c, mat='N')
    M.b(-1.6, 1.6, 5.9, 7.1, -.4, 1.0, Y); M.text(-1.5, 1.5, 6.0, 7.0, 1.06, 'HI SCORE', 'c22824', 13, back=True); M.b(-.7, -.56, 3.3, 3.9, .7, .84, 'c9d0da', mat='S'); M.b(-.82, -.44, 3.8, 4.15, .58, .96, 'e8343c', mat='S'); [M.b(x - .13, x + .13, 3.28, 3.42, .75, 1.0, c, mat='N') for x, c in ((.2, 'ff5a5a'), (.6, '5ad25a'), (1.0, '5ab4ff'))]; M.m(.2, .6, 1.4, 2.1, 1.05, 1.18, INK, mat='S'); star(M, 0, 2.55, 1.08, .3, Y, s=1)
@prop('Deck')
def deck(M):                                                   # DJ desk, show side to +z
    K = '2b2440'; M.b(-3.2, 3.2, 0, 2.7, -1.0, 1.0, K); M.b(-3.4, 3.4, 2.6, 2.95, -1.2, 1.2, '4a3f70'); [M.b(-2.9 + i * .74, -2.45 + i * .74, .5, .8 + (i * 7) % 5 * .35, .98, 1.1, ('3fe8ff', 'ff3cc8')[i % 2], mat='N') for i in range(8)]
    for x in (-1.8, 1.8): M.cyl('y', (x, 3.02, 0), .16, 1.8, INK); M.cyl('y', (x, 3.08, 0), .16, .6, 'ff3cc8' if x > 0 else '3fe8ff')
    M.b(-.6, .6, 2.95, 3.15, -.8, .8, '6b5fa0'); [M.b(-.45 + i * .3, -.3 + i * .3, 3.12, 3.3, -.5 + i * .3, -.3 + i * .3, WHITE, mat='S') for i in range(4)]
    for s in (1, -1): M.b(3.7 * s, 5.5 * s, 0, 5.6, -1, .9, K); M.cyl('z', (4.6 * s, 1.7, .95), .2, 1.5, '6b5fa0'); M.cyl('z', (4.6 * s, 1.7, 1.0), .22, .7, INK); M.cyl('z', (4.6 * s, 4.0, .95), .2, 1.2, '6b5fa0'); M.cyl('z', (4.6 * s, 4.0, 1.0), .22, .5, INK)
@prop('Kiosk')
def kiosk(M):
    B, Y = '4f86d8', 'ffc42e'; M.b(-2.3, 2.3, 0, .5, -1.8, 1.8, '2f4f8a'); M.b(-2.1, 2.1, .4, 3.2, -1.6, 1.6, B); M.m(1.8, 2.1, 3, 6.8, -1.6, 1.6, B); M.b(-2, 2, 3, 6.8, 1.1, 1.6, 'dff0ff'); M.b(-2.4, 2.4, 3.1, 3.4, -2.0, -1.0, WHITE); [M.b(-2.6 + i * .87, -1.75 + i * .87, 6.4, 6.9, -2.6, -1.4, WHITE if i % 2 else 'e8453c') for i in range(6)]; M.b(-2.5, 2.5, 6.8, 7.2, -1.9, 1.9, '2f4f8a'); M.b(-2.2, 2.2, 7.2, 8.7, -.9, -.4, Y); M.text(-2.1, 2.1, 7.3, 8.6, -.98, 'LUCKY 7', 'c22824', 32)
    [M.b(-1.6 + i * .7, -1.1 + i * .7, 4.0 + j * 1.0, 4.7 + j * 1.0, 1.02, 1.14, ('ff6f9f', '7ed348', 'ffc42e', '9b6bff')[(i + j) % 4]) for i in range(5) for j in range(2)]; M.b(-1.6, 1.6, 1.0, 2.4, -1.72, -1.55, 'fff1b8'); star(M, 0, 1.7, -1.74, .5, 'e8453c')
@prop('Stall')
def stall(M):
    P = 'ff8fae'; M.b(-2.2, 2.2, 0, .5, -1.7, 1.7, 'c2577a'); M.b(-2.0, 2.0, .4, 3.0, -1.5, 1.5, P); [M.b(x, x + .4, .5, 3.0, -1.56, -1.4, WHITE) for x in (-1.8, -.9, 0, .9)]; M.b(-2.3, 2.3, 2.9, 3.2, -1.8, 1.8, WHITE); M.m(1.9, 2.1, 3, 6.6, -1.5, -1.3, 'c9d0da'); M.m(1.9, 2.1, 3, 6.6, 1.3, 1.5, 'c9d0da')
    for i in range(6): M.b(-2.7 + i * .9, -1.8 + i * .9, 6.4, 6.8, -2.3, 2.3, WHITE if i % 2 else P); M.b(-2.7 + i * .9, -1.8 + i * .9, 6.0, 6.5, -2.4, -2.2, WHITE if i % 2 else P)
    M.b(-1.4, 1.4, 6.8, 7.1, -1.4, 1.4, 'c2577a'); [M.b(-.8 + i * .22, .8 - i * .22, 7.1 + i * .5, 7.6 + i * .5, -.8 + i * .22, .8 - i * .22, c) for i, c in enumerate(('f0b35a', 'fff3dc', 'ff8fc0'))]; M.b(-.2, .2, 8.6, 9.0, -.2, .2, 'e8343c'); [M.b(-1.6 + i * .8, -1.0 + i * .8, 3.2, 3.6, -1.1, -.3, c) for i, c in enumerate(('ff9ec8', 'fff1d0', '9ae0c0', '8a5a3a'))]
@prop('FishStand')
def fishstand(M):
    W, D = 'b8784a', '8a5530'; M.b(-3.4, 3.4, 0, .4, -1.6, 1.6, D); M.b(-3.2, 3.2, .3, 2.6, -1.4, 1.4, W); [M.b(-3.25, 3.25, y, y + .12, -1.46, 1.46, D) for y in (1.0, 1.8)]; M.b(-3.5, 3.5, 2.5, 3.0, -1.7, 1.7, D); M.b(-3.2, 3.2, 2.9, 3.2, -1.4, 1.4, 'e4f6ff', mat='S')
    for i, x in enumerate((-2.5, -1.5, -.5, .5, 1.5, 2.5)): c = ('8fb4d8', 'ff9a7a', 'a8b8c8')[i % 3]; M.b(x - .26, x + .26, 3.15, 3.45, -.9, .5, c); M.b(x - .34, x + .34, 3.18, 3.4, .5, .85, shade(c, .8)); M.m(0, 0, 0, 0, 0, 0, c) if False else M.b(x + .1, x + .2, 3.42, 3.5, -.75, -.62, INK, mat='S')
    M.b(-2.2, 2.2, .9, 2.3, -1.6, -1.38, 'fff1d0'); M.text(-2.1, 2.1, 1.0, 2.2, -1.66, 'FRESH FISH', '2f5f9a', 26)
@prop('Bus', 'big')
def bus(M):
    Y, D = 'ffc030', 'd8941a'; M.b(-3.6, 3.6, 1.4, 7.6, -8.6, 8.8, Y); M.b(-3.3, 3.3, 7.5, 8.2, -8.0, 8.4, WHITE); M.b(-3.75, 3.75, 1.3, 2.1, -8.8, 9.0, D); M.b(-3.7, 3.7, 3.7, 4.0, -8.65, 8.85, '3a3f4d'); wheels(M, 2.6, 'c9d0da', (-5.4, 5.4), 1.0, 3.3)
    for s in (1, -1):
        for i in range(5): M.b(3.55 * s, 3.72 * s, 4.5, 6.8, -5.6 + i * 2.9, -3.4 + i * 2.9, WHITE); M.b(3.6 * s, 3.8 * s, 4.7, 6.6, -5.4 + i * 2.9, -3.6 + i * 2.9, '9fdcff', mat='S')
    M.b(3.6, 3.85, 1.8, 6.8, -8.0, -6.2, '9fdcff', mat='S'); M.b(3.6, 3.9, 1.8, 6.8, -7.2, -7.0, WHITE); M.b(-3.2, 3.2, 4.2, 6.9, -8.8, -8.5, '9fdcff', mat='S'); M.b(-.12, .12, 4.2, 6.9, -8.9, -8.5, WHITE); M.b(-2.4, 2.4, 7.0, 7.9, -8.9, -8.3, INK, mat='S'); M.text(-2.3, 2.3, 7.05, 7.85, -8.96, '4K CITY', 'ffd84a', 13); M.m(2.2, 3.1, 2.5, 3.2, -8.8, -8.5, 'fff6c8', mat='N'); M.m(2.3, 3.2, 2.5, 3.2, 8.7, 8.95, 'ff5a5a', mat='N'); M.b(-3.8, 3.8, 1.2, 1.9, -9.1, -8.5, '6b7280'); M.b(-2.2, 2.2, 4.6, 6.6, 8.7, 8.92, '9fdcff', mat='S'); M.b(-1.2, 1.2, 8.1, 8.6, 5.5, 7.5, '8b97aa')
@prop('Truck', 'big')
def truck(M):
    P, W, A = 'ffb4cc', 'fff6ec', '7adcc4'; M.b(-3.2, 3.2, 1.3, 8.0, -3.4, 7.2, W); M.b(-3.3, 3.3, 1.3, 3.2, -3.5, 7.3, P); M.b(-3.0, 3.0, 1.3, 4.0, -7.4, -3.3, P); M.b(-2.8, 2.8, 3.9, 6.8, -6.0, -3.3, P); M.b(-2.5, 2.5, 4.2, 6.4, -6.15, -5.9, '9fdcff', mat='S'); M.m(2.75, 2.9, 4.3, 6.3, -5.5, -3.8, '9fdcff', mat='S'); wheels(M, 2.4, 'ffffff', (-5.2, 4.6), .9, 2.9); M.b(-3.3, 3.3, 7.9, 8.4, -3.6, 7.4, A); M.b(-3.1, 3.1, 1.0, 1.7, -7.8, -7.2, 'c9d0da'); M.m(1.9, 2.7, 2.4, 3.1, -7.55, -7.3, 'fff6c8', mat='N')
    for s in (1, -1):
        M.b(3.1 * s, 3.32 * s, 4.2, 7.0, -1.4, 4.4, '4a3a4a', mat='S'); M.b(3.1 * s, 4.1 * s, 3.9, 4.25, -1.7, 4.7, WHITE)
        for i in range(7): M.joint('aw%d%d' % (s, i), (3.2 * s, 7.4, 0), rz=-24 * s); M.b(3.1 * s, 4.9 * s, 7.2, 7.5, -1.9 + i * .97, -.93 + i * .97, WHITE if i % 2 else 'ff6f9f', 'aw%d%d' % (s, i))
        for i, c in enumerate(('ff9ec8', 'fff1d0', '9ae0c0')): M.b(3.3 * s, 3.8 * s, 4.25, 5.0, -.8 + i * 1.9, .1 + i * 1.9, 'f0b35a'); M.b(3.25 * s, 3.85 * s, 4.9, 5.5, -.9 + i * 1.9, .2 + i * 1.9, c)
    [M.b(-1.1 + i * .3, 1.1 - i * .3, 8.4 + i * .9, 9.4 + i * .9, .9 + i * .3, 3.1 - i * .3, c) for i, c in enumerate(('f0b35a', 'fff3dc', 'ffa0c8'))]; M.b(-.3, .3, 11.0, 11.6, 1.7, 2.3, 'e8343c')
@prop('Boat')
def boat(M):
    W, D = 'b87a48', '7a4a2a'; M.b(-2.2, 2.2, .4, 1.9, -5, 5, W); M.b(-1.6, 1.6, 0, .6, -4.4, 4.6, D); M.b(-1.5, 1.5, .6, 2.2, -6.4, -4.8, W); M.b(-.7, .7, 1.0, 2.5, -7.4, -6.2, W); M.m(2.0, 2.45, 1.8, 2.3, -5.1, 5.1, 'e8453c'); M.b(-2.4, 2.4, 1.8, 2.3, 4.8, 5.2, 'e8453c'); M.b(-1.9, 1.9, 1.85, 2.0, -4.8, 4.8, 'e0b070'); M.b(-1.3, 1.3, 2.0, 4.6, 2.6, 4.6, WHITE); M.b(-1.6, 1.6, 4.5, 4.9, 2.3, 4.8, '2f5f9a'); M.b(-.9, .9, 3.0, 4.1, 2.5, 2.65, '9fdcff', mat='S')
    for x, z in ((-1.2, -1.4), (1.2, -1.4), (-1.2, .4), (1.2, .4), (0, -2.8)): M.cyl('y', (x, 2.8, z), 1.7, .7, 'ff5a5a' if x else '5aaaff'); M.cyl('y', (x, 3.2, z), .3, .76, WHITE)
@prop('Saucer', 'big')
def saucer(M):
    S1, D = 'c8d2e4', '8894b0'; M.bone('Body', (0, 1, 0)); M.k = 1.25
    def oc(r, y0, y1, c, **k): M.b(-r, r, y0, y1, -r * .42, r * .42, c, 'Body', **k); M.b(-r * .42, r * .42, y0, y1, -r, r, c, 'Body', **k); M.b(-r * .76, r * .76, y0, y1, -r * .76, r * .76, c, 'Body', **k)
    oc(3.0, -.6, .2, D); oc(5.4, .1, .9, S1); oc(5.8, .8, 1.4, 'e4eaf6'); oc(4.4, 1.3, 2.0, S1); oc(2.6, 1.9, 3.3, '9ff0e0', mat='S', tr=.25); oc(1.8, 3.2, 3.9, '9ff0e0', mat='S', tr=.25); oc(1.6, -1.0, -.5, '8affdc', mat='N')
    for i in range(8): a = i * TAU / 8 + .39; M.b(5.0 * math.cos(a) - .4, 5.0 * math.cos(a) + .4, .2, .75, 5.0 * math.sin(a) - .4, 5.0 * math.sin(a) + .4, ('ffc42e', 'ff6fd0')[i % 2], 'Body', 'N')
    M.b(-.8, .8, 1.9, 2.8, -.6, .6, '6ef078', 'Body'); loops(M, lambda t: {'Body': (3 * w(.5, t), 0, 4 * w(.5, t, 1.5))})


# ------------------------------------------------------------------ smaller props
@prop('Boombox')
def boombox(M):
    K = '3a3f55'; M.b(-1.6, 1.6, 0, 1.7, -.5, .5, K); M.b(-1.7, 1.7, .1, .3, -.55, .55, 'ff6fd0'); M.b(-1.2, 1.2, 2.1, 2.3, -.12, .12, 'c9d0da'); M.m(1.0, 1.2, 1.6, 2.3, -.12, .12, 'c9d0da')
    for x in (-.95, .95): M.cyl('z', (x, .9, -.52), .16, 1.1, 'c9d0da'); M.cyl('z', (x, .9, -.56), .18, .7, INK); M.cyl('z', (x, .9, -.6), .18, .3, 'ff6fd0')
    M.b(-.36, .36, .9, 1.4, -.58, -.48, '8affdc', mat='N'); [M.b(-.36 + i * .26, -.18 + i * .26, .4, .62, -.6, -.48, GOLD) for i in range(3)]
@prop('Radio')
def radio(M):
    W = 'a86a3a'; M.b(-1.2, 1.2, .15, 1.8, -.5, .5, W); M.b(-1.0, 1.0, 1.75, 2.05, -.42, .42, shade(W, 1.15)); M.m(.8, 1.1, 0, .2, -.4, .4, '5a3418'); M.b(-1.0, .1, .5, 1.6, -.58, -.46, 'f0dca8'); [M.b(-.95 + i * .24, -.85 + i * .24, .55, 1.55, -.62, -.54, W) for i in range(4)]; M.b(.25, 1.0, 1.1, 1.6, -.58, -.46, 'ffe79a', mat='N'); [M.cyl('z', (x, .7, -.55), .2, .34, GOLD) for x in (.42, .85)]; M.joint('a', (.9, 2, .2), rz=-18); M.b(.86, .94, 2, 3.4, .16, .24, 'c9d0da', 'a', 'S')
@prop('Pot')
def pot(M): M.b(-.6, .6, .1, .9, -.6, .6, '6b7386'); M.b(-.5, .5, 0, .2, -.5, .5, '4f566a'); M.b(-.72, .72, .8, 1.0, -.72, .72, '8b94a8'); M.m(.7, 1.1, .6, .76, -.2, .2, '4f566a'); M.b(-.5, .5, .95, 1.02, -.5, .5, '6cc0ff', mat='S')
@prop('Cups')
def cups(M):
    for x in (-.45, .45): M.b(x - .24, x + .24, 0, .75, -.24, .24, 'fffaf0'); M.b(x - .27, x + .27, .2, .5, -.27, .27, 'b8784a'); M.b(x - .29, x + .29, .72, .86, -.29, .29, '4a2f20')
@prop('Trunk')
def trunk(M):
    W, Y = 'a06a3c', GOLD; M.b(-1.6, 1.6, 0, 1.4, -1, 1, W); M.b(-1.7, 1.7, 1.3, 1.6, -1.1, 1.1, '6b4226'); M.joint('lid', (0, 1.5, 1), rx=-62); M.b(-1.6, 1.6, 1.5, 2.2, -1, 1, W, 'lid'); M.b(-1.3, 1.3, 1.45, 1.55, -.8, .8, 'c8324a', 'lid'); M.m(1.3, 1.65, 0, 1.5, -1.06, 1.06, '6b4226'); M.b(-.25, .25, .8, 1.4, -1.12, -.98, Y); M.b(-1.2, .3, 1.4, 1.9, -.7, .5, '3c64c8'); M.b(.2, 1.2, 1.4, 1.8, -.6, .6, 'c8324a')
@prop('Haybale')
def haybale(M):
    Y = 'f0c850'; M.b(-1.9, 1.9, 0, 3.0, -1.7, 1.7, Y); M.b(-1.7, 1.7, 2.95, 3.3, -1.5, 1.5, shade(Y, 1.12)); M.m(.7, 1.0, -.0, 3.36, -1.8, 1.8, 'c0392b'); [M.b(x - .06, x + .06, y, y + .6, z - .06, z + .06, 'ffe08a') for x, y, z in ((.2, 3.2, .4), (-1.4, 3.2, -.8), (1.5, 3.2, 1.0), (-.3, 3.2, -1.2))]; [M.b(-1.96, 1.96, y, y + .1, -1.76, 1.76, shade(Y, .82)) for y in (.8, 1.6, 2.4)]
@prop('BinBag')
def binbag(M):
    K = '3a4050'; lump(M, 0, 1.4, 0, 1.7, 1.1, 1.6, K); M.b(-.7, .7, 2.6, 3.1, -.7, .7, K); M.b(-.35, .35, 3.0, 3.3, -.35, .35, 'e8453c'); M.b(-.6, .6, 3.25, 3.8, -.5, .5, shade(K, 1.25)); M.b(-1.0, -.6, 1.6, 2.3, -1.66, -1.5, '6b7490', mat='S'); M.b(.5, 1.3, .3, .8, -1.7, -1.3, '9ccf3f')
@prop('Cloth', 'big')
def cloth(M):
    R = 'c8324a'; M.b(-2.6, 2.6, 6.4, 8.2, -2.5, 2.5, R); M.b(-2.2, 2.2, 8.1, 8.6, -2.1, 2.1, shade(R, 1.12)); M.b(-2.9, 2.9, 1.0, 6.5, -2.8, 2.8, R); [M.b(x, x + .7, .2, 6.2, -3.05, 3.05, shade(R, .86)) for x in (-2.5, -.9, .8, 2.0)]; [M.b(-3.1, 3.1, .2, 6.2, z, z + .7, shade(R, .86)) for z in (-2.2, -.4, 1.5)]; M.b(-3.1, 3.1, 0, .4, -3.1, 3.1, GOLD); M.b(-.4, .4, 8.5, 9.1, -.4, .4, GOLD)
@prop('Statue')
def statue(M):                                                 # the town wanted a hero and got a duck
    G, L = 'a8aebb', 'c4cad6'; octo(M, 2.5, 0, .7, '7d8494'); octo(M, 2.1, .6, 1.8, '959ca c'.replace(' ', '')); M.b(-1.2, 1.2, .9, 1.5, -2.2, -2.0, GOLD); M.text(-1.15, 1.15, .95, 1.45, -2.24, 'OUR HERO', '3a3f4d', 26)
    M.b(-1.2, 1.2, 2.2, 3.9, -1.2, 1.4, G); M.b(-.9, .9, 1.8, 2.3, -.9, 1.1, G); M.b(-.6, .6, 3.4, 4.2, 1.2, 2.0, G); M.m(1.15, 1.5, 2.5, 3.7, -.7, 1.2, L); M.b(-1.0, 1.0, 3.8, 5.6, -1.5, .2, L); M.b(-.7, .7, 4.2, 4.7, -2.3, -1.4, 'd8b04a'); M.m(.4, .7, 4.8, 5.2, -1.58, -1.45, '6b7282', mat='S'); [M.b(x - .16, x + .16, 5.5, 6.2, -.75, -.45, 'd8b04a') for x in (-.6, 0, .6)]; M.b(-.8, .8, 5.5, 5.8, -1.0, -.2, 'd8b04a'); M.b(-1.0, 1.0, 2.0, 3.9, 1.35, 1.6, '8a90a0')
@prop('IceCream')
def icecream(M): [M.b(-.1 - i * .1, .1 + i * .1, i * .25, .3 + i * .25, -.1 - i * .1, .1 + i * .1, 'f0b35a' if i % 2 else 'dc9a40') for i in range(4)]; M.b(-.5, .5, 1.0, 1.6, -.5, .5, 'ffa8c8'); M.b(-.42, .42, 1.5, 2.0, -.42, .42, 'fff3dc'); M.b(-.3, .3, 1.9, 2.3, -.3, .3, '9ae0c0'); M.b(-.12, .12, 2.28, 2.52, -.12, .12, 'e8343c'); M.b(.2, .5, .8, 1.1, -.55, -.3, 'ffa8c8')
@prop('BananaPeel')
def banana(M):
    Y = 'ffd83a'; M.b(-.22, .22, .1, .55, -.22, .22, Y); M.b(-.1, .1, .5, .85, -.1, .1, '8a6a2a')
    for i in range(4): M.joint('p%d' % i, (0, 0, 0), ry=90 * i + 20); M.b(-.2, .2, .1, .34, -.75, -.15, Y, 'p%d' % i); M.b(-.18, .18, 0, .16, -1.2, -.65, 'fff0a0', 'p%d' % i); M.b(-.08, .08, 0, .14, -1.32, -1.15, '8a6a2a', 'p%d' % i)
@prop('Ledge', 'big')
def ledge(M):                                                  # top of the board is 16 high, 4 in front of the wall
    B, L = 'c87a5a', 'f4e2cc'; M.b(-7, 7, 0, 24, 0, 3, B); M.b(-7.3, 7.3, 0, 1.6, -.4, 3.2, '6b5a5a'); M.b(-7.3, 7.3, 23, 24.6, -.6, 3.4, L); M.b(-5, 5, 15.2, 16, -5.2, .2, L); M.b(-5.2, 5.2, 14.7, 15.3, -4.6, .2, shade(L, .85)); M.m(3.4, 4.2, 12.6, 14.8, -2.6, .2, shade(L, .75)); M.m(3.4, 4.2, 12.0, 12.8, -1.2, .2, shade(L, .75))
    for x in (-3.4, 3.4):
        for y in (17.2, 4.0): M.b(x - 1.7, x + 1.7, y, y + 4.6, -.35, .1, WHITE); M.b(x - 1.35, x + 1.35, y + .35, y + 4.25, -.42, -.2, 'ffe79a' if (x > 0) == (y > 10) else '8fc4e8', mat='S'); M.b(x - .12, x + .12, y + .3, y + 4.3, -.5, -.3, WHITE)
    M.b(-6.6, 6.6, 10.4, 11.1, -.3, .1, L); [M.b(x, x + .9, 16, 16.8, -.9, -.1, 'b0593c') or M.b(x + .1, x + .8, 16.7, 17.3, -.8, -.2, '5cb85a') for x in (-.5, .6)]
def keys(M, x0, x1, y, z0, z1, on=None):
    M.b(x0, x1, y, y + .12, z0, z1, WHITE, on); n = int((x1 - x0) / .32); [M.b(x0 + .2 + i * .32, x0 + .36 + i * .32, y + .1, y + .2, z0 if z0 < z1 - .3 else z0, (z0 + z1) / 2, INK, on, 'S') for i in range(n) if i % 7 not in (2, 6)]
@prop('Piano')
def piano(M):                                                  # grand piano on a rope
    K = '2b2430'; M.m(1.7, 2.1, 0, 1.8, -1.9, -1.5, K); M.b(-.2, .2, 0, 1.8, 1.6, 2.0, K); M.m(1.65, 2.15, 0, .3, -1.95, -1.45, GOLD); M.b(-2.6, 2.6, 1.7, 2.8, -1.8, .6, K); M.b(-2.6, 1.6, 1.7, 2.8, .5, 1.6, K); M.b(-2.6, .6, 1.7, 2.8, 1.5, 2.5, K); M.b(-2.4, 2.4, 1.9, 2.3, -2.6, -1.7, K); keys(M, -2.3, 2.3, 2.25, -2.5, -1.8); M.b(-2.3, 2.3, 2.75, 2.86, -1.4, .4, 'c8862a'); M.joint('lid', (-2.6, 2.9, 0), rz=36); M.b(-2.6, 2.0, 2.85, 3.05, -1.4, 1.6, '3d3445', 'lid')
    M.b(-.12, .12, 5.6, 16, -.12, .12, 'e0b070')
    for x, z in ((2.2, -1.2), (-2.2, -1.2), (-1.6, 2.0), (1.4, 1.0)): n = 'r%g%g' % (x, z); L = math.hypot(x, z); M.joint(n, (0, 5.7, 0), rx=math.degrees(math.atan2(z, 3.0)) * -1, rz=math.degrees(math.atan2(x, 3.0))); H = math.sqrt(9 + L * L); M.b(-.08, .08, 5.7 - H, 5.7, -.08, .08, 'e0b070', n)
@prop('StreetPiano')
def streetpiano(M):                                            # painted upright, keys to +z
    B, Y = '3fa0c8', 'ffc42e'; M.b(-2.6, 2.6, 0, .4, -1.0, .8, '2b6b88'); M.b(-2.5, 2.5, .3, 4.4, -.9, .5, B); M.b(-2.7, 2.7, 4.3, 4.65, -1.0, .6, '2b6b88'); M.b(-2.5, 2.5, 2.2, 2.6, .4, 1.6, '2b6b88'); keys(M, -2.3, 2.3, 2.58, .7, 1.5); M.m(2.2, 2.5, 0, 2.3, 1.2, 1.5, '2b6b88'); M.b(-1.0, 1.0, 3.0, 4.0, .48, .62, 'fff6dc')
    for x, y, c in ((-1.8, 3.4, 'ff6f9f'), (1.8, 3.4, 'ff6f9f'), (-1.7, 1.2, Y), (0, 1.3, 'ffffff'), (1.7, 1.2, Y)): M.b(x - .4, x + .4, y - .14, y + .14, .46, .58, c); M.b(x - .14, x + .14, y - .4, y + .4, .46, .58, c); M.b(x - .14, x + .14, y - .14, y + .14, .5, .64, 'fff0a8')
    M.b(-2.4, -1.4, 4.6, 5.3, -.5, .3, 'e8784a'); M.b(-2.3, -1.5, 5.2, 5.9, -.4, .2, '5cb85a'); M.b(1.2, 1.9, 4.6, 5.4, -.4, .2, 'fffaf0')
@prop('Tray')
def tray(M): M.b(-1.3, 1.3, 0, .14, -.9, .9, 'c9d0da', mat='S'); M.b(-1.4, 1.4, .08, .22, -1.0, 1.0, 'e4e9f0', mat='S'); [M.b(x - .2, x + .2, .2, .95, z - .2, z + .2, 'c8f0ff', mat='S', tr=.25) or M.b(x - .17, x + .17, .22, .7, z - .17, z + .17, c, mat='S') for x, z, c in ((-.8, -.4, 'ff8a3c'), (.8, .4, '7ed348'))]; M.b(-.5, .5, .2, .4, -.5, .5, WHITE); M.b(-.34, .34, .4, .8, -.34, .34, '8a5a3a'); M.b(-.3, .3, .78, .95, -.3, .3, 'ffb0cc'); M.b(-.1, .1, .95, 1.12, -.1, .1, 'e8343c')
@prop('MagicHat')
def magichat(M): M.b(-.8, .8, .0, 1.4, -.8, .8, '2b2433'); M.b(-.84, .84, .9, 1.2, -.84, .84, 'e8343c'); M.b(-1.2, 1.2, 1.4, 1.55, -1.2, 1.2, '2b2433'); M.b(-.7, .7, 1.5, 1.6, -.7, .7, '120e18', mat='S'); star(M, 0, .5, -.82, .26, GOLD)
def umbrella(name, a, b):
    @prop(name)
    def f(M):
        M.b(-.07, .07, .2, 3.4, -.07, .07, 'c9d0da', mat='S'); M.b(-.12, .12, 0, .5, -.12, .12, '6b4226'); M.b(-.12, .4, 0, .2, -.12, .12, '6b4226'); 
        for i, (r, y) in enumerate(((2.2, 2.5), (1.8, 2.85), (1.2, 3.15), (.6, 3.4))): c = a if i % 2 == 0 else b; M.b(-r, r, y, y + .38, -r * .5, r * .5, c); M.b(-r * .5, r * .5, y, y + .38, -r, r, c); M.b(-r * .8, r * .8, y + .01, y + .37, -r * .8, r * .8, c)
        M.b(-.1, .1, 3.7, 4.1, -.1, .1, GOLD)
umbrella('Umbrella', 'e8453c', 'fff1e4'); umbrella('Brolly', '5ac87a', 'eafff0')
@prop('Sword')
def sword(M): M.b(-.12, .12, .1, .5, -3.4, -.4, 'dfe6f0', mat='S'); M.b(-.07, .07, .15, .45, -3.9, -3.35, 'dfe6f0', mat='S'); M.b(-.14, .14, .26, .34, -3.2, -.4, 'aab4c6', mat='S'); M.b(-.16, .16, -.35, .95, -.42, -.18, GOLD); M.b(-.12, .12, .16, .44, -.2, .6, '6b4226'); M.b(-.2, .2, .08, .52, .55, .85, 'e8343c')
@prop('Signpost')
def signpost(M): M.b(-.16, .16, 0, 5.4, -.16, .16, '8a5530'); M.b(-.6, .6, 0, .3, -.6, .6, '6b7280'); M.b(-1.9, 1.9, 4.0, 6.2, -.3, -.1, 'ffd23c'); M.b(-2.05, 2.05, 3.85, 6.35, -.18, .1, 'c22824'); M.text(-1.8, 1.8, 4.1, 6.1, -.36, 'HOT DOGS', 'c22824', 32)
@prop('Cloud')
def cloud(M): [lump(M, x, y, z, r, r * .6, r * .9, c, tr=.05) for x, y, z, r, c in ((0, 1.6, 0, 1.7, 'a8b4c8'), (-1.7, 1.3, .2, 1.2, '98a4ba'), (1.7, 1.4, -.1, 1.3, '98a4ba'), (.5, 2.5, 0, 1.1, 'bcc6d8'))]; eye(M, .5, 1.8, -1.55, .24, None); M.b(-.25, .25, 1.15, 1.27, -1.6, -1.5, '4a5670', mat='S'); [M.b(x - .07, x + .07, y, y + .5, z - .07, z + .07, '6cc0ff', mat='S') for x, y, z in ((-1.4, -.6, 0), (-.5, -1.2, .4), (.3, -.7, -.4), (1.1, -1.4, .2), (1.8, -.5, .1))]
@prop('Balloon')
def balloon(M): R = 'f0465a'; lump(M, 0, 3.4, 0, 1.1, 1.0, 1.0, R); M.b(-.3, .3, 1.95, 2.3, -.3, .3, shade(R, .8)); M.b(-.7, -.35, 3.7, 4.2, -1.04, -.9, 'ffc8d0', mat='S'); M.b(-.04, .04, 0, 2.0, -.04, .04, WHITE, mat='S')
@prop('Gift')
def gift(M): P, Y = 'ff5aa0', GOLD; M.b(-.8, .8, 0, 1.2, -.8, .8, P); M.b(-.9, .9, 1.1, 1.45, -.9, .9, shade(P, 1.12)); M.b(-.18, .18, .0, 1.5, -.93, .93, Y); M.b(-.93, .93, .0, 1.5, -.18, .18, Y); M.m(.08, .6, 1.45, 1.9, -.2, .2, Y); M.b(-.16, .16, 1.42, 1.75, -.18, .18, 'fff0a8')
@prop('Cover')
def cover(M): octo(M, 1.7, 0, .24, '6b7282'); octo(M, 1.45, .2, .32, '4f5666'); [M.b(-1.0, 1.0, .3, .4, z - .1, z + .1, '8b94a8') for z in (-.75, -.25, .25, .75)]; M.b(-.2, .2, .3, .44, -.2, .2, GOLD)
@prop('Platform')
def platform(M):                                               # the cleaner stands 4 high
    M.bone('Body', (0, 12, 0))
    M.b(-3.2, 3.2, 3.6, 4.0, -1.2, 1.2, 'c98a4a'); M.b(-3.4, 3.4, 3.3, 3.65, -1.3, 1.3, '6b7280'); M.m(3.1, 3.3, 4.0, 6.2, -1.2, -1.0, 'ffc42e'); M.m(3.1, 3.3, 4.0, 6.2, 1.0, 1.2, 'ffc42e'); M.b(-3.3, 3.3, 6.0, 6.25, 1.0, 1.2, 'ffc42e'); M.b(-3.3, 3.3, 5.0, 5.2, 1.0, 1.2, 'ffc42e'); M.m(3.2, 3.36, 6, 20, -.08, .08, 'e0b070'); M.m(2.6, 3.6, 2.6, 3.4, -.6, .6, '4a5568'); M.b(1.4, 2.4, 4, 4.9, -.4, .5, '3fa0e8'); M.b(1.3, 2.5, 4.8, 5.0, -.5, .6, WHITE); [p.update(on='Body') for p in M.parts]; loops(M, lambda t: {'Body': (0, 0, 0)}, lambda t: {'Body': (0, 0, 5 * w(.5, t))})
@prop('Pie')
def pie(M): octo(M, 1.1, 0, .35, 'c9d0da'); octo(M, 1.0, .3, .7, 'e8a850'); octo(M, .85, .65, .82, 'c8324a'); [M.b(-.8, .8, .8, .92, z - .09, z + .09, 'f0b860') or M.b(z - .09, z + .09, .81, .94, -.8, .8, 'f0b860') for z in (-.5, 0, .5)]; M.b(-.4, .4, .9, 1.25, -.4, .4, WHITE); M.b(-.2, .2, 1.2, 1.5, -.2, .2, WHITE)
@prop('Board')
def board(M):                                                  # chess table; the board sits 2 above the ground
    M.bone('Body', (0, 0, 0)); T = 'Body'; W = '9a6238'; M.b(-1.5, 1.5, .4, .75, -1.5, 1.5, W, T); M.b(-.3, .3, -1.8, .5, -.3, .3, '6b4226', T); M.b(-1.0, 1.0, -2, -1.7, -1.0, 1.0, '6b4226', T); M.b(-1.2, 1.2, .74, .84, -1.2, 1.2, 'f4e2cc', T)
    [M.b(-1.2 + i * .6, -.6 + i * .6, .8, .88, -1.2 + j * .6, -.6 + j * .6, '5a4038', T, 'S') for i in range(4) for j in range(4) if (i + j) % 2]
    for x, z, c, h in ((-.9, -.9, WHITE, .5), (-.9, .3, WHITE, .8), (-.3, .9, WHITE, .5), (.9, -.3, INK, .8), (.9, .9, INK, .5), (.3, -.9, INK, .5)): M.b(x - .14, x + .14, .86, .86 + h, z - .14, z + .14, c, T, 'S'); M.b(x - .2, x + .2, .86, .98, z - .2, z + .2, c, T, 'S')
    loops(M, lambda t: {'Body': (0, 0, 0)}, lambda t: {'Body': (30 * max(0, w(.5, t)), 0, 0)})
def domino(name, c, d, h, pips):
    def make():
        M = Model(name); u = h / 4; M.bone('Body', (u, 0, 0)); M.b(-u * .45, u * .45, 0, h, -u, u, c, 'Body')
        for s in (1, -1):
            M.b(u * .43 * s, u * .5 * s, h / 2 - .05 * u, h / 2 + .05 * u, -u * .8, u * .8, d, 'Body', 'S')
            for y, z in pips: M.b(u * .43 * s, u * .52 * s, (y - .16) * u, (y + .16) * u, (z - .16) * u, (z + .16) * u, d, 'Body', 'S')
        loops(M, lambda t: {'Body': (0, 0, 0)}, lambda t: {'Body': (0, 0, 3 * w(1, t))}, lambda t: {'Body': (0, 0, 0)})
        if name == 'LastDomino': M.clips['payoffA'] = (4, False, track((0, {'Body': (0, 0, 0)}), (.7, {'Body': (0, 0, -84)}), (.9, {'Body': (0, 0, -90)}), (4, {'Body': (0, 0, -90)})))
        return M
    make.__name__ = name; ALL.append(make)
P5 = ((.6, -.5), (.6, .5), (1.0, 0), (1.4, -.5), (1.4, .5)); domino('Domino', 'fdfdf8', 'e8453c', 3.2, P5 + ((3, 0),)); domino('LastDomino', '2f3448', 'ffd23c', 6, P5 + tuple((y + 2, z) for y, z in P5))


@prop('Stool')
def stool(M): M.b(-.8, .8, 1.35, 1.6, -.8, .8, 'c98a4a'); M.b(-.7, .7, 1.58, 1.7, -.7, .7, 'e0a860'); M.b(-.2, .2, .2, 1.4, -.2, .2, '6b7280'); M.b(-.6, .6, 0, .24, -.6, .6, '4f566a')
