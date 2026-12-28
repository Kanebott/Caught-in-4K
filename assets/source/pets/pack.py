"""python pack.py [glb] : out/pets.pkl -> meshes.json, the models in ../../models, ../../PetSkins.luau and ../../UiIcons.luau.  "glb" also fills UPLOAD TO ROBLOX/New - pets and effects.
As long as the meshes are not uploaded (numbers in ../mesh/ids.json) the eggs, boards and stations are simple parts, and the pets are left to the game's own stand-ins."""
import glob, json, os, pickle, re, shutil, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'mesh')]; A = os.path.join(HERE, '..', '..'); MODELS = os.path.join(A, 'models')
IDS = json.load(open(os.path.join(HERE, '..', 'mesh', 'ids.json'))); SIZE = IDS.get('_size', {}); TURN = np.diag(np.array(IDS.get('_turn', [1, 1, 1]), float)); I3 = np.eye(3); UP = os.path.join(A, '..', 'UPLOAD TO ROBLOX', 'New - pets and effects')
EGGS = dict(Street=('ffd678', 'f2f2f2'), Neon=('46ecff', 'ff4fd0'), Monster=('96e65a', '6a3fa8'), Desert=('ffb45a', 'e2683c'), Snow=('cdf0ff', '7ab8f0'), Weekend=('ff6ebe', '7a4cff'))
MAT = dict(S=272, N=288, M=1088, G=1568); LIFT = 2.9
rgb = lambda h: 0xFF000000 | int(h, 16)
def cf(tag, R, p): return '<CoordinateFrame name="%s">%s%s</CoordinateFrame>' % (tag, ''.join('<%s>%.5g</%s>' % (a, v, a) for a, v in zip('XYZ', p)), ''.join('<R%d%d>%g</R%d%d>' % (i, j, R[i][j] + 0, i, j) for i in range(3) for j in range(3)))
def v3(tag, s): return '<Vector3 name="%s"><X>%.5g</X><Y>%.5g</Y><Z>%.5g</Z></Vector3>' % (tag, *s)
class Model:
    def __init__(self, name, root=None): self.name, self.items, self.n = name, [], 0; self.first = None; root and self.part('Root', root, (0, root[1] / 2, 0), 'ffffff', tr=1, pivot=True)
    def ref(self): self.n += 1; return 'R%d' % self.n
    def flags(self, solid): return ''.join('<bool name="%s">%s</bool>' % (k, 'true' if v else 'false') for k, v in dict(Anchored=1, CanCollide=solid, CanQuery=solid, CanTouch=0, Massless=1).items())
    def part(self, name, s, p, col, mat='S', shape=1, tr=0, solid=False, pivot=False, round=False, kids=''):
        r = self.ref(); self.first = self.first or r; R = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.]]) if shape == 2 else I3; s = (s[1], s[0], s[2]) if shape == 2 else s      # cylinders lie along x
        if round: kids += '<Item class="SpecialMesh" referent="%s"><Properties><string name="Name">Mesh</string><token name="MeshType">3</token></Properties></Item>' % self.ref()
        self.items.append('<Item class="Part" referent="%s"><Properties><string name="Name">%s</string>%s%s<Color3uint8 name="Color3uint8">%d</Color3uint8><token name="Material">%d</token><token name="shape">%d</token><float name="Transparency">%g</float>%s<bool name="CastShadow">%s</bool><token name="TopSurface">0</token><token name="BottomSurface">0</token>%s</Properties>%s</Item>' % (
            r, name, cf('CFrame', R, p), v3('size', s), rgb(col), MAT[mat], shape, tr, self.flags(solid), 'false' if tr >= 1 else 'true', cf('PivotOffset', R.T, R.T @ -np.array(p, float)) if pivot else '', kids))
    def mesh(self, name, m, up=(0, 0, 0), pivot=False):
        r = self.ref(); self.first = self.first or r; c = np.array(m['c'], float) + up
        self.items.append('<Item class="MeshPart" referent="%s"><Properties><string name="Name">%s</string>%s%s%s<Content name="MeshId"><url>rbxassetid://%d</url></Content><Content name="TextureID"><url>rbxassetid://%d</url></Content><Color3uint8 name="Color3uint8">4294967295</Color3uint8><token name="Material">272</token><token name="CollisionFidelity">2</token><token name="RenderFidelity">0</token>%s<bool name="CastShadow">true</bool>%s</Properties></Item>' % (
            r, name, cf('CFrame', TURN, c), v3('size', m['s']), v3('InitialSize', SIZE[m['name']]), IDS[m['name']], IDS['Pets_Normal'], self.flags(False), cf('PivotOffset', TURN.T, TURN.T @ -c) if pivot else ''))
    def take(self, file, move, skip=()):                             # the insides of another model file, moved
        s = open(file, encoding='utf8').read(); tag = 'T%d_' % self.ref().__len__() + str(self.n) + '_'; s = s[s.index('</Properties>') + 13:s.rindex('</Item>')]
        s = re.sub(r'referent="', 'referent="' + tag, s); s = re.sub(r'(<Ref name="\w+">)(?!null)', r'\1' + tag, s)
        def go(m): return m.group(1) + ''.join('<%s>%.5g</%s>' % (a, float(v) + d, a) for a, v, d in zip('XYZ', m.groups()[1:], move))
        self.items.append(re.sub(r'(<CoordinateFrame name="CFrame">)<X>([^<]+)</X><Y>([^<]+)</Y><Z>([^<]+)</Z>', go, s))
    def save(self): open(os.path.join(MODELS, self.name + '.rbxmx'), 'w', encoding='utf8', newline='\n').write('<roblox version="4"><Item class="Model" referent="M"><Properties><string name="Name">%s</string><Ref name="PrimaryPart">%s</Ref></Properties>\n%s\n</Item></roblox>\n' % (self.name, self.first, '\n'.join(self.items)))
