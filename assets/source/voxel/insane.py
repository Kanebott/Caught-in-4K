"""Cast and props of the insane moments (assets/InsaneMoments.luau is written by insane_plan.py). Monsters are voxel, people are avatars.
Monsters with two legs use the joints of the people, so every shared pose fits them."""
import cast
from cast import *
from cast import LIB, P_
from actors import lump, eye, loops, w
from kit import *
from avatar import dress
ALL = []; T_, H, HP = 'Torso', 'Head', 'Hip'
def who(name, use, build, k=1): cast.who(name, use, build, k); ALL.append(cast.ALL.pop())
def prop(name):
    def deco(fn):
        def make(): M = Model(name, 'big'); fn(M); return M
        make.__name__ = name; ALL.append(make); return make
    return deco
def posed(M, k, use):
    """shared poses for a two-legged monster"""
    M.k = k; M.clips = {}; M.use = dict(zip(('idle', 'action', 'payoffA', 'payoffB'), use.split())); M.rest = {b: v for b, v in LIB[M.use['action']][2](.13).items() if b in M.bones}
def ball(M, c, d, col, on=None, mat='S', tr=0): M._add(c, (d, d, d), [[1, 0, 0], [0, 1, 0], [0, 0, 1]], col, on, mat, 'ball', tr)


# ------------------------------------------------------------------ two-legged giants
def brute(name, col, k, use, head, belly=None, dark=None, wide=1.0, arm=1.0, claws=None, extra=None, pants=None):
    def make():
        M = Model(name, 'big'); D = dark or shade(col, .74); Bl = belly or shade(col, 1.2); a = 1.15 * wide + .42
        M.bone('Hip', (0, 1.6, 0)); M.bone('Torso', (0, 1.65, 0), 'Hip'); M.bone('Head', (0, 3.2, -.1), 'Torso')
        for s, n in ((1, 'R'), (-1, 'L')): M.bone('Arm' + n, (a * s, 2.95, 0), 'Torso'); M.bone('Fore' + n, (a * s, 2.1, 0), 'Arm' + n); M.bone('Leg' + n, (.52 * wide * s, 1.6, 0), 'Hip'); M.bone('Shin' + n, (.52 * wide * s, .9, 0), 'Leg' + n)
        M.b(-1.0 * wide, 1.0 * wide, 1.25, 1.95, -.62, .62, pants or D, HP); M.b(-1.1 * wide, 1.1 * wide, 1.8, 2.7, -.75, .7, col, T_); M.b(-1.25 * wide, 1.25 * wide, 2.5, 3.35, -.8, .85, col, T_); M.b(-.95 * wide, .95 * wide, 3.25, 3.6, -.55, .75, D, T_)
        M.b(-.78 * wide, .78 * wide, 1.75, 2.45, -.86, -.7, Bl, T_); M.b(-.95 * wide, .95 * wide, 2.5, 3.1, -.9, -.75, Bl, T_); [M.b(x - .16, x + .16, y, y + .3, .8, .98, D, T_) for x, y in ((-.7, 2.1), (.1, 2.6), (.75, 2.0), (-.3, 3.0))]
        for s, n in ((1, 'R'), (-1, 'L')):
            q = .5 * arm; x = a * s; M.b(x - q, x + q, 2.0, 3.3, -.5, .5, col, 'Arm' + n); M.b(x - q * .8, x + q * .8, 3.2, 3.45, -.38, .38, D, 'Arm' + n)
            M.b(x - q * 1.12, x + q * 1.12, .95, 2.1, -.55, .55, shade(col, .92), 'Fore' + n); M.b(x - q * 1.2, x + q * 1.2, .45, 1.0, -.62, .5, D, 'Fore' + n); [M.b(x + (i - 1) * q * .75 - q * .28, x + (i - 1) * q * .75 + q * .28, .35, .75, -.8, -.6, claws or D, 'Fore' + n) for i in range(3)]
            x = .52 * wide * s; M.b(x - .45 * wide, x + .45 * wide, .8, 1.6, -.5, .5, pants or col, 'Leg' + n); M.b(x - .42 * wide, x + .42 * wide, .1, .9, -.46, .46, col, 'Shin' + n); M.b(x - .5 * wide, x + .5 * wide, 0, .34, -.85, .5, D, 'Shin' + n); [M.b(x + (i - 1) * .3 * wide - .1, x + (i - 1) * .3 * wide + .1, 0, .2, -1.0, -.8, claws or 'fff1d6', 'Shin' + n) for i in range(3)]
        head(M); extra(M) if extra else None; posed(M, k, use); return M
    make.__name__ = name; ALL.append(make)
def ape_head(M):
    F, S_ = '3a3f52', '8a7466'; M.b(-.72, .72, 3.3, 4.35, -.85, .55, F, H); M.b(-.5, .5, 4.3, 4.75, -.5, .45, F, H); M.b(-.6, .6, 3.7, 4.05, -.98, -.8, S_, H); M.b(-.62, .62, 3.2, 3.75, -1.22, -.7, S_, H); M.b(-.42, .42, 3.32, 3.42, -1.27, -1.18, INK, H, 'S'); M.m(.08, .24, 3.6, 3.7, -1.26, -1.18, INK, on=H, mat='S')
    M.b(-.7, .7, 4.02, 4.2, -1.05, -.8, shade(F, .8), H); M.m(.14, .42, 3.76, 4.02, -1.04, -.96, WHITE, on=H, mat='S'); M.m(.2, .34, 3.8, 3.98, -1.07, -1.0, INK, on=H, mat='S'); M.m(.7, .9, 3.6, 4.0, -.3, 0, S_, on=H)
brute('Gorilla', '3a3f52', 5.2, 'Proud Climb Angry Dizzy', ape_head, '8a7466', '2b2f3f', 1.12, 1.25)
def yeti_head(M):
    F, S_ = 'eef4fb', '7fb0d8'; M.b(-.8, .8, 3.15, 4.5, -.75, .6, F, H); M.b(-.6, .6, 4.4, 4.8, -.5, .4, 'ffffff', H); M.b(-.58, .58, 3.4, 4.1, -.88, -.7, S_, H); M.b(-.45, .45, 3.42, 3.62, -.94, -.86, '2f4a6b', H, 'S'); M.m(.2, .34, 3.56, 3.78, -.97, -.9, WHITE, on=H, mat='S')
    M.m(.12, .44, 3.78, 4.04, -.94, -.86, WHITE, on=H, mat='S'); M.m(.2, .34, 3.8, 3.98, -.98, -.92, INK, on=H, mat='S'); M.b(-.62, .62, 4.05, 4.24, -.95, -.7, F, H); M.m(.7, 1.2, 4.2, 4.5, -.2, .15, 'c8a878', on=H); M.m(1.05, 1.3, 4.4, 5.0, -.18, .12, 'e8d0a0', on=H); [M.b(x - .14, x + .14, 2.9, 3.35, -.85, -.6, F, H) for x in (-.5, -.17, .17, .5)]
brute('Yeti', 'eef4fb', 3.6, 'Angry Hammer Cheer Hug', yeti_head, 'cfe0f2', 'b8cce4', 1.1, 1.2, '4a6b8a')
def troll_head(M):
    F = '7fae5a'; M.b(-.85, .85, 3.2, 4.3, -.8, .55, F, H); M.b(-.6, .6, 4.2, 4.5, -.6, .4, shade(F, 1.1), H); M.b(-.7, .7, 3.05, 3.5, -1.0, -.5, shade(F, .9), H); M.b(-.26, .26, 3.55, 4.0, -1.25, -.78, shade(F, .8), H); M.m(.35, .55, 3.4, 3.85, -1.06, -.94, WHITE, on=H, mat='S'); eye(M, .5, 3.95, -.84, .2, H)
    M.m(.8, 1.4, 3.7, 4.1, -.2, .1, F, on=H); M.b(-.2, .2, 4.4, 5.3, -.3, .1, 'ff5a8a', H); M.b(-.14, .14, 5.2, 5.6, -.5, -.1, 'ff8ab0', H); M.b(-.9, .9, 4.14, 4.34, -.9, .62, 'e8453c', H)
brute('Troll', '7fae5a', 4.4, 'Proud Surf Cheer Sit', troll_head, 'a8cc7a', '5a8440', 1.25, 1.1, None, lambda M: [M.b(-1.3 + i * .62, -.9 + i * .62, 2.6, 3.0, -.95, -.86, 'ffd23c', T_) for i in range(5)], 'e8453c')
def stone(name):                                               # bronze hero who has stood still for a hundred years
    M = person(name, '6fae9c', '5f9a8a', '5f9a8a', '4f8474', glove='6fae9c', plain=True, boots=True, buff=1.15); face(M, '3a5a50', 'happy', 'grin'); beard('4f8474')(M); hat(M, ('TopHat', '4f8474', None), ('HatBand', '3f6a5e', None)); cape('4f8474')(M); return M
who('BronzeMayor', 'Proud Yawn Phone Dance', stone, 4.4)


# ------------------------------------------------------------------ giant animals
def four_legs(M, w_, y, zf, zb, col, foot, r=2.2, on='Body'):
    for s, n in ((1, 'R'), (-1, 'L')):
        for z, f in ((zf, 'F'), (zb, 'B')): j = 'Leg' + f + n; M.bone(j, (w_ * s, y, z), on); M.b(w_ * s - r, w_ * s + r, 1.6, y + r, z - r, z + r, col, j); M.b(w_ * s - r * 1.15, w_ * s + r * 1.15, 0, 2.4, z - r * 1.7, z + r * 1.1, foot, j)
