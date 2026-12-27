"""Everybody else in the brief: one line of looks per person plus the pose for warning, action and both endings."""
import math
from people import *
from people import person, face, hair, mustache, glasses, tie, lapels, belt, SHARED
from poses import P, write_shared
from bld import star
LIB = {**SHARED, **P}; T_, H, HIP, FR, FL = 'Torso', 'Head', 'Hip', 'ForeR', 'ForeL'
PEACH, TAN, BROWN, DARK, PALE = 'ffcfa0', 'eda277', '9a6340', '6b4128', 'ffe0c4'
ALL = []


def who(name, use, build, k=1):
    """register an actor: use = poses for idle, action, payoffA, payoffB"""
    def make():
        M = build(name); M.k = k; M.clips = {}; M.use = dict(zip(('idle', 'action', 'payoffA', 'payoffB'), use.split())); bones = set(M.bones); M.rest = {b: v for b, v in LIB[M.use['action']][2](.13).items() if b in bones}; return M
    make.__name__ = name; ALL.append(make)
def P_(skin, shirt, pants, shoes='2a1d1a', hr=None, fc=('2b1a14', 'happy', 'smile'), deco=None, nose=None, **kw):
    def build(name):
        M = person(name, skin, shirt, pants, shoes, **kw)
        if hr: hair(M, *hr)
        face(M, *fc, nose=nose)
        if deco: [d(M) for d in (deco if isinstance(deco, (list, tuple)) else [deco])]
        return M
    return build


# ---- clothes and things to hold (hands sit at x +-1.02, y 1.65)
def stripes(c, n=3): return lambda M: [M.b(-.83, .83, 1.95 + i * .4, 2.13 + i * .4, -.46, .46, c, T_) for i in range(n)]
def badge(c, x=.45): return lambda M: M.b(x - .16, x + .16, 2.6, 2.92, -.5, -.42, c, T_, 'S')
def hoodie(c): return lambda M: (M.b(-.6, .6, 3.0, 3.36, .1, .62, c, T_), M.b(-.5, .5, 1.85, 2.3, -.52, -.42, shade(c, .85), T_), M.m(.12, .18, 2.6, 3.1, -.5, -.42, WHITE, on=T_))
def coat(c): return lambda M: (M.m(.3, .86, 1.0, 3.2, -.52, .52, c, on=T_), M.b(-.84, .84, 1.0, 3.2, .3, .54, c, T_), M.m(.24, .5, 2.4, 3.22, -.56, -.44, shade(c, .8), on=T_))
def apron(c, c2=None): return lambda M: (M.b(-.6, .6, 1.15, 2.9, -.54, -.43, c, T_), M.b(-.84, .84, 1.9, 2.04, -.5, .5, c2 or shade(c, .8), T_), M.m(.36, .48, 2.8, 3.22, -.5, .46, c2 or shade(c, .8), on=T_))
def dress(c, c2=WHITE, y=.86): return lambda M: (M.b(-.86, .86, 1.35, 1.75, -.56, .56, c, HIP), M.b(-1, 1, y + .1, 1.4, -.7, .7, shade(c, .92), HIP), M.b(-1.02, 1.02, y, y + .12, -.72, .72, c2, HIP), M.b(-.83, .83, 1.72, 1.92, -.48, .48, c2, T_))
def pack(c): return lambda M: (M.b(-.62, .62, 1.9, 3.1, .42, .95, c, T_), M.b(-.45, .45, 2.0, 2.5, .93, 1.08, shade(c, .8), T_), M.m(.34, .52, 2.2, 3.23, -.49, .46, shade(c, .8), on=T_))
def scarf(c): return lambda M: (M.b(-.5, .5, 3.05, 3.38, -.52, .5, c, T_), M.b(.12, .4, 2.3, 3.1, -.58, -.46, shade(c, .88), T_))
def hardhat(c='ffc42e'): return lambda M: (M.b(-.8, .8, 4.42, 4.95, -.72, .68, c, H), M.b(-.5, .5, 4.95, 5.12, -.5, .5, c, H), M.b(-.16, .16, 4.9, 5.2, -.76, .7, shade(c, 1.15), H), M.b(-.9, .9, 4.38, 4.5, -.96, .74, shade(c, .85), H))
def flatcap(c): return lambda M: (M.b(-.82, .82, 4.36, 4.74, -.76, .72, c, H), M.b(-.7, .7, 4.72, 4.88, -.6, .6, shade(c, 1.15), H), M.b(-.7, .7, 4.36, 4.48, -1.08, -.7, shade(c, .75), H))
def beanie(c, c2=WHITE): return lambda M: (M.b(-.82, .82, 4.3, 4.62, -.74, .7, c2, H), M.b(-.76, .76, 4.6, 5.05, -.66, .62, c, H), M.b(-.24, .24, 5.0, 5.36, -.24, .24, c2, H))
def tophat(c, band): return lambda M: (M.b(-1, 1, 4.46, 4.6, -.92, .88, c, H), M.b(-.64, .64, 4.56, 5.7, -.58, .54, c, H), M.b(-.67, .67, 4.6, 4.86, -.61, .57, band, H))
def strawhat(M): M.b(-1.2, 1.2, 4.4, 4.54, -1.1, 1.1, 'f0d080', H); M.b(-.68, .68, 4.5, 5.0, -.62, .6, 'f7dd98', H); M.b(-.7, .7, 4.54, 4.7, -.64, .62, 'e8453c', H)
def headset(c='2b2f3a'): return lambda M: (M.m(.74, 1, 3.7, 4.2, -.2, .26, c, on=H), M.b(-.9, .9, 4.94, 5.08, -.1, .16, c, H), M.m(.8, .92, 4.1, 5.0, -.08, .14, c, on=H))
def crown(M): M.b(-.6, .6, 4.86, 5.08, -.54, .54, GOLD, H); [M.b(x - .12, x + .12, 5.0, 5.4, z - .12, z + .12, GOLD, H) for x in (-.48, 0, .48) for z in (-.44, .44)]
def beard(c): return lambda M: (M.b(-.66, .66, 3.1, 3.52, -.78, -.5, c, H), M.b(-.44, .44, 2.8, 3.14, -.74, -.5, c, H), M.b(-.4, .4, 3.62, 3.78, -.78, -.64, c, H))
def cape(c, c2): return lambda M: (M.bone('Cape', (0, 3.2, .56), T_), M.b(-.9, .9, 1.1, 3.28, .52, .66, c, 'Cape'), M.b(-1.05, 1.05, .5, 1.2, .54, .68, c2, 'Cape'), M.m(.5, .95, 3.05, 3.28, -.48, .5, c, on=T_))
def chest(c, r=.44): return lambda M: star(M, 0, 2.55, -.5 * max(1, M.aw / .8), r, c)
def mask(c): return lambda M: M.b(-.76, .76, 3.72, 4.28, -.69, .34, c, H, 'S')
def pants_over(c): return lambda M: (M.b(-.8, .8, 1.45, 1.8, -.48, .48, c, HIP), M.b(-.84, .84, 1.74, 1.9, -.5, .5, GOLD, HIP))
def eyes_white(M): M.m(.18, .46, 3.82, 4.18, -.73, -.68, WHITE, on=H, mat='S'); M.m(.2, .34, 3.86, 4.1, -.76, -.72, INK, on=H, mat='S')
def cane(M): M.b(.95, 1.09, 0, 1.75, -.07, .07, '8a5228', FR); M.b(.95, 1.09, 1.72, 1.86, -.4, .1, '8a5228', FR)
def mop(M): M.b(.95, 1.09, .3, 4.2, -.4, -.26, 'e0b070', FR); M.b(.55, 1.5, 0, .4, -.6, -.06, 'e9eef5', FR)
def mic(M): M.b(.93, 1.11, 1.3, 2.0, -.35, -.17, INK, FR, 'S'); M.b(.84, 1.2, .94, 1.36, -.44, -.08, 'c9d0da', FR, 'S')
def phone(M): M.b(.8, 1.24, 1.2, 1.95, -.36, -.28, INK, FR, 'S'); M.b(.84, 1.2, 1.25, 1.9, -.4, -.35, '8fdcff', FR, 'N')
def hammer(M): M.b(.95, 1.09, .5, 1.75, -.07, .07, 'e0b070', FR); M.b(.68, 1.36, .3, .7, -.18, .18, '7d8696', FR)
def bunch(M): M.b(.95, 1.09, .9, 1.7, -.06, .06, '4faf3a', FR); [M.b(1.02 + x - .17, 1.02 + x + .17, .5 + y, .84 + y, -.17 + z, .17 + z, c, FR) for x, y, z, c in ((-.2, 0, 0, 'ff5d8f'), (.2, .05, .1, 'ffd23c'), (0, -.12, -.15, 'ff8a1f'), (0, 0, .2, WHITE))]
def can(M): M.b(.7, 1.34, .7, 1.4, -.4, .4, '3fa0e8', FR); M.joint('Sp', (1.02, 1.0, -.4), rx=40, parent=FR); M.b(.94, 1.1, .92, 1.08, -1.2, -.3, '2f7fc0', 'Sp'); M.b(.98, 1.06, 1.4, 1.75, -.3, .3, '2f7fc0', FR)
def camera(M): M.b(.56, 1.4, 1.2, 1.95, -.9, .7, '2b2f3a', FR); M.b(.72, 1.24, 1.3, 1.85, -1.3, -.86, '14161c', FR, 'S'); M.b(.8, 1.16, 1.38, 1.76, -1.36, -1.28, '8fdcff', FR, 'S'); M.b(.62, .8, 1.95, 2.1, -.5, .2, 'e8343c', FR)
def headband(c): return lambda M: M.b(-.79, .79, 4.3, 4.5, -.72, .7, c, H)
def guitar(M): M.b(-.9, .5, 1.75, 2.75, -.86, -.5, 'c97a34', T_); M.b(-.5, -.1, 2.05, 2.45, -.9, -.84, '4a2a18', T_, 'S'); M.joint('Nk', (.4, 2.3, -.7), rz=-24, parent=T_); M.b(.4, 2.3, 2.2, 2.42, -.8, -.64, '6b3f22', 'Nk'); M.b(2.3, 2.7, 2.1, 2.5, -.82, -.62, '4a2a18', 'Nk')


