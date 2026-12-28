"""Everybody else in the brief: one line of looks per person plus the pose for warning, action and both endings."""
import math
from people import *
from people import SHARED
from avatar import *
from avatar import top, low, put, pair, K
from poses import P, write_shared, w as w_
from bld import star
LIB = {**SHARED, **P}; T_, H, HIP, FR, FL = 'Torso', 'Head', 'Hip', 'ForeR', 'ForeL'
PEACH, TAN, BROWN, DARK, PALE = 'ffcfa0', 'eda277', '9a6340', '6b4128', 'ffe0c4'
ALL = []


def who(name, use, build, k=1):
    """register an actor: use = poses for idle, action, payoffA, payoffB"""
    def make():
        M = build(name); M.k = round(k * K, 3); M.clips = {}; M.use = dict(zip(('idle', 'action', 'payoffA', 'payoffB'), use.split())); bones = set(M.bones); M.rest = {b: v for b, v in LIB[M.use['action']][2](.13).items() if b in bones}; return M
    make.__name__ = name; ALL.append(make)
def P_(skin, shirt, pants, shoes='2a1d1a', hr=None, fc=('2b1a14', 'happy', 'smile'), deco=None, nose=None, **kw):
    def build(name):
        M = person(name, skin, shirt, pants, shoes, **kw)
        if hr: hair(M, *hr)
        face(M, *fc, nose=nose)
        if deco: [d(M) for d in (deco if isinstance(deco, (list, tuple)) else [deco])]
        return M
    return build


# ---- things to hold (clothes and hats: avatar.py)
@held
def cane(M): M.b(.95, 1.09, 0, 1.75, -.07, .07, '8a5228', FR); M.b(.95, 1.09, 1.72, 1.86, -.4, .1, '8a5228', FR)
@held
def mop(M): M.b(.95, 1.09, .3, 4.2, -.4, -.26, 'e0b070', FR); M.b(.55, 1.5, 0, .4, -.6, -.06, 'e9eef5', FR)
@held
def mic(M): M.cyl('y', (1.02, 1.5, -.26), .9, .16, INK, FR); M._add((1.02, 1.02, -.26), (.34, .34, .34), [[1, 0, 0], [0, 1, 0], [0, 0, 1]], 'c9d0da', FR, 'S', 'ball', 0)
@held
def phone(M): M.b(.8, 1.24, 1.2, 1.95, -.36, -.28, INK, FR, 'S'); M.b(.84, 1.2, 1.25, 1.9, -.4, -.35, '8fdcff', FR, 'N')
@held
def hammer(M): M.b(.95, 1.09, .5, 1.75, -.07, .07, 'e0b070', FR); M.b(.68, 1.36, .3, .7, -.18, .18, '7d8696', FR)
@held
def bunch(M): M.b(.95, 1.09, .9, 1.7, -.06, .06, '4faf3a', FR); [M.b(1.02 + x - .17, 1.02 + x + .17, .5 + y, .84 + y, -.17 + z, .17 + z, c, FR) for x, y, z, c in ((-.2, 0, 0, 'ff5d8f'), (.2, .05, .1, 'ffd23c'), (0, -.12, -.15, 'ff8a1f'), (0, 0, .2, WHITE))]
@held
def can(M): M.b(.7, 1.34, .7, 1.4, -.4, .4, '3fa0e8', FR); M.joint('Sp', (1.02, 1.0, -.4), rx=40, parent=FR); M.b(.94, 1.1, .92, 1.08, -1.2, -.3, '2f7fc0', 'Sp'); M.b(.98, 1.06, 1.4, 1.75, -.3, .3, '2f7fc0', FR)
def camera(M): put(M, 'Camera', WHITE, FR, 'Palette', dx=M.ax - 1.2)
def guitar(M): put(M, 'Guitar', WHITE, T_, 'Palette')


