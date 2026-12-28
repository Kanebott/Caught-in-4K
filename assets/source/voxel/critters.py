"""Seagull, Cat, Dog, plus the hat and the sandwich they are after."""
import math
from kit import Model, shade, track, add, lerp_pose
S, C, TAU = math.sin, math.cos, math.tau
INK, WHITE = '1c1a22', 'ffffff'


def seagull():                                                 # mid-heist: wings up, beak open, eyes on the prize
    M = Model('Seagull'); M.whole = .0003; W, G, T, O = 'fbfbf6', '9aa7b8', '2b2f3a', 'ff9a1f'
    M.b(-.42, .42, .62, 1.2, -.6, .7, W); M.b(-.34, .34, .5, .64, -.45, .5, 'dfe5ec'); M.b(-.34, .34, 1.2, 1.32, -.4, .6, G); M.b(-.3, .3, .7, 1.15, -.74, -.6, W)
    M.b(-.28, .28, .8, 1.12, .7, 1.05, W); M.b(-.22, .22, .86, 1.06, 1.05, 1.4, T); M.b(-.08, .08, .92, 1.0, 1.4, 1.5, WHITE)
    for s, n in ((1, 'R'), (-1, 'L')):
        M.bone('Wing' + n, (.4 * s, 1.15, 0)); M.bone('Tip' + n, (.95 * s, 1.15, 0), 'Wing' + n)
        M.b(.36 * s, .98 * s, 1.08, 1.22, -.42, .5, G, 'Wing' + n); M.b(.36 * s, .9 * s, 1.0, 1.1, -.3, .6, W, 'Wing' + n)
        M.b(.94 * s, 1.36 * s, 1.09, 1.2, -.36, .4, shade(G, .9), 'Tip' + n); M.b(1.34 * s, 1.62 * s, 1.1, 1.19, -.28, .28, T, 'Tip' + n); M.b(1.38 * s, 1.5 * s, 1.08, 1.21, -.06, .1, WHITE, 'Tip' + n)
        M.b(.12 * s, .24 * s, .1, .54, .0, .12, O); M.b(.04 * s, .34 * s, 0, .1, -.28, .16, O); M.b(.14 * s, .24 * s, 0, .09, -.4, -.26, shade(O, .85))
    M.bone('Head', (0, 1.3, -.5)); M.bone('Jaw', (0, 1.4, -1.0), 'Head')
    M.b(-.26, .26, 1.05, 1.4, -.78, -.36, W, 'Head'); M.b(-.36, .36, 1.32, 1.92, -1.05, -.35, W, 'Head'); M.b(-.26, .26, 1.92, 2.0, -.92, -.46, 'ffffff', 'Head'); M.b(-.05, .05, 1.98, 2.16, -.6, -.45, W, 'Head')
    M.b(-.17, .17, 1.52, 1.66, -1.5, -1.03, O, 'Head'); M.b(-.12, .12, 1.4, 1.56, -1.6, -1.45, shade(O, .9), 'Head'); M.b(-.14, .14, 1.3, 1.4, -1.36, -1.0, 'e8751a', 'Jaw'); M.b(-.12, .12, 1.39, 1.52, -1.2, -1.02, '7a1f2a', 'Head', 'S')
    for s, n in ((1, 'R'), (-1, 'L')):
        M.b(.33 * s, .4 * s, 1.56, 1.8, -.98, -.72, 'ffd84a', 'Head', 'S'); M.b(.36 * s, .42 * s, 1.6, 1.76, -.96, -.8, INK, 'Head', 'S')
        M.b(.12 * s, .34 * s, 1.62, 1.82, -1.09, -1.02, INK, 'Head', 'S'); M.b(.14 * s, .22 * s, 1.72, 1.8, -1.12, -1.07, WHITE, 'Head', 'S')
        M.joint('Brow' + n, (.23 * s, 1.87, -1.06), rz=24 * s, parent='Head'); M.b(.06 * s, .4 * s, 1.83, 1.9, -1.12, -1.0, T, 'Brow' + n, 'S')
    w = lambda u, v: {'WingR': (0, -6, u), 'WingL': (0, 6, -u), 'TipR': (0, 0, v), 'TipL': (0, 0, -v)}
    M.rest = {**w(24, -30), 'Head': (6, 0, 0), 'Jaw': (14, 0, 0)}
    flap = lambda t, f=2.2, a=40: {**w(10 + a * S(TAU * f * t), -14 + a * .7 * S(TAU * f * t - 1.1)), 'Head': (-4 * S(TAU * f * t), 0, 0)}
    glide = lambda t: {**w(14 + 4 * S(TAU * .7 * t), -8), 'Head': (-14, 24 * S(TAU * .5 * t), 0)}
    tug = lambda t: add(flap(t, 4.5, 46), {'Head': (-10 + 16 * S(TAU * 2.6 * t), 10 * S(TAU * 1.3 * t), 0)}); fold = lambda t: {**w(-58, -18), 'Head': (0, 40 * S(TAU * .35 * t), 0), 'Jaw': (24 * max(0, S(TAU * 1.4 * t)), 0, 0)}
    M.clips = dict(idle=(6, False, track((0, flap), (1.5, flap), (2, glide), (4.4, glide), (4.8, flap), (6, flap))), action=(5, False, track((0, glide), (1.6, glide), (2, tug), (5, tug))), payoffA=(9, True, flap), payoffB=(9, False, track((0, tug), (2.6, flap), (3.1, flap), (3.5, fold), (9, fold))), Fly=(1 / 2.2, True, flap), Sit=(6, True, fold))
    return M