# ---- cartoon people: huge head, noodle limbs, white gloves; same joints as everybody
def toon(col, fur, ears='tuft', belly='fff1d6', shoe='ffc42e', mood='happy', mouth='grin', deco=None, shorts=None):
    def build(name):
        M = Model(name); M.aw = .8; D = shade(col, .8); K = '2a2433'; M.bone('Hip', (0, 1.6, 0)); M.bone('Torso', (0, 1.65, 0), 'Hip'); M.bone('Head', (0, 3.0, 0), 'Torso')
        for s, n in ((1, 'R'), (-1, 'L')):
            M.bone('Arm' + n, (.9 * s, 2.7, 0), 'Torso'); M.bone('Fore' + n, (1.0 * s, 2.1, 0), 'Arm' + n); M.bone('Leg' + n, (.4 * s, 1.6, 0), 'Hip'); M.bone('Shin' + n, (.4 * s, .92, 0), 'Leg' + n)
            M.b(.84 * s, 1.12 * s, 2.0, 2.8, -.14, .14, K, 'Arm' + n); M.b(.86 * s, 1.1 * s, 1.6, 2.15, -.12, .12, K, 'Fore' + n); M.b(.66 * s, 1.36 * s, 1.0, 1.66, -.32, .32, WHITE, 'Fore' + n); M.b(.5 * s, .7 * s, 1.2, 1.5, -.3, -.06, WHITE, 'Fore' + n); M.b(.72 * s, 1.3 * s, 1.6, 1.78, -.27, .27, 'e4e6ee', 'Fore' + n)
            M.b(.28 * s, .54 * s, .84, 1.65, -.13, .13, K, 'Leg' + n); M.b(.29 * s, .53 * s, .3, .95, -.12, .12, K, 'Shin' + n); M.b(.05 * s, .85 * s, 0, .5, -.95, .4, shoe, 'Shin' + n); M.b(.03 * s, .87 * s, 0, .12, -.98, .43, WHITE, 'Shin' + n)
        M.b(-.72, .72, 1.3, 1.9, -.52, .52, shorts or D, 'Hip'); M.b(-.8, .8, 1.75, 2.95, -.56, .56, col, 'Torso'); M.b(-.5, .5, 1.85, 2.75, -.62, -.5, belly, 'Torso'); M.m(.14, .34, 1.4, 1.62, -.6, -.5, WHITE, on='Hip') if shorts else None
        M.b(-1.15, 1.15, 3.0, 4.9, -.9, .85, fur, H); M.b(-1.25, 1.25, 3.2, 4.6, -.75, .75, fur, H); M.b(-.95, .95, 4.85, 5.1, -.7, .65, shade(fur, 1.1), H)
        M.m(.08, .74, 3.95, 4.95, -1.02, -.88, WHITE, on=H, mat='S'); M.m(.14, .46, 4.05, 4.6, -1.08, -1, INK, on=H, mat='S'); M.m(.18, .3, 4.38, 4.55, -1.12, -1.06, WHITE, on=H, mat='S')
        t = dict(angry=20, happy=-8, worry=-20, sly=12)[mood]
        for s, n in ((1, 'R'), (-1, 'L')): M.joint('Br' + n, (.42 * s, 5.05, -1), rz=t * s, parent=H); M.b(.08 * s, .76 * s, 4.98, 5.14, -1.1, -.9, INK, 'Br' + n, 'S')
        M.b(-.85, .85, 3.1, 3.75, -1.1, -.8, belly, H); M.b(-.24, .24, 3.7, 4.0, -1.28, -1, 'ff5a6a' if ears != 'cat' else 'ff9eb0', H, 'S')
        if mouth == 'grin': M.b(-.6, .6, 3.2, 3.5, -1.15, -1.05, MOUTH, H, 'S'); M.b(-.55, .55, 3.38, 3.5, -1.18, -1.1, WHITE, H, 'S')
        elif mouth == 'open': M.b(-.45, .45, 3.05, 3.55, -1.15, -1.05, MOUTH, H, 'S'); M.b(-.3, .3, 3.05, 3.2, -1.18, -1.1, TONGUE, H, 'S')
        else: M.b(-.4, .4, 3.28, 3.38, -1.15, -1.05, MOUTH, H, 'S')
        if ears == 'cat': [M.b((.45 + i * .1) * s, (1.15 - i * .16) * s, 4.9 + i * .28, 5.2 + i * .28, -.2, .2, fur, H) for s in (1, -1) for i in range(3)]
        if ears == 'bear': M.m(.75, 1.4, 4.6, 5.3, -.18, .22, fur, on=H); M.m(.9, 1.25, 4.75, 5.15, -.24, -.16, belly, on=H)
        if ears == 'dog':
            for s, n in ((1, 'R'), (-1, 'L')): M.joint('Er' + n, (1.1 * s, 4.8, 0), rz=16 * s, parent=H); M.b(1.05 * s, 1.5 * s, 3.4, 4.9, -.35, .35, shade(fur, .65), 'Er' + n)
        if ears == 'horn': M.m(.55, .85, 5.0, 5.6, -.14, .16, 'fff1d6', on=H); M.m(.7, .92, 5.5, 5.9, -.1, .12, 'fff1d6', on=H)
        if ears == 'ant': M.m(.4, .5, 5.0, 5.8, -.05, .05, K, on=H); M.m(.27, .63, 5.7, 6.06, -.18, .18, 'ffd23c', on=H)
        if ears == 'tuft': [M.b(x - .18, x + .18, 5.0, 5.0 + h, -.2, .2, shade(fur, .7), H) for x, h in ((-.36, .45), (0, .7), (.36, .4))]
        if deco: deco(M)
        return M
    return build