def models(D):
    have = lambda *n: all(k in IDS for k in n) and 'Pets_Normal' in IDS; fx = lambda n: os.path.join(A, 'vfx', n + '.rbxmx'); real = 0
    for n, m in D.items():
        if n.startswith(('Pet_', 'EggTop_', 'EggBottom_')) and have(n): q = Model(n); q.mesh('Body', m, pivot=True); q.save(); real += 1
    for e, (c, c2) in EGGS.items():
        q = Model('Egg_' + e, (5, 6, 5)); names = ('EggStand', 'EggBottom_' + e, 'EggTop_' + e)
        if have(*names): [q.mesh(k, D[n], (0, LIFT * (i > 0), 0)) for i, (k, n) in enumerate(zip(('Stand', 'Bottom', 'Top'), names))]; real += 1
        else:
            q.part('Stand', (8, 1.2, 8), (0, .6, 0), '3a2f6b', shape=2); q.part('Rim', (7, .5, 7), (0, 1.4, 0), 'ffd52e', shape=2); q.part('Glow', (5.6, .3, 5.6), (0, 1.7, 0), c, 'N', shape=2); q.part('Egg', (4.4, 6, 4.4), (0, 4.8, 0), c, round=True)
            for x, y, z, d in ((1.2, 6, -1.3, 1.2), (-1.3, 4.4, -1.45, 1.5), (.6, 3.4, -1.6, 1), (-.6, 6.6, -1., .9), (1.7, 4.2, .8, 1.3), (-1.4, 5.4, 1.2, 1.2), (.4, 4, 1.8, 1.1)): q.part('Dot', (d, d, d), (x, y, z), c2, shape=0)
        q.part('Hull', (7, 7.6, 7), (0, 3.8, 0), 'ffffff', shape=2, tr=1, solid=True); q.take(fx('EggIdle'), (0, 6, 0)); q.save()
    q = Model('FusionMachine', (8, 8, 8))
    if have('FusionMachine'): q.mesh('Machine', D['FusionMachine']); real += 1
    else:
        q.part('Base', (14, 1.6, 14), (0, .8, 0), '3a2f6b', shape=2); q.part('Rim', (12, .6, 12), (0, 1.9, 0), 'ffd52e', shape=2); q.part('Pot', (8, 5, 8), (0, 4.4, 0), '8a4cff', shape=2); q.part('Glow', (7, .4, 7), (0, 7, 0), '5fe0ff', 'N', shape=2); q.part('Orb', (5, 5, 5), (0, 9, 0), 'ff9fe8', 'N', shape=0, tr=.25)
    q.part('Hull', (12, 9, 12), (0, 4.5, 0), 'ffffff', shape=2, tr=1, solid=True); q.take(fx('FuseIdle'), (0, 8, 0)); q.save()
    q = Model('LeaderBoard', (14, 24, 1))
    if have('LeaderBoard'): q.mesh('Board', D['LeaderBoard']); real += 1
    else:
        q.part('Back', (14.4, 22, 1), (0, 12.4, .8), '6a35d9'); q.part('Foot', (16, 1.4, 4), (0, .7, .6), '3a2f6b')
        for x, y, w, h in ((-7.2, 12.4, 1, 23), (7.2, 12.4, 1, 23), (0, 23.6, 15.4, 1.2), (0, 1.9, 15.4, 1)): q.part('Trim', (w, h, 1.6), (x, y, .7), 'ffd52e')
    q.part('Screen', (12, 18.4, .2), (0, 11.7, .1), 'ffffff'); q.part('Hull', (15, 24, 2), (0, 12, 1), 'ffffff', tr=1, solid=True); q.save()
    q = Model('SubwayStation', (4, 1, 4))
    if have('SubwayPad'): q.mesh('Pad', D['SubwayPad']); real += 1
    else: q.part('Ring', (15.2, .3, 15.2), (0, .15, 0), '2b3a6b', shape=2); q.part('Rim', (13.4, .36, 13.4), (0, .18, 0), 'ffffff', shape=2)
    q.take(os.path.join(MODELS, 'Subway.rbxmx'), (0, 0, 17)); q.save(); return real
