"""Particle effects: draws the textures (stepped like the voxel world, outline + 3 tones), writes assets/vfx/*.rbxmx and simulates a preview sheet.
Until a texture is uploaded its id is missing in textures/ids.json and a built-in Roblox texture stands in. Run: python vfx.py [preview]"""
import base64, json, math, os, random, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kit import HERE, ASSETS, rgb
import fxsoft
TEX = os.path.join(HERE, '..', 'textures'); OUT = os.path.join(ASSETS, 'vfx'); os.makedirs(OUT, exist_ok=True)
IDS = json.load(open(os.path.join(TEX, 'ids.json'))) if os.path.exists(os.path.join(TEX, 'ids.json')) else {}
B = 'rbxasset://textures/particles/'
STAND = dict(glow='explosion01_implosion_main', ring='explosion01_shockwave_main', flare='sparkles_main', star='sparkles_main', burst='sparkles_main', puff='smoke_main', splat='smoke_main', swirl='forcefield_vortex_main')
STAND.update(fxsoft.NEW)
GRID = dict(puff=(2, 1), confetti=(1, 0), debris=(1, 0))                            # texture: (layout token, flipbook mode)

# ------------------------------------------------------------------ textures: 32 x 32 blocks per sprite
S = 8
def shape(fn, n=32, outline=True):
    im = Image.new('L', (n * S, n * S)); fn(ImageDraw.Draw(im), n * S / 2.0); a = np.asarray(im.resize((n, n), Image.BOX)) > 127
    P = np.pad(a, 1); grow = P[1:-1, 1:-1] | P[:-2, 1:-1] | P[2:, 1:-1] | P[1:-1, :-2] | P[1:-1, 2:]; up, down = P[:-2, 1:-1], P[2:, 1:-1]; left, right = P[1:-1, :-2], P[1:-1, 2:]
    v = np.full((n, n), .88); v[a & (~up | ~left)] = 1; v[a & (~down | ~right)] = .66; v[grow & ~a] = .2
    al = (grow if outline else a).astype(float); return np.dstack([v, v, v, al])
def save(name, a, k): Image.fromarray((np.kron(a, np.ones((k, k, 1))) * 255).astype('uint8'), 'RGBA').save(os.path.join(TEX, name + '.png'))
def poly(pts): return lambda d, c: d.polygon([(c + x * c, c - y * c) for x, y in pts], 255)
def radial(n, r0, r1, turn=0): return [(r * math.cos(t), r * math.sin(t)) for i in range(2 * n) for r, t in (((r1 if i % 2 else r0), math.pi * i / n + math.pi / 2 + turn),)]
def multi(*f): return lambda d, c: [g(d, c) for g in f]
def disc(x, y, r, v=255): return lambda d, c: d.ellipse([c + (x - r) * c, c - (y + r) * c, c + (x + r) * c, c - (y - r) * c], fill=v)
def rect(x0, x1, y0, y1): return poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
def sheet(frames): g = int(len(frames) ** .5); return np.vstack([np.hstack(frames[r * g:r * g + g]) for r in range(g)])
def textures():
    y, x = np.mgrid[-1:1:256j, -1:1:256j]; r = np.hypot(x, y); g = np.clip(1 - r, 0, 1) ** 2; save('glow', np.dstack([np.ones_like(g)] * 3 + [g]), 1)
    save('ring', shape(multi(disc(0, 0, .92), disc(0, 0, .74, 0)), outline=False), 8); save('flare', shape(poly(radial(4, .95, .1)), outline=False), 8); save('star', shape(poly(radial(5, .9, .42))), 8)
    save('burst', shape(poly([(p[0] * k, p[1] * k) for i, p in enumerate(radial(11, .95, .52)) for k in ((1, 1, .78, 1)[i % 4],)])), 8)
    save('streak', shape(poly([(0, .95), (.12, .2), (.07, -.9), (-.07, -.9), (-.12, .2)]), outline=False), 8)
    R = random.Random(5); lobes = [(R.uniform(-.38, .38), R.uniform(-.34, .34), R.uniform(.26, .4)) for _ in range(7)]
    holes = [(R.uniform(-.7, .7), R.uniform(-.7, .7), R.uniform(.7, 1.1)) for _ in range(9)]; fr = []
    for i in range(16): t = i / 15; k = .62 + .38 * min(1, t * 3); fr.append(shape(multi(*[disc(a * k, b * k + .1 * t, c * k) for a, b, c in lobes], *[disc(a, b + .1 * t, c * max(0, t - .3) ** 1.1, 0) for a, b, c in holes if t > .3]), outline=False))
    save('puff', sheet(fr), 8)
    save('confetti', sheet([shape(rect(-.35, .35, -.6, .6)), shape(rect(-.5, .5, -.28, .28)), shape(poly([(-.5, -.45), (.5, -.45), (0, .55)])), shape(multi(rect(-.6, -.2, -.6, 0), rect(-.3, .1, -.2, .35), rect(0, .5, .15, .6)))]), 8)
    save('debris', sheet([shape(rect(-.5, .5, -.5, .5)), shape(poly([(-.6, -.4), (.3, -.6), (.6, .2), (0, .6), (-.5, .3)])), shape(rect(-.6, .6, -.3, .4)), shape(poly([(-.5, -.5), (.6, -.3), (.1, .6)]))]), 8)
    save('heart', shape(multi(disc(-.38, .3, .42), disc(.38, .3, .42), poly([(-.79, .2), (.79, .2), (0, -.8)]))), 8); save('drop', shape(multi(disc(0, -.3, .5), poly([(-.48, -.15), (.48, -.15), (0, .88)]))), 8)
    save('splat', shape(multi(disc(0, 0, .5), *[disc(d * math.cos(a), d * math.sin(a), q) for a, d, q in ((.2, .62, .2), (1.1, .56, .24), (1.9, .7, .17), (2.8, .6, .24), (3.7, .68, .18), (4.6, .58, .25), (5.5, .7, .2))])), 8)
    save('note', shape(multi(disc(-.38, -.55, .26), disc(.45, -.4, .26), rect(-.24, -.1, -.55, .65), rect(.57, .71, -.4, .8), poly([(-.24, .4), (-.24, .7), (.71, .88), (.71, .58)]))), 8)
    save('feather', shape(multi(poly([(-.1, -.9), (.05, -.9), (.45, .1), (.3, .75), (0, .92), (-.35, .5), (-.35, -.1)]))), 8); save('coin', shape(multi(disc(0, 0, .8), disc(0, 0, .56, 0), disc(0, 0, .5), rect(-.1, .1, -.3, .3))), 8)
    save('petal', shape(poly([(0, -.8), (.5, -.1), (.42, .5), (.12, .75), (0, .5), (-.12, .75), (-.42, .5), (-.5, -.1)])), 8); save('leaf', shape(poly([(-.08, -.92), (.08, -.92), (.1, -.6), (.5, -.1), (.35, .45), (0, .9), (-.35, .45), (-.5, -.1), (-.1, -.6)])), 8)
    save('bolt', shape(poly([(.15, .95), (-.5, -.05), (-.05, -.05), (-.25, -.95), (.5, .2), (.05, .2), (.4, .95)])), 8); save('alert', shape(multi(poly([(-.24, .9), (.24, .9), (.14, -.25), (-.14, -.25)]), rect(-.19, .19, -.85, -.5))), 8)
    save('anger', shape(multi(*[poly([(a * .12, b * .85), (a * .34, b * .85), (a * .34, b * .34), (a * .85, b * .34), (a * .85, b * .12), (a * .12, b * .12)]) for a in (1, -1) for b in (1, -1)])), 8)
    save('arrow', shape(multi(rect(-.24, .24, -.85, .1), poly([(-.75, .05), (.75, .05), (0, .9)]))), 8)
    save('wifi', shape(multi(disc(0, -.6, 1.4), disc(0, -.6, 1.12, 0), disc(0, -.6, .92), disc(0, -.6, .64, 0), disc(0, -.6, .42), (lambda d, c: [d.polygon([(0, 0), (0, 2 * c), (c * .95, c * 1.68)], 0), d.polygon([(2 * c, 0), (2 * c, 2 * c), (c * 1.05, c * 1.68)], 0), d.rectangle([0, c * 1.68, 2 * c, 2 * c], 0)]))), 8)
    def sw(d, c):
        for arm in range(3):
            for i in range(60): t = i / 60; a = arm * 2.094 + t * 3.6; q = .9 * t + .05; w = .13 * math.sin(math.pi * min(1, t * 1.05)) + .03; d.ellipse([c + (q * math.cos(a) - w) * c, c + (q * math.sin(a) - w) * c, c + (q * math.cos(a) + w) * c, c + (q * math.sin(a) + w) * c], 255)
    save('swirl', shape(sw, outline=False), 8); fxsoft.pictures(TEX)