# ------------------------------------------------------------------ Joy
who('Student', 'Phone Cheer Dance Cheer', P_(PEACH, '3f8f5c', '3a4a78', WHITE, ('curly', '6b3f22'), ('3a2418', 'happy', 'open'), [hoodie('3f8f5c'), pack('ff8a3c'), phone]))
who('Friend', 'Wave Clap Cheer Laugh', P_(BROWN, 'f08a3c', '2f4a6b', 'e8453c', ('pony', '241812'), ('1c120c', 'happy', 'grin'), [stripes('fff1d6'), badge(GOLD)]))
who('Toon', 'Dance Dance Cheer Proud', toon('ff5aa0', 'ff8ac0', 'cat', shoe='ffd23c'))
who('Toon2', 'Wave Dance Cheer Laugh', toon('5ad2ff', '8ae2ff', 'bear', shoe='ff6f5a', mouth='open'))
who('Cape', 'Proud Dance Cheer Facepalm', P_(TAN, 'e63c32', 'e63c32', 'ffc42e', ('side', '2b1a14'), ('2b1a14', 'happy', 'grin', False, None), [pants_over('2f4fd0'), mask('2f4fd0'), eyes_white, chest(GOLD), cape('2f4fd0', '2440a8')], glove=GOLD, buff=1.15))
who('Winner', 'Scratch Cheer Dance Run', P_(PEACH, '46c896', '4a5568', '2a1d1a', ('balding', 'a86a3a'), ('6b3f22', 'wow', 'open'), [stripes('fffaf0', 2), glasses]))
who('Walker', 'Hold Wave Laugh Scared', P_(PALE, 'ff82aa', '4a5f9e', WHITE, ('bun', '6b3f22'), ('4a2c1b', 'happy', 'smile'), [scarf('ffd23c'), badge(WHITE)]))
who('Dj', 'Hold Dance Cheer Facepalm', P_(DARK, '2b2440', '2b2440', '3fe8ff', ('spiky', 'ff3cc8'), ('ff3cc8', 'sly', 'grin', False), [headset('3fe8ff'), stripes('ff3cc8', 2), lambda M: M.b(-.62, .62, 3.82, 4.2, -.78, -.66, '3fe8ff', H, 'N')]))
who('Holo', 'Float Dance Fly Wave', toon('3cf0ff', '7af6ff', 'ant', 'd8fdff', '3cc8ff'))
def bot(col, trim, eye, screen='161b2b', tie_=None):
    def build(name):
        M = person(name, col, col, trim, trim, glove=trim, sleeve=col); M.parts = [p for p in M.parts if p['on'] != 'Head']; M.b(-.86, .86, 3.3, 4.7, -.72, .66, col, H); M.b(-.7, .7, 4.7, 4.86, -.5, .5, trim, H); M.b(-.7, .7, 3.5, 4.5, -.79, -.7, screen, H, 'S'); M.m(.18, .46, 3.95, 4.25, -.84, -.77, eye, on=H, mat='N'); M.b(-.22, .22, 3.68, 3.76, -.84, -.77, eye, H, 'N'); M.m(.22, .3, 3.74, 3.82, -.84, -.77, eye, on=H, mat='N'); M.m(.86, 1.06, 3.8, 4.3, -.24, .24, trim, on=H); M.b(-.05, .05, 4.8, 5.3, -.05, .05, trim, H); M.b(-.15, .15, 5.24, 5.52, -.15, .15, eye, H, 'N')
        M.b(-.5, .5, 2.2, 2.9, -.52, -.42, screen, T_, 'S'); M.b(-.36, 0, 2.5, 2.72, -.56, -.5, eye, T_, 'N'); M.b(.12, .36, 2.5, 2.72, -.56, -.5, 'ffc42e', T_, 'N')
        if tie_: tie_(M)
        return M
    return build