# ---- people in costume: coloured skin, ears or horns, bright kit
def toon(col, fur, ears_='tuft', belly='fff1d6', shoe='ffc42e', mood='happy', mouth='grin', deco=None, shorts=None):
    def build(name):
        M = person(name, fur, col, shorts or shade(col, .72), shoe); top(M, 'Hoodie', col, False); low(M, 'Track'); hair(M, dict(cat='bob', bear='curly', ant='spiky', horn='tousle', dog='fringe').get(ears_, 'tousle'), shade(fur, .62)); face(M, INK, mood, mouth)
        if ears_ in ('cat', 'bear', 'dog'): ears(shade(fur, .8))(M)
        if ears_ == 'horn': horns('fff1d6')(M)
        if ears_ == 'ant': headset('ffd23c')(M)
        if deco: [d(M) for d in (deco if isinstance(deco, (list, tuple)) else [deco])]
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
who('Dj', 'Hold Dance Cheer Facepalm', P_(DARK, '2b2440', '2b2440', '3fe8ff', ('spiky', 'ff3cc8'), ('ff3cc8', 'sly', 'grin', False), [headset('3fe8ff'), stripes('ff3cc8', 2), shades('3fe8ff', 'ff3cc8')]))
who('Holo', 'Float Dance Fly Wave', toon('3cf0ff', '7af6ff', 'ant', 'd8fdff', '3cc8ff'))
def bot(col, trim, eye, screen='161b2b', tie_=None):
    def build(name):
        M = person(name, col, col, trim, trim, glove=trim, plain=True, boots=True); M.parts = [p for p in M.parts if p['on'] != 'Head']; put(M, 'Plate', shade(col, 1.06), T_); pair(M, 'Shoulder', trim, 'Arm%'); M.b(-.62, .62, 3.24, 4.3, -.55, .55, col, H, 'S'); M.b(-.5, .5, 4.28, 4.4, -.42, .42, trim, H, 'S'); M.b(-.52, .52, 3.4, 4.16, -.6, -.5, screen, H, 'S'); M.m(.13, .33, 3.76, 4.0, -.63, -.58, eye, on=H, mat='N'); M.b(-.16, .16, 3.54, 3.6, -.63, -.58, eye, H, 'N'); M.m(.16, .22, 3.58, 3.66, -.63, -.58, eye, on=H, mat='N'); M.m(.6, .74, 3.6, 3.94, -.2, .2, trim, on=H, mat='S'); M.b(-.04, .04, 4.38, 4.7, -.04, .04, trim, H, 'S'); M._add((0, 4.76, 0), (.2, .2, .2), [[1, 0, 0], [0, 1, 0], [0, 0, 1]], eye, H, 'N', 'ball', 0)
        M.b(-.42, .42, 2.36, 2.9, -.60, -.48, screen, T_, 'S'); M.b(-.32, 0, 2.52, 2.72, -.63, -.56, eye, T_, 'N'); M.b(.1, .3, 2.52, 2.72, -.63, -.56, 'ffc42e', T_, 'N')
        if tie_: tie_(M)
        return M
    return build
who('Bot', 'Robot Robot Cheer Dizzy', bot('c4ccd8', '4a5c8a', '7dff6a'))
who('Butler', 'Hold Hold Bow Facepalm', bot('eef2f8', '2b2f3a', '5ff0ff', tie_=lambda M: put(M, 'Bow', 'e8343c', T_, dz=-.12)))
# ------------------------------------------------------------------ Laughter
who('Victim', 'Phone Scared Lie Shrug', P_(PEACH, '6b7fd0', '3a3f4d', '2a1d1a', ('side', 'c98a3a'), ('8a5a20', 'worry', 'open'), [tie_ := (lambda M: tie(M, 'ffb02e')), coat('4a5270')]))
who('UmbrellaTakeoff_Victim', 'Hold Lift Lift Dizzy', P_(TAN, 'fffaf0', '3a4a78', '2a1d1a', ('long', '3a2418'), ('2b1a14', 'wow', 'open'), [coat('e8a83c')]))
def mascot(name):                                             # hot dog suit: smooth bun and sausage, the face looks out of a hole
    M = person(name, PEACH, 'd8593a', 'd8593a', 'fbfbf6', glove=WHITE, plain=True); face(M, INK, 'worry', 'smile'); B = 'eeb05c'; put(M, 'Sausage', 'd8593a', T_); put(M, 'Bun', B, T_); put(M, 'Mustard', 'ffd23c', T_); return M
