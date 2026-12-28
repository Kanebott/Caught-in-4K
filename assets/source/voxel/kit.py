"""Voxel kit for Caught in 4K: a model is a list of studded boxes, written straight to .rbxmx (plain Parts, no upload).

Space = Roblox studs: x right, y up, front = -Z, pivot = bottom centre.
joint() = fixed tilt baked into the parts. bone() = moving joint (Motor6D) that the clips turn; +rx swings a hanging arm forward.
A pose is {bone: (rx, ry, rz[, tx, ty, tz])}, degrees and studs, in the bone's parent space.
"""
import json, os
from contextlib import contextmanager
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.normpath(os.path.join(HERE, '..', '..'))
MODELS = os.environ.get('C4K_MODELS') or os.path.join(ASSETS, 'models')
import dress
MAT = {'P': 272, 'S': 272, 'N': 288, 'G': 1568, **dress.CODE}        # P = plain box, dress.py picks its material; S = SmoothPlastic, Neon, Glass
IDS = json.load(open(os.path.join(HERE, '..', 'mesh', 'ids.json'))) if os.path.exists(os.path.join(HERE, '..', 'mesh', 'ids.json')) else {}     # name -> asset number, meshes and pictures (Kane's uploads)
if os.environ.get('C4K_FAKE'): IDS = type('Fake', (dict,), dict(__contains__=lambda s, k: True, __missing__=lambda s, k: 1234567))(IDS)      # dry run: pretend everything is uploaded
SHAPE = {'ball': 0, 'box': 1, 'cyl': 2}
I3 = np.eye(3); WAIT = []
MESH = json.load(open(os.path.join(HERE, '..', 'mesh', 'meshes.json')))
REAL = {}                                                       # meshes of the realistic city (realistic.py fills it): name -> middle, size
PICS = dict(Pal=('C',), Room=('C',), Leaf=('C',), Needle=('C',))               # which pictures a surface has, C N R for all others
def skins(p): return ['City_%s_%s' % (p['pbr'][0], k) for k in PICS.get(p['pbr'][0], 'CNR')] if p.get('pbr') else []


def rot(rx=0, ry=0, rz=0):                                      # = CFrame.fromEulerAnglesYXZ
    rx, ry, rz = np.radians([rx, ry, rz]); c, s = np.cos, np.sin
    X = np.array([[1, 0, 0], [0, c(rx), -s(rx)], [0, s(rx), c(rx)]])
    Y = np.array([[c(ry), 0, s(ry)], [0, 1, 0], [-s(ry), 0, c(ry)]])
    Z = np.array([[c(rz), -s(rz), 0], [s(rz), c(rz), 0], [0, 0, 1]])
    return Y @ X @ Z


def rgb(h, k=1.0): return tuple(int(min(255, max(0, round(int(h[i:i + 2], 16) * k)))) for i in (0, 2, 4))
def shade(h, k): return '%02x%02x%02x' % rgb(h, k)
def calm(h, k):                                                   # the world is quieter than what players should film: less saturation, a touch closer to mid value
    if k >= 1: return h
    r, g, b = rgb(h); y = .3 * r + .59 * g + .11 * b; return '%02x%02x%02x' % tuple(int(round(min(255, max(0, (y + (v - y) * k) * .98 + 2)))) for v in (r, g, b))
def mul(a, b): return a[0] @ b[0], a[0] @ b[1] + a[1]
def inv(a): return a[0].T, -a[0].T @ a[1]