def cat():                                                     # orange tabby crouched on the ledge, tail like a bottle brush
    M = Model('Cat'); M.whole = .0003; O, D, L = 'ff9d3b', 'd9701a', 'fff0d9'
    M.b(-.34, .34, .38, .92, -.5, .72, O); M.b(-.28, .28, .3, .4, -.4, .6, L); M.b(-.26, .26, .92, 1.0, -.3, .6, shade(O, 1.06))
    for z in (-.12, .18, .48): M.b(-.36, .36, .6, .95, z, z + .12, D); M.b(-.27, .27, .98, 1.02, z, z + .12, D)
    for s in (1, -1):
        for z in (-.46, .42): M.b(.1 * s, .34 * s, .1, .5, z, z + .24, O); M.b(.08 * s, .36 * s, 0, .13, z - .08, z + .25, L)
        M.b(.26 * s, .39 * s, .34, .74, .36, .72, O)
    M.bone('Tail', (0, .8, .7))
    M.b(-.11, .11, .72, .94, .66, .92, O, 'Tail'); M.b(-.15, .15, .9, 1.2, .74, 1.02, D, 'Tail'); M.b(-.18, .18, 1.18, 1.44, .72, 1.04, O, 'Tail'); M.b(-.14, .14, 1.42, 1.62, .76, 1.0, L, 'Tail')
    M.bone('Head', (0, .8, -.5))
    M.b(-.46, .46, .72, 1.34, -1.08, -.42, O, 'Head'); M.b(-.36, .36, 1.34, 1.41, -.98, -.52, shade(O, 1.06), 'Head'); M.b(-.24, .24, .74, .98, -1.2, -1.06, L, 'Head'); M.b(-.07, .07, .94, 1.02, -1.24, -1.18, 'ff7d8a', 'Head', 'S')
    M.b(-.1, .1, .76, .86, -1.215, -1.18, '7a1f2a', 'Head', 'S')
    M.b(-.06, .06, 1.2, 1.43, -1.1, -.6, D, 'Head'); M.m(.14, .24, 1.24, 1.42, -1.1, -.6, D, on='Head')
    for s in (1, -1):
        M.b(.2 * s, .46 * s, 1.32, 1.52, -.84, -.6, O, 'Head'); M.b(.3 * s, .44 * s, 1.5, 1.66, -.8, -.64, D, 'Head'); M.b(.26 * s, .4 * s, 1.36, 1.5, -.87, -.82, 'ff9e9e', 'Head', 'S')
        M.b(.12 * s, .38 * s, .94, 1.22, -1.12, -1.06, 'e9ff7a', 'Head', 'S'); M.b(.2 * s, .31 * s, .97, 1.21, -1.15, -1.1, INK, 'Head', 'S'); M.b(.2 * s, .25 * s, 1.12, 1.18, -1.17, -1.13, WHITE, 'Head', 'S')
        M.b(.24 * s, .62 * s, .84, .87, -1.18, -1.14, WHITE, 'Head', 'S')
    M.rest = {'Tail': (-18, 0, 0), 'Head': (-4, 0, 0)}
    look = lambda t: {'Tail': (-10, 0, 26 * S(TAU * .6 * t)), 'Head': (-16 + 8 * S(TAU * .3 * t), 34 * S(TAU * .25 * t), 0)}; shake = lambda t: {'Tail': (-20, 0, 6 * S(TAU * 6 * t)), 'Head': (4, 3 * S(TAU * 7 * t), 0)}
    M.clips = dict(idle=(4, True, look), action=(1, True, shake), payoffA=(1, True, shake), payoffB=(4, True, look)); return M