def walk4(t, f=.8, a=22): return {'LegFR': (a * w(f, t), 0, 0), 'LegBL': (a * w(f, t), 0, 0), 'LegFL': (-a * w(f, t), 0, 0), 'LegBR': (-a * w(f, t), 0, 0)}
@prop('GiantCat')
def giant_cat(M):
    O, D, C_, Pk = 'ff9d3b', 'd9701a', 'fff0d9', 'ff9eb0'; B = 'Body'; M.bone(B, (0, 12, 0)); M.bone(H, (0, 23, -13), B); M.bone('Tail', (0, 20, 15), B); M.bone('Tail2', (0, 32, 19), 'Tail')
    lump(M, 0, 17, 1, 7.5, 6.5, 17, O, B); M.b(-5, 5, 10, 12, -12, 13, C_, B); M.b(-5.5, 5.5, 12, 22, -17.4, -13, C_, B); [M.b(-7.8, 7.8, 17, 24.2, z, z + 2, D, B) for z in (-6, 0, 6, 12)]
    lump(M, 0, 29, -19, 9, 6.6, 7.5, O, H); M.b(-5, 5, 23.5, 28, -28.5, -25, C_, H); M.b(-1.2, 1.2, 27.4, 28.8, -29.2, -28, Pk, H, 'S'); M.b(-2.4, 2.4, 25.4, 25.9, -28.8, -28.3, INK, H, 'S'); [M.b(x - .8, x + .8, 34, 37.4, -25, -16, D, H) for x in (-3, 0, 3)]
    for s in (1, -1):
        M.b(3.4 * s, 9 * s, 35, 39, -20, -16.5, O, H); M.b(5.4 * s, 8.6 * s, 39, 42, -19.5, -17, D, H); M.b(4.6 * s, 7.8 * s, 35.5, 39, -20.6, -19.9, Pk, H, 'S'); M.b(2.4 * s, 6.8 * s, 28.6, 33.4, -27.6, -26.2, 'd8ff6a', H, 'S'); M.b(3.6 * s, 6 * s, 28.9, 33.1, -28, -27.4, INK, H, 'S'); M.b(3.8 * s, 4.7 * s, 31.4, 32.6, -28.3, -27.9, WHITE, H, 'S')
        for y in (25.4, 27): M.b(5 * s, 12 * s, y, y + .35, -27, -26.6, WHITE, H, 'S')
    M.b(-8, 8, 22, 23.6, -20, -12, 'e8343c', B, 'S'); ball(M, (0, 21, -20.5), 3.4, GOLD, B)
    four_legs(M, 5, 13, -11, 13, O, C_, 2.6); M.b(-1.8, 1.8, 18.5, 32, 14.5, 18, O, 'Tail'); M.b(-2, 2, 31, 38, 16.5, 21, D, 'Tail2'); M.b(-1.6, 1.6, 37.5, 42, 15.5, 19.5, C_, 'Tail2')
    tail = lambda t, a=20: {'Tail': (0, 0, a * w(.4, t)), 'Tail2': (0, 0, a * 1.3 * w(.4, t, -.8))}
    loops(M, lambda t: add(tail(t), {H: (6 * w(.25, t), 18 * w(.25, t), 0)}), lambda t: add(tail(t, 30), {'LegFR': (46 + 40 * w(1, t), 0, -8), H: (-16, 10 * w(1, t), 0), B: (3, 0, 0)}),
          lambda t: add(tail(t, 8), {B: (0, 0, 0, 0, -10 + .4 * w(.25, t), 0), 'LegFR': (86, 0, 0), 'LegFL': (86, 0, 0), 'LegBR': (-86, 0, 0), 'LegBL': (-86, 0, 0), H: (-14, 0, 5)}), lambda t: add(walk4(t, 1.5, 34), tail(t, 14), {H: (-10, 0, 0)}), L=4)
@prop('KaijuDuck')
def duck(M):
    Y, D, O = 'ffd52e', 'f0b414', 'ff8a1f'; B = 'Body'; M.bone(B, (0, 8, 0)); M.bone(H, (0, 26, -7), B); M.bone('Jaw', (0, 33, -15), H)
    lump(M, 0, 16, 1, 14, 9, 17, Y, B); M.b(-10, 10, 23, 27, -12, 10, shade(Y, 1.06), B); M.b(-7, 7, 20, 27, 14, 20, Y, B); M.b(-4.5, 4.5, 25, 30, 17, 22, D, B); M.b(-10, 10, 6.4, 9, -12, 13, D, B)
    lump(M, 0, 36, -8, 9.4, 8, 9, Y, H); M.b(-6, 6, 25, 30, -13, -1, Y, H); M.b(-5.4, 5.4, 33.4, 36.4, -24.5, -15, O, H); M.b(-4.6, 4.6, 31.4, 33.4, -23, -15, shade(O, .86), 'Jaw'); M.m(1, 2, 36.3, 36.8, -22, -20, 'c25f10', on=H, mat='S')
    for s, n in ((1, 'R'), (-1, 'L')):
        M.b(6.2 * s, 9.9 * s, 36.6, 41.6, -14.5, -10, WHITE, H, 'S'); M.b(7 * s, 10.2 * s, 37, 41, -15, -11.5, INK, H, 'S'); M.b(8 * s, 10.5 * s, 39.4, 40.6, -15.3, -14, WHITE, H, 'S')
        M.bone('Wing' + n, (13 * s, 21, -4), B); M.b(12.6 * s, 16.6 * s, 11, 22, -8, 10, D, 'Wing' + n); M.b(13 * s, 16 * s, 13, 20, 9, 15, shade(D, .92), 'Wing' + n)
        M.bone('Leg' + n, (6 * s, 9, 0), B); M.b(4.4 * s, 7.6 * s, 1, 9, -1.6, 1.6, O, 'Leg' + n); M.b(2 * s, 10 * s, 0, 1.6, -8, 3, O, 'Leg' + n); [M.b((3.4 + i * 2.6) * s - .8, (3.4 + i * 2.6) * s + .8, 0, 1.4, -10, -8, shade(O, .9), 'Leg' + n) for i in range(3)]
    M.b(-4, 4, 43.6, 45, -11, -5, GOLD, H, 'S'); [M.b(x - .9, x + .9, 45, 48, z - .9, z + .9, GOLD, H, 'S') for x in (-3, 3) for z in (-10, -6)]
    wad = lambda t: {'LegR': (28 * w(.75, t), 0, 0), 'LegL': (-28 * w(.75, t), 0, 0), B: (0, 0, 7 * w(.75, t)), H: (0, 0, -8 * w(.75, t)), 'WingR': (0, 0, 8 + 8 * w(1.5, t)), 'WingL': (0, 0, -8 - 8 * w(1.5, t))}
    loops(M, wad, wad, lambda t: {B: (0, 0, 0, 0, -6.4, 0), H: (4 * w(.25, t), 24 * w(.25, t), 0), 'LegR': (80, 0, 0), 'LegL': (80, 0, 0)}, lambda t: {'WingR': (0, 0, 70 + 30 * w(2, t)), 'WingL': (0, 0, -70 - 30 * w(2, t)), H: (16, 0, 0), 'Jaw': (-32, 0, 0)}, L=4)
@prop('Rex')
def rex(M):
    G, D, L_ = 'd9583f', '9c3a30', 'ffd9a0'; B = 'Body'; M.bone(B, (0, 11, 0)); M.bone(H, (0, 20, -6), B); M.bone('Jaw', (0, 21, -8), H); M.bone('Tail', (0, 13, 6), B); M.bone('Tail2', (0, 14, 14), 'Tail')
    M.b(-4, 4, 9, 18, -6, 7, G, B); M.b(-3.4, 3.4, 17, 23, -8.5, -2, G, B); M.b(-3, 3, 8.4, 17, -7, 4, L_, B); [M.b(-4.15, 4.15, 13 + (i % 2), 18.2, z, z + 1.3, D, B) for i, z in enumerate((-4, -1, 2, 5))]; [M.b(-.6, .6, y, y + 2, z, z + 1.6, 'ffb52e', B) for y, z in ((22.5, -4), (18, 0), (18, 4))]
    M.b(-4, 4, 22, 28, -12, -3, G, H); M.b(-3.4, 3.4, 22.6, 26.4, -19, -11, shade(G, 1.08), H); M.m(1, 1.9, 26.2, 26.8, -18.4, -17.4, INK, on=H, mat='S'); [M.m(2.6, 3.3, 21.4, 22.8, -18.6 + i * 2, -17.6 + i * 2, WHITE, on=H, mat='S') for i in range(4)]; [M.b(x - .5, x + .5, 21.4, 22.8, -19.1, -18.4, WHITE, H, 'S') for x in (-1.8, 0, 1.8)]
    M.b(-3, 3, 19.4, 21.2, -17.6, -7, G, 'Jaw'); M.b(-2.2, 2.2, 21.1, 21.5, -16.6, -8, 'ff7d8a', 'Jaw', 'S'); eye(M, 2.7, 26.6, -12.2, 1.1, H)
    for s, n in ((1, 'R'), (-1, 'L')):
        M.joint('Br' + n, (2.7 * s, 28.2, -12.4), rz=16 * s, parent=H); M.b(1.2 * s, 4.3 * s, 27.9, 28.7, -13, -12, D, 'Br' + n); M.bone('Arm' + n, (3.4 * s, 16, -6), B); M.b(3 * s, 4.4 * s, 13.6, 16.4, -7.6, -6, G, 'Arm' + n); M.b(3 * s, 4.4 * s, 13.2, 14.4, -9.4, -7, D, 'Arm' + n)
        M.bone('Leg' + n, (3.8 * s, 11, 1), B); M.b(2.2 * s, 5.8 * s, 5, 13, -2.4, 4, G, 'Leg' + n); M.b(2.6 * s, 5.2 * s, 1, 6, 0, 3, D, 'Leg' + n); M.b(2 * s, 6 * s, 0, 1.6, -4.6, 3, D, 'Leg' + n); [M.b((2.6 + i * 1.3) * s - .45, (2.6 + i * 1.3) * s + .45, 0, 1, -5.6, -4.4, WHITE, 'Leg' + n, 'S') for i in range(3)]
    M.b(-2.8, 2.8, 10, 16, 5.5, 14, G, 'Tail'); M.b(-1.6, 1.6, 12, 15.4, 13, 21, G, 'Tail2'); M.b(-.8, .8, 13, 14.8, 20, 25, D, 'Tail2')
    run = lambda t, f=1.5: {'LegR': (36 * w(f, t), 0, 0), 'LegL': (-36 * w(f, t), 0, 0), B: (-6, 0, 3 * w(f, t), 0, .6 * abs(w(f, t)), 0), 'Tail': (0, 14 * w(f, t), 0), 'Tail2': (0, 18 * w(f, t, -1), 0), H: (8, 0, 0), 'Jaw': (-16 - 10 * w(f, t), 0, 0), 'ArmR': (20 * w(3, t), 0, 0), 'ArmL': (-20 * w(3, t), 0, 0)}
    loops(M, run, run, lambda t: {H: (14, 14 * w(.5, t), 0), 'Jaw': (-34 - 5 * w(4, t), 0, 0), 'Tail': (0, 20 * w(.5, t), 0), 'Tail2': (0, 24 * w(.5, t, -1), 0), B: (-4, 0, 0)}, run)