# ------------------------------------------------------------------ effects
FX = {}
GOLD, CREAM, INK, W = 'ffcd50', 'fff3c8', '141220', 'ffffff'
def E(name, tex, n=0, life=(.5, .8), size=(1, 1), col=W, tr=None, speed=(0, 0), spread=(0, 0), acc=(0, 0, 0), drag=0, rot=(0, 0), spin=(0, 0), le=0, bright=1, z=0, flat=False, along=False, delay=0, at=(0, 0, 0), rate=0, li=0, box=None, squash=0):
    size = [(i / (len(size) - 1), s) for i, s in enumerate(size)] if not isinstance(size[0], tuple) else list(size)
    col = [(0, col), (1, col)] if isinstance(col, str) else [(i / (len(col) - 1), c) for i, c in enumerate(col)]
    return dict(name=name, tex=tex, n=n, life=life, size=size, col=col, tr=tr or [(0, 0), (.7, 0), (1, 1)], speed=speed, spread=spread, acc=acc, drag=drag, rot=rot, spin=spin, le=le, bright=bright, z=z, flat=flat, along=along, delay=delay, at=at, rate=rate, li=li, box=box, squash=squash)
FADE = [(0, .15), (.5, .4), (1, 1)]; ALL = (180, 180)
def flash(c=CREAM, s=9, **k): return E('Flash', 'glow', 1, (.12, .12), (s * .4, s, s * .7), c, [(0, 0), (1, 1)], le=1, bright=4, z=3, **k)
def star_pop(c, s=8, t=.26, **k): return [E('Pop', 'burst', 1, (t, t), [(0, s * .35), (.35, s), (1, s * 1.08)], [W, c, c], [(0, 0), (.6, 0), (1, 1)], rot=(12, 12), z=1.2, **k), E('PopBack', 'burst', 1, (t * 1.1, t * 1.1), [(0, s * .4), (.35, s * 1.25), (1, s * 1.35)], INK, [(0, .25), (.6, .35), (1, 1)], rot=(12, 12), z=.6, **k)]
def ring(c, s=14, t=.4, flat=True, **k): return E('Ring', 'ring', 1, (t, t), [(0, s * .1), (.4, s * .8), (1, s)], c, [(0, 0), (.5, .2), (1, 1)], speed=(.01, .01), flat=flat, bright=1.5, z=.3, **k)
def streaks(c, n=8, v=(30, 48), s=3, **k): return E('Streaks', 'streak', n, (.18, .3), [(0, s), (1, s * .3)], [W, c], [(0, 0), (.6, 0), (1, 1)], v, ALL, drag=5, along=True, bright=2, z=.8, **k)
def puffs(c, n=7, s=4, v=(8, 16), t=(.7, 1.1), name='Smoke', **k): k = {'spread': (180, 180), 'li': .6, **k}; return E(name, 'puff', n, t, [(0, s * .5), (.25, s), (1, s * 1.15)], c, [(0, 0), (.6, .05), (1, .6)], v, drag=4, rot=(0, 360), spin=(-30, 30), z=-.6, **k)
def toss(name, tex, n, c, s=1.1, v=(20, 34), t=(1.1, 1.7), g=-34, spread=(55, 55), **k): s = s * 1.35; return E(name, tex, n, t, [(0, s * .3), (.08, s), (.85, s), (1, 0)], c, [(0, 0), (1, 0)], v, spread, (0, g, 0), k.pop('drag', 1), (0, 360), k.pop('spin', (-300, 300)), z=1, **k)
def rise(name, tex, n, c, s=1.6, v=(4, 8), t=(1.1, 1.7), g=3, box=(8, 3, 6), **k): s = s * 1.2; return E(name, tex, n, t, [(0, 0), (.15, s * 1.2), (.25, s), (.85, s), (1, 0)], c, [(0, 0), (1, 0)], v, k.pop('spread', (18, 18)), (0, g, 0), 0, k.pop('rot', (-20, 20)), k.pop('spin', (-25, 25)), z=1, box=box, **k)
PARTY = ('ff5a8a', '4fc3ff', 'ffd84a', '7ee070')
def confetti(n=9, **k): return [toss('Confetti%d' % i, 'confetti', n, c, 1.15, (24, 42), (1.3, 2.1), -26, (50, 50), drag=1.6, **k) for i, c in enumerate(PARTY)]