def dog():                                                     # cream terrier with brown patches, one ear flopped, red bandana, full sprint
    M = Model('Dog'); M.whole = .0003; C, B, L = 'fff4e0', 'a8622f', 'f3dfc0'
    M.b(-.46, .46, .82, 1.6, -.9, 1.0, C); M.b(-.38, .38, .74, .84, -.7, .85, L); M.b(-.36, .36, 1.6, 1.68, -.7, .8, C); M.b(-.49, .49, 1.05, 1.64, .1, .8, B); M.b(-.39, .39, 1.64, 1.71, .1, .72, shade(B, 1.12))
    for i, (s, z, a) in enumerate(((1, -.7, 34), (-1, -.7, 12), (1, .75, -34), (-1, .75, -14))):
        j = M.bone('Leg%d' % i, (.28 * s, .95, z)); M.rest[j] = (a, 0, 0); M.b(.12 * s, .44 * s, .26, 1.0, z - .17, z + .17, C, j); M.b(.1 * s, .46 * s, .06, .3, z - .26, z + .18, B if i == 1 else L, j)
    M.bone('Tail', (0, 1.5, 1.0)); M.rest['Tail'] = (-34, 0, 14); M.b(-.12, .12, 1.4, 1.62, .95, 1.3, C, 'Tail'); M.b(-.13, .13, 1.55, 1.95, 1.22, 1.46, C, 'Tail'); M.b(-.1, .1, 1.9, 2.15, 1.14, 1.38, B, 'Tail')
    M.bone('Head', (0, 1.6, -.9)); M.rest['Head'] = (-8, 0, 0)
    M.b(-.36, .36, 1.3, 1.8, -1.2, -.7, C, 'Head'); M.b(-.52, .52, 1.4, 1.66, -1.24, -.66, 'e8343c', 'Head'); M.b(-.22, .22, 1.12, 1.42, -1.3, -1.18, 'e8343c', 'Head')
    M.b(-.56, .56, 1.72, 2.5, -1.62, -.84, C, 'Head'); M.b(.04, .585, 1.95, 2.52, -1.64, -.84, B, 'Head'); M.b(-.44, .44, 2.5, 2.58, -1.5, -.95, C, 'Head')
    M.b(-.3, .3, 1.78, 2.08, -2.06, -1.6, 'ffffff', 'Head'); M.b(-.13, .13, 2.0, 2.16, -2.13, -1.94, INK, 'Head', 'S'); M.b(-.24, .24, 1.64, 1.78, -1.96, -1.6, L, 'Head'); M.b(-.12, .12, 1.5, 1.7, -2.12, -1.86, 'ff7d8a', 'Head', 'S')
    M.bone('EarR', (.5, 2.5, -1.2), 'Head'); M.rest['EarR'] = (0, 0, 20); M.b(.42, .62, 2.0, 2.6, -1.4, -1.0, shade(B, .8), 'EarR')
    M.joint('EarL', (-.42, 2.5, -1.1), rz=16, rx=-14, parent='Head'); M.b(-.56, -.26, 2.46, 2.92, -1.22, -1.0, B, 'EarL'); M.b(-.5, -.32, 2.52, 2.8, -1.25, -1.2, 'ff9e9e', 'EarL', 'S')
    for s in (1, -1): M.b(.16 * s, .38 * s, 2.1, 2.36, -1.68, -1.6, INK, 'Head', 'S'); M.b(.2 * s, .28 * s, 2.24, 2.33, -1.71, -1.66, 'ffffff', 'Head', 'S')
    def gallop(t, f=2.6):
        a = S(TAU * f * t); b = S(TAU * f * t - .7); return {'Leg0': (46 * a, 0, 0), 'Leg1': (46 * b, 0, 0), 'Leg2': (-46 * a, 0, 0), 'Leg3': (-46 * b, 0, 0), 'Tail': (-20 + 16 * b, 0, 10 * a), 'Head': (-8 + 7 * a, 0, 0), 'EarR': (0, 0, 40 + 30 * a)}
    sit = lambda t: {'Tail': (-30, 0, 38 * S(TAU * 2.5 * t)), 'Head': (4 * S(TAU * 1.5 * t), 16 * S(TAU * .3 * t), 0), 'EarR': (0, 0, 14)}
    M.clips = dict(idle=(10 / 3, True, sit), action=(1 / 2.6, True, gallop), payoffA=(1 / 2.6, True, gallop), payoffB=(10 / 3, True, sit)); return M