@prop('Mammoth')
def mammoth(M):
    F, D, I = '8a5638', '6b3f28', 'fff1d6'; B = 'Body'; M.bone(B, (0, 9, 0)); M.bone(H, (0, 17, -9), B); M.bone('Trunk', (0, 14, -17), H); M.bone('Trunk2', (0, 8, -18), 'Trunk')
    lump(M, 0, 14, 1, 7.4, 6.4, 11, F, B); lump(M, 0, 21.5, -3, 5, 2.4, 5, D, B); M.b(-7.8, 7.8, 5.4, 9, -8, 9, D, B); [M.b(x - 1, x + 1, 4, 6, z - 1, z + 1, D, B) for x in (-6, 0, 6) for z in (-6, 0, 6)]; M.b(-.8, .8, 9, 16, 11.8, 13.2, D, B)
    lump(M, 0, 18.5, -13, 5.4, 5, 5, F, H); lump(M, 0, 24.5, -12, 3.6, 2, 3, D, H); eye(M, 2.8, 19.4, -18, 1.1, H); [M.b((5 if s > 0 else -9.4), (9.4 if s > 0 else -5), 14, 21, -12, -10.6, shade(F, .9), H) for s in (1, -1)]
    for s in (1, -1): M.b(2.4 * s, 4 * s, 12, 14.4, -20, -16, I, H); M.b(2.6 * s, 4.2 * s, 9.6, 12.4, -23.4, -19, I, H); M.b(2.2 * s, 3.6 * s, 11, 16, -25, -22.8, I, H)
    M.b(-1.7, 1.7, 7.6, 16, -19.4, -16.4, F, 'Trunk'); M.b(-1.3, 1.3, 2.6, 8.2, -19.6, -17, shade(F, .92), 'Trunk2'); M.b(-1.4, 1.4, 1.8, 3.2, -21.2, -17.2, D, 'Trunk2'); four_legs(M, 4.6, 9, -6, 7, F, D, 2.3)
    for x in (-4.6, 4.6):
        for z in (-6, 7): M.b(x - .35, x + .35, -.7, 0, z - 4.6, z + 3, 'c9d6e6', 'Leg' + ('F' if z < 0 else 'B') + ('R' if x > 0 else 'L'), 'S')
    tr = lambda t, a: {'Trunk': (a + 8 * w(.5, t), 8 * w(.5, t), 0), 'Trunk2': (a * 1.2, 0, 0)}
    loops(M, lambda t: add(tr(t, 0), walk4(t, .5, 6)), lambda t: add(tr(t, 60), {H: (12, 0, 5 * w(1, t))}, walk4(t, 1, 14)), lambda t: add(tr(t, 40), {'LegFR': (70, 0, 0), 'LegBL': (-60, 0, 0), B: (-8, 0, 6 * w(.5, t))}), lambda t: add(tr(t, 80), {H: (18, 0, 0)}))
@prop('SandWorm')
def worm(M):
    """arch of rings: stands out of the ground, mouth on top; rises and falls with the plan"""
    A, D, Pk = 'e0a05a', 'b8743a', 'ff8a9a'; prev = None
    for i in range(7):
        n = 'S%d' % i; M.bone(n, (0, -14 + i * 7, 0), prev); prev = n; r = 7.4 - i * .25; lump(M, 0, -10.5 + i * 7, 0, r, 3, r, A if i % 2 else shade(A, .93), n); M.b(-r * .74, r * .74, -13.4 + i * 7, -7.6 + i * 7, -r - .5, -r + .4, 'ffe3b0', n); [M.b(x - .7, x + .7, -9 + i * 7, -7 + i * 7, r - .4, r + 1.4, D, n) for x in (-3, 0, 3)]
    M.bone(H, (0, 35, 0), prev); lump(M, 0, 37, 0, 8.4, 3, 8.4, A, H); M.b(-5.4, 5.4, 38, 41, -5.4, 5.4, Pk, H, 'S'); M.b(-4, 4, 40.9, 41.3, -4, 4, '4a1f2a', H, 'S')
    for i in range(12): a = TAU * i / 12; M._add((6.4 * C(a), 41.6, 6.4 * S(a)), (1.5, 4, 1.5), rot(ry=-math.degrees(a)), WHITE, H, 'S', 'box', 0)
    for s in (1, -1): M.b(2.4 * s, 5.4 * s, 35.6, 39, -9.2, -8.2, WHITE, H, 'S'); M.b(2.8 * s, 4.4 * s, 36, 38.6, -9.6, -9, INK, H, 'S'); M.b(1.8 * s, 6 * s, 39, 40, -9.6, -8, D, H)
    sway = lambda t, a=4: {**{'S%d' % i: (a * w(.5, t, -.5 * i), 0, a * w(.25, t, -.5 * i)) for i in range(1, 7)}, H: (0, 0, 5 * w(.5, t, -3))}
    loops(M, sway, lambda t: add(sway(t, 5), {'S3': (-9, 0, 0), 'S4': (-13, 0, 0), 'S5': (-16, 0, 0), 'S6': (-18, 0, 0), H: (-14 + 10 * w(2, t), 0, 0)}), lambda t: sway(t, 7), lambda t: add(sway(t, 3), {'S5': (10, 0, 0), 'S6': (12, 0, 0)}), L=4)
def tentacle(name, turn):
    @prop(name)
    def f(M):
        A, D = 'c2458a', '8a2a6a'; prev = None
        for i in range(8):
            n = 'S%d' % i; y = -10 + i * 5.6; r = 3.6 - i * .36; M.bone(n, (0, y, 0), prev); prev = n; M.b(-r, r, y - .2, y + 5.8, -r, r, A if i % 2 else shade(A, .92), n); M.b(-r * .74, r * .74, y, y + 5.6, r - .1, r + .4, D, n); [M._add((x * r, y + 2.8, -r - .2), (.7, 1.5, 1.5), rot(ry=90), 'ffc2dc', n, 'S', 'cyl', 0) for x in (-.45, .45)]
        f_ = lambda t, a, b: {'S%d' % i: (a + 7 * w(.5, t, -.6 * i), 0, b + 6 * w(.25, t, -.5 * i + turn)) for i in range(1, 8)}
        loops(M, lambda t: f_(t, 3, 0), lambda t: f_(t, 14, 4 * (1 if turn > 0 else -1)), lambda t: f_(t, 16, 0), lambda t: f_(t, -4, 8 * w(1, t)), L=4)
for n, t in (('TentacleA', 1), ('TentacleB', -1), ('TentacleC', 2)): tentacle(n, t)
@prop('Shark')
def shark(M):                                                  # on a jet ski, with sunglasses
    G, L_ = '6f88a8', 'eef4fb'; B = 'Body'; M.bone(B, (0, 1, 0)); M.bone(H, (0, 6, -1), B); M.bone('Jaw', (0, 7, -2.4), H)
    M.b(-2, 2, 0, 1.8, -5.5, 5, 'e8453c', B, 'S'); M.b(-1.5, 1.5, .4, 2.2, -7, -5, 'e8453c', B, 'S'); M.b(-1.2, 1.2, 1.8, 2.9, -1.4, 4, INK, B, 'S'); M.b(-.5, .5, 1.8, 4.4, -4, -3, WHITE, B, 'S'); M.b(-1.8, 1.8, 4.2, 4.6, -3.8, -3.2, INK, B, 'S'); M.b(-2.05, 2.05, .9, 1.3, -5, 4.6, GOLD, B, 'S')
    M.b(-1.5, 1.5, 2.8, 7, -1.4, 1.6, G, B); M.b(-1.2, 1.2, 2.8, 6.8, -1.7, -1.2, L_, B); M.b(-.3, .3, 5, 8.4, 1.4, 3, G, B); M.b(-1.7, 1.7, 7.4, 9.4, -3.4, 1.2, G, H); M.b(-1.3, 1.3, 7.8, 9, -4.8, -3.2, G, H); [M.b(x - .18, x + .18, 7, 7.5, -4.2, -3.8, WHITE, H, 'S') for x in (-1, -.5, 0, .5, 1)]
    M.b(-1.4, 1.4, 6.4, 7.1, -4, 0, L_, 'Jaw'); M.b(-1.85, 1.85, 8.3, 9, -3.7, -3.2, INK, H, 'S'); M.m(1.6, 1.9, 8.6, 8.9, -3.4, .4, INK, on=H, mat='S')
    for s, n in ((1, 'R'), (-1, 'L')): M.bone('Arm' + n, (1.5 * s, 5.8, -.6), B); M.joint('Fi' + n, (1.5 * s, 5.8, -.6), rx=52, parent='Arm' + n); M.b(1.4 * s, 2.0 * s, 2.6, 6, -1.2, 0, shade(G, .85), 'Fi' + n)
    loops(M, lambda t: {H: (0, 10 * w(.5, t), 0)}, lambda t: {H: (6, 0, 4 * w(2, t)), B: (0, 0, 3 * w(2, t))}, lambda t: {'ArmR': (100 + 10 * w(2, t), 0, 0), H: (10, 0, 8 * w(1, t)), 'Jaw': (-16, 0, 0)}, lambda t: {H: (0, 30 * w(2, t), 0), 'Jaw': (-26, 0, 0), 'ArmR': (90 + 40 * w(3, t), 0, 0), 'ArmL': (90 - 40 * w(3, t), 0, 0)})