def effects():
    # the four the game always uses; gold means "look here"
    FX['VFX_MomentAlert'] = [flash(GOLD, 12), ring(GOLD, 16, .5, False), ring(CREAM, 11, .4, False, delay=.12), E('Mark', 'alert', 1, (.9, .9), [(0, 1), (.12, 6.4), (.2, 5), (.85, 5), (1, 0)], [W, GOLD, GOLD], [(0, 0), (1, 0)], z=2), E('Rays', 'burst', 1, (.35, .35), [(0, 3), (.4, 9), (1, 10)], GOLD, FADE, rot=(0, 360), spin=(90, 90), z=.5), toss('Stars', 'star', 6, [W, GOLD], 1.3, (14, 22), (.7, 1.1), -24, ALL)]
    FX['VFX_Payoff'] = [flash(CREAM, 14), *star_pop(GOLD, 9, .3), ring(W, 20, .45), streaks(GOLD, 10, (45, 70), 4.5), *confetti(5), toss('Stars', 'star', 5, [W, GOLD], 1.5, (20, 30), (.9, 1.3), -30), puffs(['fff6e6', 'c9bfd6'], 7, 4.5, (12, 20))]
    FX['VFX_CameraFlash'] = [flash(W, 10), E('Flare', 'flare', 1, (.2, .2), [(0, 2), (.25, 8), (1, 1)], W, [(0, 0), (1, .3)], rot=(0, 0), spin=(60, 60), le=.6, bright=4, z=3), ring('bfe8ff', 6, .22, False), toss('Glints', 'flare', 4, [W, 'bfe8ff'], .9, (8, 14), (.25, .45), 0, ALL)]
    FX['VFX_UploadSuccess'] = [flash(GOLD, 12), E('Wifi', 'wifi', 1, (1.1, 1.1), [(0, 1), (.12, 7.5), (.2, 6), (.85, 6.4), (1, 0)], [W, GOLD, GOLD], [(0, 0), (1, 0)], (3, 3), z=2, at=(0, 4, 0)), ring(GOLD, 13, .45, False, at=(0, 4, 0), delay=.1), rise('Arrows', 'arrow', 9, [W, GOLD], 1.6, (9, 16), (.8, 1.3), 6, rot=(0, 0), spin=(0, 0)), ring(GOLD, 18, .5, at=(0, -2.5, 0)), *confetti(5, delay=.12), toss('Stars', 'star', 6, [W, GOLD], 1.4, (18, 28), (.9, 1.4))]
    # what a moment ends with
    FX['VFX_Confetti'] = [flash(CREAM, 9), *confetti(11), streaks('ffd84a', 6)]
    FX['VFX_Hearts'] = [flash('ffc2d6', 10), ring('ff8fb0', 11, .45, False), rise('Hearts', 'heart', 11, ['ffd0de', 'ff5a8a', 'e8346e'], 1.7), rise('Small', 'heart', 8, ['fff0f4', 'ff9fbe'], .8, (6, 11)), E('Big', 'heart', 1, (.8, .8), [(0, 1), (.18, 5.6), (.3, 4.6), (.8, 5), (1, 0)], 'ff5a8a', [(0, 0), (1, 0)], (3, 3), z=2, at=(0, 2, 0))]
    FX['VFX_Slam'] = [flash('ffe2b0', 15), *star_pop('ffb04a', 10, .22), ring(W, 26, .4), ring('c9b59a', 20, .6, delay=.06), streaks('ffd890', 12, (60, 90), 5), puffs(['f2e4cc', 'b09a80'], 14, 6, (22, 34), (.9, 1.5), spread=(90, 90)), puffs(['8a7a6c', '4a4048'], 6, 5, (10, 18), (1, 1.6), 'Dark'), toss('Rocks', 'debris', 14, ['9a8d86', '5a5058'], 1.5, (32, 52), (1, 1.5), -80)]
    FX['VFX_Crash'] = [flash('fff0c0', 12), *star_pop('ff7a3c', 9, .24), streaks('ffd84a', 14, (50, 80), 3.4), puffs(['8a8f9c', '3a3a48'], 9, 5, (12, 20), (1, 1.6)), toss('Bits', 'debris', 12, ['d8dee8', '7a8496'], 1, (28, 46), (.9, 1.4), -70), toss('Bolts', 'coin', 4, 'aab4c4', .7, (24, 38), (.9, 1.3), -70)]
    FX['VFX_Splash'] = [ring('dff6ff', 15, .45), toss('Drops', 'drop', 22, ['e8fbff', '6fc8ff', '3a8fe0'], 1.1, (24, 40), (.7, 1.1), -70, (35, 35), spin=(0, 0)), E('Crown', 'splat', 1, (.35, .35), [(0, 2), (.4, 7), (1, 7.6)], ['e8fbff', '7fd0ff'], FADE, (4, 8), rot=(0, 360), z=.4), puffs(['f4fcff', 'bfe4f8'], 5, 3.6, (8, 14), (.5, .8), 'Mist')]
    FX['VFX_Slime'] = [E('Splat', 'splat', 1, (.7, .7), [(0, 2), (.18, 9), (.3, 8), (1, 7)], ['c8ff7a', '7ed348', '4a9a34'], [(0, 0), (.6, 0), (1, 1)], (1, 3), rot=(0, 360), z=1), toss('Blobs', 'splat', 16, ['b8f56a', '5fb83c'], 1.6, (22, 38), (.8, 1.2), -60), toss('Drips', 'drop', 14, '8ee050', .8, (16, 34), (.8, 1.2), -60), ring('c8ff7a', 13, .35)]
    FX['VFX_Stink'] = [puffs(['d6e87a', '8fa83c', '5a6a34'], 12, 4.4, (9, 17), (1.2, 1.9), 'Gas', spread=(50, 50), acc=(0, 7, 0)), puffs(['6a7a3a', '3a4426'], 6, 5, (5, 9), (1.3, 2), 'GasDark', acc=(0, 5, 0)), E('Wisps', 'swirl', 5, (.9, 1.4), [(0, .5), (.4, 3), (1, 3.6)], ['e8f59a', 'a8c04a'], FADE, (5, 9), (40, 40), (0, 5, 0), rot=(0, 360), spin=(-120, 120), z=1)]
    FX['VFX_Fire'] = [flash('ffd27a', 16), *star_pop('ff8a2c', 11, .24), puffs(['fff0a0', 'ff9a2c', 'e0432c', '3a2430'], 14, 6, (16, 28), (.6, 1.1), 'Flames', li=0, bright=2, acc=(0, 16, 0)), puffs(['ff8a4a', '6a5560', '2e2836'], 8, 6.5, (12, 20), (1.2, 1.9), delay=.08, acc=(0, 9, 0)), streaks('ffb43c', 12, (50, 80), 4), toss('Embers', 'debris', 18, ['fff3b0', 'ff9a2c', 'c0321c'], .5, (16, 40), (.8, 1.5), -14, ALL, bright=3)]
    FX['VFX_Notes'] = [flash('d8c8ff', 8), rise('NotesA', 'note', 7, 'ffd84a', 1.8, (6, 11)), rise('NotesB', 'note', 7, '4fc3ff', 1.5, (5, 10)), rise('NotesC', 'note', 6, 'ff6f9f', 1.6, (7, 12)), ring('e8dcff', 13, .5, False), ring('c9b4ff', 17, .6, False, delay=.15)]
    FX['VFX_Feathers'] = [flash(W, 7), puffs(['ffffff', 'c8ccd8'], 6, 3.8, (8, 14), (.5, .8)), toss('Feathers', 'feather', 18, ['ffffff', 'dfe4ee'], 1.4, (16, 30), (1.4, 2.2), -9, ALL, drag=3, spin=(-120, 120)), streaks('e8ecf6', 6, (30, 44), 2.4)]
    FX['VFX_Coins'] = [flash(GOLD, 12), *star_pop('ffe07a', 7, .24), toss('Coins', 'coin', 22, ['fff0a8', 'ffc42e'], 1.3, (28, 46), (1.1, 1.6), -56, (32, 32)), toss('Bills', 'confetti', 10, ['b8f0a8', '5fb868'], 1.2, (20, 34), (1.6, 2.2), -16, drag=2.2), toss('Glints', 'flare', 6, W, 1.1, (10, 20), (.4, .7), 0, ALL)]
    FX['VFX_Petals'] = [flash('ffe8f0', 9), ring('d8ffc8', 12, .5), toss('Petals', 'petal', 16, ['fff0f6', 'ffa8c8'], 1.1, (14, 26), (1.5, 2.3), -10, drag=2.4, spin=(-160, 160)), toss('Leaves', 'leaf', 9, ['d0f58a', '62b84a'], 1.2, (14, 26), (1.4, 2.1), -14, drag=2, spin=(-160, 160)), rise('Glints', 'flare', 7, ['ffffff', 'fff0a0'], .9)]
    FX['VFX_Tears'] = [puffs(['c4cee4', '56628a'], 8, 5, (5, 9), (1, 1.5), 'Cloud', at=(0, 5, 0)), E('Rain', 'drop', 26, (.6, .95), [(0, 1.2), (.9, 1.2), (1, 0)], ['c8e6ff', '5a9ae0'], [(0, 0), (1, 0)], (0, 2), (20, 20), (0, -22, 0), z=.8, at=(0, 5, 0), box=(9, 2, 6)), E('Broken', 'heart', 1, (1.2, 1.2), [(0, .5), (.12, 5.4), (.2, 4.4), (.8, 4.4), (1, 0)], ['a8b8d8', '6a7aa8'], [(0, 0), (1, 0)], (2, 2), rot=(-14, -14), z=2, at=(0, 2, 0))]
    FX['VFX_Shock'] = [flash('c8b4ff', 11), *star_pop('8a5ae0', 9, .3), E('Swirl', 'swirl', 1, (.7, .7), [(0, 2), (.3, 10), (1, 12)], ['e8dcff', '7a4fd0'], FADE, spin=(260, 260), z=.2), toss('Marks', 'alert', 6, ['ffffff', 'ffe25a'], 1.9, (15, 23), (.7, 1), -14, (70, 70), spin=(-30, 30)), puffs(['5a4a78', '2a2240'], 6, 4.6, (8, 14), (.8, 1.2))]
    FX['VFX_Anger'] = [flash('ff9a8a', 9), *star_pop('ff4a3c', 8, .26), rise('Marks', 'anger', 6, ['ffb0a0', 'e8343c'], 2, (4, 8), (.8, 1.2), box=(7, 3, 5)), puffs(['ffffff', 'e0c8c8'], 6, 3, (16, 24), (.4, .7), 'Steam'), rise('Bolts', 'bolt', 5, 'ffc42e', 1.6, (6, 12), (.5, .8))]
    FX['VFX_Sparkle'] = [flash('dff4ff', 13), E('Halo', 'ring', 2, (.7, .9), [(0, 2), (.5, 13), (1, 16)], ['ffffff', '9fdcff'], FADE, z=.2, bright=1.5), rise('Flares', 'flare', 14, ['ffffff', 'ffe9a0'], 1.9, (3, 9), (.8, 1.5), box=(11, 7, 8)), rise('Stars', 'star', 7, ['ffffff', '8fd8ff'], 1.2, (6, 12), (1, 1.6), box=(9, 3, 7)), E('Rays', 'burst', 1, (.6, .6), [(0, 4), (.5, 13), (1, 14)], 'fff3c8', [(0, .5), (.5, .65), (1, 1)], spin=(40, 40), z=-.4, le=.4)]
    FX['VFX_Electric'] = [flash('b4f6ff', 12), *star_pop('3fd8ff', 8, .2), toss('Bolts', 'bolt', 12, ['ffffff', '5fe8ff'], 1.9, (20, 38), (.3, .55), 0, ALL, drag=4), ring('8ff0ff', 14, .3, False), streaks('ff6fe0', 10, (45, 70), 3), puffs(['4a5a88', '232a48'], 5, 4, (8, 14), (.7, 1.1))]
    FX['VFX_FoodSplat'] = [E('Splat', 'splat', 1, (.6, .6), [(0, 2), (.18, 8), (1, 7)], ['fff8ec', 'ffe0c8'], [(0, 0), (.6, 0), (1, 1)], (1, 3), rot=(0, 360), z=1), toss('Cream', 'splat', 14, ['ffffff', 'ffe4d0'], 1.4, (20, 36), (.8, 1.2), -56), toss('Crumbs', 'debris', 14, ['e8b878', 'a86a3c'], .8, (20, 38), (.8, 1.3), -60), toss('Berries', 'debris', 6, ['ff8a9a', 'd8324a'], .9, (18, 32), (.9, 1.3), -56)]
    FX['VFX_Dizzy'] = [flash('fff0b8', 8), *star_pop('ffd84a', 7, .24), toss('Stars', 'star', 8, ['ffffff', 'ffd84a'], 1.5, (12, 18), (.9, 1.3), -10, (80, 80)), E('Swirl', 'swirl', 2, (.9, 1.1), [(0, .5), (.25, 3), (1, 3)], ['ffffff', 'ffc42e'], FADE, (4, 6), (60, 10), spin=(300, 400), z=1.4, at=(0, 2.5, 0)), puffs(['fff6e6', 'c9bfd6'], 6, 3.6, (12, 18), (.5, .8))]
    FX['VFX_UpRain'] = [ring('bfe8ff', 14, .5), E('Rain', 'drop', 26, (.9, 1.4), [(0, .9), (.9, .9), (1, 0)], ['dff6ff', '5ab4f0'], [(0, 0), (1, 0)], (12, 20), (6, 6), (0, 8, 0), rot=(0, 0), z=.8, box=(10, 1, 10)), rise('Bubbles', 'ring', 8, 'dff6ff', 1.2, (6, 12))]
    FX['VFX_Firework'] = [flash(CREAM, 18), *[E('Trails%d' % i, 'streak', 14, (.6, .9), [(0, 4.5), (1, .6)], [W, c], [(0, 0), (.7, 0), (1, 1)], (34, 46), ALL, (0, -8, 0), 2.2, along=True, bright=3, z=.5, delay=i * .1) for i, c in enumerate(('ff5a8a', '4fc3ff', 'ffd84a'))], toss('Stars', 'star', 14, [W, GOLD], 1.4, (22, 40), (1, 1.6), -12, ALL, drag=2.4), toss('Glints', 'flare', 12, W, 1.3, (10, 30), (.7, 1.6), -6, ALL, drag=2), ring('ffe9a0', 22, .5, False)]
    # the big ones for the announced moments
    FX['VFX_DustWave'] = [flash('fff0d0', 12), ring('fff6e6', 34, .55), ring('d8c4a4', 26, .75, delay=.08), puffs(['f6ead4', 'b8a48c'], 16, 6, (26, 40), (.9, 1.5), 'Skirt', spread=(90, 8)), puffs(['d8c8b0', '8a7a6c'], 6, 7, (6, 12), (1.2, 1.9), 'Hang'), toss('Rocks', 'debris', 12, ['a89c90', '5a5058'], 1.3, (28, 46), (.9, 1.4), -80)]
    FX['VFX_BrickBurst'] = [flash('fff0c0', 14), *star_pop('ffb04a', 11, .22), streaks('fff0c8', 14, (60, 95), 4.5), toss('Bricks', 'debris', 18, ['e0785a', '9c4030'], 1.7, (30, 58), (1.1, 1.7), -72, (70, 70)), toss('Chips', 'debris', 16, ['f4e4c4', 'b89a78'], .8, (24, 60), (.9, 1.5), -60, (80, 80)), puffs(['f0e0c8', '8a7468'], 13, 6.5, (16, 30), (1, 1.7)), ring('ffe8c0', 22, .4, False)]
    FX['VFX_Roar'] = [ring('ffffff', 12, .45, False), ring('ffe0a0', 18, .5, False, delay=.12), ring('ff9a6a', 24, .55, False, delay=.24), ring('ffffff', 28, .6, False, delay=.36), streaks('ffffff', 12, (44, 70), 5), toss('Marks', 'alert', 4, ['ffffff', 'ff6a4a'], 2.2, (12, 20), (.7, 1), -10, (60, 60), spin=(-30, 30))]
    FX['VFX_MoneyRain'] = [flash('d8ffd0', 9), toss('Bills', 'confetti', 26, ['c8f8b8', '4fae5a'], 1.4, (16, 34), (2.2, 3.2), -9, (100, 100), drag=2.6, spin=(-260, 260)), toss('Coins', 'coin', 14, ['fff0a8', 'ffc42e'], 1.2, (16, 34), (1.4, 2.2), -44, (90, 90)), rise('Glints', 'flare', 9, ['ffffff', 'ffe9a0'], 1.6, (1, 6), (.7, 1.6), box=(16, 8, 16))]
    FX['VFX_IceBurst'] = [flash('dff4ff', 14), *star_pop('8fd8ff', 9, .22), toss('Shards', 'debris', 20, ['ffffff', '8fd0f4'], 1.5, (30, 56), (1, 1.6), -70, (75, 75)), toss('Glints', 'flare', 10, ['ffffff', 'bfe8ff'], 1.4, (14, 30), (.5, .9), -10, ALL), puffs(['ffffff', 'cfe6f6'], 12, 5.5, (14, 26), (1, 1.6), 'Frost'), ring('dff4ff', 22, .45)]
    FX['VFX_SandBurst'] = [ring('fff0c8', 28, .5), puffs(['f8e0a8', 'c89a58'], 18, 6, (24, 40), (.9, 1.6), 'Sand', spread=(80, 80)), toss('Grains', 'debris', 24, ['ffe8b0', 'c89048'], .7, (30, 60), (.9, 1.5), -66, (50, 50)), puffs(['d8b070', '8a6238'], 6, 7, (8, 16), (1.2, 1.9), 'Dark')]
    # always running in the city, a handful of particles each
    A = lambda name, tex, rate, **k: E(name, tex, 0, rate=rate, **k)
    FX['AMB_Chimney'] = [A('Smoke', 'puff', 1.6, life=(3, 4.5), size=[(0, 1.2), (1, 4.5)], col=['e8e4ee', 'a8a8bc'], tr=[(0, .2), (.6, .5), (1, 1)], speed=(2.5, 4), spread=(8, 8), acc=(.8, .3, 0), rot=(0, 360), spin=(-15, 15), li=.8)]
    FX['AMB_Steam'] = [A('Steam', 'puff', 3, life=(1.6, 2.4), size=[(0, 1), (1, 4)], col='f4f8ff', tr=[(0, .35), (.5, .6), (1, 1)], speed=(4, 6), spread=(10, 10), rot=(0, 360), spin=(-20, 20), li=.8)]
    FX['AMB_Leaves'] = [A('Leaves', 'leaf', 1.5, life=(4, 6), size=[(0, 0), (.1, .6), (.9, .6), (1, 0)], col='8fd05a', tr=[(0, 0), (1, 0)], speed=(1, 2), spread=ALL, acc=(.6, -.7, .2), drag=1, rot=(0, 360), spin=(-90, 90), box=(8, 1, 8), li=.8)]
    FX['AMB_Petals'] = [A('Petals', 'petal', 1.8, life=(4, 6), size=[(0, 0), (.1, .55), (.9, .55), (1, 0)], col='ffc2d8', tr=[(0, 0), (1, 0)], speed=(1, 2), spread=ALL, acc=(.6, -.7, .2), drag=1, rot=(0, 360), spin=(-90, 90), box=(8, 1, 8), li=.8)]
    FX['AMB_Fireflies'] = [A('Flies', 'glow', 3, life=(3, 5), size=[(0, 0), (.2, .8), (.5, .4), (.75, .8), (1, 0)], col='d8ff7a', tr=[(0, 0), (1, 0)], speed=(.5, 1.6), spread=ALL, le=1, bright=3, box=(14, 5, 14))]
    FX['AMB_Embers'] = [A('Embers', 'debris', 5, life=(2, 3.5), size=[(0, .6), (1, .1)], col=['fff0a0', 'ff7a2c', '8a2418'], tr=[(0, 0), (1, 0)], speed=(6, 11), spread=(20, 20), acc=(.6, 1, 0), rot=(0, 360), spin=(-120, 120), bright=3, box=(8, 1, 8)), A('Smoke', 'puff', 1.5, life=(4, 6), size=[(0, 4), (1, 12)], col=['8a5a58', '4a4050'], tr=[(0, .3), (.6, .5), (1, 1)], speed=(5, 7), spread=(8, 8), rot=(0, 360), spin=(-12, 12), li=.6)]
    FX['AMB_Portal'] = [A('Swirl', 'swirl', 1, life=(3, 3), size=[(0, 6), (1, 13)], col=['ffffff', 'b89aff'], tr=[(0, 1), (.3, .35), (1, 1)], spin=(70, 70), le=.4, bright=1.5), A('Motes', 'star', 4, life=(1.4, 2.2), size=[(0, 0), (.2, .7), (1, 0)], col=['ffffff', '9ae8ff'], tr=[(0, 0), (1, 0)], speed=(2, 5), spread=ALL, rot=(0, 360), spin=(-60, 60), box=(8, 9, 1))]
    FX['AMB_WifiSpot'] = [A('Arrows', 'arrow', 1.6, life=(1.6, 2.2), size=[(0, 0), (.2, 1), (.8, 1), (1, 0)], col=['fff3c8', GOLD], tr=[(0, 0), (1, 0)], speed=(3, 4.5), box=(5, 1, 5)), A('Pulse', 'ring', .6, life=(1.6, 1.6), size=[(0, 5), (1, 13)], col=GOLD, tr=[(0, .1), (.6, .5), (1, 1)], speed=(.01, .01), flat=True)]

    fxsoft.effects(FX, E, flash, ring, streaks, puffs, toss, rise, confetti, W)