def hat():
    M = Model('Hat'); P, D, G = '7a3fd0', '5a2aa3', 'ffcf3d'
    M.b(-.75, .75, 0, .12, -.55, .55, D); M.b(-.55, .55, 0, .125, -.75, .75, D); M.m(.66, .82, .06, .2, -.4, .4, P)
    M.b(-.46, .46, .1, .9, -.46, .46, P); M.b(-.5, .5, .1, .34, -.5, .5, G); M.b(-.52, .52, .84, 1.0, -.52, .52, P); M.b(-.4, .4, 1.0, 1.04, -.4, .4, shade(P, 1.2))
    for x, y in ((0, .7), (-.1, .62), (.1, .62), (0, .54)): M.b(x - .07, x + .07, y - .06, y + .06, -.53, -.45, 'fff3b0', mat='N')
    M.b(-.12, .12, .14, .3, -.56, -.48, 'fff3b0', mat='S'); return M


def sandwich():
    M = Model('Sandwich'); B, C = 'f0b35a', 'b9742a'
    M.b(-.46, .46, 0, .12, -.42, .42, B); M.b(-.48, .48, .0, .1, -.44, .44, C)
    M.b(-.52, .5, .12, .18, -.47, .5, '7ed348'); M.b(-.38, .54, .13, .17, -.52, .3, '5cb531'); M.b(-.46, .46, .18, .24, -.42, .42, 'ff8f8a')
    M.b(-.48, .48, .24, .29, -.45, .45, 'ffd23c'); M.b(.2, .46, .17, .26, -.475, -.4, 'ffd23c'); M.b(-.4, .02, .29, .34, -.44, .4, 'e8453c'); M.b(.06, .42, .29, .34, -.4, .44, 'e8453c')
    M.b(-.46, .46, .34, .5, -.42, .42, B); M.b(-.49, .49, .36, .46, -.45, .45, C); M.b(-.38, .38, .5, .56, -.34, .34, 'ffca78')
    for x, z in ((-.2, -.15), (.15, .1), (.2, -.2), (-.1, .2)): M.b(x - .03, x + .03, .56, .575, z - .05, z + .05, 'fff1d6', mat='S')
    M.b(-.02, .02, .5, .78, -.02, .02, 'e9d3a5', mat='S'); M.b(-.08, .08, .72, .86, -.08, .08, '6f9e2f', mat='S'); M.b(-.03, .03, .77, .82, -.1, -.07, 'e8453c', mat='S'); return M