who('Mascot', 'Wave Dizzy Lie Dance', mascot)
who('Knight', 'Proud Angry Laugh Kneel', P_(PEACH, 'b4bccb', '8c94a6', '6b7286', None, ('4a2c1b', 'angry', 'open'), [helmet('c3cad8'), lambda M: (put(M, 'Plate', 'c3cad8', T_), pair(M, 'Shoulder', 'dfe5ef', 'Arm%'), put(M, 'Star', GOLD, T_, dz=-.12))], plain=True, boots=True, glove='6b7286', sleeve='9aa3b5'))
who('Cutter', 'Sneak Eat Facepalm Cry', P_(PEACH, 'f0642e', '2b2f3a', WHITE, ('spiky', 'ffd23c'), ('a8741a', 'sly', 'grin'), [hoodie('f0642e')]))
who('Queuer', 'Phone Angry Laugh Cheer', P_(BROWN, '5a8cdc', '4a5568', '2a1d1a', ('bun', '1c120c'), ('1c120c', 'worry', 'sad'), [glasses, badge(WHITE)]))
who('Magician', 'Tada Scared Bow Angry', P_(TAN, '3a2a88', '2b2433', '1c1a22', ('side', '2b1a14'), ('2b1a14', 'worry', 'open'), [lambda M: lapels(M, '4a3aa0'), bow('e8343c'), lambda M: mustache(M, '2b1a14'), tophat('2b2433', 'e8343c'), cape('5a46c0', 'e8343c')], glove=WHITE, low='Slacks'))
who('Reporter', 'Sing Sing Scared Run', P_(TAN, 'c8324a', '2b2440', 'c8324a', ('long', 'e8b04a'), ('a8741a', 'happy', 'open'), [lambda M: lapels(M, 'c8324a'), lambda M: put(M, 'Skirt', '2b2440', 'Hip', 'Cloth'), mic], skirt='2b2440'))
who('CameraCrew', 'Film Film Laugh Film', P_(BROWN, '4a5058', '3a3f4d', '2a1d1a', ('cap', '2f7de0'), ('1c120c', 'happy', 'smile'), [camera, headset()]))
# ------------------------------------------------------------------ Surprise
for n, sh, hr, sk in (('Lead', 'ff5050', ('spiky', '2b1a14'), TAN), ('Dancer1', '508cff', ('pony', 'c4552b'), PEACH), ('Dancer2', '5ac86e', ('curly', '1c120c'), DARK), ('Dancer3', 'fabe3c', ('short', 'e8b04a'), PALE)): who(n, 'Phone Dance Cheer Shrug', P_(sk, sh, '2b2f3a', WHITE, hr, ('2b1a14', 'happy', 'grin'), [headband(WHITE), stripes(shade(sh, .75), 1)]))
who('Buyer', 'Hammer Scared Cheer Cry', P_(PEACH, '7a7ac8', '3a4a78', '2a1d1a', ('short', '4a2c1b'), ('3a2418', 'worry', 'open'), [stripes('fffaf0', 1), belt]))
def alien(name): M = person(name, '7ee07a', '5ab8a0', '3f7f9f', 'b8ffc0', plain=True, boots=True, glove='ffc42e'); face(M, INK, 'wow', 'open'); [M.cyl('y', (x, 4.42, 0), .5, .07, '5cc060', H) or M._add((x, 4.72, 0), (.24, .24, .24), [[1, 0, 0], [0, 1, 0], [0, 0, 1]], 'ffd23c', H, 'S', 'ball', 0) for x in (-.24, .24)]; belt(M, 'ffc42e', WHITE); chest('b8ffc0')(M); return M
who('Alien', 'Wave Shrug Dance Wave', alien, .8)
who('Waiter', 'Hold Lift Proud Facepalm', P_(TAN, 'fffaf0', '2b2f3a', '1c1a22', ('side', '241812'), ('241812', 'wow', 'wow'), [wears('Vest', '2b2f3a', False), bow('e8343c')]))
# ------------------------------------------------------------------ Awe
who('Janitor', 'Sweep Piano Bow Proud', P_(BROWN, '5a7090', '5a7090', '3a2a20', ('balding', 'c9ced8'), ('b8bdc8', 'happy', 'smile'), [wears('Overall', 'b9c6d8'), flatcap('46566e'), lambda M: mustache(M, 'c9ced8')]))
who('Fan', 'Idle Clap Cheer Clap', P_(PALE, 'fa8282', '3a4a78', WHITE, ('bun', 'c4552b'), ('9c3f1f', 'happy', 'open'), [dress('fa8282')], skirt='fa8282', short=True))
who('Fan2', 'Idle Clap Cheer Clap', P_(DARK, '82dc96', '2f4a6b', 'ffc42e', ('curly', '1c120c'), ('1c120c', 'happy', 'grin'), [stripes('fffaf0', 2)]))
who('HeroLanding_Hero', 'Fly Hero3 Proud Wave', P_(BROWN, 'f0b83a', '4a2f8f', 'f0b83a', ('spiky', '1c120c'), ('1c120c', 'angry', 'grin', False, None), [pants_over('4a2f8f'), mask('4a2f8f'), eyes_white, chest(WHITE, .5), cape('6a45c0', '4a2f8f')], glove='4a2f8f', buff=1.22))
# ------------------------------------------------------------------ Heartwarming
who('Soldier', 'Salute Hug Hug Hug', P_(TAN, '6e8052', '6e8052', '4a3a28', ('short', '4a2c1b'), ('3a2418', 'happy', 'smile'), [wears('Camo', short=False), legs('Cargo'), cap_('5a6b42'), pack('4f5f3a'), belt], boots=True))
who('Kid', 'Wave Cheer Hug Cheer', P_(PEACH, 'ffc846', '3f7fc9', 'e8453c', ('spiky', '8a5a2a'), ('6b3f22', 'happy', 'open'), [stripes('e8453c', 1), badge(WHITE)]), .66)
who('Parent', 'Wave Clap Clap Hug', P_(PEACH, 'be6ec8', '4a5568', '2a1d1a', ('long', '6b3f22'), ('4a2c1b', 'happy', 'smile'), [dress('be6ec8', 'ffe3f5')], skirt='be6ec8'))
who('LostKid', 'Cry Hold Wave Cheer', P_(PEACH, '64c8e6', '3a4a78', 'ffc42e', ('curly', 'e8b04a'), ('a8741a', 'worry', 'sad'), [stripes('fffaf0', 2), pack('ff8fb0')]), .64)
who('Mum', 'Wail Cheer Hug Hug', P_(TAN, 'f08264', '4a5568', '2a1d1a', ('bun', '3a2418'), ('2b1a14', 'worry', 'open'), [scarf('fff1d6'), dress('f08264', 'ffd9b0')], skirt='f08264'))
who('Villain', 'Laugh Hold Wave Cry', P_('b8d8b0', '5a2878', '3a1a50', '1c1a22', ('side', '1c1a22'), ('1c1a22', 'sly', 'grin', False), [pants_over('2b1040'), cape('8a2f9f', '5a1f70'), horns('8a2f9f'), lambda M: mustache(M, '1c1a22'), chest('7dff6a', .4)], glove='8a2f9f', buff=1.15))
who('Soaked', 'Cry Shrug Cheer Wave', P_(PALE, '6e7aa8', '3a4a68', '2a1d1a', ('long', '3a4a68'), ('2b3550', 'worry', 'sad'), [coat('5a6694')]))
who('Kind', 'Lift Lift Laugh Lift', P_(BROWN, 'faaa50', '4a5568', 'ffd23c', ('curly', '241812'), ('1c120c', 'happy', 'grin'), [coat('ffc42e'), scarf('4fae6a')]))
# ------------------------------------------------------------------ Sadness, gentle
who('OldMan', 'Idle Sit Sit Sit', P_('f0c8a8', 'a08c6e', '5a5448', '3a2a20', ('balding', 'dfe3ea'), ('c9ced8', 'worry', 'sad'), [glasses, flatcap('7a6e58'), lambda M: mustache(M, 'dfe3ea'), scarf('8a3f3f'), coat('8c7a5c')]))
who('Stranger', 'Idle Shrug Sit Wave', P_(TAN, '50aac8', '3a4a78', '2a1d1a', ('pony', '241812'), ('1c120c', 'happy', 'smile'), [coat('3f8fa8'), pack('e8b04a')]))
who('RobotWrongGuest_Stranger', 'Phone Shrug Scared Cheer', P_(PALE, '7a8290', '4a5058', '2a1d1a', ('short', 'c98a3a'), ('8a5a20', 'worry', 'wow'), [tie_, glasses]))
who('Artist', 'Weld Scared Cry Laugh', P_(PEACH, '3c4048', '3c4048', '6b3f22', ('long', '4a2c1b'), ('3a2418', 'worry', 'open'), [beret('e8343c'), apron('fffaf0'), lambda M: [M._add((x, y, -.50), (.2, .2, .04), [[1, 0, 0], [0, 1, 0], [0, 0, 1]], c, T_, 'S', 'ball', 0) for x, y, c in ((-.3, 1.75, '3fa0e8'), (.2, 2.0, 'ffd23c'), (.36, 1.6, 'e8453c'), (-.1, 2.3, '4fae6a'))]]))
who('Grown', 'Idle Point Wave Lift', P_(TAN, '966e50', '4a5568', '2a1d1a', ('short', '3a2418'), ('2b1a14', 'happy', 'smile'), [lambda M: lapels(M, '7a5a40'), belt]))
who('LostBalloon_Kid', 'Lift Wail Cry Cheer', P_(PEACH, '5ab4e6', '3a4a78', 'e8453c', ('bun', 'c4552b'), ('9c3f1f', 'worry', 'open'), [dress('5ab4e6')], skirt='5ab4e6', short=True), .64)
# ------------------------------------------------------------------ Fear, gentle
def shadow(name): M = person(name, '2a2440', '1e1932', '1e1932', '1e1932', plain=True); put(M, 'HoodUp', '1e1932', H, 'Cloth'); put(M, 'MaskEyes', 'd8c8ff', H, mat='N'); [M.b(x - .06, x + .06, y, y + .05, -.545, -.5, 'd8c8ff', H, 'N') for x, y in ((-.2, 3.56), (-.1, 3.51), (0, 3.49), (.1, 3.51), (.2, 3.56))]; cape('2a2440')(M); return M
who('Shadow', 'Sneak Sneak Wave Dance', shadow, 1.25)
who('CopySteps_Walker', 'Scared Scared Run Shrug', P_(PEACH, 'c87850', '3a4a78', '2a1d1a', ('cap', '4a5f9e'), ('3a2418', 'worry', 'wow'), [hoodie('c87850'), phone]))
who('Scared', 'Hold Scared Dizzy Run', P_(PALE, 'be965a', '4a5568', '2a1d1a', ('side', '6b3f22'), ('4a2c1b', 'wow', 'open'), [tie_, glasses]))
who('Passer', 'Idle Scared Run Dizzy', P_(BROWN, '50a096', '2b2f3a', 'ffc42e', ('pony', '1c120c'), ('1c120c', 'worry', 'wow'), [scarf('ff8a3c'), pack('2f6b5c')]))
who('Citizen', 'Phone Scared Shrug Run', P_(PALE, '645ab4', '2a305a', '3fe8ff', ('spiky', '7af6ff'), ('3fa0b8', 'worry', 'wow'), [coat('4a4190'), shades('ff4fd0', '2a305a')]))
# ------------------------------------------------------------------ Suspense
who('Mover', 'Point Push Scared Cheer', P_(BROWN, 'fabe3c', '3f66a8', '8a5228', ('cap', '3f66a8'), ('1c120c', 'worry', 'open'), [wears('Overall', short=True), legs('Jeans')], buff=1.12, boots=True))
who('WindowCleaner_Cleaner', 'Weld Scared Dizzy Cheer', P_(TAN, 'fad232', 'fad232', '3a2a20', None, ('3a2418', 'wow', 'open'), [hardhat('ff8a3c'), wears('HiVis', short=False), suspenders('4a5568'), held(lambda M: (M.b(.95, 1.09, 1.0, 1.7, -.07, .07, INK, FR), M.b(.6, 1.44, .84, 1.04, -.12, .12, '8fdcff', FR)))]))
who('Builder', 'Hammer Hammer Cheer Scared', P_(PEACH, 'f08a3c', '4a7fc0', '8a5228', ('short', '8a5228'), ('6b3f22', 'happy', 'grin'), [wears('HiVis', short=False), legs('Jeans'), hardhat('ffc42e'), belt, hammer], buff=1.1, boots=True))
who('Builder2', 'Hold Hammer Clap Lift', P_(DARK, '5ac88c', '4a5568', '8a5228', ('braids', '241812'), ('1c120c', 'happy', 'grin'), [wears('HiVis', short=False), legs('Cargo'), hardhat(WHITE), hammer], boots=True))
who('DominoRun_Builder', 'Sneak Scared Cheer Cry', P_(PALE, '5adcb4', '6a55b8', 'ff8a3c', ('tousle', 'b8a0ff'), ('6a55b8', 'worry', 'smile'), [hoodie('5adcb4'), glasses, legs('Ripped')]))
# ------------------------------------------------------------------ Anger
who('Loser', 'Chess Angry Run Lie', P_(PEACH, 'be3c3c', '3a3f4d', '2a1d1a', ('balding', '6b3f22'), ('4a2c1b', 'angry', 'grit', False), [lambda M: lapels(M, '8a2828'), lambda M: mustache(M, '6b3f22')]))
who('Winner2', 'Chess Chess Laugh Shrug', P_(DARK, '468259', '4a5568', '2a1d1a', ('bun', 'c9ced8'), ('b8bdc8', 'sly', 'smile'), [glasses, scarf('fff1d6')]))
who('Vendor', 'Wave Angry Run Cheer', P_(TAN, '3c6eaa', '2f3f6b', 'ffc42e', ('balding', '6b3f22'), ('4a2c1b', 'angry', 'open'), [apron('fffaf0', 'e8453c'), beard('6b3f22'), cap_('2f3f6b')]))
# ------------------------------------------------------------------ Gross-out, cartoon only
who('Cleaner', 'Sweep Push Facepalm Scared', P_(BROWN, 'faa028', 'faa028', '3a2a20', ('cap', '4fae6a'), ('1c120c', 'worry', 'sad'), [wears('HiVis', short=False), mop], glove='4fae6a'))
def marcher(c, c2, prop):
    def d(M): top(M, 'Uniform', c, False); hair(M, 'short', '4a2c1b'); hat(M); M.cyl('y', (0, 4.62, 0), 1.1, 1.14, c, H); M.cyl('y', (0, 4.14, 0), .14, 1.2, GOLD, H); M.cyl('y', (0, 5.18, 0), .08, 1.2, INK, H); M.b(-.42, .42, 4.06, 4.12, -.84, -.5, INK, H, 'S'); M._add((0, 5.42, 0), (.3, .56, .3), [[1, 0, 0], [0, 1, 0], [0, 0, 1]], WHITE, H, 'S', 'ball', 0); put(M, 'Star', GOLD, H, dy=2.0, dz=-.12, scale=(.7, .7, 1)); pair(M, 'Shoulder', GOLD, 'Arm%', scale=(.96, .7, .96), dy=.06); prop(M)
    return P_(PEACH if prop is trumpet else DARK, c, c2, '1c1a22', None, ('2b1a14', 'happy', 'open'), d, glove=WHITE)