@prop('Cow')
def cow(M):
    W_, K_ = 'fbfaf4', '2b2f3a'; B = 'Body'; M.bone(B, (0, 3, 0)); M.bone(H, (0, 5, -3), B); M.b(-1.5, 1.5, 2.4, 5.4, -3, 3, W_, B); [M.b(x0, x1, y0, y1, z0, z1, K_, B) for x0, x1, y0, y1, z0, z1 in ((1, 1.58, 3.4, 5, -2, 0), (-1.58, -1, 3, 4.6, 0, 2.2), (-1, .8, 5, 5.46, .4, 2.2), (.6, 1.56, 3, 4.2, 1.6, 2.8))]; M.b(-.7, .7, 2, 2.5, 1, 2.4, 'ffb0c0', B); M.b(-.14, .14, 3, 5, 3, 3.2, K_, B)
    M.b(-1.1, 1.1, 4.4, 6.6, -5, -3, W_, H); M.b(-1.2, 1.2, 4.2, 5.2, -5.7, -4.8, 'ffb0c0', H); M.m(.3, .6, 4.6, 4.9, -5.78, -5.6, 'c2708a', on=H, mat='S'); eye(M, .62, 5.9, -5.05, .34, H); M.m(1, 1.9, 5.8, 6.3, -4.2, -3.8, K_, on=H); M.m(.7, 1, 6.5, 7.2, -4.2, -3.8, 'e8d0a0', on=H); M.b(-.9, .9, 4, 4.4, -4.6, -3, 'e8343c', H, 'S'); ball(M, (0, 3.7, -4.6), .8, GOLD, H)
    for s, n in ((1, 'R'), (-1, 'L')):
        for z, f in ((-2.2, 'F'), (2.2, 'B')): j = 'Leg' + f + n; M.bone(j, (1 * s, 2.6, z), B); M.b(.6 * s, 1.4 * s, .5, 2.8, z - .4, z + .4, W_, j); M.b(.55 * s, 1.45 * s, 0, .6, z - .45, z + .45, K_, j)
    loops(M, lambda t: {H: (-20 + 6 * w(1, t), 0, 0)}, lambda t: add(walk4(t, 3, 50), {H: (8, 16 * w(1, t), 0)}), lambda t: {H: (0, 12 * w(.5, t), 0)}, lambda t: {'LegFR': (30, 0, 10), 'LegFL': (30, 0, -10), 'LegBR': (-10, 0, 16), 'LegBL': (-10, 0, -16), H: (10, 0, 10 * w(1, t))}); M.k = 1.15
def penguin(name, hat_=None):
    @prop(name)
    def f(M):
        K_, O = '2b3350', 'ff9a1f'; B = 'Body'; M.bone(B, (0, .4, 0)); M.bone(H, (0, 3, 0), B); M.b(-1.1, 1.1, .3, 3.1, -.9, .9, K_, B); M.b(-.85, .85, .4, 2.9, -1.02, -.85, WHITE, B); M.b(-.9, .9, 3, 4.6, -.85, .8, K_, H); M.b(-.7, .7, 3.1, 4.1, -.95, -.8, WHITE, H); M.b(-.3, .3, 3.4, 3.75, -1.5, -.9, O, H, 'S'); eye(M, .42, 4.0, -.97, .2, H)
        for s, n in ((1, 'R'), (-1, 'L')): M.bone('Arm' + n, (1.1 * s, 2.8, 0), B); M.b(1.05 * s, 1.4 * s, 1.1, 2.9, -.5, .5, K_, 'Arm' + n); M.bone('Leg' + n, (.5 * s, .4, 0)); M.b(.1 * s, .95 * s, 0, .35, -1.1, .5, O, 'Leg' + n)
        if hat_ == 'boss': M.b(-1, 1, 4.5, 4.9, -1, .9, '3f7f4a', H, 'S'); M.b(-1.1, 1.1, 4.45, 4.6, -1.5, .9, '2f5f38', H, 'S'); M.b(-.2, .2, 4.55, 4.85, -1.08, -.98, GOLD, H, 'S')
        if hat_ == 'mask': M.b(-.95, .95, 3.8, 4.25, -.94, .86, 'e8343c', H, 'S'); eye(M, .42, 4.0, -.99, .2, H)
        wad = lambda t, a=0: {'LegR': (30 * w(2.5, t), 0, 0), 'LegL': (-30 * w(2.5, t), 0, 0), B: (0, 0, 9 * w(2.5, t)), 'ArmR': (a, 0, 12), 'ArmL': (a, 0, -12)}
        loops(M, lambda t: {H: (0, 34 * w(.5, t), 0)}, lambda t: wad(t, 170), lambda t: {**wad(t), 'ArmR': (0, 0, 90 + 40 * w(2.5, t)), 'ArmL': (0, 0, -90 - 40 * w(2.5, t))}, lambda t: wad(t, 60)); M.k = 1.1
for n, h_ in (('PenguinBoss', 'boss'), ('PenguinA', 'mask'), ('PenguinB', 'mask'), ('PenguinC', None), ('PenguinD', None)): penguin(n, h_)
@prop('BabyDino')
def baby_dino(M):
    G, D = '7ed860', '4aa548'; B = 'Body'; M.bone(B, (0, 1.4, 0)); M.bone(H, (0, 3.4, -.6), B); M.bone('Jaw', (0, 3.9, -1), H); M.bone('Tail', (0, 1.6, 1.4), B); M.b(-1.2, 1.2, .8, 3.6, -1.2, 1.5, G, B); M.b(-.9, .9, .8, 3.2, -1.34, -1.1, 'f4ffd0', B); M.b(-1.6, 1.6, 4, 6.4, -2, 1, G, H); M.b(-1.1, 1.1, 4, 5, -2.9, -1.9, shade(G, 1.1), H); eye(M, .85, 5.4, -2.05, .5, H); M.b(-1, 1, 3.5, 4, -2.7, -.6, G, 'Jaw'); [M.b(-.25, .25, y, y + .8, z, z + .7, 'ff8a3c', on) for y, z, on in ((6.3, -.8, H), (6.2, .2, H), (3.4, .6, B))]
    M.b(-.6, .6, 1, 2, 1.4, 3.4, D, 'Tail')
    for s, n in ((1, 'R'), (-1, 'L')): M.bone('Leg' + n, (.8 * s, 1.2, 0)); M.b(.3 * s, 1.3 * s, 0, 1.3, -.9, .7, D, 'Leg' + n); M.bone('Arm' + n, (1.1 * s, 2.8, -.8), B); M.b(1 * s, 1.4 * s, 2, 2.9, -1.5, -.8, D, 'Arm' + n)
    M.b(-1.5, 1.5, 6.3, 7.1, -1.6, .8, 'efe6d6', H, 'S'); f = lambda t, a=30: {'LegR': (a * w(2.5, t), 0, 0), 'LegL': (-a * w(2.5, t), 0, 0), 'Tail': (0, 24 * w(2.5, t), 0), H: (0, 0, 8 * w(1.5, t)), 'ArmR': (40 * w(3, t), 0, 0), 'ArmL': (-40 * w(3, t), 0, 0)}
    loops(M, lambda t: f(t, 0), lambda t: f(t, 8), f, lambda t: add(f(t, 0), {'Jaw': (-36, 0, 0), H: (10, 0, 0)}))


# ------------------------------------------------------------------ things that move by themselves
def twister(name, cols, bits):
    @prop(name)
    def f(M):
        prev = None; n = 9
        for i in range(n):
            b = 'R%d' % i; M.bone(b, (0, i * 6, 0)); r = 2.6 + (i / (n - 1)) ** 1.25 * 15; c = cols[i % len(cols)]
            for q in range(2): M.joint('%s_%d' % (b, q), (0, i * 6, 0), ry=45 * q + 20 * i, parent=b); M.b(-r, r, i * 6, i * 6 + 5.4, -r * .52, r * .52, c, '%s_%d' % (b, q), 'S', tr=.45)
            for q in range(3): a = q * 2.1 + i; x, z = (r + 1.4) * C(a), (r + 1.4) * S(a); M._add((x, i * 6 + 3, z), bits[1], rot(30 * q, 50 * i, 20), bits[0][(i + q) % len(bits[0])], b, 'S', 'box', 0)
        spin = lambda t, a=1.6: {'R%d' % i: (0, 360 * t * (3 if i < 4 else 2), 0, a * w(.5, t, -.5 * i) * i * .5, 0, a * w(.5, t, -.5 * i + 1.5) * i * .5) for i in range(n)}
        loops(M, spin, spin, spin, spin)
twister('DustTornado', ('c9a878', 'b8946a', 'd8bc90'), (('8a5a34', '6b7f3a', 'a87848'), (1.8, 1.0, 1.4)))
twister('MoneyTwister', ('8fd8a0', '6fc48a', 'b8f0c0'), (('4fae5a', '7fe08a', 'fff3c8'), (2.8, .16, 1.4)))
@prop('MeteorRock')
def meteor(M): M.bone('Body', (0, 4.6, 0)); lump(M, 0, 4.6, 0, 4.4, 3.4, 4.2, '4a4252', 'Body'); [M.b(x - .7, x + .7, y - .5, y + .5, z - .6, z + .6, c, 'Body', 'N') for x, y, z, c in ((2, 6, -4, 'ff8a2c'), (-2.6, 3.4, -3.6, 'ffb52e'), (.4, 4.6, -4.4, 'ff6a1c'), (4.2, 4, 1, 'ff8a2c'), (-4.2, 5.4, .6, 'ffb52e'), (0, 8.6, 1, 'ff6a1c'), (1, 5, 4.2, 'ff8a2c'))]; loops(M, lambda t: {'Body': (360 * w(.25, t) * .2, 0, 0)}, lambda t: {'Body': (0, 0, 3 * w(4, t))})
@prop('MeteorEggHalf')
def egg(M):
    for i in range(8): a = TAU * i / 8; M._add((3.4 * C(a), 1.7, 3.4 * S(a)), (1.2, 3.4 + .8 * (i % 2), 2.8), rot(ry=-math.degrees(a)), '4a4252', None, 'P', 'box', 0); M._add((2.7 * C(a), 1.5, 2.7 * S(a)), (.5, 2.8, 2.4), rot(ry=-math.degrees(a)), 'ff8a2c', None, 'N', 'box', 0)
