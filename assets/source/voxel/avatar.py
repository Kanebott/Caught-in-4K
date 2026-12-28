"""People in the Roblox avatar look: smooth block bodies from assets/source/mesh with real clothes, faces and hair. Same joints and calls as the old voxel people, so every clip still fits.
Body: hip 1.6, neck 3.2, head top 4.24, arms at x +-1.2, legs at x +-.4. K = size of a grown-up in the city (about 5.2 studs)."""
import json, os, zlib
from kit import Model, shade, HERE
INFO = json.load(open(os.path.join(HERE, '..', 'mesh', 'meshes.json')))
INK, WHITE, GOLD = '1c1a22', 'ffffff', 'ffcf3d'; K = 1.16
FACES = ['happy-smile', 'happy-grin', 'happy-open', 'happy-lash', 'worry-open', 'worry-sad', 'worry-smile', 'worry-wow', 'wow-open', 'wow-wow', 'sly-grin', 'sly-smile', 'angry-open', 'angry-grit', 'angry-grin', 'happy-grit',
         'cool-smile', 'freckle-smile', 'wink-grin', 'cat-smile', 'sleepy-smile', 'lash-grin', 'lash-wow', 'plain-none']      # same order as paint.py
SWAP = {'happy-wow': 'wow-wow', 'wow-smile': 'happy-smile', 'wow-grin': 'happy-open', 'sly-open': 'sly-grin', 'worry-grit': 'happy-grit', 'worry-grin': 'worry-open', 'angry-smile': 'sly-smile', 'happy-sad': 'worry-sad'}
LASH = {'happy-smile': 'happy-lash', 'happy-grin': 'lash-grin', 'happy-open': 'lash-grin', 'wow-wow': 'lash-wow', 'wow-open': 'lash-wow'}
SOFT = {'long', 'pony', 'bun', 'wavy', 'bob', 'braids'}


def put(M, mesh, col, on, tex=None, side=1, dx=0, dy=0, dz=0, scale=(1, 1, 1), slot=None, mat='S'):
    """one mesh part; side -1 = same mesh on the left. On the torso it grows with the build of the person."""
    q = INFO['Av_' + mesh]; w = getattr(M, 'w', 1) if on in ('Torso', 'Cape', 'Cape2') else 1; c = [q['c'][0] * side * w + dx, q['c'][1] + dy, q['c'][2] * (1 + (w - 1) * .6) + dz]; s = [q['s'][0] * scale[0] * w, q['s'][1] * scale[1], q['s'][2] * scale[2] * (1 + (w - 1) * .6)]
    M._add(c, s, [[1, 0, 0], [0, 1, 0], [0, 0, 1]], col, on, mat, 'mesh', 0); p = M.parts[-1]; p['mesh'] = 'Av_' + mesh; p['tex'] = tex
    if slot: M.slot.setdefault(slot, []).append(p)
    return p
def pair(M, mesh, col, on, **k):
    """right and left, '%' in the joint name becomes R / L"""
    for s, n in ((1, 'R'), (-1, 'L')): put(M, mesh, col, on.replace('%', n), side=s, dx=(M.ax - 1.2) * s if on[0] in 'AF' else 0, **k)


