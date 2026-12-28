"""Pictures for the GUI: python icons.py jobs -> blender shot.py -> python icons.py finish. Portraits come from the pets and eggs, the rest are small models made here."""
import json, math, os, pickle, sys
import numpy as np
from soft import *
from pets import star, horn, P as PETS
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, 'out'); I = {}
def icon(f): I[f.__name__] = f; return f
arc = lambda r, a0, a1, n=14, z=0, y=0: [(r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)), z) for i in range(n + 1)]
def arrow(t, col, r, a0, a1, w=.26):
    t.blob(col, path(arc(r, a0, a1), w), k=0, h=.12); d = 1 if a1 > a0 else -1; a = math.radians(a1); p = np.array((r * math.cos(a), r * math.sin(a))); u = np.array((-math.sin(a), math.cos(a))) * d; n = np.array((math.cos(a), math.sin(a))); t.slab(col, [tuple(p + n * .75 - u * .1), tuple(p - n * .75 - u * .1), tuple(p + u * 1.05)], 0, w)
def cursor(t, col='white', k=1., x=0, y=0): t.slab('eyek', [(x + q * k, y + w * k) for q, w in ((-1.25, 1.95), (1.5, -.5), (.35, -.55), (1.0, -1.95), (.2, -2.3), (-.45, -.9), (-1.25, -1.6))], .1, .22); t.slab(col, [(x + q * k, y + w * k) for q, w in ((-1.02, 1.45), (.95, -.30), (.02, -.35), (.68, -1.80), (.33, -1.96), (-.33, -.52), (-1.02, -1.05))], -.12, .26)
def heart(t, col, k=1., x=0, y=0, z=0): t.blob(col, C((x - .62 * k, y + .45 * k, z), (x, y - .85 * k, z), .72 * k, .22 * k), C((x + .62 * k, y + .45 * k, z), (x, y - .85 * k, z), .72 * k, .22 * k), k=.15 * k, h=.15)
def coin(t, x=0, y=0, k=1., z=0, sign=True, col='gold'):
    t.lathe(col, [(0, -.3 * k), (1.3 * k, -.3 * k), (1.45 * k, -.15 * k), (1.45 * k, .15 * k), (1.3 * k, .3 * k), (1.12 * k, .3 * k), (1.08 * k, .18 * k), (0, .18 * k)], (x, y, z), rot(-90), 26)
    if sign: t.slab('yellow', [(x + p, y + q) for p, q in star(.75 * k, .34 * k)], z - .26 * k, .1 * k)