who('Bot', 'Robot Robot Cheer Dizzy', bot('c4ccd8', '4a5c8a', '7dff6a'))
who('Butler', 'Hold Hold Bow Facepalm', bot('eef2f8', '2b2f3a', '5ff0ff', tie_=lambda M: (M.m(.06, .36, 2.94, 3.2, -.62, -.48, 'e8343c', on=T_), M.b(-.08, .08, 2.98, 3.16, -.66, -.5, 'a81f2a', T_), M.m(.42, .84, 1.7, 3.22, -.5, .5, '2b2f3a', on=T_))))
# ------------------------------------------------------------------ Laughter
who('Victim', 'Phone Scared Lie Shrug', P_(PEACH, '6b7fd0', '3a3f4d', '2a1d1a', ('side', 'c98a3a'), ('8a5a20', 'worry', 'open'), [coat('4a5270'), tie_ := (lambda M: tie(M, 'ffb02e'))]))
who('UmbrellaTakeoff_Victim', 'Hold Lift Lift Dizzy', P_(TAN, 'fffaf0', '3a4a78', '2a1d1a', ('long', '3a2418'), ('2b1a14', 'wow', 'open'), [coat('e8a83c')]))
def mascot(name):                                             # hot dog suit, tired eyes looking out
    M = person(name, 'd2643c', 'd2643c', 'f0b35a', 'ffffff', glove=WHITE); M.parts = [p for p in M.parts if p['on'] != 'Head']; B = 'f0b35a'
    M.b(-.7, .7, 1.7, 6.0, -.5, .5, 'd8593a', T_); M.b(-.55, .55, 5.9, 6.4, -.4, .4, 'd8593a', T_); M.m(.66, 1.0, 1.5, 5.6, -.62, .7, B, on=T_); M.b(-.95, .95, 1.6, 5.5, .35, .8, B, T_); M.b(-.6, .6, 3.4, 4.5, -.56, -.48, PEACH, H)
    for i in range(7): x = .22 if i % 2 else -.22; M.b(x - .3, x + .3, 1.9 + i * .22 + (1.2 if i > 5 else 0), 2.12 + i * .22 + (1.2 if i > 5 else 0), -.62, -.48, 'ffd23c', T_)
    M.m(.12, .36, 3.9, 4.24, -.64, -.55, INK, on=H, mat='S'); M.m(.1, .4, 4.12, 4.3, -.68, -.55, 'e8b48a', on=H); M.b(-.2, .2, 3.6, 3.7, -.64, -.55, MOUTH, H, 'S'); [M.b(x - .22, x + .22, 5.0 + y, 5.24 + y, -.62, -.45, 'ffd23c', T_) for x, y in ((-.2, 0), (.2, .24), (-.2, .48))]; return M
who('Mascot', 'Wave Dizzy Lie Dance', mascot)
who('Knight', 'Proud Angry Laugh Kneel', P_(PEACH, 'b4bccb', '8c94a6', '6b7286', None, ('4a2c1b', 'angry', 'open'), [chest('3f7fe8', .5), lambda M: (M.b(-.86, .86, 4.2, 5.0, -.78, .74, 'b4bccb', H), M.b(-.7, .7, 4.95, 5.16, -.56, .56, 'd6dce8', H), M.m(.68, .9, 3.2, 4.3, -.72, .7, '9aa3b5', on=H), M.b(-.86, .86, 3.2, 4.3, .4, .74, '9aa3b5', H), M.b(-.86, .86, 4.2, 4.36, -.84, -.7, GOLD, H), M.b(-.16, .16, 5.1, 5.7, -.4, .7, 'e8343c', H), M.b(-.14, .14, 4.4, 5.3, .7, 1.1, 'e8343c', H), M.m(.72, 1.4, 2.86, 3.36, -.44, .44, 'd6dce8', on=T_), M.b(-.86, .86, 1.6, 1.84, -.5, .5, '6b4226', HIP))], glove='6b7286', sleeve='9aa3b5'))
who('Cutter', 'Sneak Eat Facepalm Cry', P_(PEACH, 'f0642e', '2b2f3a', WHITE, ('spiky', 'ffd23c'), ('a8741a', 'sly', 'grin'), [hoodie('f0642e')]))
who('Queuer', 'Phone Angry Laugh Cheer', P_(BROWN, '5a8cdc', '4a5568', '2a1d1a', ('bun', '1c120c'), ('1c120c', 'worry', 'sad'), [glasses, badge(WHITE)]))
who('Magician', 'Tada Scared Bow Angry', toon('4a3aa0', 'ffd0a8', 'none', 'ffffff', '2b2433', 'worry', 'open', deco=lambda M: (M.m(.5, .84, 1.7, 2.96, -.6, .6, '3a2a88', on=T_), M.m(.08, .4, 2.7, 3.0, -.72, -.56, 'e8343c', on=T_), M.b(-.5, .1, 3.72, 3.86, -1.3, -1.05, INK, H), M.b(0, .5, 3.72, 3.86, -1.3, -1.05, INK, H), M.b(-1.0, 1.0, 4.9, 5.2, -.7, .8, '2b2433', H))))
who('Reporter', 'Sing Sing Scared Run', P_(TAN, 'c8324a', '2b2440', 'c8324a', ('long', 'e8b04a'), ('a8741a', 'happy', 'open'), [lapels_ := (lambda M: lapels(M, 'a02438')), mic], skirt='2b2440'))
who('CameraCrew', 'Film Film Laugh Film', P_(BROWN, '4a5058', '3a3f4d', '2a1d1a', ('cap', '2f7de0'), ('1c120c', 'happy', 'smile'), [camera, headset()]))
# ------------------------------------------------------------------ Surprise
for n, sh, hr, sk in (('Lead', 'ff5050', ('spiky', '2b1a14'), TAN), ('Dancer1', '508cff', ('pony', 'c4552b'), PEACH), ('Dancer2', '5ac86e', ('curly', '1c120c'), DARK), ('Dancer3', 'fabe3c', ('short', 'e8b04a'), PALE)): who(n, 'Phone Dance Cheer Shrug', P_(sk, sh, '2b2f3a', WHITE, hr, ('2b1a14', 'happy', 'grin'), [headband(WHITE), stripes(shade(sh, .75), 1)]))
who('Buyer', 'Hammer Scared Cheer Cry', P_(PEACH, '7a7ac8', '3a4a78', '2a1d1a', ('short', '4a2c1b'), ('3a2418', 'worry', 'open'), [stripes('fffaf0', 1), belt]))
def alien(name):
    M = toon('5ab8a0', '6ef078', 'ant', 'b8ffc0', '3f7f9f', 'happy', 'smile')(name); M.m(.02, .86, 3.9, 5.0, -1.13, -.95, INK, on=H, mat='S'); M.m(.2, .42, 4.5, 4.8, -1.17, -1.1, WHITE, on=H, mat='S'); M.b(-.86, .86, 2.8, 3.06, -.6, .6, 'ffc42e', T_); return M