# which effect each ending gets (A, B)
MOMENTS = dict(UfoAbduction='Hearts Electric', WallPunch='Confetti BrickBurst', HouseLiftoff='Firework DustWave', MeteorStrike='Sparkle Shock', TRexShopping='Coins Crash', GiantBaby='Hearts Anger', TornadoCow='Hearts Shock', KrakenAttack='Splash Splash', SharkBite='Hearts FoodSplat', ColossusWades='Sparkle Shock', ApeVsHelicopter='Hearts Roar', HeroThroughWall='Slam BrickBurst', AnvilDrop='Confetti Dizzy', HouseStandsUp='Notes Shock', MechThrowsCar='Sparkle Electric', SeaSerpent='Splash Roar', YetiSkiLift='Hearts IceBurst', SnowballDoom='IceBurst IceBurst', SandwormGulp='SandBurst SandBurst', RocketSideways='Firework Fire', SnowmanRevenge='IceBurst Dizzy', IceFishingSurprise='Confetti Splash', CactusHug='Dizzy Hearts', BuriedTreasure='Coins Stink', SandCastleWave='Tears Confetti', CrabChase='Dizzy Dizzy', PlaneCatch='Confetti Roar', CatZilla='Hearts Anger', KaijuDuck='Hearts Roar', MoneyTornado='MoneyRain MoneyRain', ToiletGeyser='Confetti Splash', StatueAlive='CameraFlash Notes', SkeletonRave='Notes Dizzy', CannonWall='Confetti Fire', GumBubble='Hearts Slime', TrollSkate='Firework Crash', MammothIce='Hearts Roar', PenguinHeist='Hearts IceBurst', GrandmaJet='Hearts SandBurst', BabyMech='Hearts Electric', SharkJump='Confetti Crash', RocketChair='Confetti Firework', ExamPass='Confetti Dizzy', StreetDance='Confetti Dizzy', HornScare='Shock Feathers', OldSongDance='Hearts Notes', LedgeCat='Hearts Shock', JanitorPiano='Notes Sparkle', TwoCoffees='Hearts Tears', VillainHelps='Hearts Tears', PigeonStorm='Feathers Feathers', BrokenBus='Confetti Crash', BananaSlip='Dizzy Dizzy', GoosePhotobomb='Feathers Feathers', RabbitShow='Sparkle Dizzy', IceCreamKarma='FoodSplat FoodSplat', SlimeSneeze='Slime Slime', WrongWave='Dizzy Hearts', WrongStatue='Dizzy Confetti', BinBagSplit='Stink Slime', HatDog='Confetti Dizzy', RetiredHero='Sparkle Hearts', FallingTray='Sparkle Crash', BridgeClash='Fire Electric', PianoRope='Slam Sparkle', UpwardRain='Splash UpRain', BrakesGone='Slam Crash', SoldierHome='Hearts Hearts', Treehouse='Petals Crash', CopySteps='Shock Shock', ParkingFight='Anger Crash', HarborRainbow='Sparkle Petals', VendingJackpot='Coins Crash', IceCreamTruck='Notes Hearts', MonsterReunion='Hearts Hearts', LostBalloon='Tears Hearts', MeltedSculpture='Splash Confetti', NeonBlockParty='Notes Electric', FrozenMascot='Dizzy Dizzy', PeekingPumpkin='Shock Hearts', ArcadeChampion='Confetti Tears', UfoHello='Hearts Electric', RobotWrongGuest='Confetti Dizzy', FireworkShow='Firework Firework', SeagullMob='Feathers Anger', LiveMicFail='Dizzy Notes', SewerBurp='Stink Stink', ElevatorDrones='Sparkle Shock', WindowCleaner='Splash Dizzy', DominoRun='Confetti Slam', PuppyParade='Hearts Hearts', ChessRage='Anger Hearts', PieContest='FoodSplat FoodSplat', KnightAtTheATM='Coins Dizzy', FirstSprout='Petals Petals', LotteryWin='Coins Tears', SkyWhale='Sparkle Splash', FirstFlight='Slam Hearts', UmbrellaShare='Hearts Splash', FlashMob='Confetti Notes', HeroLanding='Slam Slam', UmbrellaTakeoff='Petals Dizzy', RaccoonCake='FoodSplat FoodSplat', SeagullSandwich='Feathers Feathers', HeroRevolvingDoor='Sparkle Dizzy', StreetProposal='Hearts Shock', RobotPortal='Electric Tears')