def clover(t, k=1., x=0, y=0): [t.ball('green', (x + .62 * k * math.cos(a) + dx * k, y + .62 * k * math.sin(a) + dy * k, 0), (.52 * k, .52 * k, .26 * k), n=12) for a in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4) for dx, dy in ((.3 * math.cos(a + .7), .3 * math.sin(a + .7)), (.3 * math.cos(a - .7), .3 * math.sin(a - .7)))]; t.blob('darkgreen', path([(x, y, .1), (x + .15 * k, y - 1.0 * k, .1), (x + .6 * k, y - 1.75 * k, .1)], .13 * k), k=0)
def crown(t, col='gold', k=1., y=0): t.slab(col, [(-1.6 * k, y - .9 * k), (1.6 * k, y - .9 * k), (1.85 * k, y + .9 * k), (.85 * k, y + .05 * k), (0, y + 1.35 * k), (-.85 * k, y + .05 * k), (-1.85 * k, y + .9 * k)], 0, .32 * k); t.rbox('orange', 0, y - .85 * k, 0, 1.65 * k, .26 * k, .42 * k, .1); [t.ball(c, (x * k, y + q * k, 0), .25 * k, n=10) for x, q, c in ((-1.85, 1.0, 'red'), (0, 1.5, 'irisb'), (1.85, 1.0, 'red'))]; [t.ball(c, (x * k, y - .85 * k, -.45 * k), (.18 * k, .18 * k, .1), n=8) for x, c in ((-.9, 'irisb'), (0, 'red'), (.9, 'irisb'))]
def paw(t, col='orange', k=1., x=0, y=0): t.blob(col, E(x, y - .55 * k, 0, 1.0 * k, .8 * k, .4 * k), E(x - .45 * k, y - .85 * k, 0, .55 * k, .5 * k, .36 * k), E(x + .45 * k, y - .85 * k, 0, .55 * k, .5 * k, .36 * k), k=.2); [t.ball(col, (x + p * k, y + q * k, 0), (.38 * k, .52 * k, .34 * k), rot(0, 0, -p * 16), 12) for p, q in ((-1.25, .15), (-.48, .85), (.48, .85), (1.25, .15))]
def box(t, col='tan', lid='orange', k=1., y=0): t.rbox(col, 0, y, 0, 1.6 * k, 1.1 * k, 1.2 * k, .18); t.rbox(lid, 0, y + 1.05 * k, 0, 1.75 * k, .32 * k, 1.35 * k, .14); t.rbox('white', 0, y + .1 * k, -1.2 * k, .34 * k, 1.05 * k, .08 * k, .04)
def egg(t, col, spot, x=0, y=0, k=1., z=0): t.head = ((x, y - .2 * k, z), (1.2 * k, 1.55 * k, 1.2 * k)); t.blob(col, E(x, y - .2 * k, z, 1.2 * k, 1.2 * k, 1.2 * k), E(x, y + .25 * k, z, 1.0 * k, 1.35 * k, 1.0 * k), k=.3 * k, h=.16 * k); [t.disc(spot, a, p, r * k, r * k, .12 * k, .02, n=10) for a, p, r in ((-22, 24, .36), (30, -8, .42), (-34, -28, .30), (18, 50, .24))]
@icon
def Inventory():
    t = Toy('i'); t.rbox('orange', 0, 0, 0, 1.5, 1.7, .8, .5); t.rbox('darkred', 0, 1.0, -.25, 1.55, .75, .8, .35); t.rbox('orange', 0, -.75, -.85, 1.1, .7, .35, .22); t.rbox('gold', 0, .35, -1.05, .28, .32, .14, .08); t.rbox('gold', 0, -.35, -1.2, .8, .09, .06, .03); t.blob('darkred', path(arc(.55, 0, 180, y=1.7), .15), k=0); [t.rbox('darkred', 1.6 * g, -.5, 0, .28, .8, .5, .2) for g in (1, -1)]; return t
@icon
def Shop():
    t = Toy('i'); t.lathe('red', [(1.15, -1.5), (1.75, .3), (1.95, .3), (1.95, .65), (1.6, .65), (1.0, -1.3), (0, -1.3)], n=24); [t.lathe('darkred', [(1.25 + .16 * i, -1.1 + .5 * i), (1.42 + .16 * i, -1.02 + .5 * i), (1.3 + .16 * i, -.92 + .5 * i)], n=24) for i in range(3)]; t.blob('darkred', path(arc(1.75, 10, 170, y=.5), .15), k=0); t.ball('gold', (-.6, .9, -.2), .62); t.ball('green', (.5, .95, -.3), .7); t.ball('irisb', (.1, 1.0, .6), .7); return t