who('Alien', 'Wave Shrug Dance Wave', alien, .8)
who('Waiter', 'Hold Lift Proud Facepalm', P_(TAN, 'fffaf0', '2b2f3a', '1c1a22', ('side', '241812'), ('241812', 'wow', 'wow'), [lambda M: (M.m(.36, .84, 1.74, 3.2, -.5, .5, '2b2f3a', on=T_), M.m(.06, .32, 2.92, 3.18, -.58, -.44, 'e8343c', on=T_)), apron_ := (lambda M: M.b(-.72, .72, .7, 1.75, -.52, -.42, 'fffaf0', HIP))]))
# ------------------------------------------------------------------ Awe
who('Janitor', 'Sweep Piano Bow Proud', P_(BROWN, '5a7090', '5a7090', '3a2a20', ('balding', 'c9ced8'), ('b8bdc8', 'happy', 'smile'), [flatcap('46566e'), badge(WHITE), lambda M: mustache(M, 'c9ced8'), lambda M: M.b(-.6, .6, 1.8, 2.9, -.5, -.42, '4a5c78', T_)]))
who('Fan', 'Idle Clap Cheer Clap', P_(PALE, 'fa8282', '3a4a78', WHITE, ('bun', 'c4552b'), ('9c3f1f', 'happy', 'open'), [dress('fa8282')], skirt='fa8282', short=True))
who('Fan2', 'Idle Clap Cheer Clap', P_(DARK, '82dc96', '2f4a6b', 'ffc42e', ('curly', '1c120c'), ('1c120c', 'happy', 'grin'), [stripes('fffaf0', 2)]))
who('HeroLanding_Hero', 'Fly Hero3 Proud Wave', P_(BROWN, 'f0b83a', '4a2f8f', 'f0b83a', ('spiky', '1c120c'), ('1c120c', 'angry', 'grin', False, None), [pants_over('4a2f8f'), mask('4a2f8f'), eyes_white, chest(WHITE, .5), cape('6a45c0', '4a2f8f')], glove='4a2f8f', buff=1.22))
# ------------------------------------------------------------------ Heartwarming
who('Soldier', 'Salute Hug Hug Hug', P_(TAN, '6e8052', '6e8052', '4a3a28', ('short', '4a2c1b'), ('3a2418', 'happy', 'smile'), [flatcap('5a6b42'), pack('4f5f3a'), badge(GOLD), belt, lambda M: M.m(.82, 1.26, 2.6, 2.78, -.27, .27, GOLD, on='Arm%')]))
who('Kid', 'Wave Cheer Hug Cheer', P_(PEACH, 'ffc846', '3f7fc9', 'e8453c', ('spiky', '8a5a2a'), ('6b3f22', 'happy', 'open'), [stripes('e8453c', 1), badge(WHITE)]), .66)
who('Parent', 'Wave Clap Clap Hug', P_(PEACH, 'be6ec8', '4a5568', '2a1d1a', ('long', '6b3f22'), ('4a2c1b', 'happy', 'smile'), [dress('be6ec8', 'ffe3f5')], skirt='be6ec8'))
who('LostKid', 'Cry Hold Wave Cheer', P_(PEACH, '64c8e6', '3a4a78', 'ffc42e', ('curly', 'e8b04a'), ('a8741a', 'worry', 'sad'), [stripes('fffaf0', 2), pack('ff8fb0')]), .64)
who('Mum', 'Wail Cheer Hug Hug', P_(TAN, 'f08264', '4a5568', '2a1d1a', ('bun', '3a2418'), ('2b1a14', 'worry', 'open'), [scarf('fff1d6'), dress('f08264', 'ffd9b0')], skirt='f08264'))
who('Villain', 'Laugh Hold Wave Cry', P_('b8d8b0', '5a2878', '3a1a50', '1c1a22', ('side', '1c1a22'), ('1c1a22', 'sly', 'grin', False), [pants_over('2b1040'), cape('8a2f9f', '5a1f70'), lambda M: (M.m(.7, 1.1, 3.2, 3.9, .2, .5, '8a2f9f', on=T_), M.b(-.06, .06, 3.0, 3.42, -.74, -.62, '1c1a22', H), M.m(.55, .72, 4.7, 5.3, -.3, 0, '8a2f9f', on=H)), chest('7dff6a', .4)], glove='8a2f9f', buff=1.15))
who('Soaked', 'Cry Shrug Cheer Wave', P_(PALE, '6e7aa8', '3a4a68', '2a1d1a', ('long', '3a4a68'), ('2b3550', 'worry', 'sad'), [coat('5a6694')]))
who('Kind', 'Lift Lift Laugh Lift', P_(BROWN, 'faaa50', '4a5568', 'ffd23c', ('curly', '241812'), ('1c120c', 'happy', 'grin'), [coat('ffc42e'), scarf('4fae6a')]))
# ------------------------------------------------------------------ Sadness, gentle
who('OldMan', 'Idle Sit Sit Sit', P_('f0c8a8', 'a08c6e', '5a5448', '3a2a20', ('balding', 'dfe3ea'), ('c9ced8', 'worry', 'sad'), [glasses, flatcap('7a6e58'), lambda M: mustache(M, 'dfe3ea'), scarf('8a3f3f'), coat('8c7a5c')]))
who('Stranger', 'Idle Shrug Sit Wave', P_(TAN, '50aac8', '3a4a78', '2a1d1a', ('pony', '241812'), ('1c120c', 'happy', 'smile'), [coat('3f8fa8'), pack('e8b04a')]))
who('RobotWrongGuest_Stranger', 'Phone Shrug Scared Cheer', P_(PALE, '7a8290', '4a5058', '2a1d1a', ('short', 'c98a3a'), ('8a5a20', 'worry', 'wow'), [tie_, glasses]))
who('Artist', 'Weld Scared Cry Laugh', P_(PEACH, '3c4048', '3c4048', '6b3f22', ('long', '4a2c1b'), ('3a2418', 'worry', 'open'), [lambda M: (M.b(-.9, .7, 4.7, 5.0, -.7, .7, 'e8343c', H), M.b(-.2, 0, 5.0, 5.2, -.1, .1, 'e8343c', H)), apron('fffaf0', 'c9b894'), lambda M: [M.b(x - .1, x + .1, y - .1, y + .1, -.57, -.52, c, T_, 'S') for x, y, c in ((-.3, 1.6, '3fa0e8'), (.2, 1.9, 'ffd23c'), (.3, 1.4, 'e8453c'))]]))
who('Grown', 'Idle Point Wave Lift', P_(TAN, '966e50', '4a5568', '2a1d1a', ('short', '3a2418'), ('2b1a14', 'happy', 'smile'), [lambda M: lapels(M, '7a5a40'), belt]))
who('LostBalloon_Kid', 'Lift Wail Cry Cheer', P_(PEACH, '5ab4e6', '3a4a78', 'e8453c', ('bun', 'c4552b'), ('9c3f1f', 'worry', 'open'), [dress('5ab4e6')], skirt='5ab4e6', short=True), .64)
# ------------------------------------------------------------------ Fear, gentle
def shadow(name): M = person(name, '2a2440', '1e1932', '1e1932', '1e1932'); hair(M, 'short', '1e1932'); M.m(.16, .48, 3.8, 4.16, -.74, -.64, 'd8c8ff', on=H, mat='N'); M.b(-.34, .34, 3.44, 3.56, -.72, -.64, 'd8c8ff', H, 'N'); M.m(.34, .46, 3.54, 3.68, -.72, -.64, 'd8c8ff', on=H, mat='N'); M.b(-.9, .9, .9, 1.6, .2, .5, '2a2440', HIP); return M
who('Shadow', 'Sneak Sneak Wave Dance', shadow, 1.25)
who('CopySteps_Walker', 'Scared Scared Run Shrug', P_(PEACH, 'c87850', '3a4a78', '2a1d1a', ('cap', '4a5f9e'), ('3a2418', 'worry', 'wow'), [hoodie('c87850'), phone]))
who('Scared', 'Hold Scared Dizzy Run', P_(PALE, 'be965a', '4a5568', '2a1d1a', ('side', '6b3f22'), ('4a2c1b', 'wow', 'open'), [tie_, glasses]))
who('Passer', 'Idle Scared Run Dizzy', P_(BROWN, '50a096', '2b2f3a', 'ffc42e', ('pony', '1c120c'), ('1c120c', 'worry', 'wow'), [scarf('ff8a3c'), pack('2f6b5c')]))
who('Citizen', 'Phone Scared Shrug Run', P_(PALE, '645ab4', '2a305a', '3fe8ff', ('spiky', '7af6ff'), ('3fa0b8', 'worry', 'wow'), [coat('4a4190'), lambda M: M.b(-.6, .6, 3.86, 4.16, -.76, -.66, 'ff4fd0', H, 'N')]))
# ------------------------------------------------------------------ Suspense
who('Mover', 'Point Push Scared Cheer', toon('fabe3c', 'c98a5a', 'dog', shoe='4a5568', mood='worry', mouth='open', shorts='3f6fb5'))
who('WindowCleaner_Cleaner', 'Weld Scared Dizzy Cheer', P_(TAN, 'fad232', 'fad232', '3a2a20', None, ('3a2418', 'wow', 'open'), [hardhat('ff8a3c'), lambda M: (M.b(-.84, .84, 1.9, 2.06, -.47, .47, '4a5568', T_), M.m(.4, .56, 1.7, 3.22, -.48, .46, '4a5568', on=T_), M.b(.95, 1.09, 1.0, 1.7, -.07, .07, INK, FR), M.b(.6, 1.44, .84, 1.04, -.12, .12, '8fdcff', FR))]))
who('Builder', 'Hammer Hammer Cheer Scared', toon('fac83c', 'ffb878', 'none', shoe='8a5228', shorts='4a7fc0', deco=lambda M: (M.b(-1.2, 1.2, 4.8, 5.3, -.95, .9, "ffc42e", H), M.b(-.8, .8, 5.25, 5.55, -.6, .6, 'ffd95c', H), M.b(-1.3, 1.3, 4.76, 4.92, -1.3, .95, 'e0a01e', H), hammer(M))))
who('Builder2', 'Hold Hammer Clap Lift', toon('5ac88c', 'a8e060', 'horn', shoe='ff6f5a', shorts='7a5cd8'))
who('DominoRun_Builder', 'Sneak Scared Cheer Cry', toon('5adcb4', 'b8a0ff', 'ant', shoe='ff8a3c', mood='worry', mouth='smile'))
# ------------------------------------------------------------------ Anger
who('Loser', 'Chess Angry Run Lie', P_(PEACH, 'be3c3c', '3a3f4d', '2a1d1a', ('balding', '6b3f22'), ('4a2c1b', 'angry', 'grit', False), [lambda M: lapels(M, '8a2828'), lambda M: mustache(M, '6b3f22')]))
who('Winner2', 'Chess Chess Laugh Shrug', P_(DARK, '468259', '4a5568', '2a1d1a', ('bun', 'c9ced8'), ('b8bdc8', 'sly', 'smile'), [glasses, scarf('fff1d6')]))
who('Vendor', 'Wave Angry Run Cheer', P_(TAN, '3c6eaa', '2f3f6b', 'ffc42e', ('balding', '6b3f22'), ('4a2c1b', 'angry', 'open'), [apron('fffaf0', 'e8453c'), beard('6b3f22'), lambda M: (M.b(-.78, .78, 4.4, 4.8, -.7, .68, WHITE, H), M.b(-.8, .8, 4.4, 4.54, -1.0, .7, '2f3f6b', H))]))
# ------------------------------------------------------------------ Gross-out, cartoon only
who('Cleaner', 'Sweep Push Facepalm Scared', P_(BROWN, 'faa028', 'faa028', '3a2a20', ('cap', '4fae6a'), ('1c120c', 'worry', 'sad'), [lambda M: (M.b(-.84, .84, 2.0, 2.16, -.47, .47, 'e8ffb0', T_), M.b(-.84, .84, 2.6, 2.76, -.47, .47, 'e8ffb0', T_)), mop], glove='4fae6a'))
def marcher(c, c2, prop):
    def d(M): M.b(-.6, .6, 4.5, 5.9, -.56, .54, c, H); M.b(-.64, .64, 4.5, 4.7, -.6, .58, GOLD, H); M.b(-.66, .66, 4.48, 4.6, -.98, -.5, INK, H, 'S'); M.b(-.15, .15, 5.8, 6.6, -.15, .15, WHITE, H); star(M, 0, 5.25, -.56, .26, GOLD); [M.b(-.5, .5, y, y + .08, -.5, -.42, GOLD, T_) for y in (2.0, 2.3, 2.6, 2.9)]; M.b(.7, 1.36, 3.05, 3.24, -.36, .36, GOLD, 'ArmR'); M.b(-1.36, -.7, 3.05, 3.24, -.36, .36, GOLD, 'ArmL'); prop(M)
    return P_(PEACH if prop is trumpet else DARK, c, c2, '1c1a22', None, ('2b1a14', 'happy', 'open'), d, glove=WHITE)