def raccoon():                                                 # stands on hind legs, mask, huge ringed tail
    M = Model('Raccoon'); M.whole = .0003; G, D, L, K = '8d929e', '5d626e', 'd9dbe0', '2a2c35'
    M.b(-.48, .48, .3, 1.15, -.36, .42, G); M.b(-.34, .34, .36, 1.05, -.42, -.34, L); M.b(-.42, .42, .26, .34, -.3, .36, D)
    for s, n in ((1, 'R'), (-1, 'L')):
        M.bone('Leg' + n, (.28 * s, .4, 0)); M.b(.1 * s, .44 * s, .08, .5, -.2, .24, D, 'Leg' + n); M.b(.08 * s, .46 * s, 0, .14, -.42, .26, K, 'Leg' + n)
        M.bone('Arm' + n, (.52 * s, 1.05, 0)); M.b(.42 * s, .68 * s, .52, 1.14, -.16, .16, G, 'Arm' + n); M.b(.4 * s, .7 * s, .3, .56, -.2, .18, K, 'Arm' + n)
    M.bone('Tail', (0, .5, .4)); M.bone('Tail2', (0, .8, 1.15), 'Tail')
    M.b(-.22, .22, .32, .74, .36, .7, G, 'Tail'); M.b(-.27, .27, .36, .9, .68, .98, K, 'Tail'); M.b(-.3, .3, .5, 1.1, .94, 1.24, L, 'Tail2'); M.b(-.3, .3, .72, 1.3, 1.16, 1.46, K, 'Tail2'); M.b(-.27, .27, 1.0, 1.55, 1.28, 1.6, L, 'Tail2'); M.b(-.2, .2, 1.4, 1.74, 1.32, 1.6, K, 'Tail2')
    M.bone('Head', (0, 1.1, 0)); H = 'Head'
    M.b(-.66, .66, 1.1, 1.98, -.56, .42, G, H); M.b(-.5, .5, 1.96, 2.06, -.44, .32, shade(G, 1.12), H); M.b(-.7, .7, 1.42, 1.76, -.6, -.1, K, H); M.b(-.6, .6, 1.76, 1.86, -.6, -.5, 'ffffff', H); M.b(-.1, .1, 1.5, 2.0, -.62, -.4, L, H)
    M.b(-.3, .3, 1.16, 1.46, -.86, -.54, 'ffffff', H); M.b(-.12, .12, 1.36, 1.5, -.93, -.8, K, H, 'S'); M.b(-.2, .2, 1.2, 1.26, -.89, -.84, '7a1f2a', H, 'S'); M.b(.06, .14, 1.12, 1.24, -.9, -.84, 'ffffff', H, 'S')
    for s, n in ((1, 'R'), (-1, 'L')):
        M.b(.2 * s, .46 * s, 1.48, 1.72, -.65, -.58, 'ffffff', H, 'S'); M.b(.22 * s, .36 * s, 1.5, 1.7, -.68, -.63, '1c1a22', H, 'S'); M.b(.24 * s, .29 * s, 1.61, 1.67, -.7, -.66, 'ffffff', H, 'S')
        M.b(.38 * s, .72 * s, 1.92, 2.2, -.3, 0, D, H); M.b(.44 * s, .64 * s, 1.94, 2.12, -.34, -.28, 'ffb3a8', H, 'S'); M.b(.6 * s, .84 * s, 1.16, 1.4, -.44, -.2, 'ffffff', H)
    sway = lambda t, f=1.4: {'Tail': (0, 14 * S(TAU * f * t), 0), 'Tail2': (0, 22 * S(TAU * f * t - 1), 0)}
    def walkr(t, f=2.6, a=46): s = S(TAU * f * t); return {'LegR': (a * s, 0, 0), 'LegL': (-a * s, 0, 0), **sway(t, f)}
    sneak = lambda t: add(walkr(t, 1.8, 34), {'ArmR': (70, 0, 0), 'ArmL': (70, 0, 0), 'Head': (0, 26 * S(TAU * .7 * t), 0)}); grab = lambda t: {'ArmR': (40 + 24 * S(TAU * 3 * t), 0, 10), 'ArmL': (40 - 24 * S(TAU * 3 * t), 0, -10), 'Head': (-16 + 10 * S(TAU * 3 * t), 0, 0), **sway(t, 2.4)}
    carry = lambda t: add(walkr(t, 3.4, 56), {'ArmR': (172, 0, 12), 'ArmL': (172, 0, -12)}); shrug = lambda t: {'ArmR': (40, 0, 70 + 6 * S(TAU * t)), 'ArmL': (40, 0, -70 - 6 * S(TAU * t)), 'Head': (0, 0, 14 * S(TAU * .5 * t)), **sway(t, .8)}
    M.rest = {'ArmR': (150, 0, 14), 'ArmL': (150, 0, -14), 'Head': (6, 0, 6), 'Tail': (0, 12, 0)}
    M.clips = dict(idle=(6, False, track((0, sneak), (6, sneak))), action=(5, False, track((0, sneak), (.9, sneak), (1.3, grab), (5, grab))), payoffA=(10, False, track((0, grab), (.6, carry), (10, carry))), payoffB=(10, False, track((0, grab), (.8, grab), (1.4, shrug), (10, shrug))), Walk=(1 / 1.8, True, lambda t: walkr(t, 1.8, 34))); return M