def person(name, skin='ffcfa0', shirt='2f7de0', pants='3a3f4d', shoes='2a1d1a', sleeve=None, short=False, skirt=None, glove=None, buff=1.0, bones=(), plain=False, top=None, low=None, boots=False):
    M = Model(name); M.whole = .0003; M.smooth = True; M.slot = {}; M.skin = skin; M.shirt = shirt; M.w = w = 1 + (buff - 1) * .7; M.aw = .8 * w; M.ax = ax = .8 * w + .4; M.hat = False; M.style = None; n0 = zlib.crc32(name.encode()); M.K = K
    M.bone('Hip', (0, 1.6, 0)); M.bone('Torso', (0, 1.65, 0), 'Hip'); M.bone('Head', (0, 3.2, 0), 'Torso')
    for s, n in ((1, 'R'), (-1, 'L')): M.bone('Arm' + n, (ax * s, 2.95, 0), 'Torso'); M.bone('Fore' + n, (ax * s, 2.38, 0), 'Arm' + n); M.bone('Leg' + n, (.4 * s, 1.6, 0), 'Hip'); M.bone('Shin' + n, (.4 * s, .90, 0), 'Leg' + n)
    top = 'Top_' + (top or ('Hero' if plain else 'Tee' if short else ('Shirt', 'Tee', 'Knit', 'Flannel', 'Track')[n0 % 5])); M.short = short = short or top == 'Top_Tee' and not sleeve; low = 'Low_' + (low or ('Slacks' if plain else ('Jeans', 'Slacks', 'Cargo', 'Jeans', 'Ripped')[n0 // 7 % 5])); sl = sleeve or shirt
    legs = skin if skirt else pants; lt = None if skirt else low; bare = low == 'Low_Shorts' and not skirt
    put(M, 'Torso', shirt, 'Torso', top, slot='top'); put(M, 'Hip', skirt or pants, 'Hip', low, slot='low'); put(M, 'Head%d' % 0, skin, 'Head', None, slot='head')
    pair(M, 'ArmU', sl, 'Arm%', tex=top, slot='sleeve'); [put(M, 'Joint', skin if short else sl, 'Fore' + n, dx=ax * s, dy=2.40, slot='elbow') for s, n in ((1, 'R'), (-1, 'L'))]; pair(M, 'ArmL', skin if short else sl, 'Fore%', tex=None if short else top, slot='cuff'); [put(M, 'Hand' + ('' if s > 0 else 'L'), glove or skin, 'Fore' + n, dx=(ax - 1.2) * s) for s, n in ((1, 'R'), (-1, 'L'))]
    pair(M, 'LegU', legs, 'Leg%', tex=lt, slot='low'); [put(M, 'Joint', skin if bare else legs, 'Shin' + n, dx=.4 * s, dy=.92, slot='knee') for s, n in ((1, 'R'), (-1, 'L'))]; pair(M, 'LegL', skin if bare else legs, 'Shin%', tex=None if bare else lt, slot='shin')
    if boots: pair(M, 'Boot', shoes, 'Shin%')
    else: pair(M, 'Shoe', shoes, 'Shin%')
    pair(M, 'Sole', WHITE if shoes not in (WHITE, 'fbfbf6') else 'c9ced8', 'Shin%') if not plain else pair(M, 'Sole', shade(shoes, .6), 'Shin%')
    return M


# ------------------------------------------------------------------ clothes
def top(M, kind, col=None, short=None):
    for q in ('top', 'sleeve', 'cuff'):
        for p in M.slot.get(q, []):
            if q == 'cuff' and M.short and not (short is False): continue
            p['tex'] = 'Top_' + kind; p['col'] = col or p['col']
    if short is False or not M.short:
        for q in ('cuff', 'elbow'):
            for p in M.slot[q]: p['col'] = col or M.shirt; p['tex'] = 'Top_' + kind if q == 'cuff' else None
        M.short = False
        if kind in ('Varsity', 'Vest'): [p.update(col='f3ead6' if kind == 'Varsity' else 'f6f7fa') for p in M.slot['elbow']]
    if short:
        for p in M.slot['cuff'] + M.slot['elbow']: p['col'] = M.skin; p['tex'] = None
        M.short = True
    if kind in ('Overall', 'HiVis', 'Chef', 'Uniform') and M.slot['low'][0]['tex'] == 'Low_Ripped': low(M, 'Jeans')
    return M
def low(M, kind):
    for p in M.slot['low'] + M.slot['shin']:
        if p['tex']: p['tex'] = 'Low_' + kind
    if kind == 'Shorts':
        for p in M.slot['shin'] + M.slot['knee']: p['tex'] = None; p['col'] = M.skin
def wears(kind, col=None, short=None): return lambda M: top(M, kind, col, short)
def legs(kind): return lambda M: low(M, kind)
def stripes(c=WHITE, n=3): return lambda M: top(M, 'Stripe', short=True)
def badge(c=WHITE, x=0): return lambda M: top(M, 'Star' if zlib.crc32(M.name.encode()) % 2 else 'Number', short=True)
def hoodie(c): return lambda M: (top(M, 'Hoodie', c, False), put(M, 'Hood', shade(c, .94), 'Torso', 'Cloth'))
def ziphood(c): return lambda M: (top(M, 'ZipHood', c, False), put(M, 'Hood', shade(c, .94), 'Torso', 'Cloth'))
def coat(c, inner=None):
    """long open coat over whatever is under it"""
    def d(M): sleeves(M, c); put(M, 'Jacket', c, 'Torso', 'Cloth'); put(M, 'CoatTail', c, 'Hip', 'Cloth')
    return d
def jacket(c): return lambda M: (sleeves(M, c), put(M, 'Jacket', c, 'Torso', 'Cloth'))
def sleeves(M, c, kind='Suit'):
    for q in ('sleeve', 'cuff', 'elbow'):
        for p in M.slot[q]: p['col'] = c; p['tex'] = None if q == 'elbow' else 'Top_Knit' if kind == 'Knit' else 'Top_Tee'
    M.short = False
def apron(c, c2=None): return lambda M: put(M, 'Apron', c, 'Torso', None)
def dress(c, c2=WHITE, y=None): return lambda M: (top(M, 'Blouse', c), put(M, 'LongSkirt' if y else 'Skirt', c, 'Hip', 'Cloth'), None if y else put(M, 'Trim', c2, 'Hip'))
def pack(c): return lambda M: (put(M, 'Backpack', c, 'Torso', None), put(M, 'Straps', shade(c, .66), 'Torso', None))
def scarf(c): return lambda M: put(M, 'Scarf', c, 'Torso', 'Cloth')
def tie(M, c): low(M, 'Slacks'); top(M, 'Shirt', short=False); put(M, 'Collar', M.shirt, 'Torso'); put(M, 'Tie', c, 'Torso')
def bow(c): return lambda M: put(M, 'Bow', c, 'Torso')
def lapels(M, c, inner=WHITE): low(M, 'Slacks'); top(M, 'Suit', c, False)
def belt(M, c='6b4226', b=GOLD): put(M, 'Belt', c, 'Hip'); put(M, 'Buckle', b, 'Hip')
def pants_over(c): return lambda M: ([p.update(col=c) for p in M.slot['low'][:1]], belt(M, shade(c, .7)))
def chest(c, r=.44): return lambda M: put(M, 'Star', c, 'Torso', dz=-.03)
def cape(c, c2=None): return lambda M: (M.bone('Cape', (0, 3.2, .46), 'Torso'), put(M, 'CapeFull', c, 'Cape', 'Cloth'), put(M, 'CapeCollar', c2 or shade(c, .85), 'Torso'))
def bangles(c): return lambda M: pair(M, 'Bangle', c, 'Fore%')
def suspenders(c): return lambda M: put(M, 'Suspenders', c, 'Torso')


# ------------------------------------------------------------------ head
def face(M, brow=None, mood='happy', mouth='smile', blush=True, eye=INK, nose=None):
    n = mood + '-' + mouth; n = SWAP.get(n, n); n = LASH.get(n, n) if M.style in SOFT and getattr(M, 'lash', True) else n
    if n == 'happy-smile': n = ('happy-smile', 'freckle-smile', 'happy-smile', 'cool-smile')[zlib.crc32(M.name.encode()) % 4]
    i = FACES.index(n); p = M.slot['head'][0]; p['mesh'] = 'Av_Head%d' % (i % 4); p['tex'] = 'Face_%d' % (i // 4); M.face = n
HAIR = dict(short='Short', side='Side', long='Long', pony='Pony', bun='Bun', spiky='Spiky', curly='Curly', balding='Balding', afro='Afro', wavy='Wavy', bob='Bob', braids='Braids', mohawk='Mohawk', tousle='Tousle', fringe='Fringe', cap='UnderShort')
def hair(M, style, c, cap=None):
    if style == 'cap': M.style = 'short'; M.hat = True; M.hairp = put(M, 'HairUnderShort', cap or '4a2c1b', 'Head', 'Strands'); put(M, 'Cap', c, 'Head'); return
    if style == 'short': style = ('short', 'tousle', 'fringe')[zlib.crc32(M.name.encode()) % 3]
    M.style = style; c = c if sum(int(c[i:i + 2], 16) for i in (0, 2, 4)) > 110 else shade(c, 1.15); M.hairp = put(M, 'Hair' + HAIR[style], c, 'Head', 'Strands')
def hat(M, *parts):
    """hat on: hair that would stick through is swapped for hair that only shows below the brim"""
    if not M.hat and getattr(M, 'hairp', None) and M.style != 'balding':
        n = 'Av_HairUnderLong' if M.style in ('long', 'wavy', 'bob', 'braids', 'pony') else 'Av_HairUnderShort'; q = INFO[n]; M.hairp.update(mesh=n, c=__import__('numpy').array(q['c'], float), s=list(q['s']))
    M.hat = True; [put(M, m, c, 'Head', t) for m, c, t in parts]
def beanie(c, c2=WHITE): return lambda M: hat(M, ('Beanie', c, None))
def tophat(c, band): return lambda M: hat(M, ('TopHat', c, None), ('HatBand', band, None))
def strawhat(M): hat(M, ('Straw', 'f2d58a', None), ('HatBand', 'e8453c', None)); M.parts[-1]['c'][1] -= .05
def flatcap(c): return lambda M: hat(M, ('FlatCap', c, 'Cloth'))
def cap_(c): return lambda M: hat(M, ('Cap', c, None))
def bucket(c): return lambda M: hat(M, ('Bucket', c, None))
def beret(c): return lambda M: hat(M, ('Beret', c, None))
def hardhat(c): return lambda M: hat(M, ('HardHat', c, None))
def chefhat(M, on='Head'): hat(M); put(M, 'ChefHat', WHITE, on)
def crown(M): put(M, 'Crown', GOLD, 'Head')
def headset(c='2b2f3a'): return lambda M: put(M, 'Phones', c, 'Head')
def headband(c): return lambda M: put(M, 'Band', c, 'Head')
def ears(c): return lambda M: put(M, 'Ears', c, 'Head')
def horns(c): return lambda M: put(M, 'Horns', c, 'Head')
def helmet(c): return lambda M: put(M, 'Helmet', c, 'Head')
def beard(c): return lambda M: (put(M, 'Beard', c, 'Head', 'Strands'), put(M, 'Mustache', c, 'Head'))
def mustache(M, c): put(M, 'Mustache', c, 'Head')
def glasses(M, c=None): put(M, ('Glasses', 'Square')[zlib.crc32(M.name.encode()) % 2], c or '2b2f3a', 'Head')
def shades(c='14161c', f='2b2f3a'): return lambda M: (put(M, 'Lenses', c, 'Head'), put(M, 'Square', f, 'Head'))
def goggles(c, mat='S'): return lambda M: put(M, 'Goggles', c, 'Head', mat=mat)
def facemask(c): return lambda M: put(M, 'FaceMask', c, 'Head', 'Cloth')
def mask(c): return lambda M: (top(M, 'Hero', short=False), low(M, 'Slacks'), put(M, 'EyeMask', c, 'Head'))
def eyes_white(M): put(M, 'MaskEyes', WHITE, 'Head')


# ------------------------------------------------------------------ things in the hand: built for the old hand at x 1.02, moved out to the avatar hand
def held(fn):
    def d(M):
        n = len(M.parts); fn(M)
        for p in M.parts[n:]:
            if p['on'] in ('ForeR', 'ArmR'): p['c'] = p['c'] + (M.ax - 1.02, .02, 0)
            if p['on'] in ('ForeL', 'ArmL'): p['c'] = p['c'] - (M.ax - 1.02, -.02, 0)
    return d