def trumpet(M): M.b(.92, 1.12, .6, 1.8, -.12, .1, GOLD, FR, 'S'); M.b(.7, 1.34, .1, .62, -.34, .32, GOLD, FR, 'S'); M.b(.86, 1.18, .06, .14, -.18, .16, 'a87a1e', FR, 'S')
def drum(M): M.cyl('y', (0, 1.75, -1.05), .8, 1.5, 'e8343c', T_); M.cyl('y', (0, 2.18, -1.05), .1, 1.58, WHITE, T_); M.cyl('y', (0, 1.33, -1.05), .1, 1.58, GOLD, T_); M.b(.98, 1.06, .7, 1.7, -.04, .04, 'e0b070', FR)
who('Marcher', 'Idle Sing Dizzy Idle', marcher('e63c5a', WHITE, trumpet)); who('Marcher2', 'Idle Hammer Dizzy Idle', marcher('faa028', '2f4fd0', drum))
who('EaterA', 'Eat Eat Dizzy Laugh', toon('fa7878', 'ffb0a0', 'bear', shoe='8a3a3a', mouth='open')); who('EaterB', 'Eat Eat Cheer Dizzy', toon('78a0fa', 'a0c0ff', 'dog', shoe='2f4f9f', mouth='open'))
who('Unlucky', 'Idle Phone Dizzy Wail', P_(PEACH, 'f4f6fa', 'f4f6fa', WHITE, ('side', '2b1a14'), ('2b1a14', 'happy', 'smile'), [lambda M: lapels(M, 'dfe3ee', '8fdcff'), tie_]))
# ------------------------------------------------------------------ Embarrassment
who('Waver', 'Idle Wave Facepalm Shrug', P_(PEACH, 'fac83c', '3a4a78', '2a1d1a', ('curly', 'c4552b'), ('9c3f1f', 'happy', 'open'), [stripes('ff8a3c', 1), pack('4a7fc0')]))
who('Stranger2', 'Wave Wave Hug Shrug', P_(BROWN, '6464b4', '2b2f3a', '2a1d1a', ('short', '1c120c'), ('1c120c', 'happy', 'smile'), [lambda M: lapels(M, '4a4a8f'), tie_]))
who('RealFriend', 'Wave Wave Hug Laugh', P_(PALE, '50b478', '4a5568', 'ffc42e', ('pony', 'e8b04a'), ('a8741a', 'happy', 'grin'), [hoodie('50b478')]))
who('Mayor', 'Clap Tada Facepalm Laugh', P_(PEACH, '3c3c50', '3c3c50', '1c1a22', ('balding', 'c9ced8'), ('b8bdc8', 'happy', 'grin'), [lambda M: lapels(M, '2b2b3a'), lambda M: tie(M, 'e8343c'), tophat('2b2b3a', 'e8343c'), lambda M: mustache(M, 'dfe3ea'), lambda M: (M.joint('Sash', (0, 2.4, 0), rz=38, parent=T_), M.b(-.18, .18, 1.5, 3.3, -.58, -.44, GOLD, 'Sash'))], buff=1.12))
who('HeroGuest', 'Proud Shrug Cry Laugh', P_(TAN, 'f0be28', 'e86a2c', 'e86a2c', ('long', '6b2f1a'), ('4a1f10', 'worry', 'wow', False, None), [mask('e86a2c'), eyes_white, chest('e86a2c'), cape('e86a2c', 'b84c1a')], glove='e86a2c'))
who('Singer', 'Phone Sing Run Bow', P_(PEACH, 'b450c8', '2b2440', 'ff6fc0', ('long', 'ff8ac0'), ('b04a80', 'happy', 'open'), [headset('fffaf0'), dress('b450c8', GOLD)], skirt='b450c8', short=True))
who('Crowd1', 'Idle Film Laugh Clap', P_(DARK, '5a8cc8', '4a5568', '2a1d1a', ('cap', 'e8453c'), ('1c120c', 'happy', 'grin'), [phone, stripes('fffaf0', 1)])); who('Crowd2', 'Idle Film Laugh Cheer', P_(PALE, 'c88c5a', '3a4a78', WHITE, ('bun', '6b3f22'), ('4a2c1b', 'happy', 'open'), [phone, scarf('4fae6a')]))
# ------------------------------------------------------------------ Nostalgia
who('Grandma', 'Idle Hug Hug Dance', P_('f5cdb0', 'c878be', '6b5a80', '4a3a50', ('bun', 'e4e6ee'), ('c9ced8', 'happy', 'smile'), [glasses, dress('c878be', 'fff1fa', .6), scarf('f4d8f0')], skirt='c878be'), .94)
who('Grandpa', 'Idle Hug Hug Dance', P_('f0c8a8', '788264', '5a5448', '3a2a20', ('balding', 'e4e6ee'), ('c9ced8', 'happy', 'smile'), [glasses, lambda M: lapels(M, '5f6a4c'), lambda M: (M.m(.06, .3, 2.92, 3.16, -.58, -.46, 'c8324a', on=T_)), lambda M: mustache(M, 'e4e6ee')]), .96)
who('OldHero', 'Hold Proud Fly Sit', P_('f0c8a8', '3c64c8', '3c64c8', 'c8324a', ('balding', 'e4e6ee'), ('c9ced8', 'happy', 'smile', False, None), [pants_over('c8324a'), mask('c8324a'), eyes_white, chest(GOLD, .5), cape('c8324a', '9a2438'), beard('e4e6ee')], glove='c8324a', buff=1.2))
who('Grown1', 'Idle Cheer Laugh Run', P_(TAN, '64785a', '4a5568', '2a1d1a', ('side', '6b3f22'), ('4a2c1b', 'wow', 'open'), [lambda M: lapels(M, '4f6046'), tie_])); who('Grown2', 'Idle Cheer Laugh Run', P_(PALE, '8c5a6e', '2b2f3a', '2a1d1a', ('long', '241812'), ('1c120c', 'wow', 'open'), [coat('7a4a5c')]))
who('Veteran', 'Idle Hammer Cheer Bow', P_(PEACH, '6e6482', '3a4a78', WHITE, ('side', '8a8f9c'), ('6a6f7c', 'sly', 'grin'), [lambda M: lapels(M, '4a4168', 'e8453c'), headband('e8343c'), glasses]))
who('Kid1', 'Idle Clap Cheer Point', P_(PEACH, 'fac850', '4a7fc0', 'e8453c', ('cap', 'e8453c'), ('6b3f22', 'wow', 'open'), [stripes('fffaf0', 2)]), .7); who('Kid2', 'Idle Clap Cheer Wail', P_(BROWN, '5ad2c8', '3a4a78', 'ffc42e', ('pony', '1c120c'), ('1c120c', 'wow', 'open'), [badge('ff6f9f')]), .7)
# ------------------------------------------------------------------ Hope
who('Helper', 'Point Push Cheer Lie', P_(TAN, '5aa0e6', '4a5568', '2a1d1a', ('short', '3a2418'), ('2b1a14', 'happy', 'grit'), [stripes('fffaf0', 1), belt], short=True)); who('Helper2', 'Wave Push Cheer Lie', P_(DARK, 'e66e5a', '3a4a78', WHITE, ('bun', '1c120c'), ('1c120c', 'happy', 'grit'), [headband('ffd23c'), badge(WHITE)], short=True))
who('FirstSprout_Helper', 'Hold Weld Cheer Kneel', P_(BROWN, 'e68246', '4a7fc0', '4fae6a', ('curly', '241812'), ('1c120c', 'happy', 'grin'), [apron('4a7fc0'), can]))
who('Gardener', 'Hold Weld Cheer Kneel', P_(PEACH, '50aa5a', '6b7fa8', '8a5228', None, ('4a2c1b', 'happy', 'smile'), [strawhat, apron('6b7fa8'), beard('dfe3ea'), can], short=True))
who('Junior', 'Proud Fly Fly Cry', P_(PEACH, 'fa8c28', '3f6fb5', 'e8453c', ('spiky', '6b3f22'), ('4a2c1b', 'happy', 'open'), [cape('e8453c', 'c22824'), lambda M: (M.b(-.8, .8, 4.3, 5.0, -.72, .7, 'c9d0da', H), M.m(.6, .84, 4.9, 5.3, -.1, .14, 'c9d0da', on=H)), chest(WHITE, .4)]), .72)
who('Mentor', 'Proud Clap Cheer Point', P_(DARK, '3c6edc', '3c6edc', GOLD, ('short', '1c120c'), ('1c120c', 'happy', 'smile', False, None), [pants_over(GOLD), mask(GOLD), eyes_white, chest(GOLD, .5), cape(GOLD, 'd89a1c')], glove=GOLD, buff=1.2))
# ------------------------------------------------------------------ street people
who('Npc_Townie', 'Idle Walk Cheer Wave', P_(TAN, '5f8fc4', '4a5568', '2a1d1a', ('short', '4a2c1b'), ('3a2418', 'happy', 'smile'), [lambda M: lapels(M, '4a739f'), badge(WHITE, -.4)]))
who('Npc_Busker', 'Idle Dance Bow Wave', P_(BROWN, 'c2743c', '3a3f5a', '6b3f22', ('long', '241812'), ('1c120c', 'happy', 'grin'), [flatcap('5a4a78'), scarf('4fae9a'), guitar]))
who('Npc_Janitor', 'Sweep Sweep Bow Wave', P_(PEACH, '6a8a5a', '6a8a5a', '3a2a20', ('balding', 'a86a3a'), ('6b3f22', 'happy', 'smile'), [flatcap('4f6a42'), badge('ffd23c'), lambda M: mustache(M, 'a86a3a'), mop]))
who('Npc_Kid', 'Idle Run Cheer Wave', P_(PEACH, 'f07a5a', '3f7fc9', WHITE, ('cap', '4fae6a'), ('6b3f22', 'happy', 'open'), [stripes('fffaf0', 2), pack('ffc42e')]), .7)
write_shared()