def robot():                                                   # the one who waits: round teal shoulders, tube arms, sad screen face, a flower for the friend
    M = Model('Robot'); M.whole = .0003; W, D, T, K, CY = 'dfe5ee', '9aa6b8', '35b8b0', '2b3040', '5ff0ff'
    M.bone('Body', (0, 1.5, 0)); M.b(-1.0, 1.0, 1.5, 3.2, -.68, .68, W, 'Body'); M.b(-1.08, 1.08, 1.75, 2.95, -.6, .6, W, 'Body'); M.b(-.8, .8, 1.36, 1.55, -.52, .52, K, 'Body'); M.b(-.66, .66, 1.9, 2.95, -.76, -.66, D, 'Body')
    M.b(-.5, .02, 2.45, 2.8, -.81, -.74, CY, 'Body', 'N'); M.b(.18, .5, 2.5, 2.75, -.82, -.74, 'ff5a5f', 'Body'); M.b(-.5, .5, 2.05, 2.2, -.8, -.74, K, 'Body', 'S'); M.b(-.5, -.1, 2.05, 2.2, -.82, -.76, 'ffc42e', 'Body', 'N'); M.b(-.7, .7, 1.9, 3.0, .66, 1.0, T, 'Body'); M.m(.2, .5, 1.7, 1.95, .7, .95, K, on='Body')
    M.b(-.3, .3, 3.15, 3.45, -.3, .3, K, 'Body')
    for s, n in ((1, 'R'), (-1, 'L')):
        M.bone('Arm' + n, (1.3 * s, 2.85, 0), 'Body'); M.bone('Fore' + n, (1.36 * s, 2.0, 0), 'Arm' + n)
        M.b(1.02 * s, 1.62 * s, 2.5, 3.2, -.42, .42, T, 'Arm' + n); M.b(1.16 * s, 1.5 * s, 1.95, 2.55, -.18, .18, K, 'Arm' + n); M.b(1.08 * s, 1.6 * s, 1.35, 2.05, -.28, .28, W, 'Fore' + n); M.b(1.08 * s, 1.24 * s, 1.05, 1.4, -.2, .2, K, 'Fore' + n); M.b(1.44 * s, 1.6 * s, 1.05, 1.4, -.2, .2, K, 'Fore' + n)
        M.bone('Leg' + n, (.5 * s, 1.45, 0)); M.b(.3 * s, .7 * s, .5, 1.45, -.2, .2, K, 'Leg' + n); M.b(.16 * s, .86 * s, .1, .72, -.6, .45, T, 'Leg' + n); M.b(.13 * s, .89 * s, 0, .16, -.66, .5, K, 'Leg' + n)
    M.b(1.3, 1.36, .5, 1.5, -.03, .03, '4faf3a', 'ForeR', 'S'); M.b(1.18, 1.48, .3, .52, -.15, .15, 'ff6f9f', 'ForeR', 'S'); M.b(1.26, 1.4, .24, .56, -.17, .17, 'ffd23c', 'ForeR', 'S')
    M.bone('Head', (0, 3.4, 0), 'Body'); H = 'Head'
    M.b(-.95, .95, 3.4, 4.6, -.7, .62, W, H); M.b(-.85, .85, 4.6, 4.72, -.6, .52, 'f7fafd', H); M.b(-.78, .78, 3.56, 4.46, -.77, -.68, '161b2b', H, 'S'); M.m(.95, 1.14, 3.72, 4.28, -.28, .26, T, on=H)
    for s in (1, -1):
        M.b(.2 * s, .52 * s, 3.92, 4.2, -.82, -.75, CY, H, 'N'); M.joint('Lid%d' % s, (.36 * s, 4.22, -.8), rz=-20 * s, parent=H); M.b(.12 * s, .62 * s, 4.17, 4.34, -.85, -.76, '161b2b', 'Lid%d' % s, 'S')
    M.b(-.16, .16, 3.68, 3.75, -.81, -.75, CY, H, 'N'); M.m(.16, .24, 3.64, 3.71, -.81, -.75, CY, on=H, mat='N')
    M.bone('Antenna', (.4, 4.7, 0), H); M.b(.35, .45, 4.68, 5.3, -.05, .05, K, 'Antenna', 'S'); M.b(.26, .54, 5.25, 5.52, -.14, .14, 'ffc42e', 'Antenna', 'N')
    wait = lambda t: {'Head': (-10 + 4 * S(TAU * t / 4), 14 * S(TAU * t / 6), 0), 'Antenna': (0, 0, -34 + 4 * S(TAU * t / 2)), 'ArmR': (52, 0, 0), 'ForeR': (56, 0, 0), 'ArmL': (4, 0, -4), 'Body': (-3, 0, 0)}
    hope = lambda t: {'Head': (16, 6 * S(TAU * .5 * t), 0), 'Antenna': (0, 0, 14 * S(TAU * 2 * t)), 'ArmR': (76, 0, 4), 'ForeR': (40, 0, 0), 'ArmL': (60, 0, -10), 'ForeL': (50, 0, 0), 'LegR': (20 * S(TAU * 1.2 * t), 0, 0), 'LegL': (-20 * S(TAU * 1.2 * t), 0, 0)}
    joy = lambda t: {'Head': (14, 0, 12 * S(TAU * 2 * t)), 'Antenna': (0, 0, 30 * S(TAU * 4 * t)), 'ArmR': (170, 0, 20 + 16 * S(TAU * 2 * t)), 'ArmL': (170, 0, -20 - 16 * S(TAU * 2 * t)), 'LegR': (0, 0, 12), 'LegL': (0, 0, -12)}
    drop = lambda t: {'Body': (-6, 0, 0, 0, -1.2, 0), 'LegR': (84, 0, 8, 0, -1.2, 0), 'LegL': (84, 0, -8, 0, -1.2, 0), 'Head': (-26 + 3 * S(TAU * t / 4), 0, 0), 'Antenna': (0, 0, -74), 'ArmR': (34, 0, 0), 'ForeR': (30, 0, 0), 'ArmL': (30, 0, 0)}
    M.rest = wait(.5); M.clips = dict(idle=(12, True, wait), action=(7, False, track((0, wait), (.8, hope), (7, hope))), payoffA=(9, False, track((0, hope), (.4, joy), (9, joy))), payoffB=(9, False, track((0, hope), (1.5, wait), (4, wait), (5.2, drop), (9, drop))), Idle=(12, True, wait), Cheer=(1, True, joy)); return M


ALL = [seagull, cat, dog, raccoon, robot, hat, sandwich]