def tables():
    link = lambda k: '"rbxassetid://%d"' % IDS[k]; put = lambda f, note, rows: open(os.path.join(A, f), 'w', encoding='utf8', newline='\n').write('-- Generated by assets/source/pets/pack.py: %s\nreturn {\n%s}\n' % (note, ''.join('\t%s = %s,\n' % r for r in rows)))
    put('PetSkins.luau', 'the picture on a pet for each look. A look without upload is missing.', [(k, link('Pets_' + k)) for k in ('Normal', 'Golden', 'Rainbow', 'Shiny') if 'Pets_' + k in IDS])
    names = json.load(open(os.path.join(HERE, 'pictures.json')))['Icon']; put('UiIcons.luau', 'pictures for the menus. The ones without upload are missing and the menu shows an emoji.', [(n, link('Icon_' + n)) for n in names if 'Icon_' + n in IDS]); return sum('Icon_' + n in IDS for n in names), len(names)
if __name__ == '__main__':
    D = pickle.load(open(os.path.join(HERE, 'out', 'pets.pkl'), 'rb')) if os.path.exists(os.path.join(HERE, 'out', 'pets.pkl')) else {}
    [m.setdefault('name', n) for n, m in D.items()]
    if D: json.dump({n: dict(file='C4K_Pets', s=[round(float(v), 4) for v in m['s']], c=[round(float(v), 4) for v in m['c']], tris=len(m['idx'])) for n, m in sorted(D.items())}, open(os.path.join(HERE, 'meshes.json'), 'w'), indent=0)
    else: D = {n: dict(m, name=n) for n, m in json.load(open(os.path.join(HERE, 'meshes.json'))).items()}
    if 'glb' in sys.argv:
        import glb; icons = sorted(glob.glob(os.path.join(HERE, 'out', 'up', '*.png'))); looks = sorted(glob.glob(os.path.join(HERE, 'out', 'C4K_Pets_*.png'))); fxs = [os.path.join(HERE, '..', 'textures', n + '.png') for n in 'rays shine halo smoke spark shell paw clover gem'.split()]
        json.dump(dict(Pets=[os.path.basename(p)[9:-4] for p in looks], Icon=[os.path.basename(p)[9:-4] for p in icons], Fx=[os.path.basename(p)[:-4] for p in fxs]), open(os.path.join(HERE, 'pictures.json'), 'w'), indent=0)
        for d in ('Pictures', 'Sounds', 'Saved back'): os.makedirs(os.path.join(UP, d), exist_ok=True)
        glb.write(D, 'C4K_Pets.glb', os.path.join(UP, 'Models')); [shutil.copy(p, os.path.join(UP, 'Pictures')) for p in icons + looks]; [shutil.copy(p, os.path.join(UP, 'Pictures', 'C4K_Fx_' + os.path.basename(p))) for p in fxs]
        for n, v in re.findall(r'(\w+) = (\d+)', open(os.path.join(A, 'SoundIds.luau'), encoding='utf8').read()):
            if v == '0': shutil.copy(os.path.join(A, 'sfx', n + '.ogg'), os.path.join(UP, 'Sounds'))
        print({d: len(os.listdir(os.path.join(UP, d))) for d in os.listdir(UP) if os.path.isdir(os.path.join(UP, d))})
    print(len(D), 'meshes,', models(D), 'models with meshes, icons', tables())
