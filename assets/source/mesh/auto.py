"""Smooth car builder: one lofted body surface, one glass house, everything else (lights, seams, grilles) projected onto them. Metres in here, studs outside (x K)."""
import math
import numpy as np
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from geo import *
K = 2.9                                                         # studs per metre; an avatar is 5 studs tall


class Surf:
    """triangles you can shoot at: hit(origin, direction) -> point, smooth normal"""
    def __init__(self, V, F):
        V = np.array(V, float); T = np.array([(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)]); n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); T = T[np.linalg.norm(n, axis=1) > 1e-10]; n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
        N = np.zeros_like(V); [np.add.at(N, T[:, i], n) for i in range(3)]; self.V, self.T = V, T; self.N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); self.t = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(map(int, t)) for t in T]); self.fn = n / np.linalg.norm(n, axis=1, keepdims=True)
    def smooth(self, p, i):
        a, b, c = self.V[self.T[i]]; v0, v1, v2 = b - a, c - a, p - a; d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; q = d00 * d11 - d01 * d01
        if abs(q) < 1e-14: return self.fn[i]
        v = (d11 * d20 - d01 * d21) / q; w = (d00 * d21 - d01 * d20) / q; n = self.N[self.T[i]].T @ np.clip((1 - v - w, v, w), 0, 1); return n / max(np.linalg.norm(n), 1e-9)
    def hit(self, o, d):
        p, n, i, _ = self.t.ray_cast(Vector(o), Vector(d))
        if p is None: p, n, i, _ = self.t.find_nearest(Vector(o) + Vector(d) * 4)
        p = np.array(p); return p, self.smooth(p, i)
    def near(self, p): q, n, i, d = self.t.find_nearest(Vector(p)); return np.array(q), self.smooth(np.array(q), i), i, d


def obj(V, F):
    """closed mesh: equal points become one before the faces are made, small holes are filled"""
    key, idx, pts = {}, [], []
    for v in V:
        k = tuple(np.round(v, 5) + 0.)
        if k not in key: key[k] = len(pts); pts.append(tuple(map(float, v)))
        idx.append(key[k])
    me = bpy.data.meshes.new('tmp'); bm = bmesh.new(); vs = [bm.verts.new(v) for v in pts]
    for f in F:
        f = list(dict.fromkeys(idx[i] for i in f))
        if len(f) > 2:
            try: bm.faces.new([vs[i] for i in f])
            except ValueError: pass
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if len(e.link_faces) == 1], sides=0); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('tmp', me); bpy.context.scene.collection.objects.link(o); return o
def outside(P, s):
    """a good cut never leaves anything outside the old skin"""
    for p in P[::2]:
        q, n, i, d = s.near(p)
        if d > .004 and (p - q) @ n > .003: return True
    return False