@prop('CraterRing')
def crater(M):
    for i in range(14): a = TAU * i / 14; k = 1 + .3 * (i % 3); M._add((9 * C(a), .9 * k - .3, 9 * S(a)), (3.4, 2 * k, 4.4), rot(8 * (i % 2), -math.degrees(a), 24), ('b8743a', '9c5f30', 'd09050')[i % 3], None, 'P', 'box', 0)
    M.b(-6, 6, 0, .2, -6, 6, '4a3a34', mat='S')
@prop('Geyser')
def geyser(M):
    M.bone('Body', (0, 0, 0)); prev = 'Body'
    for i in range(7): b = 'W%d' % i; M.bone(b, (0, i * 6, 0), prev); prev = b; r = 2.2 + .22 * i; M.b(-r, r, i * 6, i * 6 + 6.2, -r * .7, r * .7, '7ccfff', b, 'S', tr=.25); M.b(-r * .7, r * .7, i * 6, i * 6 + 6.1, -r, r, 'b8e8ff', b, 'S', tr=.25)
    for i in range(8): a = TAU * i / 8; M._add((4 * C(a), 41, 4 * S(a)), (3.4, 2.4, 3), rot(0, -math.degrees(a), -28), 'e8f8ff', prev, 'S', 'box', .1)
    M.b(-4.6, 4.6, 0, 1.4, -4.6, 4.6, 'e8f8ff', 'Body', 'S', tr=.15); loops(M, lambda t: {'W%d' % i: (0, 40 * w(2, t, -i), 0, .3 * w(2, t, -i), 0, 0) for i in range(7)})
def bubble(name, d):
    @prop(name)
    def f(M): M.bone('Body', (0, 0, 0)); ball(M, (0, d / 2, 0), d, 'ff7ac0', 'Body', 'S', .18); ball(M, (-d * .2, d * .72, -d * .3), d * .2, 'ffd0ea', 'Body', 'S', .1); M.b(-.3, .3, -.5, .4, -.3, .3, 'ff5aa8', 'Body', 'S'); loops(M, lambda t: {'Body': (3 * w(1, t), 0, 4 * w(.5, t))})
for n, d in (('Bubble1', 5), ('Bubble2', 12), ('Bubble3', 22)): bubble(n, d)
@prop('GumSplat')
def gum(M): [M.b(-a, a, 0, y, -b, b, c, mat='S') for a, b, y, c in ((9, 5, .3, 'ff7ac0'), (5, 9, .32, 'ff7ac0'), (6, 6, .7, 'ff5aa8'))]; [M.b(x - 1.4, x + 1.4, 0, .3, z - 1.4, z + 1.4, 'ff7ac0', mat='S') for x, z in ((12, 3), (-11, 6), (4, -12), (-6, -11), (9, 10))]
@prop('BigBeam')
def beam(M):
    M.bone('Body', (0, 0, 0)); [M.b(-r, r, y, y + 8, -r * .8, r * .8, c, 'Body', 'N', tr=.72) for i, (r, y, c) in enumerate(((9.4, 0, '8affdc'), (7.6, 8, '9affe0'), (5.8, 16, 'b4ffe8')))]; [M.b(-r, r, y, y + .5, -r, r, 'e4fff6', 'Body', 'N', tr=.45) for r, y in ((9.8, .2), (9, 6), (7.8, 12), (6.4, 18))]; loops(M, lambda t: {'Body': (0, 360 * t / 2, 0)})
@prop('MotherShip')
def ufo(M):
    A, D = 'c4ccdc', '5a6684'; B = 'Body'; M.bone(B, (0, 0, 0)); M.bone('Ring', (0, 4, 0), B)
    for r, y0, y1, c in ((8, 0, 1.4, D), (13, 1.2, 2.8, A), (17, 2.6, 5.2, A), (13, 5, 6.6, shade(A, 1.08)), (9, 6.4, 7.8, A)): M.b(-r, r, y0, y1, -r * .42, r * .42, c, B); M.joint('A%d' % r + str(y0), (0, 0, 0), ry=45, parent=B); M.b(-r, r, y0, y1, -r * .42, r * .42, c, 'A%d' % r + str(y0)); M.b(-r * .42, r * .42, y0, y1, -r, r, c, B); M.b(-r * .42, r * .42, y0, y1, -r, r, c, 'A%d' % r + str(y0))
    ball(M, (0, 8, 0), 13, 'a8f0ff', B, 'S', .35); M.b(-4, 4, -.3, .1, -4, 4, '8affdc', B, 'N')
    for i in range(12): a = TAU * i / 12; M._add((15.6 * C(a), 3.9, 15.6 * S(a)), (1.8, 1.6, 1.8), rot(ry=-math.degrees(a)), ('ff5a8a', 'ffd84a', '7ee070')[i % 3], 'Ring', 'N', 'box', 0)
    lump(M, 0, 9, 0, 1.7, 1.6, 1.5, '7ee07a', B); eye(M, .8, 9.4, -1.6, .55, B); loops(M, lambda t: {B: (3 * w(.5, t), 0, 4 * w(.5, t, 1)), 'Ring': (0, 180 * t, 0)})


# ------------------------------------------------------------------ houses, walls and vehicles
def cottage(M, hole=False, x0=-9, x1=9, h=12, z0=-7, z1=7):
    W_, R_ = 'f2c078', 'c2453c'; M.b(x0, x1, 0, 1, z0, z1, '8b8f9c'); M.b(x0, x0 + .8, 1, h, z0, z1, W_); M.b(x1 - .8, x1, 1, h, z0, z1, W_); M.b(x0 + .8, x1 - .8, 1, 1.3, z0, z1, 'a87848')
    for z, side in ((z0, -1), (z1 - .8, 1)):
        if hole:
            for y in range(6): q = (3.2, 4.0, 4.4, 4.2, 3.4, 2.2)[y] + .4 * (y % 2); M.b(x0, -q, 1 + y * 1.6, 2.6 + y * 1.6, z, z + .8, W_); M.b(q, x1, 1 + y * 1.6, 2.6 + y * 1.6, z, z + .8, W_)
            M.b(x0, x1, 10.6, h, z, z + .8, W_)
        else: M.b(x0, x1, 1, h, z, z + .8, W_)
        for x in (-6.6, 6.6): M.b(x - 1.5, x + 1.5, 5, 8.4, z - .15 if side < 0 else z + .75, z + .1 if side < 0 else z + .95, WHITE, mat='S'); M.b(x - 1.2, x + 1.2, 5.3, 8.1, z - .2 if side < 0 else z + .8, z + .1 if side < 0 else z + 1, '8fd8ff', mat='S')
    if not hole: M.b(-1.8, 1.8, 1, 7.4, z0 - .3, z0, '3f7fc9'); M.b(1, 1.4, 4, 4.4, z0 - .5, z0 - .3, GOLD, mat='S')
    for i in range(6): M.b(x0 - 1.2, x1 + 1.2, h + i * 1.2, h + 1.25 + i * 1.2, z0 - 1.2 + i * 1.35, z1 + 1.2 - i * 1.35, R_ if i % 2 else shade(R_, .9))
    M.b(5, 7, h + 3, h + 10, 1.5, 3.5, '9c5a48')
@prop('PunchHouse')
def ph(M): cottage(M)
@prop('PunchHouseHole')
def phh(M): cottage(M, True)
@prop('HouseRubble')
def rub(M):
    R_ = __import__('random').Random(4)
    for i in range(26): a, d = R_.uniform(0, TAU), R_.uniform(0, 10); s = R_.uniform(1.4, 4); M._add((d * C(a) * 1.1, s * .3 + (10 - d) * .22, d * S(a) * .8), (s * 1.5, s * .5, s), rot(R_.uniform(-25, 25), R_.uniform(0, 180), R_.uniform(-25, 25)), R_.choice(('f2c078', 'c2453c', 'a87848', '8b8f9c', 'd8a860')), None, 'P', 'box', 0)
def chunks(name, seed, cols, n=6, s0=1.2):
    @prop(name)
    def f(M):
        R_ = __import__('random').Random(seed); [M._add((R_.uniform(-2.4, 2.4), 2.6 + R_.uniform(-2, 2.4), R_.uniform(-2, 2)), (s0 * R_.uniform(.8, 2), s0 * R_.uniform(.6, 1.1), s0 * R_.uniform(.7, 1.3)), rot(R_.uniform(0, 90), R_.uniform(0, 90), 0), R_.choice(cols), None, 'P', 'box', 0) for _ in range(n)]
for i, n in enumerate(('WallBitsA', 'WallBitsB', 'WallBitsC')): chunks(n, i, ('f2c078', 'c2573c', 'd8a860', '9c5a48'), 7)
for i, n in enumerate(('BrickBitsA', 'BrickBitsB')): chunks(n, 10 + i, ('c2573c', 'a84a34', 'd8765a'), 8, 1.4)
for i, n in enumerate(('IceBitsA', 'IceBitsB', 'IceBitsC')): chunks(n, 20 + i, ('b8e8ff', 'dcf4ff', '8fd0f4'), 7, 2)
@prop('Bathtub')
def tub(M): M.b(-3, 3, .8, 1.3, -1.6, 1.6, WHITE, mat='S'); [M.b(-3, 3, 1.2, 3.2, z - .2, z + .2, WHITE, mat='S') for z in (-1.5, 1.5)]; [M.b(x - .2, x + .2, 1.2, 3.4, -1.6, 1.6, WHITE, mat='S') for x in (-2.9, 2.9)]; M.b(-2.7, 2.7, 1.3, 2.8, -1.3, 1.3, '9fe0ff', mat='S'); [ball(M, (x, 3, z), d, WHITE) for x, z, d in ((-1.6, -.5, 1.4), (-.4, .7, 1.1), (1.8, -.6, 1.3), (1.2, .6, .9), (.3, -.9, .9))]; [M.b(x - .25, x + .25, 0, .9, z - .25, z + .25, GOLD, mat='S') for x in (-2.3, 2.3) for z in (-1.1, 1.1)]; M.b(2.7, 3.1, 3.2, 4.4, -.2, .2, GOLD, mat='S')
@prop('Outhouse')
def outhouse(M):
    W_ = 'b8804a'; M.b(-2.6, 2.6, 0, .5, -2.6, 2.6, '7a5230'); [M.b(x - .25, x + .25, .5, 9, -2.5, 2.5, W_) for x in (-2.3, 2.3)]; M.b(-2.3, 2.3, .5, 9, 2.1, 2.5, W_); M.b(-2, 2, .5, 8.4, -2.7, -2.4, 'd89a5a'); M._add((0, 6.6, -2.8), (1.5, 1.5, .2), rot(rz=45), INK, None, 'S', 'box', 0); [M.b(-3.1 + i * .7, 3.1 - i * .7, 9 + i * .6, 9.7 + i * .6, -3.1, 3.1, '8a4a34') for i in range(4)]; M.b(1.4, 1.8, 4, 4.4, -3, -2.7, GOLD, mat='S')