@icon
def Quest(): t = Toy('i'); t.rbox('brown', 0, 0, .1, 1.5, 1.95, .2, .16); t.rbox('white', 0, -.15, -.12, 1.25, 1.6, .1, .06); t.rbox('silver', 0, 1.75, -.15, .65, .3, .22, .12); [t.rbox('grey', .35, .75 - .85 * i, -.25, .6, .11, .05, .03) or t.slab('green', [(-.95, .78 - .85 * i), (-.72, .5 - .85 * i), (-.2, 1.12 - .85 * i), (-.36, 1.22 - .85 * i), (-.72, .82 - .85 * i), (-.84, .92 - .85 * i)], -.28, .08) for i in range(3)]; return t
@icon
def Pets(): t = Toy('i'); paw(t, 'orange', 1.15); return t
@icon
def Phone(): t = Toy('i'); t.rbox('black', 0, 0, 0, 1.15, 2.05, .2, .2); t.rbox('sky', 0, .05, -.17, 1.0, 1.75, .06, .05); [t.rbox(c, x, y, -.26, .22, .22, .05, .05) for x, y, c in ((-.6, 1.2, 'red'), (0, 1.2, 'green'), (.6, 1.2, 'yellow'), (-.6, .55, 'magenta'), (0, .55, 'white'), (.6, .55, 'orange'))]; t.slab('white', [(-.42, -.95), (-.42, .05), (.55, -.45)], -.28, .08); t.rbox('white', 0, -1.45, -.26, .4, .07, .04, .02); return t
@icon
def Camera(): t = Toy('i'); t.rbox('navy', 0, 0, 0, 1.95, 1.2, .6, .3); t.rbox('navy', .1, 1.25, 0, .75, .3, .5, .15); t.rbox('red', -1.3, 1.2, 0, .32, .2, .3, .08); t.rbox('white', 0, .72, -.5, 1.96, .16, .14, .05); t.lathe('silver', [(1.0, 0), (1.05, .5), (.85, .6), (.78, .3), (0, .3)], (0, -.1, -.5), rot(-90), 26); t.ball('irisb', (0, -.1, -.78), (.74, .74, .25), n=20); t.ball('eyek', (0, -.1, -.9), (.4, .4, .18), n=16); t.ball('eyew', (.3, .25, -1.02), (.18, .16, .06)); t.ball('yellow', (1.4, .3, -.6), (.2, .2, .08)); return t
@icon
def Clicks(): t = Toy('i'); cursor(t, 'white', 1.0, .15, -.1); [t.slab('yellow', [(-.14, 0), (.14, 0), (.14, .7), (-.14, .7)], 0, .14, tuple(np.array((-1.1, 1.65, 0)) + np.array((-math.sin(math.radians(a)), math.cos(math.radians(a)), 0)) * .5), rot(0, 0, a)) for a in (0, 50, 100, -50)]; return t
@icon
def Cash(): t = Toy('i'); coin(t, .65, .55, 1.0, .5); coin(t, -.45, -.3, 1.15); return t
@icon
def Clout(): t = Toy('i'); t.slab('gold', star(2.2, 1.05), .1, .3); t.slab('yellow', star(1.65, .8), -.12, .3); return t
@icon
def Likes(): t = Toy('i'); heart(t, 'red', 1.55, 0, .1); t.ball('pink', (-.95, 1.05, -.95), (.36, .24, .12), rot(0, 0, 40)); return t
@icon
def Followers(): t = Toy('i'); [t.ball(c, (x, .85 + y, z), .72 * k) or t.blob(c, E(x, -.75 + y, z, 1.15 * k, .95 * k, .55 * k), B(x, -1.35 + y, z, 1.1 * k, .4, .5 * k, .2), k=.1) for x, y, z, k, c in ((1.05, .25, .7, .85, 'blue'), (-1.05, .25, .7, .85, 'blue'), (0, -.1, -.2, 1.05, 'cyan'))]; return t
@icon
def Rebirth(): t = Toy('i'); arrow(t, 'magenta', 1.65, 35, 185); arrow(t, 'cyan', 1.65, 215, 365); t.slab('yellow', star(.85, .4), 0, .28); return t
@icon
def Trade(): t = Toy('i'); [t.slab(c, [(x * g, y0 + y * g) for x, y in ((-1.9, .28), (.5, .28), (.5, .85), (1.9, 0), (.5, -.85), (.5, -.28), (-1.9, -.28))], 0, .3) for g, y0, c in ((1, .85, 'green'), (-1, -.85, 'orange'))]; return t
@icon
def Index():
    t = Toy("i"); t.rbox("purple", 0, 0, .25, 2.0, 1.55, .16, .1); [t.rbox("white", .95 * g, .05, -.05, .9, 1.4, .16, .1, rot(0, 8 * g)) for g in (1, -1)]; t.rbox("purple", 0, 0, .1, .16, 1.55, .25, .08); [t.rbox("silver", .95, .7 - .45 * i, -.26, .6, .09, .04, .02, rot(0, 8)) for i in range(4)]; b = len(t.P); paw(t, "orange", .5, -.95, .15); t.P[b:] = [(c, v + (0, 0, -.25), n, f) for c, v, n, f in t.P[b:]]; return t