# ------------------------------------------------------------------ rbxmx
def attrs(d): return base64.b64encode(struct.pack('<I', len(d)) + b''.join(struct.pack('<I', len(k)) + k.encode() + b'\x06' + struct.pack('<d', v) for k, v in sorted(d.items()))).decode()
def seq(s): return ' '.join('%g %g 0' % p for p in s) + ' '
def emitter(e, i):
    own = e['tex'] in IDS; url = 'rbxassetid://%s' % IDS[e['tex']] if own else B + STAND.get(e['tex'], 'explosion01_implosion_main') + '.dds'; g = GRID.get(e['tex']) if own else None
    f = lambda n, v: '<float name="%s">%g</float>' % (n, v); t = lambda n, v: '<token name="%s">%d</token>' % (n, v); rng = lambda n, v: '<NumberRange name="%s">%g %g </NumberRange>' % (n, *v)
    a = {'EmitCount': e['n'], 'EmitDelay': e['delay']} if e['n'] else {}
    p = ['<string name="Name">%s</string>' % e['name'], '<Content name="Texture"><url>%s</url></Content>' % url, '<NumberSequence name="Size">%s</NumberSequence>' % seq(e['size']), '<NumberSequence name="Transparency">%s</NumberSequence>' % seq(e['tr']),
         '<ColorSequence name="Color">%s </ColorSequence>' % ' '.join('%g %.4g %.4g %.4g 0' % (q, *[c / 255 for c in rgb(h)]) for q, h in e['col']), rng('Lifetime', e['life']), rng('Speed', e['speed']), rng('Rotation', e['rot']), rng('RotSpeed', e['spin']),
         '<Vector2 name="SpreadAngle"><X>%g</X><Y>%g</Y></Vector2>' % e['spread'], '<Vector3 name="Acceleration"><X>%g</X><Y>%g</Y><Z>%g</Z></Vector3>' % e['acc'], f('Drag', e['drag']), f('LightEmission', e['le']), f('LightInfluence', e['li']), f('Brightness', e['bright']), f('ZOffset', e['z']), f('Rate', e['rate'] or 10),
         t('EmissionDirection', 1), t('Orientation', 3 if e['flat'] else 2 if e['along'] else 0), '<bool name="Enabled">%s</bool>' % ('false' if e['n'] else 'true')]
    if g: p += [t('FlipbookLayout', g[0]), t('FlipbookMode', g[1])] + (['<bool name="FlipbookStartRandom">true</bool>', rng('FlipbookFramerate', (0, 0))] if g[1] == 0 else [])
    if a: p.append('<BinaryString name="AttributesSerialize">%s</BinaryString>' % attrs(a))
    return '<Item class="ParticleEmitter" referent="E%d"><Properties>%s</Properties></Item>' % (i, ''.join(p))