@prop('ToiletSeat')
def toilet(M): M.b(-.9, .9, 0, .8, -.6, 1, WHITE, mat='S'); M.b(-1.1, 1.1, .8, 1.7, -1.1, 1.1, WHITE, mat='S'); M.b(-1.2, 1.2, 1.7, 1.95, -1.2, 1.1, 'dfe8f4', mat='S'); M.b(-1.1, 1.1, 1.6, 3.9, 1.0, 1.8, WHITE, mat='S'); M.b(-1.2, 1.2, 3.9, 4.15, .9, 1.9, 'dfe8f4', mat='S'); M.b(.5, .9, 3.2, 3.4, .8, 1.0, GOLD, mat='S')
@prop('ArmoredTruck')
def truck(M):
    G, D = '4f8a6a', '2f5f48'; M.b(-3.6, 3.6, 1.4, 9, -2, 9, G); M.b(-3.4, 3.4, 1.4, 6.6, -7.4, -2, G); M.b(-3.0, 3.0, 6.4, 8.4, -5.6, -2, G); M.b(-2.7, 2.7, 6.5, 8.1, -5.8, -5.5, '9fd8ff', mat='S'); M.b(-3.8, 3.8, 1.2, 1.9, -7.8, 9.3, D); M.m(3.55, 3.8, 3.4, 7.6, 0, 7, GOLD, mat='S'); M.m(2, 3, 3, 4, -7.6, -7.3, 'fff3c8', mat='N')
    for s in (1, -1): M.text(-3, 3, 4, 7, 9.1, 'CASH', GOLD, back=True) if s > 0 else None; [M.cyl('x', (3.2 * s, 1.5, z), 1.2, 3, INK) or M.cyl('x', (3.5 * s, 1.5, z), .9, 1.5, 'c9d0da') for z in (-4.6, 5.6)]
@prop('RadioTower')
def tower(M):
    for i in range(9):
        a, b = 5.4 - i * .55, 4.85 - i * .55; y = i * 7; c = 'e8453c' if i % 2 == 0 else 'f4f6fa'
        for sx in (1, -1):
            for sz in (1, -1): M.b(sx * a - .45, sx * a + .45, y, y + 7, sz * a - .45, sz * a + .45, c)
        M.b(-a, a, y + 6.4, y + 7, -a - .3, -a + .3, c); M.b(-a, a, y + 6.4, y + 7, a - .3, a + .3, c); M.b(-a - .3, -a + .3, y + 6.4, y + 7, -a, a, c); M.b(a - .3, a + .3, y + 6.4, y + 7, -a, a, c)
        [M._add((0, y + 3.4, z), (.4, math.hypot(7, 2 * a), .4), rot(rz=math.degrees(math.atan2(2 * a, 7)) * q), c, None, 'P', 'box', 0) for z, q in ((-a, 1), (a, -1))]
    M.b(-2.4, 2.4, 63, 64, -2.4, 2.4, '4a5568'); M.b(-.3, .3, 64, 78, -.3, .3, 'f4f6fa'); ball(M, (0, 78.6, 0), 2, 'ff4a4a', None, 'N')
@prop('GiantBanana')
def banana(M): [M._add((x, y, 0), (1.9, 4.2, 1.9), rot(rz=a), c, None, 'S', 'box', 0) for x, y, a, c in ((1.4, 2, 34, 'ffd52e'), (0, 5, 10, 'ffdf4a'), (0, 8.4, -14, 'ffd52e'), (1.4, 11.4, -36, 'ffdf4a'))]; M._add((3, 13.6, 0), (.9, 2, .9), rot(rz=-40), '7a5a2a', None, 'S', 'box', 0); M._add((2.8, .4, 0), (1, 1, 1), rot(rz=34), '7a5a2a', None, 'S', 'box', 0)
@prop('Airliner')
def plane(M):
    W_, B_ = 'f4f7fb', '2f7de0'; lump(M, 0, 6, 0, 3.6, 3.2, 21, W_); M.b(-3, 3, 3.6, 8.6, -25, -20, W_); M.b(-2, 2, 4, 7.4, -27.6, -24.8, W_); M.b(-3.1, 3.1, 7.2, 8.7, -24, -21.6, '3a4a68', mat='S'); M.b(-2.6, 2.6, 5, 9, 20, 27, W_); M.b(-1.6, 1.6, 6.4, 9, 26, 32, W_); M.m(3.5, 3.75, 5.2, 6, -19, 20, B_, mat='S'); [M.m(3.5, 3.72, 6.8, 8, z, z + 1.2, '3a4a68', mat='S') for z in range(-17, 18, 3)]
    for s in (1, -1): [M.b((3 + i * 5) * s, (8 + i * 5) * s, 4.4 + i * .3, 5.2 + i * .3, -4 + i * 2.6, 4 + i * 1.8, W_ if i < 3 else B_) for i in range(4)]; M.cyl('z', (10 * s, 3.2, -1), 6, 2.8, B_); M.cyl('z', (10 * s, 3.2, -4.1), .3, 2.2, INK); M.b(1.5 * s, 9 * s, 8, 8.6, 27, 31, W_)
    M.b(-.4, .4, 8.6, 13, 24, 31, B_); M.b(-.4, .4, 13, 17, 27.4, 32.6, B_)
@prop('Cannon')
def cannon(M):
    M.b(-2.6, 2.6, 1, 2.4, -2, 4, '8a5228'); [M.cyl('x', (2.9 * s, 2, 1), .8, 4, '6b3f22') or M.cyl('x', (3.2 * s, 2, 1), .6, 1.4, GOLD) for s in (1, -1)]
    for i in range(6): M._add((0, 3.6 + i * .82, 2.4 - i * 1.5), (3.6 - (.0 if i else -.8), 3.6 - (.0 if i else -.8), 1.9), rot(rx=28), 'e8453c' if i % 2 else '3a3f52', None, 'S', 'box', 0)
    M._add((0, 8.6, -6.6), (4.4, 4.4, 1.0), rot(rx=28), GOLD, None, 'S', 'box', 0)
def brick_wall(M, hole):
    grid = {(i, j) for i in range(-6, 6) for j in range(9)}
    if hole: grid -= {(i, j) for i, j in grid if (j in (2, 3) and i in (-2, 1)) or (j in (4, 5) and i in (-1, 0)) or (j == 5 and i in (-3, -2, 1, 2)) or (j == 6 and i in (-3, 2)) or (j == 7 and i in (-1, 0)) or (j == 6 and i in (-1, 0))}
    for j in range(9):
        i = -6
        while i < 6:
            if (i, j) not in grid: i += 1; continue
            k = i
            while k < 6 and (k, j) in grid and k - i < 4: k += 1
            M.b(i * 2, k * 2, j * 1.8, j * 1.8 + 1.8, -1, 1, ('c2573c', 'b34c34', 'cf6448')[(i + j) % 3]); i = k
    M.b(-12.6, 12.6, 16.2, 17.2, -1.4, 1.4, 'e8d8b8'); M.m(12, 13.4, 0, 16.2, -1.4, 1.4, 'e8d8b8')
@prop('ToonWall')
def tw(M): brick_wall(M, False)
@prop('ToonWallHole')
def twh(M): brick_wall(M, True)
@prop('WalkingHouse')
def wh(M):
    P1, R_, Y = '6a5a8a', '3a2f55', 'ffd23c'; B = 'Body'; M.bone(B, (0, 14, 0)); M.bone('Door', (-1.6, 16, -7.2), B)
    M.b(-8, 8, 14, 15, -7.5, 7.5, '4a3a34', B); M.b(-7.4, 7.4, 15, 27, -7, 7, P1, B); [M.b(-7.6, 7.6, y, y + .3, -7.2, 7.2, shade(P1, .84), B) for y in (17.5, 20.2, 22.9, 25.6)]; M.b(-4.4, 4.4, 27, 34, -4.6, 4.6, shade(P1, 1.1), B)
    for i in range(3): M.b(-8.6 + i * 1.3, 8.6 - i * 1.3, 27 + i * .8, 27.9 + i * .8, -8.2 + i * 1.2, 8.2 - i * 1.2, R_, B)
    for i in range(6): M.b(-5.6 + i * .9, 5.6 - i * .9, 34 + i * 1.3, 35.4 + i * 1.3, -5.6 + i * .9, 5.6 - i * .9, R_, B)
    for x in (-4.6, 4.6): M.b(x - 1.8, x + 1.8, 20, 25, -7.6, -7, R_, B); M.b(x - 1.4, x + 1.4, 20.4, 24.6, -7.8, -7.4, Y, B, 'N'); M.b(x - .7 + .5, x + .7, 20.8, 23, -8, -7.7, INK, B, 'S')
    M.b(-1.6, 1.6, 15, 20.4, -7.5, -7.1, '8a2f3f', 'Door'); M.b(-1.7, 1.7, 29, 32, -4.9, -4.5, Y, B, 'N'); [M.b(-3 + i * 1.3, -2.2 + i * 1.3, 14, 14.9, -8, -7.4, WHITE, B, 'S') for i in range(5)]
    for s, n in ((1, 'R'), (-1, 'L')): M.bone('Leg' + n, (4 * s, 14, 0), B); M.bone('Shin' + n, (4 * s, 8, 1.5), 'Leg' + n); M.b(2.8 * s, 5.2 * s, 7.4, 14.4, -1.4, 2, 'ffb52e', 'Leg' + n); M.b(3.3 * s, 4.7 * s, 1, 8, .4, 1.8, 'ff9a1f', 'Shin' + n); [M.b((2 + i * 1.6) * s - .5, (2 + i * 1.6) * s + .5, 0, 1.1, -4, 1.6, 'ff9a1f', 'Shin' + n) for i in range(3)]; M.b(3.4 * s, 4.6 * s, 0, 1, 1, 4, 'ff9a1f', 'Shin' + n)
    walk = lambda t: {'LegR': (34 * w(1, t), 0, 0), 'LegL': (-34 * w(1, t), 0, 0), 'ShinR': (-26 * max(0, w(1, t, 1.6)), 0, 0), 'ShinL': (-26 * max(0, w(1, t, -1.6)), 0, 0), B: (0, 0, 6 * w(1, t), 0, .7 * abs(w(1, t)), 0), 'Door': (0, 30 + 20 * w(2, t), 0)}
    loops(M, lambda t: {B: (0, 0, 2 * w(2, t), 0, -13.4, 0), 'LegR': (88, 0, 0), 'LegL': (88, 0, 0), 'ShinR': (-90, 0, 0), 'ShinL': (-90, 0, 0)}, walk, walk, lambda t: {B: (0, 0, 0, 0, -12, 0), 'LegR': (86, 0, 20), 'LegL': (86, 0, -20), 'Door': (0, 60 * abs(w(1, t)), 0)})