class Model:
    def __init__(self, name, stud='fine', solid=False):
        """solid: big parts collide and can be hit by rays (world props)"""
        self.name, self.stud, self.solid = name, stud, solid
        self.parts = []; self.j = {None: (I3, np.zeros(3), None)}; self.bones = {}; self.rest = {}; self.clips = {}; self.use = {}; self.k = 1; self.det = False; self.whole = False; self.tag = None; self.base = None     # base: joint used when none is named (tilts a whole house)

    def joint(self, name, pivot, rx=0, ry=0, rz=0, parent=None):
        R, t, bone = self.j[parent or self.base]; p = np.array(pivot, float); r = rot(rx, ry, rz)
        self.j[name] = (R @ r, R @ (p - r @ p) + t, bone); return name

    def bone(self, name, pivot, parent=None):
        self.bones[name] = (np.array(pivot, float), parent); self.j[name] = (I3, np.zeros(3), name); return name

    def _add(self, c, s, R, col, on, mat, shape, tr):
        mat = 'S' if mat == 'P' and getattr(self, 'smooth', False) else mat; jr, jt, bone = self.j[on or self.base]; n = sum(1 for p in self.parts if not p.get('d')); e = self.whole * n if self.whole else .0008 * (len(self.parts) % 25) if self.det else .0012 * (n if n < 150 else 150 + n % 50)     # later part wins on shared faces, so nothing flickers
        self.parts.append(dict(c=jr @ np.array(c, float) + jt, s=[a + e for a in s], R=jr @ R, col=col, on=bone, mat=mat, shape=shape, tr=tr, **(dict(d=1) if self.det else {}), **({'name': self.tag} if self.tag else {})))

    @contextmanager
    def fine(self):
        """parts made in here are small detail: they go to CityDetail/<Name>.rbxmx and only exist near the camera (whole models keep everything together)"""
        self.det = not self.whole
        try: yield self
        finally: self.det = False

    def spot(self, name, x, y, z, yaw=0, size=(1, 1, 1)):
        """invisible named part for the game code; -Z of the part looks where yaw says (0 = front)"""
        self.tag = name; self._add((x, y, z), size, rot(ry=yaw), 'ffffff', None, 'S', 'box', 1); self.tag = None; self.parts[-1]['spot'] = 1

    def light(self, x, y, z, reach=24, col='ffe2b0', power=1):
        self.spot('Light', x, y, z, size=(.2, .2, .2)); self.parts[-1]['light'] = (reach, col, power)

    def b(self, x0, x1, y0, y1, z0, z1, col, on=None, mat='P', tr=0):
        """box by ranges"""
        self._add(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), I3, col, on, mat, 'box', tr)

    def m(self, x0, x1, *a, on=None, **k):
        """mirrored pair; '%' in the joint name becomes R (+x) / L"""
        for s, n in ((1, 'R'), (-1, 'L')): self.b(x0 * s, x1 * s, *a, on=on.replace('%', n) if on else None, **k)

    def text(self, x0, x1, y0, y1, z, words, col='ffffff', font=26, back=False, on=None):
        """sign lettering on an invisible sheet at z, readable from the front (-Z) or from the back"""
        self._add(((x0 + x1) / 2, (y0 + y1) / 2, z), (abs(x1 - x0), abs(y1 - y0), .05), rot(ry=180) if back else I3, col, on, 'S', 'box', 1); self.parts[-1]['text'] = (words, font)

    def cyl(self, axis, c, L, d, col, on=None, mat='S', tr=0):
        self._add(c, (L, d, d), {'x': I3, 'y': rot(rz=90), 'z': rot(ry=90)}[axis], col, on, mat, 'cyl', tr)

    def world(self, pose):
        T = {None: (I3, np.zeros(3))}
        for n, (p, par) in self.bones.items():
            v = list(pose.get(n, (0, 0, 0))) + [0] * 6; r = rot(*v[:3])
            T[n] = mul(T[par], (r, p + np.array(v[3:6], float) - r @ p))
        return T

    def posed(self, pose=None):
        T = self.world(self.rest if pose is None else pose); out = []
        for p in self.parts: R, c = mul(T[p['on']], (p['R'], p['c'])); out.append(dict(p, R=R.tolist(), c=c.tolist()))
        return out

    def bounds(self):
        lo, hi = np.full(3, 1e9), np.full(3, -1e9)
        for p in self.posed():
            if p.get('d') or p.get('spot'): continue
            h = np.abs(np.array(p['R'])) @ (np.array(p['s']) / 2); c = np.array(p['c']); lo = np.minimum(lo, c - h); hi = np.maximum(hi, c + h)
        return lo, hi

    def rescale(self):
        k = self.k
        if k == 1 or getattr(self, 'scaled', False): return
        self.scaled = True
        for p in self.parts: p['c'] = np.array(p['c']) * k; p['s'] = [v * k for v in p['s']]
        self.bones = {n: (p * k, par) for n, (p, par) in self.bones.items()}; self.rest = {n: tuple(v[:3]) + tuple(x * k for x in v[3:6]) for n, v in self.rest.items()}

    def write(self):
        self.rescale()
        lo, hi = self.bounds(); axis = -lo[1] if getattr(self, 'mid', False) else 0; self.sink = max(0., -float(lo[1])) if not self.bones else 0.      # how deep the model reaches below its own ground line
        if not self.bones:
            for p in self.parts: p['c'] = p['c'] - np.array((0, lo[1], 0))      # feet exactly on the floor
            hi[1] -= lo[1]; lo[1] = 0
        W, H, D = 2 * max(-lo[0], hi[0]), hi[1], 2 * max(-lo[2], hi[2]); self.size = (W, H, D)
        if getattr(self, 'real', None): W, H, D = self.size = self.real                                        # keeps the footprint the map was planned with
        if any('mesh' in p and not (p['mesh'] in IDS and (not p.get('tex') or p['tex'] in IDS) and all(t in IDS for t in skins(p))) for p in self.parts): WAIT.append(self.name); return self.record()       # not uploaded yet: pictures only
        big = sorted((i for i in range(len(self.parts)) if not self.parts[i].get('d')), key=lambda i: -np.prod(self.parts[i]['s'])); shadow = set(big[:max(6, len(big) // 5)])
        if getattr(self, 'real', None):                                 # realistic models: only the big body throws a shadow, trim and glass sit on it anyway (phones)
            mesh = {p.get('name'): i for i, p in enumerate(self.parts) if 'mesh' in p}; body = [mesh[n] for n in ('Wall', 'Base') if n in mesh] or [i for n, i in mesh.items() if n in ('Bits', 'Leaf', 'Trim', 'Needle')]; shadow = set(body)
        f = lambda v: ('%.4f' % v).rstrip('0').rstrip('.').replace('-0', '0') if abs(v) < 5e-5 else ('%.4f' % v).rstrip('0').rstrip('.')
        cf = lambda n, T: '<CoordinateFrame name="%s">%s</CoordinateFrame>' % (n, ''.join('<%s>%s</%s>' % (t, f(v), t) for t, v in zip(
            ('X', 'Y', 'Z', 'R00', 'R01', 'R02', 'R10', 'R11', 'R12', 'R20', 'R21', 'R22'), list(T[1]) + [x for r in T[0] for x in r])))
        v3 = lambda n, s: '<Vector3 name="%s"><X>%s</X><Y>%s</Y><Z>%s</Z></Vector3>' % (n, *map(f, s))
        def sign(p):
            if 'light' in p:
                refs[0] += 1; r, g, b = (v / 255 for v in rgb(p['light'][1]))
                return '<Item class="PointLight" referent="L%d"><Properties><string name="Name">Glow</string><float name="Range">%g</float><float name="Brightness">%g</float><Color3 name="Color"><R>%g</R><G>%g</G><B>%g</B></Color3><bool name="Shadows">false</bool></Properties></Item>' % (refs[0], p['light'][0], p['light'][2], r, g, b)
            if 'text' not in p: return ''
            r, g, b = (v / 255 for v in rgb(p['col'])); refs[0] += 1
            return ('<Item class="SurfaceGui" referent="G%d"><Properties><string name="Name">Sign</string><token name="Face">5</token><token name="SizingMode">1</token><float name="PixelsPerStud">24</float><float name="MaxDistance">500</float><float name="LightInfluence">0</float></Properties>'
                    '<Item class="TextLabel" referent="T%d"><Properties><string name="Name">Words</string><string name="Text">%s</string><bool name="TextScaled">true</bool><token name="Font">%d</token><float name="BackgroundTransparency">1</float><Color3 name="TextColor3"><R>%g</R><G>%g</G><B>%g</B></Color3>'
                    '<UDim2 name="Size"><XS>1</XS><XO>0</XO><YS>1</YS><YO>0</YO></UDim2></Properties></Item></Item>') % (refs[0], refs[0], p['text'][0].replace('&', '&amp;'), p['text'][1], r, g, b)
        rig = bool(self.bones); rootN = (I3, np.array((0, H / 2, 0)))

        def part(i, name, T, s, col, mat, shape, tr, extra='', cast=False, solid=False, anchored=True, kids=''):
            r, g, b = rgb(col); variant = ''
            return ('<Item class="Part" referent="P%d"><Properties><string name="Name">%s</string>%s%s<Color3uint8 name="Color3uint8">%d</Color3uint8>'
                    '<token name="Material">%d</token><string name="MaterialVariantSerialized">%s</string><token name="shape">%d</token><float name="Transparency">%g</float>'
                    '<bool name="Anchored">%s</bool><bool name="CanCollide">%s</bool><bool name="CanQuery">%s</bool><bool name="CanTouch">false</bool><bool name="Massless">true</bool>'
                    '<bool name="CastShadow">%s</bool><token name="TopSurface">0</token><token name="BottomSurface">0</token>%s</Properties>%s</Item>') % (
                        i, name, cf('CFrame', T), v3('size', s), 0xFF000000 | r << 16 | g << 8 | b, MAT[mat], variant, SHAPE[shape], tr,
                        *('true' if v else 'false' for v in (anchored, solid, solid, cast)), extra, kids)

        carrier = {None: 0}
        for n in self.bones:
            own = [i for i in range(len(self.parts)) if self.parts[i]['on'] == n]; assert own, (self.name, n, 'has no parts')
            carrier[n] = max(own, key=lambda i: np.prod(self.parts[i]['s'])) + 1
        face = np.diag(np.array(IDS.get('_turn', [1, 1, 1]), float)); N = [rootN] + [(p['R'] @ face if 'mesh' in p else p['R'], p['c']) for p in self.parts];      # the importer turned the meshes: joints must know
        posed = self.posed(); refs = [0]

        def link(cls, name, p0, p1, C0, C1):
            refs[0] += 1
            return ('<Item class="%s" referent="J%d"><Properties><string name="Name">%s</string><Ref name="Part0">P%d</Ref><Ref name="Part1">P%d</Ref>%s%s</Properties></Item>'
                    % (cls, refs[0], name, p0, p1, cf('C0', C0), cf('C1', C1)))
        def meshpart(i, name, T, p, cast, anchored, kids):
            r, g, b = rgb(p['col']); refs[0] += 1; q = REAL.get(p['mesh']) or MESH[p['mesh']]; url = lambda n: 'rbxassetid://%s' % IDS[n]; turn = np.array(IDS.get('_turn', [1, 1, 1]), float); flat = p.get('tex') == 'Palette'
            skin = '<Item class="SurfaceAppearance" referent="S%d"><Properties><string name="Name">Look</string><token name="AlphaMode">0</token><Content name="ColorMap"><url>%s</url></Content></Properties></Item>' % (refs[0], url(p['tex'])) if p.get('tex') and not flat else ''
            if p.get('pbr'):
                t, c = p['pbr']; m = dict(zip('CNR', skins(p))); c3 = lambda n, h: '<Color3 name="%s"><R>%g</R><G>%g</G><B>%g</B></Color3>' % (n, *(v / 255 for v in rgb(h))); skin = '<Item class="SurfaceAppearance" referent="S%d"><Properties><string name="Name">Look</string><token name="AlphaMode">%d</token>%s%s%s</Properties></Item>' % (
                    refs[0], t in ('Leaf', 'Needle'), c3('Color', c), ''.join('<Content name="%s"><url>%s</url></Content>' % (n, url(m[k])) for k, n in (('C', 'ColorMap'), ('N', 'NormalMap'), ('R', 'RoughnessMap')) if k in m), '<Content name="EmissiveMaskContent"><uri>%s</uri></Content><float name="EmissiveStrength">1.2</float>%s' % (url(m['C']), c3('EmissiveTint', 'ffffff')) if t == 'Room' else '')
            return ('<Item class="MeshPart" referent="P%d"><Properties><string name="Name">%s</string>%s%s%s<Content name="MeshId"><url>%s</url></Content>%s<Color3uint8 name="Color3uint8">%d</Color3uint8><token name="Material">%d</token><float name="Transparency">%g</float><float name="Reflectance">%g</float><token name="CollisionFidelity">2</token><token name="RenderFidelity">0</token>'
                    '<bool name="Anchored">%s</bool><bool name="CanCollide">false</bool><bool name="CanQuery">false</bool><bool name="CanTouch">false</bool><bool name="Massless">true</bool><bool name="CastShadow">%s</bool></Properties>%s%s</Item>') % (
                        i, name, cf('CFrame', (np.array(T[0]) @ np.diag(turn), T[1])), v3('size', p['s']), v3('InitialSize', IDS.get('_size', {}).get(p['mesh'], q['s'])), url(p['mesh']), '<Content name="TextureID"><url>%s</url></Content>' % url(p['tex']) if flat else '', 0xFF000000 | r << 16 | g << 8 | b, MAT[p['mat']], p['tr'], p.get('shine', 0), *('true' if v else 'false' for v in (anchored, cast)), skin, kids)
        out = ['<roblox version="4"><Item class="Model" referent="M"><Properties><string name="Name">%s</string><Ref name="PrimaryPart">P0</Ref></Properties>' % self.name,
               part(0, 'Root', rootN, (W, H, D), 'ffffff', 'S', 'box', 1, cf('PivotOffset', (I3, np.array((0, float(axis) - H / 2, 0)))))]
        fineout = [part(0, 'Root', rootN, (W, H, D), 'ffffff', 'S', 'box', 1, cf('PivotOffset', (I3, np.array((0, float(axis) - H / 2, 0)))))]
        for i, p in enumerate(posed):
            k = i + 1; kids = ''; n = p['on']
            if p.get('d') and not rig: fineout.append(part(k, 'Detail', (np.array(p['R']), np.array(p['c'])), p['s'], p['col'], p['mat'], p['shape'], p['tr'], kids=sign(p))); continue
            if rig:
                if n and carrier[n] == k:
                    piv, par = self.bones[n]; v = list(self.rest.get(n, (0, 0, 0))) + [0] * 6
                    kids = link('Motor6D', n, carrier[par], k, mul(inv(N[carrier[par]]), (rot(*v[:3]), piv + np.array(v[3:6]))), mul(inv(N[k]), (I3, piv)))
                else: kids = link('Weld', 'Weld', carrier[n], k, mul(inv(N[carrier[n]]), N[k]), (I3, np.zeros(3)))
            kids += sign(p)
            if 'mesh' in p: out.append(meshpart(k, p.get('name') or n or 'Body', (np.array(p['R']), np.array(p['c'])), p, i in shadow, not rig, kids)); continue
            out.append(part(k, p.get('name') or n or 'Body', (np.array(p['R']), np.array(p['c'])), p['s'], p['col'], p['mat'], p['shape'], p['tr'], cast=i in shadow,
                            solid=bool(p.get('hull')) or self.solid and not p.get('spot') and (p['tr'] < .5 or p['mat'] == 'G') and min(p['s']) > .3 and np.prod(p['s']) > 2.5, anchored=not rig, kids=kids))
        out.append('</Item></roblox>')
        os.makedirs(MODELS, exist_ok=True)
        open(os.path.join(MODELS, self.name + '.rbxmx'), 'w', encoding='utf8').write('\n'.join(out))
        fp = os.path.join(MODELS, 'CityDetail', self.name + '.rbxmx')
        if len(fineout) > 1: open(fp, 'w', encoding='utf8').write('\n'.join(['<roblox version="4"><Item class="Model" referent="M"><Properties><string name="Name">%s</string><Ref name="PrimaryPart">P0</Ref></Properties>' % self.name] + fineout + ['</Item></roblox>']))
        elif os.path.exists(fp): os.remove(fp)
        if self.clips or self.use: self.write_clips()
        return self.record()

    def record(self): return dict(name=self.name, calm=getattr(self, 'calm', 1), sink=self.sink, stud=self.stud, size=[round(float(v), 2) for v in self.size], parts=self.posed())

    def write_clips(self, fps=12, file=None):
        """assets/anims/<Name>Clips.luau: Rest = pose baked into the model, clips = sampled poses (only bones that move)."""
        num = lambda v: ('%.1f' % v).rstrip('0').rstrip('.').replace('-0', '0') if abs(v) < .05 else ('%.1f' % v).rstrip('0').rstrip('.')
        num2 = lambda v: '0' if abs(v) < .005 else ('%.2f' % v).rstrip('0').rstrip('.')
        fmt = lambda v: '{%s}' % ','.join([num(x) for x in v[:3]] + ([num2(x) for x in v[3:6]] if len(v) > 3 and any(v[3:]) else []))
        L = ['-- Generated by assets/source/voxel. Poses: { rx, ry, rz [, x, y, z] } in degrees / studs per joint. Play with Animator.play(model, clips, name).',
             'return {', '\tRest = {' + ', '.join('%s = %s' % (n, fmt(v)) for n, v in self.rest.items()) + '},', *(['\tScale = %g, Move = true, Use = {%s},' % (self.k, ', '.join('%s = "%s"' % kv for kv in self.use.items()))] if self.use else []), '\tClips = {']
        for name, (length, loop, fn) in self.clips.items():
            n = max(2, int(round(length * fps)) + 1); keys = [fn(length * i / (n - 1)) for i in range(n)]
            used = sorted({b for k in keys for b in k}, key=list(self.bones).index)
            L.append('\t\t%s = { Length = %g, Loop = %s, Fps = %g, Joints = {' % (name, length, 'true' if loop else 'false', (n - 1) / length))
            for b in used:
                vals = [fmt(k.get(b, (0, 0, 0))) for k in keys]
                L.append('\t\t\t%s = {%s},' % (b, vals[0] if len(set(vals)) == 1 else ','.join(vals)))
            L.append('\t\t} },')
        L += ['\t},', '}']
        d = os.path.join(ASSETS, 'anims'); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, (file or self.name + 'Clips') + '.luau'), 'w', encoding='utf8').write('\n'.join(L) + '\n')


# ---- clip helpers ----
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def lerp_pose(a, b, u):
    out = {}
    for k in {**a, **b}:
        x = (list(a.get(k, ())) + [0] * 6)[:6]; y = (list(b.get(k, ())) + [0] * 6)[:6]; out[k] = tuple(p + (q - p) * u for p, q in zip(x, y))
    return out
def track(*keys):
    """keys: (time, pose or fn(t)->pose); eased blend between neighbours"""
    def fn(t):
        ev = lambda k: k[1](t) if callable(k[1]) else k[1]
        for a, b in zip(keys, keys[1:]):
            if t <= b[0]: return lerp_pose(ev(a), ev(b), ease((t - a[0]) / (b[0] - a[0])))
        return ev(keys[-1])
    return fn
def add(*poses):
    out = {}
    for p in poses:
        for k, v in p.items(): a = (list(out.get(k, ())) + [0] * 6)[:6]; b = (list(v) + [0] * 6)[:6]; out[k] = tuple(x + y for x, y in zip(a, b))
    return out