def holder(name, cls, pos, size, inner, ref):
    cf = '<CoordinateFrame name="CFrame"><X>%g</X><Y>%g</Y><Z>%g</Z><R00>1</R00><R01>0</R01><R02>0</R02><R10>0</R10><R11>1</R11><R12>0</R12><R20>0</R20><R21>0</R21><R22>1</R22></CoordinateFrame>' % pos
    ex = '<bool name="Anchored">true</bool><bool name="CanCollide">false</bool><bool name="CanTouch">false</bool><bool name="CanQuery">false</bool><bool name="CastShadow">false</bool><float name="Transparency">1</float><Vector3 name="size"><X>%g</X><Y>%g</Y><Z>%g</Z></Vector3>' % size
    return '<Item class="Part" referent="%s"><Properties><string name="Name">%s</string>%s%s</Properties>%s</Item>' % (ref, name, cf, ex, inner)
def write():
    for name, es in FX.items():
        groups = {}
        for e in es: groups.setdefault((e['at'], e['box'] or (1, 1, 1)), []).append(e)
        i = 0; parts = []
        for g, ((at, box), items) in enumerate(groups.items()):
            inner = ''
            for e in items: inner += emitter(e, i); i += 1
            parts.append(holder('Emit%d' % g, 'Part', at, box, inner, 'P%d' % g))
        root = holder('Root', 'Part', (0, 0, 0), (1, 1, 1), '', 'R')
        open(os.path.join(OUT, name + '.rbxmx'), 'w', encoding='utf8', newline='\n').write('<roblox version="4"><Item class="Model" referent="M"><Properties><string name="Name">%s</string><Ref name="PrimaryPart">R</Ref></Properties>%s%s</Item></roblox>\n' % (name, root, ''.join(parts)))
    L = ['-- Generated by assets/source/voxel/vfx.py. The effect each ending of a moment plays on top of VFX_Payoff.', 'return {'] + ['\t%s = { A = "VFX_%s", B = "VFX_%s" },' % (k, *v.split()) for k, v in sorted(MOMENTS.items())] + ['}', '']
    open(os.path.join(OUT, 'MomentEffects.luau'), 'w', encoding='utf8', newline='\n').write('\n'.join(L))