@prop('IceCubeBig')
def ice(M): M.b(-10, 10, 0, 26, -23, 14, 'b8e8ff', mat='S', tr=.35); M.b(-10.6, 10.6, 25.6, 27, -23.6, 14.6, 'f4faff', mat='S'); M.b(-11.4, 11.4, 0, 2, -24.4, 15.4, 'f4faff', mat='S'); [M.b(x - .3, x + .3, y, y + 6, -23.3, -22.9, 'f4faff', mat='S') for x, y in ((-6, 14), (3, 6), (7, 17), (-2, 19))]
@prop('Freezer')
def freezer(M): M.b(-3.4, 3.4, .4, 4.6, -2.2, 2.2, 'f4f8ff', mat='S'); M.b(-3.5, 3.5, 4.5, 5.1, -2.3, 2.3, '7fc8f0', mat='S'); M.b(-3.6, 3.6, 0, .5, -2.4, 2.4, '4a5568', mat='S'); M.text(-3, 3, 1.4, 3.8, -2.3, 'ICE CREAM', 'ff5aa0'); [ball(M, (x, 5.7, 0), 1.5, c) for x, c in ((-2, 'ff9ec0'), (0, 'fff3c8'), (2, '9a6340'))]
@prop('SnowballBig')
def snowball(M): ball(M, (0, 5, 0), 10, 'f7fbff'); [ball(M, (x, y, z), 3, 'dce9f6') for x, y, z in ((3, 7, -2.4), (-3.4, 4, -2), (.6, 2.4, -3.6), (-1, 8, 2.4))]; M.b(3.6, 7.4, 5.2, 5.8, -1.2, -.6, '3f6fb5', mat='S'); M.b(-7.4, -3.6, 4.2, 4.8, .4, 1, '3f6fb5', mat='S')
@prop('BurgerStand')
def stand(M): M.b(-4.4, 4.4, 0, 4, -2.6, 2.6, 'e8453c'); M.b(-4.7, 4.7, 4, 4.5, -3, 3, 'fff1d6'); [M.b(x - .2, x + .2, 4.4, 10, z - .2, z + .2, WHITE) for x in (-4.2, 4.2) for z in (-2.4, 2.4)]; [M.b(-5 + i * 1.25, -3.75 + i * 1.25, 10, 11, -3.4, 3.4, 'e8453c' if i % 2 else WHITE) for i in range(8)]; M.cyl('y', (0, 11.6, 0), 1.2, 4.6, 'd8934a'); M.cyl('y', (0, 12.5, 0), .6, 5, '5cb85a'); M.cyl('y', (0, 13, 0), .7, 4.6, '6b3a24'); M.cyl('y', (0, 14, 0), 1.6, 4.4, 'e0a050'); M.text(-4, 4, 1, 3.4, -2.7, 'BURGERS', GOLD)
@prop('RocketChair')
def chair(M): M.b(-1.2, 1.2, 1.6, 2, -1.1, 1.1, '2b2f3a'); M.b(-1.2, 1.2, 2, 5, .9, 1.3, '2b2f3a'); M.b(-.2, .2, .4, 1.7, -.2, .2, 'c9d0da', mat='S'); M.b(-1.3, 1.3, .2, .5, -.2, .2, 'c9d0da', mat='S'); M.b(-.2, .2, .2, .5, -1.3, 1.3, 'c9d0da', mat='S'); [M.cyl('y', (1.9 * s, 2.4, .6), 4, 1.3, 'e8453c') or M.cyl('y', (1.9 * s, 4.7, .6), .8, .8, WHITE) or M.cyl('y', (1.9 * s, .2, .6), .5, 1.0, INK) or M.b(1.9 * s - .4, 1.9 * s + .4, -.9, .1, .2, 1, 'ffb52e', mat='N') for s in (1, -1)]
@prop('Parachute')
def chute(M):
    for i, (r, y) in enumerate(((7, 0), (6.4, 1.4), (5, 2.8), (3, 4))): M.b(-r, r, 9 + y, 10.6 + y, -r * .5, r * .5, ('ff5a5a', WHITE)[i % 2], mat='S'); M.b(-r * .5, r * .5, 9 + y, 10.6 + y, -r, r, ('ff5a5a', WHITE)[i % 2], mat='S')
    [M._add((x * .5, 4.8, z * .5), (.12, 10.4, .12), rot(rz=-24 * (x > 0) + 24 * (x < 0), rx=24 * (z > 0) - 24 * (z < 0)), WHITE, None, 'S', 'box', 0) for x, z in ((4.6, 0), (-4.6, 0), (0, 4.6), (0, -4.6))]
@prop('FireRing')
def firering(M):
    for i in range(16): a = TAU * i / 16; M._add((8 * C(a), 13 + 8 * S(a), 0), (1.6, 3.4, 1.6), rot(rz=math.degrees(a)), 'e8453c' if i % 2 else 'fff1d6', None, 'S', 'box', 0); M._add((9.6 * C(a), 13 + 9.6 * S(a), 0), (1.8 + (i % 2), 1.4, 1), rot(rz=math.degrees(a)), 'ff9a2c' if i % 2 else 'ffd84a', None, 'N', 'box', 0)
    M.m(1.6, 2.4, 0, 5, -.5, .5, '4a5568'); M.b(-5, 5, 0, .8, -2, 2, '4a5568')
@prop('SkiRamp')
def ramp(M): [M.b(-3.4, 3.4, 0, .8 + i * .75, 7 - i * 2, 9 - i * 2, ('ffd23c', 'e8453c')[i % 2]) for i in range(8)]
@prop('TimeGate')
def gate(M):
    M.bone('Body', (0, 15, 0)); M.bone('Swirl', (0, 15, 0))
    for i in range(16): a = TAU * i / 16; M._add((13 * C(a), 15 + 13 * S(a), 0), (3, 5.4, 3.4), rot(rz=math.degrees(a)), '3a3f5a', 'Body', 'P', 'box', 0); (M._add((13 * C(a), 15 + 13 * S(a), -1.9), (1.2, 2.4, .5), rot(rz=math.degrees(a)), 'b89aff', 'Body', 'N', 'box', 0) if i % 2 else None)
    M.b(-8, 8, 0, 2, -4, 4, '2b2f45', 'Body'); M.cyl('z', (0, 15, .4), .6, 23, '6a4fd8', 'Swirl', 'N', tr=.2)
    for i in range(3):
        M.joint('Q%d' % i, (0, 15, 0), rz=60 * i, parent='Swirl'); M.b(-10.6, 10.6, 14.2, 15.8, -.1, .1, ('9ae8ff', 'ffffff', 'd8b0ff')[i], 'Q%d' % i, 'N', tr=.2)
    loops(M, lambda t: {'Swirl': (0, 0, 180 * t)}, lambda t: {'Swirl': (0, 0, 360 * t)})
@prop('Tombs')
def tombs(M): [M.b(x - 1.5, x + 1.5, 0, 4.4, z - .4, z + .4, 'a8aebc') or M.b(x - 1.1, x + 1.1, 4.3, 5.2, z - .4, z + .4, 'a8aebc') or M.b(x - 2, x + 2, 0, .5, z - 5, z - .5, '6b4a34') for x, z in ((-10, 9), (0, 11), (10, 9))]
@prop('DiscoBall')
def disco(M): M.bone('Body', (0, 20, 0)); M.b(-.15, .15, 19, 32, -.15, .15, 'c9d0da', 'Body', 'S'); lump(M, 0, 16, 0, 3.2, 2.6, 3.2, 'c8d8f4', 'Body', mat='S'); [M._add((3.3 * C(a) * C(b), 16 + 3.3 * S(b), 3.3 * S(a) * C(b)), (1, 1, 1), rot(20, 30 * i, 0), c, 'Body', 'N', 'box', 0) for i, (a, b, c) in enumerate(((0, 0, 'ff5a8a'), (1.2, .5, 'ffd84a'), (2.4, -.4, '7ee070'), (3.6, .3, '4fc3ff'), (4.8, -.5, 'd8b0ff'), (5.6, .7, 'ff9a2c')))]; loops(M, lambda t: {'Body': (0, 180 * t, 0)})
@prop('ScoreTable')
def score(M): M.b(-5, 5, 0, 3, -1, 1, '2f7de0'); M.b(-5.2, 5.2, 3, 3.4, -1.3, 1.3, WHITE)
@prop('BabyMech')
def babymech(M):
    import actors; X = next(f for f in actors.ALL if f.__name__ == 'mech')(); M.__dict__.update(X.__dict__); M.name = 'BabyMech'; sw = {'d8dfea': 'ffd6e6', 'f2f5fa': 'fff0f6', 'e8453c': '6fc8ff', '8b97aa': 'c8a0d8', '39415a': '7a6aa8'}; M.parts = [p for p in X.parts if p['on'] not in ('Head', 'HnR', 'HnL')]
    for p in M.parts: p['col'] = sw.get(p['col'].lower(), p['col'])
    M.b(-.9, .9, 4.75, 5.0, -.8, .8, 'ffffff', 'Head', 'S'); lump(M, 0, 5.5, 0, .42, .5, .4, 'ffcfa0', 'Head'); eye(M, .2, 5.6, -.44, .12, 'Head'); M.b(-.14, .14, 5.28, 5.42, -.5, -.42, '6fc8ff', 'Head', 'S'); M.b(-.06, .1, 6.1, 6.4, -.1, .1, '8a5a2a', 'Head'); ball(M, (0, 5.6, 0), 2.1, 'c8f0ff', 'Head', 'S', .6)