def tidy(me):
    """tiny slivers left by earlier cuts upset the next one"""
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if len(e.link_faces) == 1], sides=0); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
def vol(me): bm = bmesh.new(); bm.from_mesh(me); v = abs(bm.calc_volume(signed=True)); bm.free(); return v
def carve(V, F, cutters, skin=None):
    """boolean difference, one cutter at a time; a cut that makes the body bigger is a failed one and is tried again a hair further"""
    o = obj(V, F); box = np.abs(np.array(V)).max(0) + 1e-3
    for c in cutters:
        for i in range(10):
            if i == 4: tidy(o.data)
            q = obj(np.array(c.V) + (np.array((.0011, .0007, .0013)) * i), c.F); v0, vq = vol(o.data), vol(q.data); m = o.modifiers.new('b', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = ('MANIFOLD', 'EXACT')[i % 2]; m.object = q; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.remove(m); d = q.data; bpy.data.objects.remove(q); bpy.data.meshes.remove(d)
            P = np.array([tuple(v.co) for v in me.vertices]); v1 = vol(me); good = len(P) > 50 and (np.abs(P).max(0) <= box).all() and 5e-6 < v0 - v1 < vq * 1.01 and (skin is None or not outside(P, skin))
            if good: old = o.data; o.data = me; bpy.data.meshes.remove(old); break
            bpy.data.meshes.remove(me)
        else: print('cut failed', np.round(np.array(c.V).mean(0), 2), 'v', round(v0 - v1, 5), round(vq, 5), len(P), outside(P, skin) if skin else '')
    me = o.data; me.calc_loop_triangles(); V = [tuple(v.co) for v in me.vertices]; F = [tuple(t.vertices) for t in me.loop_triangles]; bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return V, F


class Car:
    def __init__(self, name, tier, L, W, wheel, axles, rim, body, house, paints, **o):
        """body / house: curves over z (front negative), see defaults"""
        self.name, self.tier, self.L, self.W, self.paints = name, tier, L, W / 2, paints; self.R, self.tw = wheel; self.za, self.zb = axles; self.rim = rim; self.o = o; self.pk = []; self.holes = []; self.floors = []; self.lift = o.get('lift')
        self.paint, self.trim, self.glass = Geo(), Geo(), Geo(); b = dict(top=[(0, .9)], crown=[(0, .04)], it=[(0, .16)], drop=[(0, .07)], si=[(0, .035)], w=[(0, W / 2)], mid=[(0, .62)], low=[(0, .3)], li=[(0, .03)], bot=[(0, .2)], bt=[(0, .14)],
                 er=(.22, .22), bow=(.28, .2), rake=([(0, 0)], [(0, 0)]), f=(.5, .5, .6, .5, .6, .5), ry=(1, 1)); b.update(body); self.b = b
        h = dict(zc=-.9, ze=1.6, roof=[], gi=[(0, .02)], tumble=.2, crown=.045, rf=-.2, rr=.9, c=(1.2, .9), pil=[], cab=(-.6, 1.1), glassroof=False, sink=.02, band=.06, f=.55); h.update(house); self.h = h; self.shell()

    # ---- body
    def sec(self, z):
        b, h = self.b, self.L / 2; g = lambda k: pchip(b[k], z); W, yt, cr, it, dr, si, mid, low, li, yb, bt = (g(k) for k in ('w', 'top', 'crown', 'it', 'drop', 'si', 'mid', 'low', 'li', 'bot', 'bt'))
        for e, r, ry in ((z + h, b['er'][0], b['ry'][0]), (h - z, b['er'][1], b['ry'][1])):
            u = np.clip(1 - e / r, 0, 1); q = (1 - np.sqrt(np.maximum(1 - u * u, 0))) * r; W = W - q * .75; yt = yt - q * .55 * ry; yb = yb + q * .5; cr = np.where(u > 0, np.maximum(cr, .012), cr)
        o = np.zeros_like(z); return np.stack([np.stack(p, -1) for p in ((o, yt + cr), (.55 * (W - it), yt + cr * .75), (W - it, yt), (W - si, yt - dr), (W, yb + (yt - yb) * mid), (W - li, yb + (yt - yb) * low), (W - bt, yb), (o, yb - .015))], 1)
    def bend(self, P):
        b, h = self.b, self.L / 2; P = np.array(P, float); x, y, z = P[..., 0], P[..., 1], P[..., 2]; X = np.abs(x) / self.W; g0 = np.clip(1 - (z + h) / 1.15, 0, 1) ** 1.6; g1 = np.clip(1 - (h - z) / 1.15, 0, 1) ** 1.6
        P[..., 2] = z + (b['bow'][0] * X ** 2.3 + pchip(b['rake'][0], y)) * g0 - (b['bow'][1] * X ** 2.3 + pchip(b['rake'][1], y)) * g1; return P
    def shell(self):
        h = self.L / 2; e0, e1 = self.b['er']; t = 1 - np.cos(np.linspace(0, math.pi / 2, 6)); z = np.concatenate([-h + e0 * t, np.linspace(-h + e0, h - e1, 30)[1:-1], (h - e1 * t)[::-1]]); S_ = self.sec(z); f = [0, *self.b['f'], 0]; Rg = np.array([fillet(s, f, 4, 2) for s in S_]); n = Rg.shape[1]
        P = np.concatenate([Rg, np.repeat(z[:, None, None], n, 1)], -1); full = np.concatenate([P, (P * (-1, 1, 1))[:, -2:0:-1]], 1); g = Geo(); g.grid(self.bend(full), wrap=True); c = np.linspace(1, -1, 15)
        for i, fl in ((0, True), (len(z) - 1, False)): g.grid(self.bend(P[i][:, None] * np.stack([c, c * 0 + 1, c * 0 + 1], 1)[None]), flip=fl)
        o = obj(g.V, g.F); self.V = [tuple(v.co) for v in o.data.vertices]; self.F = [tuple(p.vertices) for p in o.data.polygons]; d = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d); self.s = Surf(self.V, self.F); s = self.s; k = int(((s.N[s.T] * s.fn[:, None]).sum(-1).min(1) < 0).sum()); print('folds', k) if k else None

    def cut(self):
        cs = []; a = self.R + self.o.get('gap', .055)
        for z in (self.za, self.zb):
            for s in (1, -1): cs.append(Geo().lathe([(0, -.4), (a, -.4), (a, .4), (0, .4)], 'x', (s * (self.W + .4 - self.tw - .1), self.R + .01, z), 40))
        if self.h['cab']:
            z0, z1 = self.h['cab']; z = np.linspace(z0, z1, 25); x = self.wg(z) - .11; x = np.where(z > self.zb - a - .12, np.minimum(x, self.W - self.tw - .15), x); r = np.concatenate([np.stack([x, z], 1), np.stack([-x, z], 1)[::-1]]); cs.append(Geo().plate(r, self.o.get('floor', .36), 1.6))
        V, F = carve(self.V, self.F, self.holes + cs + self.o.get('cuts', []), self.s); VV = np.array(V)
        o = 0; fv, ff = [], []
        for Q, G_ in self.floors: fv += [tuple(q) for q in Q]; ff += [tuple(int(i) + o for i in f) for f in G_]; o += len(Q)
        fl = BVHTree.FromPolygons(fv, ff) if ff else None
        for f in F:
            p = VV[list(f)]; n = np.cross(p[1] - p[0], p[2] - p[0]); a = np.linalg.norm(n)
            if a < 1e-9: continue
            c = p.mean(0); q, nn, i, d = self.s.near(c); skin = d < 2e-3 and abs(self.s.fn[i] @ n / a) > .9
            if skin and self.opened(c, n / a): continue
            if fl and not skin and (h := fl.find_nearest(Vector((abs(c[0]), c[1], c[2]))))[0] is not None and h[3] < 1.5e-3 and abs(h[1] @ Vector((abs(n[0]) * (1 if n[0] * c[0] >= 0 else -1), n[1], n[2]))) > .9 * a: continue          # hidden under the coloured floor
            g = self.paint if skin and not n[1] / a < -.965 else self.trim; g.add(p, [(0, 1, 2)], 'white' if g is self.paint else 'trim' if skin or c[1] < .5 else 'dark')

    def opened(self, c, n):
        """slivers of skin left standing in front of an opening"""
        x = abs(c[0]); z0 = self.L / 2 - 1.1
        for ax, poly, dp in self.pk:
            if ax == 'side': q = (c[2], c[1]) if x > .5 else None
            else: s = -1 if ax == 'front' else 1; h = s * c[2] - z0; q = (x / h * 1.1, c[1]) if h > .25 and n[2] * s > -.1 else None
            if q and inside(np.array([q]), poly)[0] and edge(np.array([q]), poly)[0] > .004: return True
        return False

    # ---- glass house
    def wg(self, z): b = self.b; return pchip(b['w'], z) - pchip(b['it'], z) - pchip(self.h['gi'], z)
    def G(self, z, v, off=0):
        z, v = np.broadcast_arrays(np.asarray(z, float), np.asarray(v, float)); e = 1e-3; f = self._G; p = f(z, v)
        if not off: return p
        n = np.cross(f(z + e, v) - f(z - e, v), f(z, v + e) - f(z, v - e)); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9); return p + n * off
    def _G(self, z, v):
        h = self.h; yb = pchip(self.b['top'], z) - h['sink']; yr = np.maximum(pchip(h['roof'], z), yb + .004); w = self.wg(z); H = max(y for _, y in h['roof']) - pchip(self.b['top'], 0); wr = w - h['tumble'] * np.clip((yr - yb) / H, 0, 1.2) ** 1.0
        A = np.stack([z * 0, yr + h['crown']], -1); A1 = np.stack([wr * .6, yr + h['crown'] * .7], -1); B = np.stack([wr, yr], -1); D = np.stack([w, yb], -1); t = np.clip(v, -.05, 1.05); r = .09 * h['f'] / .55
        def top(u): u = u[..., None]; return (1 - u) ** 2 * A + 2 * u * (1 - u) * (2 * A1 - (A + B) / 2) + u * u * B
        def side(u): bulge = np.stack([.035 * np.clip((yr - yb) / H, 0, 1) * 4 * u * (1 - u), 0 * u], -1); u = u[..., None]; return B + (D - B) * u + bulge
        p = np.where((t < .5)[..., None], top(np.minimum(t, .5) * 2), side(np.maximum(t, .5) * 2 - 1)); q = np.clip((t - (.5 - r)) / (2 * r), 0, 1); a, c = top(np.full_like(t, 1 - 2 * r)), side(np.full_like(t, 2 * r)); q_ = q[..., None]; bz = (1 - q_) ** 2 * a + 2 * q_ * (1 - q_) * B + q_ ** 2 * c
        p = np.where((np.abs(t - .5) < r)[..., None], bz, p); return np.concatenate([p, z[..., None]], -1)
    def gp(self, poly, col, off=.012, step=.07, thick=True, half=False):
        """patch on the glass house, polygon in (z, v); both sides"""
        k = 2.2; q = np.array(poly, float) * (1, k); P, F = cdt(q, step * 1.5); P = P / (1, k); g = self.paint if col == 'paint' else self.trim; c = 'white' if col == 'paint' else col; T = Geo(); T.add(self.G(P[:, 0], P[:, 1], off), F, c); self.face(T, lambda p: (0, .75, .2)); g.join(T); g.join(T.mirror_only())
        if thick: P, F = cdt(np.array(poly, float) * (1, .8), step * 1.8); P = P / (1, .8); I = Geo(); I.add(self.G(P[:, 0], P[:, 1], -.03), F, self.o.get('head', 'grey')); self.face(I, lambda p: (0, .75, .2)); I.F = [f[::-1] for f in I.F]; self.trim.join(I); self.trim.join(I.mirror_only())
    @staticmethod
    def face(T, inner):
        """all faces look away from the point inner(p)"""
        V = np.array(T.V)
        for i, f in enumerate(T.F):
            p = V[f[:3]]; n = np.cross(p[1] - p[0], p[2] - p[0])
            if n @ (p.mean(0) - np.array(inner(p))) < 0: T.F[i] = f[::-1]; T.U[i] = T.U[i][::-1]
    def house(self):
        h = self.h; zc, ze, rf, rr = h['zc'], h['ze'], h['rf'], h['rr']; z = np.concatenate([np.linspace(zc, rf, 13), np.linspace(rf, rr, 9)[1:], np.linspace(rr, ze, 13)[1:]]) if h.get('back', True) else np.linspace(zc, rf, 13); v = np.concatenate([np.linspace(0, .4, 5), np.linspace(.41, .6, 6), np.linspace(.7, 1, 4)])
        P = self.G(z[:, None], v[None]); c0, c1 = h['c']; T = Geo(); F = []; b = len(v)
        for i in range(len(z) - 1):
            for j in range(b - 1):
                zm, vm = (z[i] + z[i + 1]) / 2, (v[j] + v[j + 1]) / 2
                if rf < zm < rr and vm < .5 and not h['glassroof']: continue
                if h.get('back', True) and vm > .52 and zm > max(c0, c1) + .05: continue
                if not h.get('back', True) and vm > .5 and zm > rf - .1: continue
                F.append((i * b + j, i * b + j + 1, (i + 1) * b + j + 1, (i + 1) * b + j))
        T.add(P.reshape(-1, 3), F, 'glow'); self.face(T, lambda p: (0, .7, p[:, 2].mean())); self.glass.join(T); self.glass.join(T.mirror_only()); w = h['band']; lin = np.linspace
        if not h.get('back', True): return
        ge = max(rr + .07, c1 + .05); self.gp([(rf - .02, -.0), (rf - .02, .5), (rr + .02, .5), (rr + .02, 0)], 'black' if h['glassroof'] else 'paint', .014, .09)
        self.gp([(zc, .5 - w), (rf + .06, .5 - w), (rf + .06, .5 + w * .9), (zc, .5 + w * 1.6)], 'paint', .014, .05); self.gp([(rf, .5 - w), (ge, .5 - w), (ge, .5 + w * .8), (rf, .5 + w * .8)], 'paint', .016, .06)                 # A pillar, gutter
        self.gp([(c1, .5), (rr, .5 - w * 1.2), (ze, .5 - w * 1.6), (ze, 1), (c0, 1)], 'paint', .014, .06)                      # rear pillar
        self.gp([(zc, .5 - w * 1.9), (rf, .5 - w * 1.9), (rf, .5 + w * 2.2), (zc, .5 + w * 2.6)], 'black', .005, .06, False); self.gp([(rf - .1, 0), (rf - .1, .45), (rf + .02, .45), (rf + .02, 0)], 'black', .006, .08, False); self.gp([(rr - .02, 0), (rr - .02, .45), (rr + .06, .45), (rr + .06, 0)], 'black', .006, .08, False)
        self.gp([(c1 - .035, .5), (c1 + .02, .5), (c0 + .02, 1), (c0 - .035, 1)], 'black', .008, .05, False); self.gp([(rf, .5 + w * .5), (c1, .5 + w * .5), (c1, .5 + w * 1.5), (rf, .5 + w * 1.5)], 'black', .007, .06, False)
        self.gp([(zc + .05, .955), (c0, .955), (c0, 1.02), (zc + .05, 1.02)], h.get('belt', 'black'), .012, .07, False); self.gp([(zc, 0), (zc, .5), (zc + .05, .5), (zc + .05, 0)], 'black', .008, .08, False)
        for p in h['pil']: b0, b1, t0, t1, col = p; self.gp([(t0, .52), (t1, .52), (b1, 1), (b0, 1)], col, .01 if col != 'paint' else .014, .05)

    # ---- things on the skin
    def up(self, axis, P):
        """front art was drawn for a lower nose: lift = (from y, full at y, by) raises lamps and grilles with the bonnet edge"""
        P = np.array(P, float)
        if axis == 'front' and self.lift: a, b, d = self.lift; P[:, 1] += d * np.clip((P[:, 1] - a) / (b - a), 0, 1)
        return P
    HOLE = dict(ink=.05, black=.05, lens=.036, deepred=.016)
    def on(self, axis, poly, col, off=.012, holes=(), step=.06, both=True, sm=0, flat=False):
        """polygon projected along an axis: 'side' (z, y), 'top' (x, z), 'front' / 'rear' (x, y); both = mirrored too. Dark openings and lamps become real recesses, what lies inside sinks with them"""
        poly = curve(poly, sm * 2, True) if sm else np.array(poly, float); poly = self.up(axis, poly); holes = [self.up(axis, h) for h in holes]
        return self._on(axis, poly, col, off, holes, step, both, flat)
    def _on(self, axis, poly, col, off=.012, holes=(), step=.06, both=True, flat=False):
        dp = 0 if flat else self.depth(axis, poly)
        if not flat and not dp and col in self.HOLE and off <= .0125 and axis != 'top' and not len(holes) and self.pocket(axis, poly, col, both): return self
        if dp and col in ('lamp', 'chrome', 'white', 'red') or axis == 'rear' and col in ('carbon', 'silver', 'trim'): step = .03; off = max(off, .014)
        if col in self.HOLE and not dp and axis != 'top': step = min(step, .028); off = max(off, .012)
        P, F = cdt(poly, step * 1.45, holes); g = self.paint if col == 'paint' else self.trim; c = 'white' if col == 'paint' else col; V = []; e = edge(P, poly) if dp and col in ('lamp', 'white', 'red') else P[:, 0] * 0
        for (a, b), q in zip(P, e): p, n = self.at(axis, a, b); V.append(p + n * (off - dp + min(q, .035) * .55))
        self.patch(axis, V, F, c, g, both); return self
    def patch(self, axis, V, F, c, g, both):
        T = Geo(); T.add(V, F, c); d = {'side': (1, 0, 0), 'top': (0, 1, 0), 'front': (0, 0, -1), 'rear': (0, 0, 1)}[axis]; W_ = np.array(V)
        for i, f in enumerate(T.F):
            p = W_[f[:3]]
            if np.cross(p[1] - p[0], p[2] - p[0]) @ d < 0: T.F[i] = f[::-1]; T.U[i] = T.U[i][::-1]
        g.join(T)
        if both: g.join(T.mirror_only())
    def depth(self, axis, P):
        """how deep the recess is that this shape lies in (0 = on the skin; a rim along the edge stays up)"""
        P = np.asarray(P, float); best = 0
        for ax, poly, dp in self.pk:
            if ax == axis and inside(P, poly).mean() > .85 and edge(P, poly).mean() > .006: best = max(best, dp)
        return best
    def clip(self, axis, p, r):
        """bars end at the wall of their recess"""
        q = resample(p, .008); best = q[:0]
        for ax, poly, dp in self.pk:
            if ax != axis: continue
            ok = inside(q, poly) & (edge(q, poly) > r * .4); i = 0
            while i < len(q):
                j = i
                while j < len(q) and ok[j]: j += 1
                if j - i > len(best): best = q[i:j]
                i = j + 1
        if len(best) < 3: return p
        k = max(1, len(best) // max(1, round(len(best) / (14 if len(p) < 3 else 5)))); return np.concatenate([best[:-1:k][:-1] if len(best) % k and len(best) > k + 2 else best[:-1:k], best[-1:]])
    def pocket(self, axis, poly, col, both):
        t = 2 * abs(area(poly)) / np.linalg.norm(poly - np.roll(poly, 1, 0), axis=1).sum()
        if t < .012: return False
        dp = min(self.HOLE[col], 1.3 * t); P, F = cdt(poly, .05); H = [self.at(axis, a, b) for a, b in P]; d = np.array({'side': (1, 0, 0), 'front': (0, 0, -1), 'rear': (0, 0, 1)}[axis]); A = np.array([p for p, n in H]); N = np.array([n for p, n in H])
        if axis != 'side': d = np.array([(a, 0, d[2] * 1.1) / np.hypot(a, 1.1) for a, b in P])
        if (N * d).sum(1).min() < (.10 if axis != 'side' else .22): print('flat', self.name, axis, col, poly[0].round(2), A[(N * d).sum(1).argmin()].round(2), N[(N * d).sum(1).argmin()].round(2), (N * d).sum(1).round(1)[:12]); return False
        I, J_ = np.array([(a, b) for f in F for a, b in zip(f, (*f[1:], f[0]))]).T
        for _ in range(10): M = N.copy(); np.add.at(M, I, N[J_]); np.add.at(M, J_, N[I]); N = M / np.linalg.norm(M, axis=1, keepdims=True)          # calm walls and floor
        k = len(P); E = {}
        for f in F:
            for a, b in zip(f, (*f[1:], f[0])): E[(a, b)] = 1
        rim = [(a, b) for a, b in E if (b, a) not in E]; Q = A - N * dp; fix = np.zeros(k, bool); fix[[a for e in rim for a in e]] = True
        for _ in range(12): M = np.zeros_like(Q); w = np.zeros(k); np.add.at(M, I, Q[J_]); np.add.at(M, J_, Q[I]); np.add.at(w, I, 1); np.add.at(w, J_, 1); Q = np.where(fix[:, None], Q, M / np.maximum(w, 1)[:, None])          # the floor is one calm sheet, whatever crease runs above it
        C_ = Geo(); C_.add(np.concatenate([A + N * .07, Q]), [tuple(f) for f in F] + [tuple(k + i for i in f[::-1]) for f in F] + [(b, a, k + a, k + b) for a, b in rim], 'dark')
        self.holes.append(C_)
        if both: self.holes.append(C_.mirror_only())
        self.floors.append((Q, F)); self.patch(axis, Q + N * .004, F, col, self.trim, both); self.pk.append((axis, poly, dp)); return True
    def line(self, axis, path, col='ink', w=.013, off=.009, both=True, sm=0, closed=False):
        p = self.up(axis, curve(path, sm, closed) if sm else np.array(path, float)); dp = self.depth(axis, resample(p, .05)) if axis != 'top' else 0
        if (dp or closed and w >= .016) and col != 'paint':                                                # bars, rims and light tubes are round
            r = max(w * .5, .0045)
            if dp and not closed: p = self.clip(axis, p, r)
            q = p if closed or dp else resample(p, .09); V = [self.at(axis, a, b) for a, b in q]; X = np.array([v + n * (off * .6 - dp * (.62 if col not in ('drl', 'lamp', 'red') else .45)) for v, n in V]); U = np.array([n for v, n in V])
            self.add(lambda g: g.tube(X, r, col, 6 if w > .013 else 4, up=U, close=closed), both=both and not closed or both and p[:, 0].min() > 0 or both and axis == 'side'); return self
        if closed:
            a, b = ribbon(p, w, True); a, b = (a, b) if abs(area(a)) > abs(area(b)) else (b, a); return self._on(axis, a, col, off, (b,), .1, both, True)
        return self._on(axis, ribbon(p, w), col, off, (), .07, both, True)
    def at(self, axis, a, b):
        if axis in ('side', 'top'): return self.s.hit(*{'side': ((4, b, a), (-1, 0, 0)), 'top': ((a, 4, b), (0, -1, 0))}[axis])
        s = -1 if axis == 'front' else 1; d = np.array((a, 0, s * 1.1)); return self.s.hit((0, b, s * (self.L / 2 - 1.1)), d / np.linalg.norm(d))           # from the inside outwards, so lamps wrap round the corners
    def add(self, fn, to='trim', both=False):
        g = Geo(); fn(g); t = getattr(self, to); t.join(g)
        if both: t.join(g.mirror_only())
        return self

    def basics(self, plate='rear', handles=(), mirror=None, doors=(), hood=None, trunk=None, arch=None, seats=2, exhaust=(), fuel=True, wipers=True):
        """what every car has"""
        for z in (self.za, self.zb):
            a = self.R + self.o.get('gap', .055); col, w = arch or ('paint', .028); cy = self.R + .01; lo = float(pchip(self.b['bot'], z)) + .03; t0 = math.asin(np.clip((lo - cy) / a, -.9, .9)); t = np.linspace(t0, math.pi - t0, 26); up = .024 if arch else .010; G = []
            for q in t:                                                # a rolled lip round the wheel opening
                H = [self.at('side', z + C(q) * rr, max(cy + S(q) * rr, lo)) for rr in (a + .004, a + w * .5, a + w)]; X = [h[0][0] - (.10 if self.opened(*h) else 0) for h in H]; G.append([(X[0] - .05, cy + S(q) * (a - .004), z + C(q) * (a - .004)), (X[0] + up, cy + S(q) * (a - .004), z + C(q) * (a - .004)), (X[1] + up, cy + S(q) * (a + w * .55), z + C(q) * (a + w * .55)), (X[2] + up * .4, cy + S(q) * (a + w), z + C(q) * (a + w)), (X[2] - .012, cy + S(q) * (a + w * 1.05), z + C(q) * (a + w * 1.05))])
            self.add(lambda g: (g.grid(np.array(G), 'white' if col == 'paint' else col), self.face(g, lambda p: (p[:, 0].mean() - .3, p[:, 1].mean(), p[:, 2].mean()))), 'paint' if col == 'paint' else 'trim', True)
            self.add(lambda g: g.rbox((self.W - self.tw * .55, self.R + .12, z + self.R * .42), (.07, .2, .1), .02, self.o.get('caliper', 'grey')), both=True)
        for p in doors: self.line('side', p, sm=5)
        if hood: self.line('top', hood, sm=5)
        if trunk: self.line(*trunk, sm=5)
        for z, y in handles:
            p, n = self.at('side', z, y); self.on('side', [(z - .1, y - .025), (z + .1, y - .025), (z + .1, y + .025), (z - .1, y + .025)], 'ink', .006, sm=3); self.add(lambda g: g.rbox(p + np.array((.016, .006, 0)), (.022, .022, .19), .01, 'white', 2), self.o.get('handle', 'paint'), True)
        if mirror:
            z, y = mirror; w = float(self.at('side', z, y - .08)[0][0]); X = self.W + self.o.get('mx', .0)
            self.add(lambda g: (g.tube([(w - .03, y - .05, z + .02), ((w + X) / 2 + .02, y - .02, z), (X + .04, y + .04, z)], .026, 'black', 6),), both=True); self.add(lambda g: g.rbox((X + .045, y + .07, z), (.2, .13, .12), .055, 'white', 4, rot(0, -12, 0), lambda v: v * np.stack([1 - .0 * v[:, 0], 1 - 1.2 * (v[:, 0]), np.ones(len(v))], 1)), 'paint', True); self.add(lambda g: g.rbox((X + .042, y + .07, z + .056), (.165, .1, .012), .005, 'silver', 2, rot(0, -12, 0)), both=True)
        for x, y in exhaust: p, n = self.at('rear', x, y); self.add(lambda g: (g.lathe([(.05, -.12), (.05, .045), (.045, .052), (.037, .045), (.036, .018), (0, .018)], 'z', (p[0], y, p[2] + .012), 16, uvs=['chrome', 'chrome', 'chrome', 'ink', 'ink']),), both=x > 0)
        if fuel: self.line('side', [(self.zb + .02 + .062 * C(t), 2 * self.R + .185 + .055 * S(t)) for t in np.linspace(0, TAU, 14, endpoint=False)], w=.009, both=False, closed=True)
        if wipers:
            zc = self.h['zc']
            for x in (-.42, .12): self.add(lambda g: g.tube([self.wind(x, .04), self.wind(x + .3, .16), self.wind(x + .52, .2)], .009, 'black', 4))
        self.cabin(seats)
    def wind(self, x, t, off=.02):
        """point on the windscreen: x, share of the way from cowl to roof"""
        z = self.h['zc'] + (self.h['rf'] - self.h['zc']) * t; w = self.G(z, .5)[0]; return self.G(z, np.clip(abs(x) / w * .5, 0, .45), off) * (math.copysign(1, x), 1, 1)
    def cabin(self, rows):
        z0, z1 = self.h['cab']; fl = self.o.get('floor', .36); c = self.o.get('seat', 'seat'); belt = float(pchip(self.b['top'], 0)); x = self.o.get('sx', .37); zs = self.o.get('zs', z0 + .95); W = float(self.wg(np.array(z0 + .3))) - .13; self.driver = (-x, fl + .2, zs)
        self.add(lambda g: (g.rbox((0, belt - .06, z0 + .2), (2 * W, .22, .42), .07, 'trim', 4), g.rbox((-x, belt + .05, z0 + .3), (.4, .08, .2), .035, 'dark'), g.rbox((0, belt - .02, z0 + .425), (.24, .11, .014), .006, 'lens'), g.rbox((0, fl + .14, zs - .05), (.22, .28, 1.0), .05, 'trim'), g.lathe([(.034, 0), (.026, .06), (0, .07)], 'y', (0, fl + .3, zs - .25), 10, 'silver')))
        t = np.linspace(0, TAU, 18, endpoint=False); T = rot(-24); c0 = np.array((-x, belt + .06, z0 + .52)); self.wheel = c0
        self.add(lambda g: (g.tube([T @ np.array((.18 * C(a), .18 * S(a), 0)) + c0 for a in t], .017, 'ink', 6, close=True), g.rbox(c0, (.12, .09, .03), .012, 'dark', 2, T), g.rbox(c0, (.34, .035, .018), .006, 'dark', 2, T), g.tube([c0, c0 + T @ np.array((0, 0, -.3))], .03, 'ink', 6)))
        def seat(g, X, Z, w): g.rbox((X, fl + .17, Z), (w, .16, .5), .06, c, 2); g.rbox((X, fl + .46, Z + .27), (w, .6, .14), .06, c, 2, rot(14)); g.rbox((X, fl + .84, Z + .37), (.27 if w < 1 else w * .8, .18, .1), .045, c, 2, rot(14)); [g.rbox((X + s * (w / 2 - .03), fl + .44, Z + .24), (.07, .5, .18), .03, self.o.get('bolster', 'dark'), 2, rot(14)) for s in (1, -1)]
        self.add(lambda g: [seat(g, s * x, zs, .5) for s in (1, -1)])
        if rows > 1: self.add(lambda g: seat(g, 0, min(z1 - .5, zs + 1.0), 2 * W - .1))
        z = zs - .35; self.add(lambda g: g.rbox(self.wind(0, .86, -.07), (.24, .07, .03), .014, 'ink', 2))

    def done(self):
        self.cut(); self.house(); s = self.s; ref = lambda P, N, fn: self.snap(P / K, N, fn); out = {}
        for k, g, hard in (('Paint', self.paint, 32), ('Trim', self.trim, 38), ('Glass', self.glass, 60)):
            g.V = [(x * K, y * K, z * K) for x, y, z in g.V]; out[k] = g.done('Car_%s_%s' % (self.name, k), hard, ref if k == 'Paint' else None)
        x = self.W - self.tw / 2 - .02; self.info = dict(name=self.name, tier=self.tier, rim=self.rim, R=self.R * K, tw=self.tw * K, wheels=[(s * x * K, self.R * K, z * K) for z in (self.za, self.zb) for s in (1, -1)], paints=self.paints, driver=[v * K for v in self.driver], wheel=[float(v) * K for v in self.wheel], taxi=bool(self.o.get('taxi'))); return list(out.values())
    def snap(self, P, N, fn):
        """paint on the body takes the clean normals of the uncut body"""
        N = N.copy()
        for i in range(len(P)):
            q, n, j, d = self.s.near(P[i])
            if d < 2e-3 and n @ fn[i] > .8: N[i] = n
        return N


def edge(P, poly):
    """distance of points to the outline"""
    P = np.asarray(P, float); a = np.asarray(poly, float); b = np.roll(a, -1, 0); d = b - a; t = np.clip(((P[:, None] - a) * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-12), 0, 1); return np.linalg.norm(P[:, None] - a - d * t[..., None], axis=-1).min(1)
def resample(p, step):
    out = [p[0]]
    for a, b in zip(p, p[1:]): m = max(1, int(np.ceil(np.linalg.norm(b - a) / step))); out += [a + (b - a) * i / m for i in range(1, m + 1)]
    return np.array(out)
def area(p): p = np.asarray(p); return .5 * (p[:, 0] @ np.roll(p[:, 1], -1) - p[:, 1] @ np.roll(p[:, 0], -1))
def _mo(self): g = Geo(); g.join(self, np.diag((-1., 1, 1))); return g
Geo.mirror_only = _mo


# ---------------------------------------------------------------- wheels: radius 1, width 1 (scaled per car), outside = +x
def rim(style, n=10):
    g = Geo(); g.lathe([(.70, -.5), (.93, -.5), (.985, -.42), (1, -.3), (1, .3), (.985, .42), (.93, .5), (.80, .5), (.74, .47)], 'x', n=32, uvs=['rubber', 'rubber', 'rubber', 'black', 'rubber', 'rubber', 'rubber', 'rubber'])
    for i in range(32): a = TAU * i / 32; g.add([(x, r * C(a + d), r * S(a + d)) for x in (-.36, .36) for d, r in ((-.03, .99), (0, 1.012), (.03, .99))], [(0, 1, 4, 3), (1, 2, 5, 4)], 'black', flip=True)
    col, lip, dark = dict(steel=('silver', 'silver', 'dark'), five=('steel', 'silver', 'ink'), ten=('grey', 'silver', 'ink'), mesh=('dark', 'silver', 'ink'), black=('trim', 'dark', 'ink'), off=('dark', 'grey', 'ink'), turbine=('chrome', 'chrome', 'dark'), gold=('gold', 'gold', 'ink'), aero=('grey', 'silver', 'dark'), lux=('chrome', 'chrome', 'silver'))[style]
    g.lathe([(.745, .47), (.755, .5), (.72, .5), (.69, .44), (.68, .1), (.68, -.45)], 'x', n=32, uvs=[lip, lip, lip, dark, dark]); g.lathe([(.58, .02), (.58, .06), (.2, .06), (.2, .02)], 'x', n=24, uvs=['brake', 'brake', 'mid']); g.lathe([(.68, -.4), (0, -.38)], 'x', n=24, uv='ink')
    def spoke(a, w0, w1, x0, x1, r0=.1, r1=.73, c=col, bow=.05, sk=0):
        r = np.linspace(r0, r1, 4); W = np.linspace(w0, w1, 4); X = np.linspace(x0, x1, 4) - bow * np.sin(np.linspace(0, math.pi, 4)); A = a + sk * ((r - r0) / (r1 - r0)) ** 1.3; P = []
        for q, w, x, b in zip(r, W, X, A):
            e, f = np.array((0, C(b), S(b))), np.array((0, -S(b), C(b))); m = e * q; P.append([m + np.array((h, 0, 0)) + f * d for h, d in ((x - .14, -w), (x - .02, -w), (x, -w * .6), (x, w * .6), (x - .02, w), (x - .14, w))])
        g.grid(np.array(P), c, flip=False)
    if style in ('steel', 'aero', 'lux'):
        if style == 'steel':
            g.lathe([(.7, .4), (.6, .46), (.3, .47), (.2, .52), (0, .53)], 'x', n=24, uv=col); [g.rbox((.445 + .02, .49 * C(TAU * i / 10), .49 * S(TAU * i / 10)), (.04, .17, .1), .03, 'ink', 2, rot(math.degrees(TAU * i / 10))) for i in range(10)]
        elif style == 'aero': g.lathe([(.72, .42), (.66, .45), (.2, .43), (0, .45)], 'x', n=28, uv='dark'); [spoke(TAU * i / 5, .1, .15, .47, .47, .05, .73, bow=0, sk=.35) for i in range(5)]
        else: g.lathe([(.72, .44), (.55, .47), (.24, .46), (.2, .52), (0, .53)], 'x', n=28, uv=col); [spoke(TAU * i / 24, .012, .03, .48, .475, .24, .7, 'mid', 0) for i in range(24)]
    elif style == 'mesh': [spoke(TAU * i / 12 + s * .06, .035, .03, .44, .46, .16, .73, sk=s * .3) for i in range(12) for s in (1, -1)]
    elif style == 'turbine': [spoke(TAU * i / 16, .03, .06, .44, .47, .14, .73, sk=.35) for i in range(16)]
    elif style == 'off': [spoke(TAU * i / 8, .09, .075, .36, .46, .1, .73) for i in range(8)]; [g.lathe([(.022, 0), (.022, .03), (0, .035)], 'x', (.485, .72 * C(TAU * i / 16), .72 * S(TAU * i / 16)), 6, 'silver') for i in range(16)]
    elif style == 'ten' or style == 'gold': [spoke(TAU * i / 10, .04, .05, .4, .47) for i in range(10)]
    elif style == 'black': [spoke(TAU * i / 5 + s * .09, .045, .05, .4, .47, .1, .73, sk=s * .13) for i in range(5) for s in (1, -1)]
    else: [spoke(TAU * i / 5, .12, .1, .4, .46) for i in range(5)]
    g.lathe([(.17, .2), (.17, .46), (.13, .49), (0, .49)], 'x', n=20, uv=col); g.lathe([(.08, .49), (.075, .51), (0, .51)], 'x', n=16, uv='dark'); [g.lathe([(.02, .45), (.02, .5), (0, .505)], 'x', (0, .125 * C(TAU * i / 5), .125 * S(TAU * i / 5)), 6, 'chrome') for i in range(5)]
    return g.done('Wheel_' + style, 40)
