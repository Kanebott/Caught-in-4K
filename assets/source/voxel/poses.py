"""Poses shared by everybody (written to assets/anims/Shared.luau). All loop."""
from people import *
from people import both, SHARED, STAND, KNEEL, SIT, FLOOR, CRAWL, PLANK, CHEEKS, HUG, FLY
w = lambda f, t, p=0: S(TAU * f * t + p)
P = {}
def pose(length):
    def deco(fn): P[fn.__name__] = (length, True, fn); return fn
    return deco


@pose(1)
def Air(t): return {**both(Arm=(150 + 14 * w(3, t), 0, 30 + 14 * w(3, t, 1)), Fore=(20, 0, 0)), 'LegR': (34 * w(2, t), 0, 6), 'LegL': (-34 * w(2, t), 0, -6), 'ShinR': (-40, 0, 0), 'ShinL': (-40, 0, 0), 'Head': (10, 0, 4 * w(2, t))}
@pose(1)
def Laugh(t): a = abs(w(1.5, t)); return {**both(Arm=(44, 0, -18), Fore=(96, 0, 0), Leg=(8, 0, 4), Shin=(-16, 0, 0)), 'Torso': (-16 + 12 * a, 0, 0), 'Head': (16 * a, 0, 5 * w(1, t)), 'Hip': (0, 0, 0, 0, -.08 * a, 0)}
@pose(2)
def Point(t): return {'ArmR': (92 + 4 * w(1, t), 0, 0), 'ForeR': (2, 0, 0), 'ArmL': (10, 0, -30), 'ForeL': (70, 0, 0), 'Torso': (0, 10, 0), 'Head': (4, -8, 0), 'LegR': (-8, 0, 3), 'LegL': (10, 0, -3)}
@pose(4)
def Phone(t): return {'ArmR': (46, 0, -10), 'ForeR': (62, 0, 0), 'ArmL': (4, 0, -4), 'Head': (-24 + 3 * w(.5, t), -6, 0), 'Torso': (-4, 0, 0), 'LegR': (6, 0, 3), 'Hip': (0, 0, 1.4 * w(.25, t))}
@pose(3)
def Dizzy(t): return {**both(Arm=(0, 0, 48), Fore=(10, 0, 0)), 'Hip': (6 * w(2 / 3, t), 0, 9 * w(2 / 3, t, 1.57)), 'Head': (8 * w(2 / 3, t, 1.57), 0, 14 * w(2 / 3, t))}
@pose(3)
def Lie(t): return {**both(Arm=(30, 0, 96), Fore=(8, 0, 0), Leg=(4, 0, 14), Shin=(-6, 0, 0)), 'Hip': (88, 0, 0, 0, -1.12, 0), 'Torso': (1.5 * w(1 / 3, t), 0, 0), 'Head': (-10, 8 * w(1 / 3, t), 0)}
@pose(1)
def Push(t): return {**both(Arm=(88, 0, -4), Fore=(14, 0, 0)), 'Hip': (-26, 0, 0, 0, -.12, .1), 'Head': (16, 0, 0), 'LegR': (30 + 26 * w(1, t), 0, 0), 'LegL': (30 - 26 * w(1, t), 0, 0), 'ShinR': (-26, 0, 0), 'ShinL': (-26, 0, 0)}
@pose(2)
def Lift(t): return {**both(Arm=(168, 0, 6), Fore=(8, 0, 0), Leg=(6, 0, 6), Shin=(-10, 0, 0)), 'Torso': (3 * w(.5, t), 0, 2 * w(.5, t)), 'Head': (18, 0, 0)}
@pose(2)
def Hold(t): return {**both(Arm=(62, 0, -8), Fore=(32, 0, 0)), 'Torso': (2 * w(.5, t), 0, 0), 'Head': (-4, 8 * w(.5, t), 0)}
@pose(3)
def Bow(t): a = .5 - .5 * C(TAU * t / 3); return {'Torso': (-52 * a, 0, 0), 'Head': (-10 * a, 0, 0), 'ArmR': (60 * a, 0, -30 * a), 'ForeR': (70 * a, 0, 0), 'ArmL': (-20 * a, 0, -40 * a), 'LegL': (-10 * a, 0, 0)}
@pose(2)
def Facepalm(t): return {'ArmR': (96, 0, -34), 'ForeR': (92, 0, 0), 'ArmL': (20, 0, 16), 'ForeL': (80, 0, 0), 'Head': (-22, 0, 4 * w(1, t)), 'Torso': (-6, 0, 0)}
@pose(1.5)
def Sweep(t): s = w(2 / 3, t); return {'ArmR': (56 + 8 * s, 0, -20), 'ForeR': (24, 0, 0), 'ArmL': (44 + 8 * s, 0, 24), 'ForeL': (40, 0, 0), 'Torso': (-14, 22 * s, 0), 'Head': (-8, -12 * s, 0), 'LegR': (8, 0, 4), 'LegL': (-8, 0, -4)}
@pose(1)
def Piano(t): return add(SIT, {**both(Arm=(24, 0, -6), Fore=(30, 0, 0)), 'ArmR': (24 + 9 * w(3, t), 0, 8 * w(1, t)), 'ArmL': (24 - 9 * w(3, t), 0, 8 * w(1, t)), 'Torso': (-6 + 4 * w(2, t), 0, 6 * w(1, t)), 'Head': (10 * w(2, t), 0, 8 * w(1, t))})
@pose(1.2)
def Fly(t): return add(FLY, {'Hip': (-50, 0, 3 * w(1 / 1.2, t)), 'Head': (24, 0, 0), 'LegR': (6 * w(1 / .6, t), 0, 0), 'LegL': (-6 * w(1 / .6, t), 0, 0)})
@pose(4)
def Proud(t): return {**both(Arm=(0, 0, 36), Fore=(0, 0, -62), Leg=(0, 0, 8)), 'Torso': (5 + 1.5 * w(.5, t), 0, 0), 'Head': (6, 14 * w(.25, t), 0)}
@pose(3)
def Salute(t): return {'ArmR': (70, 0, 52), 'ForeR': (0, 0, -118), 'ArmL': (0, 0, -3), 'Torso': (4, 0, 0), 'Head': (4, 4 * w(1 / 3, t), 0)}
@pose(2)
def Tada(t): return {**both(Arm=(24, 0, 122 + 6 * w(1, t)), Leg=(0, 0, 9)), 'Torso': (7, 0, 0), 'Head': (7, 0, 6 * w(.5, t)), 'Hip': (0, 0, 0, 0, .05 * abs(w(1, t)), 0)}
@pose(1.2)
def Sneak(t): return {**both(Arm=(66, 0, 8), Fore=(74, 0, 0)), 'Torso': (-22, 0, 0), 'Head': (18, 22 * w(1 / 1.2, t), 0), 'LegR': (24 + 16 * w(1 / 1.2, t), 0, 0), 'LegL': (24 - 16 * w(1 / 1.2, t), 0, 0), 'ShinR': (-46, 0, 0), 'ShinL': (-46, 0, 0), 'Hip': (0, 0, 0, 0, -.2, 0)}
@pose(3)
def Kneel(t): return add(KNEEL, {'Head': (4 * w(1 / 3, t), 0, 0), 'Torso': (-6, 0, 0)})
@pose(.6)
def Eat(t): return {**both(Arm=(70, 0, -20), Fore=(78, 0, 0)), 'ArmR': (70 + 14 * w(1 / .6, t), 0, -20), 'ArmL': (70 - 14 * w(1 / .6, t), 0, 20), 'Head': (-10 + 8 * w(2 / .6, t), 0, 0), 'Torso': (-8, 0, 0)}
@pose(.8)
def Hammer(t): return {'ArmR': (110 + 44 * w(1.25, t), 0, 4), 'ForeR': (36, 0, 0), 'ArmL': (62, 0, -4), 'ForeL': (18, 0, 0), 'Torso': (-8 + 5 * w(1.25, t), 0, 0), 'Head': (-6, 0, 0)}
@pose(3)
def Shrug(t): return {**both(Arm=(30, 0, 40 + 8 * w(2 / 3, t)), Fore=(76, 0, 0)), 'Torso': (0, 0, 2 * w(1 / 3, t)), 'Head': (0, 0, 14 * w(1 / 3, t))}
@pose(2)
def Sing(t): return {'ArmR': (66, 0, -16), 'ForeR': (88, 0, 0), 'ArmL': (40 + 30 * w(.5, t), 0, -60), 'ForeL': (16, 0, 0), 'Torso': (8 + 3 * w(1, t), 0, 6 * w(.5, t)), 'Head': (20, 0, 8 * w(.5, t)), 'LegR': (0, 0, 6), 'LegL': (0, 0, -6)}
@pose(2)
def Robot(t):
    q = lambda f, p=0: max(-1, min(1, 2.4 * w(f, t, p))); return {'ArmR': (45 + 45 * q(.5), 0, 6), 'ForeR': (90, 0, 0), 'ArmL': (45 - 45 * q(.5), 0, -6), 'ForeL': (90, 0, 0), 'Torso': (0, 22 * q(.5), 0), 'Head': (0, 30 * q(.5, 1.5), 0), 'Hip': (0, 0, 0, 0, -.06 * abs(q(1)), 0)}