@icon
def Fusion(): t = Toy('i'); [t.ball(c, (1.35 * math.cos(math.radians(a)), 1.35 * math.sin(math.radians(a)), 0), .62, n=14) or t.blob('white', C((1.35 * math.cos(math.radians(a)) * .6, 1.35 * math.sin(math.radians(a)) * .6, 0), (.5 * math.cos(math.radians(a)), .5 * math.sin(math.radians(a)), 0), .16), k=0) for a, c in ((90, 'cyan'), (210, 'magenta'), (330, 'orange'))]; t.slab('yellow', star(.95, .45), -.1, .3); return t
@icon
def Luck(): t = Toy('i'); clover(t, 1.25, 0, .3); return t
@icon
def Voucher(): t = Toy('i'); R = rot(0, 0, 14); t.rbox('gold', 0, 0, 0, 2.1, 1.15, .16, .1, R); t.rbox('yellow', 0, 0, -.1, 1.8, .88, .12, .06, R); t.slab('red', star(.72, .33), -.25, .12, (-.5, -.12, 0), R); [t.rbox('orange', *(R @ (1.05, y, -.24)), .07, .14, .05, .02, R) for y in (-.6, -.2, .2, .6)]; [t.ball('black', R @ (2.1 * g, 0, -.05), (.34, .34, .26)) for g in ()]; return t
@icon
def Settings(): t = Toy('i'); t.slab('silver', [((1.95 if (i // 2) % 2 == 0 else 1.45) * math.cos(math.radians(11.25 * i + 5)), (1.95 if (i // 2) % 2 == 0 else 1.45) * math.sin(math.radians(11.25 * i + 5))) for i in range(32)], 0, .35); t.lathe('grey', [(1.05, 0), (1.05, .45), (.75, .45), (.7, .1), (0, .1)], (0, 0, -.05), rot(-90), 24); t.ball('black', (0, 0, -.2), (.68, .68, .1), n=18); return t
@icon
def Home(): t = Toy('i'); t.rbox('cream', 0, -.6, 0, 1.4, 1.15, .9, .08); t.slab('red', [(-2.1, .35), (2.1, .35), (0, 2.1)], 0, 1.15); t.rbox('brown', 0, -1.05, -.92, .42, .7, .08, .05); t.ball('gold', (.25, -1.05, -1.02), .09); [t.rbox('sky', x, -.35, -.92, .3, .32, .06, .04) for x in (-.9, .9)]; return t
@icon
def Map(): t = Toy('i'); [t.rbox(c, x, 0, 0, .68, 1.45, .12, .05, rot(0, r)) for x, c, r in ((-1.25, 'lime', 16), (0, 'green', -16), (1.25, 'lime', 16))]; t.blob('white', path([(-1.7, -.9, -.4), (-.9, -.2, -.25), (0, -.6, -.4), (.8, .1, -.4)], .09), k=0); t.blob('red', C((.75, 1.05, -.6), (.75, .15, -.6), .55, .08), k=0); t.ball('white', (.75, 1.1, -1.1), (.24, .24, .12)); return t
@icon
def Ranking(): t = Toy('i'); t.lathe('gold', [(0, -1.9), (.95, -1.9), (.95, -1.5), (.3, -1.3), (.24, -.6), (.8, -.2), (1.35, .7), (1.4, 1.7), (1.2, 1.7), (0, 1.3)], n=26); [t.blob('gold', path([(1.3 * g, 1.35, 0), (2.0 * g, 1.3, 0), (1.95 * g, .5, 0), (1.05 * g, .1, 0)], .16), k=.1) for g in (1, -1)]; t.slab('white', star(.62, .29), 0, .12, (0, .8, -1.3)); return t
@icon
def Gift(): t = Toy('i'); t.rbox('magenta', 0, -.5, 0, 1.45, 1.15, 1.2, .12); t.rbox('magenta', 0, .75, 0, 1.65, .36, 1.4, .1); t.rbox('yellow', 0, -.35, 0, .3, 1.32, 1.42, .05); t.ball('yellow', (0, 1.35, 0), .3); [t.blob('yellow', T(.62 * g, 1.6, 0, .42, .16, rot(90, 0, 0)), k=0) for g in (1, -1)]; return t
@icon
def Subway(): t = Toy('i'); t.rbox('blue', 0, .2, 0, 1.5, 1.7, .9, .4); t.rbox('white', 0, -.65, -.05, 1.52, .3, .92, .1); [t.rbox('sky', .68 * g, .75, -.85, .56, .55, .1, .08) or t.ball('yellow', (.95 * g, -.65, -1.0), (.26, .26, .12)) or t.blob('grey', C((.6 * g, -1.5, -.2), (1.3 * g, -2.2, -.2), .16), k=0) for g in (1, -1)]; t.rbox('yellow', 0, 1.6, -.82, .6, .2, .12, .05); return t
@icon
def Pass_DoubleClicks(): t = Clicks(); return t
@icon
def Pass_DoubleClout(): return Clout()
@icon
def Pass_Lucky(): t = Luck(); [t.slab('yellow', star(.4, .16, 4), -.4, .1, (x, y, 0)) for x, y in ((-1.5, 1.7), (1.6, -.6))]; return t
@icon
def Pass_TripleHatch(): t = Toy('i'); egg(t, 'sky', 'white', -1.3, -.1, .85, .7); egg(t, 'magenta', 'yellow', 1.3, -.1, .85, .7); egg(t, 'orange', 'white', 0, -.15, 1.05, -.6); return t
@icon
def Pass_AutoHatch(): t = Toy('i'); arrow(t, 'green', 1.9, 35, 165, .24); arrow(t, 'green', 1.9, 215, 345, .24); egg(t, 'yellow', 'orange', 0, -.05, .85, -.2); return t
@icon
def Pass_PetSlots(): t = Toy('i'); paw(t, 'magenta', 1.15); return t
@icon
def Pass_PetStorage(): t = Toy('i'); box(t, 'tan', 'brown', 1.1, -.6); paw(t, 'orange', .7, 0, 1.5); return t
@icon
def Pass_FastUpload(): t = Toy('i'); t.blob('white', C((0, -.6, 0), (0, .9, 0), .8, .7), C((0, .9, 0), (0, 2.1, 0), .66, .12), k=.3); t.ball('irisb', (0, .7, -.68), (.36, .36, .16)); horn(t, 'red', (0, 1.35, 0), (0, 2.35, 0), .52, .04, 14); [t.slab('red', [(.6 * g, -.1), (1.5 * g, -1.1), (.6 * g, -1.0)], 0, .16) for g in (1, -1)]; [horn(t, c, (x, -1.25, 0), (x, -1.25 - l, 0), w, .03, 10) for x, l, w, c in ((0, 1.2, .5, 'orange'), (-.35, .8, .3, 'yellow'), (.35, .8, .3, 'yellow'))]; return t
@icon
def Pass_RadarPro(): t = Toy('i'); t.lathe('silver', [(0, 0), (.9, .18), (1.6, .7), (1.75, 1.05), (1.6, 1.0), (.85, .45), (0, .3)], (-.1, -.2, 0), rot(-38, 0, -32), 26); t.blob('red', C((.1, .2, -.3), (.65, 1.0, -.8), .1), k=0); t.ball('red', (.72, 1.1, -.88), .28); t.rbox('grey', -.2, -1.5, .3, .3, .7, .3, .1); t.rbox('grey', -.2, -2.0, .3, 1.0, .2, .6, .1); [t.blob('cyan', path([(1.0 + r * math.cos(math.radians(a)), 1.2 + r * math.sin(math.radians(a)), -.9) for a in range(5, 86, 10)], .11), k=0) for r in (.6, 1.1)]; return t
@icon
def Pass_AutoAds(): t = Toy('i'); [t.rbox('green', 0, -.9 + .42 * i, .1 * i, 1.8, .18, .95, .08) or t.rbox('white', 0, -.9 + .42 * i, .1 * i, .45, .2, .97, .05) for i in range(4)]; coin(t, .85, 1.0, .85, -.8); return t
@icon
def Pass_ExtraClips(): t = Toy('i'); t.slab('blue', [(-1.4, -1.9), (1.4, -1.9), (1.4, 1.9), (-.55, 1.9), (-1.4, 1.05)], 0, .22); [t.rbox('gold', -.35 + .45 * i, 1.35, -.22, .15, .38, .06, .03) for i in range(4)]; t.rbox('white', 0, -.65, -.2, 1.1, .95, .08, .05); t.slab('red', [(-.4, -1.2), (-.4, -.1), (.65, -.65)], -.32, .08); return t
@icon
def Pass_VIP(): t = Toy('i'); crown(t, 'gold', 1.15, -.1); return t
TEXT = {'Pass_DoubleClicks': 'x2', 'Pass_DoubleClout': 'x2', 'Pass_PetSlots': '+3', 'Pass_PetStorage': '+150', 'Pass_TripleHatch': 'x3', 'Pass_ExtraClips': '+2'}
def jobs():
    D = {n: f().mesh(4.2) for n, f in I.items()}; pickle.dump(D, open(os.path.join(O, 'icons.pkl'), 'wb')); pets = pickle.load(open(os.path.join(O, 'pets.pkl'), 'rb')); J = []; tex = os.path.join(O, 'C4K_Pets_%s.png'); os.makedirs(os.path.join(O, 'ico'), exist_ok=True); A = os.path.join(O, 'pets.pkl')
    def job(name, items, lo, hi, yaw, up=.22):
        a, b = math.radians(yaw), 0; m = (lo + hi) / 2; r = max(np.linalg.norm((hi - lo)[[0, 1]]) * .5, (hi - lo)[1] * .62, (hi - lo)[2] * .5); d = r * 6.2; J.append(dict(out=os.path.join(O, 'ico', name + '.png'), w=512, h=512, tex=tex, items=items, eye=(float(m[0]), float(m[1] + d * up), float(m[2] - d)), at=[float(v) for v in m], lens=98, clear=1))
    def bounds(M, yaw):
        a = math.radians(yaw); R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); V = np.concatenate([(m['pos'] + m['c']) @ R.T for m in M]); return V.min(0), V.max(0)
    for n in PETS: yaw = 24; job('Pet_' + n, [(A, 'Pet_' + n, 0, 0, 0, yaw)], *bounds([pets['Pet_' + n]], yaw), yaw, .16)
    for n in 'Street Neon Monster Desert Snow Weekend'.split(): job('Egg_' + n, [(A, k + n, 0, 0, 0, 0) for k in ('EggTop_', 'EggBottom_')], *bounds([pets[k + n] for k in ('EggTop_', 'EggBottom_')], 0), 0, .1)
    for n in I: yaw = 14; job(n, [(os.path.join(O, 'icons.pkl'), n, 0, 0, 0, yaw)], *bounds([D[n]], yaw), yaw, .2)
    json.dump(J, open(os.path.join(O, 'jobs_i.json'), 'w')); print(len(J), 'pictures')
def finish():
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    F = os.path.join(O, 'up'); os.makedirs(F, exist_ok=True); N = sorted(f[:-4] for f in os.listdir(os.path.join(O, 'ico')) if f.endswith('.png')); T_ = []
    for n in N:
        im = Image.open(os.path.join(O, 'ico', n + '.png')).convert('RGBA'); im = im.crop(im.getchannel('A').point(lambda v: 255 * (v > 20)).getbbox()); k = 440 / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); c = Image.new('RGBA', (512, 512)); c.paste(im, ((512 - im.width) // 2, (512 - im.height) // 2), im)
        a = np.asarray(c).astype(float) / 255; col = a[..., :3]; g = col.mean(-1, keepdims=True); col = np.clip(g + (col - g) * 1.22, 0, 1) ** .94; al = c.getchannel('A').point(lambda v: 255 * (v > 90)); edge = al.filter(ImageFilter.GaussianBlur(9)).point(lambda v: max(0, min(255, (v - 14) * 9)))
        out = Image.new('RGBA', (512, 512), (18, 14, 28, 0)); out.putalpha(edge); top = Image.fromarray((np.dstack([col, a[..., 3]]) * 255).astype('u1'), 'RGBA'); out = Image.alpha_composite(out, top)
        if n in TEXT: f = ImageFont.truetype('ariblk.ttf', 170 if len(TEXT[n]) < 4 else 130); d = ImageDraw.Draw(out); w = d.textlength(TEXT[n], font=f); d.text((500 - w, 300), TEXT[n], '#ffe14a', f, stroke_width=16, stroke_fill='#120e1c')
        out.resize((256, 256), Image.LANCZOS).save(os.path.join(F, 'C4K_Icon_%s.png' % n)); T_.append(n)
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; r = np.hypot(x, y); s = np.full((128, 128), 255.); s[(r < .62)] = 232; ed = (r > .55) & (r < .64); s[ed] = np.where((x + y)[ed] > 0, 170, 255); s[r < .55] = 240; Image.fromarray(np.dstack([s, s, s]).astype('u1')).filter(ImageFilter.GaussianBlur(.7)).save(os.path.join(F, 'C4K_Icon_Studs.png'))
    c = 12; sh = Image.new('RGB', (c * 150, -(-len(T_) // c) * 150), '#5b74c9')
    for i, n in enumerate(T_): q = Image.open(os.path.join(F, 'C4K_Icon_%s.png' % n)).resize((142, 142), Image.LANCZOS); sh.paste(q, (i % c * 150 + 4, i // c * 150 + 4), q)
    sh.save(os.path.join(O, 'icons.png')); print(len(T_))
if __name__ == '__main__': dict(jobs=jobs, finish=finish)[sys.argv[1]]()