# ------------------------------------------------------------------ preview: the same numbers played by a small particle simulator
def lerp(s, t):
    for (a, u), (b, v) in zip(s, s[1:]):
        if t <= b: k = (t - a) / max(b - a, 1e-6); return tuple(p + (q - p) * k for p, q in zip(u, v)) if isinstance(u, tuple) else u + (v - u) * k
    return s[-1][1]
SPR = {}
def sprite(tex, frame):
    if (tex, frame) not in SPR:
        im = Image.open(os.path.join(TEX, tex + '.png')).convert('RGBA'); g = {'puff': 4, 'confetti': 2, 'debris': 2}.get(tex, 1); c = im.width // g; SPR[tex, frame] = im.crop((frame % g * c, frame // g * c, (frame % g + 1) * c, (frame // g + 1) * c))
    return SPR[tex, frame]
def shot(es, T, W_=300, H=300, k=11):
    y = np.linspace(0, 1, H)[:, None, None]; bg = np.where(y < .72, np.array([134, 160, 190]) * (1 - .1 * y), np.array([196, 196, 190]) * 1.0) * np.ones((H, W_, 1)); cv = Image.fromarray(bg.astype('uint8')).convert('RGB'); todo = []
    for j, e in enumerate(es):
        R = random.Random(j * 97 + 3); D = random.Random(j + 11); births = [e['delay']] * e['n'] if e['n'] else [i / e['rate'] - 6 + T for i in range(int(6 * e['rate']) + 1)]
        for b in births:
            L = R.uniform(*e['life']); sp = R.uniform(*e['speed']); a1, a2 = (math.radians(R.uniform(-s, s)) for s in e['spread']); ro = R.uniform(*e['rot']); sn = R.uniform(*e['spin']); fr = R.randrange(4); bx = [R.uniform(-.5, .5) * q for q in (e['box'] or (0, 0, 0))]; t = T - b
            if not 0 <= t < L: continue
            d = (math.sin(a1), math.cos(a1) * math.cos(a2), math.sin(a2) * math.cos(a1)); kd = e['drag'] * .693; m = (1 - math.exp(-kd * t)) / kd if kd else t
            p = [e['at'][i] + bx[i] + d[i] * sp * m + .5 * e['acc'][i] * (t * t if not kd else t * m) for i in range(3)]; v = [d[i] * sp * math.exp(-kd * t) + e['acc'][i] * t for i in range(3)]; u = t / L; s = lerp(e['size'], u) * k
            if s < 1.5: continue
            c = lerp([(q, tuple(float(z) for z in rgb(h))) for q, h in e['col']], u); al = 1 - min(1, lerp(e['tr'], u)); ang = ro + sn * t
            if e['along']: ang = math.degrees(math.atan2(-(v[0] + .3 * v[2]), v[1]))
            todo.append((e['z'], W_ / 2 + (p[0] + .3 * p[2]) * k, H * .62 - (p[1] + .18 * p[2]) * k, s, c, al, ang, sprite(e['tex'], min(15, int(u * 16)) if e['tex'] == 'puff' else fr if e['tex'] in GRID else 0), e))
    base = np.asarray(cv).astype(float)
    for z, x, y0, s, c, al, ang, im, e in sorted(todo, key=lambda q: q[0]):
        n = max(2, int(s)); q = im.resize((n, n), Image.BILINEAR).rotate(ang, expand=True, resample=Image.BILINEAR)
        if e['flat']: q = q.resize((q.width, max(1, int(q.height * .36))))
        A = np.asarray(q).astype(float) / 255; X, Y = int(x - q.width / 2), int(y0 - q.height / 2); x0, x1, ya, yb = max(0, X), min(W_, X + q.width), max(0, Y), min(H, Y + q.height)
        if x0 >= x1 or ya >= yb: continue
        A = A[ya - Y:yb - Y, x0 - X:x1 - X]; a = A[..., 3:] * al; src = A[..., :3] * np.array(c) * min(1.6, 1 + .1 * e['bright']); D_ = base[ya:yb, x0:x1]; D_[:] = np.minimum(255, D_ * (1 - a * (1 - e['le'])) + src * a)
    return Image.fromarray(base.astype('uint8'))