# ------------------------------------------------------------------ people
who('AbductKid', 'Wave Air Cheer Fly', P_(PEACH, 'e8453c', '3f7fc9', WHITE, ('cap', '2f7de0'), ('6b3f22', 'wow', 'open'), [stripes('fffaf0', 2), pack('ffc42e')]), .68)
who('AbductDad', 'Phone Lift Wail Cheer', P_(TAN, '4fae9a', '4a5568', '2a1d1a', ('short', '3a2418'), ('2b1a14', 'wow', 'open'), [glasses, belt]))
who('Puncher', 'Angry Hammer Proud Scared', P_(TAN, 'e8453c', '2b2f3a', WHITE, ('balding', '2b1a14'), ('2b1a14', 'angry', 'grit', False), [headband(WHITE), belt], buff=1.55, glove='e8343c', short=True), 1.25)
who('BathMan', 'Sing Scared Wave Wail', P_(PEACH, PEACH, 'ffd23c', PEACH, ('balding', '6b3f22'), ('4a2c1b', 'wow', 'open'), [lambda M: M.b(-.6, .6, 4.1, 4.5, -.6, .6, '7fd8ff', H, 'S')], plain=True))
who('ToiletMan', 'Sit Sit Sit Sit', P_(PEACH, 'fffaf0', '4a7fc0', '6b3f22', ('balding', 'a86a3a'), ('6b3f22', 'wow', 'open'), [lambda M: tie(M, 'e8343c'), glasses]))
who('CashGuard', 'Salute Scared Cheer Run', P_(DARK, '3f6b8a', '2b3550', '1c1a22', None, ('1c120c', 'wow', 'open'), [cap_('2b3550'), belt, shades()], boots=True))
who('CashLady', 'Phone Dance Cheer Dance', P_(PALE, 'b450c8', '2b2f3a', 'ffc42e', ('long', '6b3f22'), ('4a2c1b', 'happy', 'grin'), [coat('8a3f9c')]))
who('LaserGuy', 'Point Point Shrug Run', P_(BROWN, '50b478', '3a4a78', WHITE, ('afro', '1c120c'), ('1c120c', 'happy', 'grin'), [hoodie('50b478')]))
who('PlaneHero', 'Fly Lift Proud Lift', P_(BROWN, '2fae9c', '2fae9c', GOLD, ('spiky', '241812'), ('1c120c', 'angry', 'grin', False, None), [pants_over('ffc42e'), mask('ffc42e'), eyes_white, chest(WHITE, .5), cape('ffc42e', 'd89a1c')], glove=GOLD, buff=1.25), 1.3)
who('PlanePilot', 'Scared Scared Clap Air', P_(PEACH, 'fffaf0', '2b3550', '1c1a22', None, ('4a2c1b', 'wow', 'open'), [cap_('2b3550'), lambda M: tie(M, '2b3550')]))
who('Tourist', 'Film Scared Phone Run', P_(PALE, 'ff8a3c', 'd8c8a0', WHITE, None, ('6b3f22', 'wow', 'open'), [bucket('e8dcc0'), wears('Flannel', 'ff8a3c', True), pack('4fae6a')]))
who('MechNanny', 'Idle Scared Wail Run', P_(TAN, '6fc8ff', '4a5568', WHITE, ('bun', '241812'), ('1c120c', 'worry', 'open'), [apron(WHITE)]))
who('LateMan', 'Phone Run Shrug Cheer', P_(PEACH, '5a6694', '3a4a78', '2a1d1a', ('side', '6b3f22'), ('4a2c1b', 'wow', 'open'), [lambda M: lapels(M, '5a6694')]))
who('HouseOwner', 'Idle Run Wail Beg', P_('f0c8a8', '8a5a9c', '4a3a50', '2a1d1a', ('balding', 'e4e6ee'), ('c9ced8', 'wow', 'open'), [lambda M: mustache(M, 'e4e6ee'), glasses]))
def bones_(c):
    def build(name):
        M = person(name, 'f2eee0', '2b2838', '2b2838', 'f2eee0', plain=True, glove='f2eee0'); face(M, INK, 'happy', 'grin'); [M.b(-.56, .56, y, y + .14, -.6, -.46, 'f2eee0', T_, 'S') for y in (2.0, 2.32, 2.64, 2.96)]; M.b(-.1, .1, 1.8, 3.15, -.62, -.48, 'f2eee0', T_, 'S'); headband(c)(M); return M
    return build
for n, c, u in (('SkeletonA', 'ff5a8a', 'Sneak Dance Dance Air'), ('SkeletonB', '4fc3ff', 'Sneak Dance Dance Dizzy'), ('SkeletonC', 'ffd84a', 'Sneak Dance Dance Air')): who(n, u, bones_(c), 1.1)
who('ToonFlyer', 'Wave Fly Dizzy Dizzy', toon('ffd23c', 'ffb05a', 'dog', shoe='e8453c', mouth='open'))
who('Gunner', 'Tada Hammer Laugh Scared', toon('8a5ad8', 'b89aff', 'cat', shoe='ffd23c'))
who('Chewer', 'Eat Lift Lie Fly', toon('4fc3ff', '9ae0ff', 'bear', shoe='ff6f5a'))
who('BusDriver', 'Wave Scared Angry Wail', P_(DARK, '3f7fc9', '2b3550', '2a1d1a', None, ('1c120c', 'wow', 'open'), [cap_('2b3550')]))
who('Fisherman', 'Hold Scared Kneel Air', P_('f0c8a8', 'ffc42e', 'e0a820', '3f6b4a', None, ('c9ced8', 'wow', 'open'), [bucket('ffc42e'), coat('ffc42e'), beard('e4e6ee')], boots=True))
who('Farmer', 'Sweep Air Lie Cheer', P_(TAN, 'e8453c', '4a7fc0', '8a5228', None, ('4a2c1b', 'wow', 'open'), [strawhat, wears('Overall', 'e8453c', False)]))
who('MeteorDoc', 'Hold Scared Hug Run', P_(PALE, 'f4f6fa', '4a5568', '2a1d1a', ('spiky', 'e4e6ee'), ('c9ced8', 'wow', 'open'), [coat('f4f6fa'), goggles('8fdcff')]))
who('StrongGrandma', 'Proud Lift Push Lift', P_('f5cdb0', 'e85a9c', '6b5a80', WHITE, ('bun', 'e4e6ee'), ('c9ced8', 'angry', 'grin'), [glasses, headband('4fc3ff'), belt], buff=1.35, short=True), 1.1)
who('JetPilot', 'Salute Scared Cheer Facepalm', P_(PEACH, 'fffaf0', '2b3550', '1c1a22', None, ('4a2c1b', 'wow', 'open'), [cap_('2b3550'), lambda M: tie(M, '2b3550'), shades()]))
who('BurgerBoss', 'Wave Scared Wail Cheer', P_(PEACH, 'fffaf0', '3a4a78', '2a1d1a', None, ('4a2c1b', 'wow', 'open'), [chefhat, apron('e8453c')], buff=1.2))
who('RocketBoss', 'Sit Sit Sit Sit', P_(PEACH, '8a94a8', '3a3f4d', '1c1a22', ('side', '6b3f22'), ('4a2c1b', 'wow', 'open'), [lambda M: lapels(M, '5a6478'), goggles('ffb52e')]))
who('SkiGuy', 'Wave Scared Dizzy Hug', P_(PEACH, 'ff5a8a', '2b3550', '2f7de0', None, ('4a2c1b', 'wow', 'open'), [beanie('4fc3ff'), goggles('ffd23c'), jacket('ff5a8a')], boots=True))
who('IceSkater', 'Dance Scared Dance Air', P_(BROWN, '6a55d8', '2b2f55', WHITE, ('pony', '1c120c'), ('1c120c', 'wow', 'open'), [scarf('ffd23c'), dress('6a55d8')], skirt='6a55d8'))
who('IceCreamMan', 'Wave Run Wail Cheer', P_(TAN, 'fff0f6', 'ff9ec0', WHITE, None, ('3a2418', 'angry', 'open'), [chefhat, bow('ff5aa0'), lambda M: mustache(M, '3a2418')]))
who('Lifeguard', 'Proud Scared Wail Wave', P_(DARK, 'e8453c', 'e8453c', DARK, None, ('1c120c', 'wow', 'open'), [cap_('e8453c'), wears('Tee', 'ffd23c', True)]))
who('JudgeA', 'Clap Clap Cheer Shrug', P_(PEACH, '3f8f5c', '3a4a78', '2a1d1a', ('bun', 'c4552b'), ('9c3f1f', 'happy', 'open'), [shades()])); who('JudgeB', 'Clap Clap Cheer Facepalm', P_(BROWN, 'ff8a3c', '3a4a78', '2a1d1a', ('balding', '1c120c'), ('1c120c', 'happy', 'grin'), [sunhat := strawhat]))