@held
def trumpet(M): M.b(.92, 1.12, .6, 1.8, -.12, .1, GOLD, FR, 'S'); M.b(.7, 1.34, .1, .62, -.34, .32, GOLD, FR, 'S'); M.b(.86, 1.18, .06, .14, -.18, .16, 'a87a1e', FR, 'S')
def drum(M): M.cyl('y', (0, 1.75, -1.05), .8, 1.5, 'e8343c', T_); M.cyl('y', (0, 2.18, -1.05), .1, 1.58, WHITE, T_); M.cyl('y', (0, 1.33, -1.05), .1, 1.58, GOLD, T_); M.b(1.16, 1.24, .7, 1.7, -.04, .04, 'e0b070', FR)
who('Marcher', 'Idle Sing Dizzy Idle', marcher('e63c5a', WHITE, trumpet)); who('Marcher2', 'Idle Hammer Dizzy Idle', marcher('faa028', '2f4fd0', drum))
who('EaterA', 'Eat Eat Dizzy Laugh', P_(PEACH, 'fa7878', '3a4a78', WHITE, ('balding', '6b3f22'), ('4a2c1b', 'happy', 'open'), [wears('Star', short=True), suspenders('8a3a3a')], buff=1.3)); who('EaterB', 'Eat Eat Cheer Dizzy', P_(DARK, '78a0fa', '4a5568', 'ffc42e', ('afro', '241812'), ('1c120c', 'happy', 'open'), [wears('Number', short=True), headband('ffd23c')], buff=1.3))
who('Unlucky', 'Idle Phone Dizzy Wail', P_(PEACH, 'f4f6fa', 'f4f6fa', WHITE, ('side', '2b1a14'), ('2b1a14', 'happy', 'smile'), [lambda M: lapels(M, 'f4f6fa')]))
# ------------------------------------------------------------------ Embarrassment
who('Waver', 'Idle Wave Facepalm Shrug', P_(PEACH, 'fac83c', '3a4a78', '2a1d1a', ('curly', 'c4552b'), ('9c3f1f', 'happy', 'open'), [stripes('ff8a3c', 1), pack('4a7fc0')]))
who('Stranger2', 'Wave Wave Hug Shrug', P_(BROWN, '6464b4', '2b2f3a', '2a1d1a', ('short', '1c120c'), ('1c120c', 'happy', 'smile'), [tie_, jacket('4a4a8f')]))
who('RealFriend', 'Wave Wave Hug Laugh', P_(PALE, '50b478', '4a5568', 'ffc42e', ('pony', 'e8b04a'), ('a8741a', 'happy', 'grin'), [hoodie('50b478')]))
who('Mayor', 'Clap Tada Facepalm Laugh', P_(PEACH, '3c3c50', '3c3c50', '1c1a22', ('balding', 'c9ced8'), ('b8bdc8', 'happy', 'grin'), [lambda M: lapels(M, '3c3c50'), bow('e8343c'), tophat('2b2b3a', 'e8343c'), lambda M: mustache(M, 'dfe3ea'), lambda M: (M.joint('Sash', (0, 2.5, 0), rz=38, parent=T_), M.b(-.14, .14, 1.8, 3.2, -.5, -.42, GOLD, 'Sash', 'S'))], buff=1.12))
who('HeroGuest', 'Proud Shrug Cry Laugh', P_(TAN, 'f0be28', 'e86a2c', 'e86a2c', ('long', '6b2f1a'), ('4a1f10', 'worry', 'wow', False, None), [mask('e86a2c'), eyes_white, chest('e86a2c'), cape('e86a2c', 'b84c1a')], glove='e86a2c'))
who('Singer', 'Phone Sing Run Bow', P_(PEACH, 'b450c8', '2b2440', 'ff6fc0', ('long', 'ff8ac0'), ('b04a80', 'happy', 'open'), [headset('fffaf0'), dress('b450c8', GOLD)], skirt='b450c8', short=True))
who('Crowd1', 'Idle Film Laugh Clap', P_(DARK, '5a8cc8', '4a5568', '2a1d1a', ('cap', 'e8453c'), ('1c120c', 'happy', 'grin'), [phone, stripes('fffaf0', 1)])); who('Crowd2', 'Idle Film Laugh Cheer', P_(PALE, 'c88c5a', '3a4a78', WHITE, ('bun', '6b3f22'), ('4a2c1b', 'happy', 'open'), [phone, scarf('4fae6a')]))
# ------------------------------------------------------------------ Nostalgia
who('Grandma', 'Idle Hug Hug Dance', P_('f5cdb0', 'c878be', '6b5a80', '4a3a50', ('bun', 'e4e6ee'), ('c9ced8', 'happy', 'smile'), [glasses, dress('c878be', 'fff1fa', .6), scarf('f4d8f0')], skirt='c878be'), .94)
who('Grandpa', 'Idle Hug Hug Dance', P_('f0c8a8', '788264', '5a5448', '3a2a20', ('balding', 'e4e6ee'), ('c9ced8', 'happy', 'smile'), [glasses, lambda M: lapels(M, '5f6a4c'), bow('c8324a'), lambda M: mustache(M, 'e4e6ee')]), .96)
who('OldHero', 'Hold Proud Fly Sit', P_('f0c8a8', '3c64c8', '3c64c8', 'c8324a', ('balding', 'e4e6ee'), ('c9ced8', 'happy', 'smile', False, None), [pants_over('c8324a'), mask('c8324a'), eyes_white, chest(GOLD, .5), cape('c8324a', '9a2438'), beard('e4e6ee')], glove='c8324a', buff=1.2))
who('Grown1', 'Idle Cheer Laugh Run', P_(TAN, '64785a', '4a5568', '2a1d1a', ('side', '6b3f22'), ('4a2c1b', 'wow', 'open'), [tie_, jacket('4f6046')])); who('Grown2', 'Idle Cheer Laugh Run', P_(PALE, '8c5a6e', '2b2f3a', '2a1d1a', ('long', '241812'), ('1c120c', 'wow', 'open'), [coat('7a4a5c')]))
who('Veteran', 'Idle Hammer Cheer Bow', P_(PEACH, '6e6482', '3a4a78', WHITE, ('side', '8a8f9c'), ('6a6f7c', 'sly', 'grin'), [lambda M: lapels(M, '4a4168'), headband('e8343c'), glasses]))
who('Kid1', 'Idle Clap Cheer Point', P_(PEACH, 'fac850', '4a7fc0', 'e8453c', ('cap', 'e8453c'), ('6b3f22', 'wow', 'open'), [stripes('fffaf0', 2)]), .7); who('Kid2', 'Idle Clap Cheer Wail', P_(BROWN, '5ad2c8', '3a4a78', 'ffc42e', ('pony', '1c120c'), ('1c120c', 'wow', 'open'), [badge('ff6f9f')]), .7)
# ------------------------------------------------------------------ Hope
who('Helper', 'Point Push Cheer Lie', P_(TAN, '5aa0e6', '4a5568', '2a1d1a', ('short', '3a2418'), ('2b1a14', 'happy', 'grit'), [stripes('fffaf0', 1), belt], short=True)); who('Helper2', 'Wave Push Cheer Lie', P_(DARK, 'e66e5a', '3a4a78', WHITE, ('bun', '1c120c'), ('1c120c', 'happy', 'grit'), [headband('ffd23c'), badge(WHITE)], short=True))
who('FirstSprout_Helper', 'Hold Weld Cheer Kneel', P_(BROWN, 'e68246', '4a7fc0', '4fae6a', ('curly', '241812'), ('1c120c', 'happy', 'grin'), [apron('4a7fc0'), can]))
who('Gardener', 'Hold Weld Cheer Kneel', P_(PEACH, '50aa5a', '6b7fa8', '8a5228', None, ('4a2c1b', 'happy', 'smile'), [strawhat, apron('6b7fa8'), beard('dfe3ea'), can], short=True))
who('Junior', 'Proud Fly Fly Cry', P_(PEACH, 'fa8c28', '3f6fb5', 'e8453c', ('spiky', '6b3f22'), ('4a2c1b', 'happy', 'open'), [cape('e8453c', 'c22824'), goggles('8fdcff'), chest(WHITE, .4)]), .72)
who('Mentor', 'Proud Clap Cheer Point', P_(DARK, '3c6edc', '3c6edc', GOLD, ('short', '1c120c'), ('1c120c', 'happy', 'smile', False, None), [pants_over(GOLD), mask(GOLD), eyes_white, chest(GOLD, .5), cape(GOLD, 'd89a1c')], glove=GOLD, buff=1.2))
# ------------------------------------------------------------------ street people
who('Npc_Townie', 'Idle Walk Cheer Wave', P_(TAN, '5f8fc4', '4a5568', '2a1d1a', ('short', '4a2c1b'), ('3a2418', 'happy', 'smile'), [wears('Star', short=True), jacket('35506e')]))
who('Npc_Busker', 'Idle Dance Bow Wave', P_(BROWN, 'c2743c', '3a3f5a', '6b3f22', ('long', '241812'), ('1c120c', 'happy', 'grin'), [wears('Flannel', short=False), flatcap('5a4a78'), scarf('4fae9a'), guitar]))
who('Npc_Janitor', 'Sweep Sweep Bow Wave', P_(PEACH, '6a8a5a', '6a8a5a', '3a2a20', ('balding', 'a86a3a'), ('6b3f22', 'happy', 'smile'), [wears('Overall', 'd8e0c8', True), flatcap('4f6a42'), lambda M: mustache(M, 'a86a3a'), mop]))
who('Npc_Kid', 'Idle Run Cheer Wave', P_(PEACH, 'f07a5a', '3f7fc9', WHITE, ('cap', '4fae6a'), ('6b3f22', 'happy', 'open'), [stripes('fffaf0', 2), pack('ffc42e')]), .7)
# poses only the giants use
from people import both
P["Surf"] = (2, True, lambda t: {**both(Arm=(0, 0, 74 + 8 * w_(1, t)), Fore=(10, 0, 0)), "Hip": (0, 34, 5 * w_(1, t), 0, -.3, 0), "Torso": (-8, 10, 0), "Head": (0, -40, 0), "LegR": (24, 0, 14), "LegL": (-16, 0, -14), "ShinR": (-30, 0, 0), "ShinL": (-30, 0, 0)})
P["Climb"] = (2, True, lambda t: {"ArmR": (150 + 24 * w_(1, t), 0, -8), "ArmL": (150 - 24 * w_(1, t), 0, 8), "ForeR": (24, 0, 0), "ForeL": (24, 0, 0), "LegR": (40 - 26 * w_(1, t), 0, 12), "LegL": (40 + 26 * w_(1, t), 0, -12), "ShinR": (-50, 0, 0), "ShinL": (-50, 0, 0), "Head": (22, 14 * w_(.5, t), 0)})
LIB.update(P); write_shared()