@pose(2)
def Scratch(t): return {'ArmR': (60, 0, 70), 'ForeR': (0, 0, -118 + 12 * w(3, t)), 'ArmL': (4, 0, -6), 'Head': (-4, 14 * w(.5, t), -8), 'LegR': (4, 0, 3)}
@pose(2)
def Chess(t): return add(SIT, {'ArmR': (34, 0, -14), 'ForeR': (92, 0, 0), 'ArmL': (10, 0, 0), 'Torso': (-14, 0, 0), 'Head': (-8, 6 * w(.5, t), 0)})
@pose(1)
def Weld(t): return {**both(Arm=(70, 0, -12), Fore=(20, 0, 0)), 'ArmR': (70 + 8 * w(4, t), 0, -12 + 8 * w(1, t)), 'Torso': (-8, 0, 0), 'Head': (-10, 0, 6 * w(1, t))}
@pose(3)
def Hero3(t): return {'LegR': (88, 0, 10), 'ShinR': (-88, 0, 0), 'LegL': (-20, 0, -14), 'ShinL': (-70, 0, 0), 'Hip': (-24, 0, 0, 0, -.78, 0), 'ArmR': (58, 0, -6), 'ForeR': (0, 0, 0), 'ArmL': (-60, 0, -40), 'Head': (26, 0, 0), 'Torso': (-14 + 1.5 * w(1 / 3, t), 0, 0)}
@pose(1.2)
def Yawn(t): return {**both(Arm=(150, 0, 40), Fore=(40, 0, 0)), 'Torso': (10, 0, 4 * w(1 / 1.2, t)), 'Head': (14, 0, 0)}
@pose(2)
def Beg(t): return add(KNEEL, {**both(Arm=(14, 0, -6), Fore=(30, 0, 0)), 'Torso': (6 * w(1, t), 0, 0)})
@pose(2)
def Plank(t): return add(PLANK, {'LegR': (14 * w(1.5, t), 0, 0), 'LegL': (-14 * w(1.5, t), 0, 0)})
@pose(2)
def Wail(t): return {**both(Arm=(160, 0, 12), Fore=(70, 0, 0)), 'Torso': (10, 0, 5 * w(1, t)), 'Head': (22, 0, 8 * w(1, t)), 'LegR': (8, 0, 3), 'LegL': (-6, 0, -3)}
@pose(3)
def Float(t): return {**both(Arm=(20, 0, 30 + 8 * w(1 / 3, t)), Fore=(20, 0, 0), Leg=(8, 0, 4), Shin=(-20, 0, 0)), 'Hip': (0, 0, 2 * w(1 / 3, t), 0, .25 + .2 * w(2 / 3, t), 0), 'Head': (6, 0, 0)}


def write_shared():
    """assets/anims/Shared.luau, 12 poses a second"""
    from kit import Model
    M = Model('Shared'); M.bones = {n: None for n in ('Hip', 'Torso', 'Head', 'ArmR', 'ForeR', 'ArmL', 'ForeL', 'LegR', 'ShinR', 'LegL', 'ShinL')}; M.clips = {**SHARED, **P}; M.write_clips(file='Shared')