def preview(names, file, times=(.05, .15, .35, .7, 1.1)):
    from PIL import ImageFont
    F = ImageFont.truetype('arialbd.ttf', 20); im = Image.new('RGB', (len(times) * 304, len(names) * 304), 'white')
    for r, n in enumerate(names):
        for c, t in enumerate(times): im.paste(shot(FX[n], t), (c * 304, r * 304))
        ImageDraw.Draw(im).text((8, r * 304 + 8), n.split('_')[-1], 'white', F, stroke_width=2, stroke_fill='black')
    im.save(file)


if __name__ == '__main__':
    textures(); effects(); write(); print(len(FX), 'effects', sum(len(v) for v in FX.values()), 'emitters', len(MOMENTS), 'moments; most particles', max((sum(e['n'] for e in v), k) for k, v in FX.items()))
    import moments; M = set(moments.load()); print('missing', M - set(MOMENTS), 'unknown', set(MOMENTS) - M, {x for v in MOMENTS.values() for x in v.split() if 'VFX_' + x not in FX})
    if 'soft' in sys.argv: [preview(fxsoft.SHOW[i:i + 8], os.path.join(HERE, 'out', 'vs%d.png' % (i // 8))) for i in range(0, len(fxsoft.SHOW), 8)]
    if 'preview' in sys.argv:
        N = [n for n in FX if n[:3] == 'VFX']; [preview(N[i:i + 6], os.path.join(HERE, 'out', 'v%d.png' % (i // 6))) for i in range(0, len(N), 6)]; preview([n for n in FX if n[:3] == 'AMB'], os.path.join(HERE, 'out', 'va.png'), (0, .5, 1))
        im = Image.new('RGB', (1040, 392), (110, 120, 140)); names = sorted(f[:-4] for f in os.listdir(TEX) if f.endswith('.png') and f != 'stud_diffuse.png')
        for i, n in enumerate(names): q = Image.open(os.path.join(TEX, n + '.png')).resize((124, 124), Image.NEAREST); im.paste(q, (i % 8 * 130 + 3, i // 8 * 130 + 3), q)
        im.save(os.path.join(HERE, 'out', 'vt.png')); print(len(names), 'textures')
