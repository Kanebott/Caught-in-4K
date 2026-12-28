"""Architecture kit: real building pieces as smooth meshes. Studs, x right, y up, front = -z, ground y = 0. One mesh per surface:
Wall (brick, stone, rock or stucco picture), Trim (stone), Metal/paint bits with the small colour palette, Glass, Lit (warm windows), Leaf.
Everything on a wall is given as (u, y, out): u along the wall, out = towards the street."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TAU = math.tau
PAL = dict(iron='1b1c20', black='101114', charcoal='2c2e33', darkgrey='44474d', grey='6d7076', zinc='8d9298', galv='a9aeb2', white='e8e6e0', cream='d9ccb0', sand='bfa67c', terracotta='a5502e', soil='3a2a1e', wood='6b4427', oak='8f6238', walnut='3d2618', greendoor='1f4a3a', bluedoor='23415f', reddoor='7a2420', orangedoor='b8541f', brass='b08a3c',
           hydrant='c8a02a', hydrantred='a82c22', awning='23302b', awningred='6e1f22', awningblue='1f3350', awningcream='cfc3a6', tar='303236', tarlight='4a4c50', water='6f5338', copper='5f8f7c', bag='15161a', paper='cfc9bb', poster='c25a3a', poster2='3f7f8c', rubber='1a1a1c', lamp='ffe2ac', signred='b0342c', signgreen='1f6a48', bark='54402e', bark2='6a523a', pink='d98aa8', violet='7a62b0', yellow='e6b83a', leafdark='4d6b2c', white2='cfd4d8', neonpink='ff4fb0', neonblue='46d8ff')
NAMES = list(PAL)
def sw(n): i = NAMES.index(n); return ((i % 8 + .5) / 8, 1 - (i // 8 + .5) / 8)
TILE = dict(Brick=8., Stone=10., Rock=10., Stucco=16.)
def rot(rx=0, ry=0, rz=0):
    rx, ry, rz = np.radians([rx, ry, rz]); c, s = np.cos, np.sin
    return np.array([[c(ry), 0, s(ry)], [0, 1, 0], [-s(ry), 0, c(ry)]]) @ np.array([[1, 0, 0], [0, c(rx), -s(rx)], [0, s(rx), c(rx)]]) @ np.array([[c(rz), -s(rz), 0], [s(rz), c(rz), 0], [0, 0, 1]])


def _n(v): return (v - v.min()) / max(v.max() - v.min(), 1e-6)
def side(q): s = np.cross((0, 1, 0), q); return s / max(np.linalg.norm(s), 1e-6) if np.linalg.norm(s) > .1 else np.array((1., 0, 0))


class Build:
    """triangle lists per surface; surface name 'Wall', 'Trim', 'Bits', 'Glass', 'Lit', 'Leaf' ..."""
    def __init__(self, name, seed=1, tiles=None): self.name = name; self.cell = 7; self.T = {}; self.R = np.random.default_rng(seed); self.tiles = dict(Wall='Brick', Trim='Stone', Wall2='Stucco', **(tiles or {})) if not tiles else {**dict(Wall='Brick', Trim='Stone', Wall2='Stucco'), **tiles}; self.lights = []; self.texts = []; self.hull = []; self.spots = []

    def poly(self, m, P, n, uv=None, nrm=None):
        """convex polygon P (k, 3), turned so that it looks towards n; uv swatch name, array or None = tiled picture; nrm = smooth corner normals"""
        P = np.asarray(P, float); q = np.zeros(3)
        for i in range(len(P)): a, b = P[i], P[(i + 1) % len(P)]; q += np.cross(a, b)
        L = np.linalg.norm(q)
        if L < 1e-7: return
        q /= L; flip = q @ np.asarray(n, float) < 0; q = -q if flip else q
        if uv is None or isinstance(uv, str) and m not in ('Bits', 'Glass', 'Lit'):
            t = TILE[self.tiles.get(m, 'Stone')]; ax = int(np.argmax(np.abs(q) * (1, 1.02, 1))); U = np.stack([P[:, 2 if ax == 0 else 0], P[:, 1] if ax != 1 else P[:, 2]], 1) / t
        elif m == 'Lit': U = np.stack([(self.cell % 4 + .02 + .96 * _n(P @ side(q))) / 4, 1 - (self.cell // 4 + .98 - .96 * _n(P[:, 1])) / 2], 1)
        elif isinstance(uv, str): U = np.tile(sw(uv), (len(P), 1))
        else: U = np.asarray(uv, float)
        Q = np.tile(q, (len(P), 1)) if nrm is None else np.asarray(nrm, float); I = list(range(len(P))); I = I[::-1] if flip else I
        V = self.T.setdefault(m, []); [V.append((P[[I[0], I[i], I[i + 1]]], Q[[I[0], I[i], I[i + 1]]], U[[I[0], I[i], I[i + 1]]])) for i in range(1, len(I) - 1)]

    def box(self, m, x0, x1, y0, y1, z0, z1, uv=None, skip='', R=None, at=(0, 0, 0)):
        """skip: faces nobody sees, letters l r d u f b (f = -z)"""
        x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1); z0, z1 = min(z0, z1), max(z0, z1); f = lambda P: (np.asarray(P, float) @ np.asarray(R).T if R is not None else np.asarray(P, float)) + np.asarray(at, float); g = lambda n: np.asarray(R) @ np.array(n, float) if R is not None else np.array(n, float)
        for k, n, P in (('l', (-1, 0, 0), [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)]), ('r', (1, 0, 0), [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)]), ('d', (0, -1, 0), [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]),
                        ('u', (0, 1, 0), [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)]), ('f', (0, 0, -1), [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]), ('b', (0, 0, 1), [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])):
            if k not in skip: self.poly(m, f(P), g(n), uv)

    def rod(self, m, a, b, r, uv='iron', n=5, r2=None, caps=False):
        a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); d /= max(L, 1e-9); s = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); s /= np.linalg.norm(s); t = np.cross(d, s); r2 = r if r2 is None else r2
        A = [TAU * i / n + TAU / (2 * n) for i in range(n)]; D = [s * math.cos(q) + t * math.sin(q) for q in A]
        for i in range(n):
            u, v = D[i], D[(i + 1) % n]; self.poly(m, [a + u * r, a + v * r, b + v * r2, b + u * r2], u + v, uv, [u, v, v, u] if n > 4 else None)
        if caps: self.poly(m, [a + u * r for u in D], -d, uv); self.poly(m, [b + u * r2 for u in D], d, uv)

    def lathe(self, m, prof, c, n=10, uv='iron'):
        """prof [(radius, height)] bottom to top round a standing axis through c"""
        A = [(math.cos(TAU * i / n), math.sin(TAU * i / n)) for i in range(n + 1)]
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            s = np.array((y1 - y0, r0 - r1)); s = s / max(np.linalg.norm(s), 1e-9)
            for i in range(n):
                p, q = A[i], A[i + 1]; N = [np.array((a[0] * s[0], s[1], a[1] * s[0])) for a in (p, q, q, p)]; self.poly(m, [(c[0] + p[0] * r0, c[1] + y0, c[2] + p[1] * r0), (c[0] + q[0] * r0, c[1] + y0, c[2] + q[1] * r0), (c[0] + q[0] * r1, c[1] + y1, c[2] + q[1] * r1), (c[0] + p[0] * r1, c[1] + y1, c[2] + p[1] * r1)], N[0] + N[1], uv, N)

    def sweep(self, m, path, prof, uv=None, ends=True):
        """moulding: plan path [(x, z)] walked with the street on the left (front from +x to -x seen from above means outward = -z), profile [(out, y)] bottom to top"""
        P = np.asarray(path, float); k = len(P); D = P[1:] - P[:-1]; D /= np.linalg.norm(D, axis=1, keepdims=True); O = np.stack([D[:, 1], -D[:, 0]], 1); M = []
        for i in range(k):
            a, b = O[max(i - 1, 0)], O[min(i, k - 2)]; q = a + b; q /= max(q @ q / 2, .3); M.append(q)
        S = [[(P[i][0] + M[i][0] * o, y, P[i][1] + M[i][1] * o) for o, y in prof] for i in range(k)]
        for i in range(k - 1):
            for j in range(len(prof) - 1):
                (o0, y0), (o1, y1) = prof[j], prof[j + 1]; n = np.array((O[i][0] * (y1 - y0), -(o1 - o0), O[i][1] * (y1 - y0))); self.poly(m, [S[i][j], S[i + 1][j], S[i + 1][j + 1], S[i][j + 1]], n, uv)
        if ends:
            for i, s in ((0, -1), (k - 1, 1)): d = D[0] if i == 0 else D[-1]; self._cap(m, S[i], (d[0] * s, 0, d[1] * s), uv)

    def _cap(self, m, L, n, uv):                                   # a profile end: slices from the wall line, good for every profile that only goes outwards
        base = np.array(L[0]); top = np.array(L[-1])
        for a, b in zip(L, L[1:]):
            a, b = np.array(a), np.array(b); t = lambda p: base + (top - base) * ((p[1] - base[1]) / max(top[1] - base[1], 1e-9)); self.poly(m, [t(a), a, b, t(b)], n, uv)

    # ---- result
    def meshes(self):
        out = {}
        for m, L in self.T.items():
            P = np.concatenate([a for a, b, c in L]); Nn = np.concatenate([b for a, b, c in L]); U = np.concatenate([c for a, b, c in L]); X = np.concatenate([np.round(P, 3), np.round(Nn / np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-9), 2), np.round(U, 4)], 1)
            Q, f, idx = np.unique(X, axis=0, return_index=True, return_inverse=True); idx = idx.reshape(-1, 3); idx = idx[(idx[:, 0] != idx[:, 1]) & (idx[:, 1] != idx[:, 2]) & (idx[:, 0] != idx[:, 2])]; lo, hi = Q[:, :3].min(0), Q[:, :3].max(0); c = (lo + hi) / 2
            out[m] = dict(name='City_%s_%s' % (self.name, m), pos=(Q[:, :3] - c).astype('f4'), nrm=Q[:, 3:6].astype('f4'), uv=Q[:, 6:].astype('f4'), idx=idx.astype('u4'), c=c.tolist(), s=(hi - lo).tolist())
        return out
    def tris(self): return {m: len(L) for m, L in self.T.items()}


class Face:
    """one side of a building. T(u, y, out) -> world. side: f(ront) b(ack) l r"""
    def __init__(self, B, side, w, d, x=0, z=0):
        self.B, self.side = B, side; self.half = w if side in 'fb' else d; self.n = np.array(dict(f=(0, 0, -1), b=(0, 0, 1), l=(-1, 0, 0), r=(1, 0, 0))[side], float); self.u = np.array(dict(f=(1, 0, 0), b=(-1, 0, 0), l=(0, 0, 1), r=(0, 0, -1))[side], float); self.o = np.array((x, 0, z), float) + self.n * (d if side in 'fb' else w); self.up = np.array((0., 1, 0)); self.holes = []
    def T(self, u, y, out=0): return self.o + self.u * u + self.up * y + self.n * out
    def dirv(self, u, y, out): return self.u * u + self.up * y + self.n * out
    def quad(self, m, L, n, uv=None, nrm=None): self.B.poly(m, [self.T(*p) for p in L], self.dirv(*n), uv, None if nrm is None else [self.dirv(*q) for q in nrm])
    def box(self, m, u0, u1, y0, y1, o0, o1, uv=None, skip='b'):
        """skip letters: l r d u f(ront = street side) b(ack)"""
        for k, n, P in (('l', (-1, 0, 0), [(u0, y0, o0), (u0, y1, o0), (u0, y1, o1), (u0, y0, o1)]), ('r', (1, 0, 0), [(u1, y0, o0), (u1, y1, o0), (u1, y1, o1), (u1, y0, o1)]), ('d', (0, -1, 0), [(u0, y0, o0), (u1, y0, o0), (u1, y0, o1), (u0, y0, o1)]),
                        ('u', (0, 1, 0), [(u0, y1, o0), (u1, y1, o0), (u1, y1, o1), (u0, y1, o1)]), ('f', (0, 0, 1), [(u0, y0, o1), (u1, y0, o1), (u1, y1, o1), (u0, y1, o1)]), ('b', (0, 0, -1), [(u0, y0, o0), (u1, y0, o0), (u1, y1, o0), (u0, y1, o0)])):
            if k not in skip: self.quad(m, P, n, uv)
    def rod(self, m, a, b, r, uv='iron', n=4, **k): self.B.rod(m, self.T(*a), self.T(*b), r, uv, n, **k)

    # ---- wall with real openings
    def wall(self, m, y0, y1, u0=None, u1=None):
        """opening = dict(u, y, w, h, arch); u is the middle. Arched ones end in a half circle inside h"""
        u0 = -self.half if u0 is None else u0; u1 = self.half if u1 is None else u1; H = [h for h in self.holes if h['y'] < y1 - 1e-6 and h['y'] + h['h'] > y0 + 1e-6 and h['u'] + h['w'] / 2 > u0 and h['u'] - h['w'] / 2 < u1]
        ys = sorted({y0, y1} | {min(max(v, y0), y1) for h in H for v in (h['y'], h['y'] + h['h'])})
        for a, b in zip(ys, ys[1:]):
            if b - a < 1e-6: continue
            c = u0
            for h in sorted((h for h in H if h['y'] < (a + b) / 2 < h['y'] + h['h']), key=lambda h: h['u']):
                l, r = h['u'] - h['w'] / 2, h['u'] + h['w'] / 2
                if l > c + 1e-6: self.quad(m, [(c, a, 0), (l, a, 0), (l, b, 0), (c, b, 0)], (0, 0, 1))
                c = r
            if u1 > c + 1e-6: self.quad(m, [(c, a, 0), (u1, a, 0), (u1, b, 0), (c, b, 0)], (0, 0, 1))
        for h in H:
            if h.get('arch') and y0 <= h['y'] + h['h'] <= y1 + 1e-6:
                r = h['w'] / 2; cy = h['y'] + h['h'] - r; A = [math.pi * i / 12 for i in range(13)]
                for s in (1, -1):
                    for p, q in zip(A[:7], A[1:7]): self.quad(m, [(h['u'] + s * r, cy + r, 0), (h['u'] + s * r * math.cos(p), cy + r * math.sin(p), 0), (h['u'] + s * r * math.cos(q), cy + r * math.sin(q), 0)], (0, 0, 1))
    def ring(self, h, grow=0):
        """outline of an opening from the left foot over the top to the right foot"""
        u, y, w, H = h['u'], h['y'], h['w'] / 2 + grow, h['h'] + grow
        if not h.get('arch'): return [(u - w, y), (u - w, y + H), (u + w, y + H), (u + w, y)]
        r = w; cy = y + H - r; return [(u - w, y)] + [(u - r * math.cos(math.pi * i / 12), cy + r * math.sin(math.pi * i / 12)) for i in range(13)] + [(u + w, y)]
    def strip(self, m, A, oa, B_, ob, uv=None, close=False, face=None):
        """band between two outlines (same number of points)"""
        n = len(A); k = n if close else n - 1
        for i in range(k):
            j = (i + 1) % n; P = [(*A[i], oa), (*A[j], oa), (*B_[j], ob), (*B_[i], ob)]; c = np.mean(P, 0); self.quad(m, P, face(c) if callable(face) else face, uv)
    def surround(self, m, h, w=.5, out=.35, uv=None, step=True):
        """moulded frame round an opening: two steps"""
        cu, cy = h['u'], h['y'] + h['h'] * .5
        A, B_, C_ = self.ring(h), self.ring(h, w * .55), self.ring(h, w); outw = lambda c: (c[0] - cu, max(c[1] - cy, 0) * 1.0 if h.get('arch') else (c[1] - cy if c[1] > h['y'] + h['h'] - .05 else 0), 0); inw = lambda c: tuple(-v for v in outw(c))
        self.strip(m, A, 0, A, out * .6, uv, face=inw); self.strip(m, A, out * .6, B_, out * .6, uv, face=(0, 0, 1)); self.strip(m, B_, out * .6, B_, out, uv, face=inw); self.strip(m, B_, out, C_, out, uv, face=(0, 0, 1)); self.strip(m, C_, out, C_, 0, uv, face=outw)

    def window(self, h, frame='white', lit=False, deep=.75, bars=1, blind=None, reveal='Wall', glass='Glass'):
        """what sits in the opening: reveal, sash frame, two panes one behind the other, a roller blind"""
        u, y, w, H, ar = h['u'], h['y'], h['w'], h['h'], h.get('arch'); A = self.ring(h); cu, cy = u, y + H / 2; inw = lambda c: (cu - c[0], cy - c[1], 0) if ar else ((cu - c[0], 0, 0) if abs(abs(c[0] - cu) - w / 2) < .02 else (0, -1, 0))
        self.strip(reveal, A, 0, A, -deep, face=inw); self.quad(reveal, [(u - w / 2, y, 0), (u + w / 2, y, 0), (u + w / 2, y, -deep), (u - w / 2, y, -deep)], (0, 1, 0))
        f = .26; o = -deep + .32; I = self.ring(dict(h, w=w - 2 * f, h=H - f, y=y)); I = [(p, max(q, y + f)) if i in (0, len(I) - 1) else (p, q) for i, (p, q) in enumerate(I)]; self.strip('Bits', A, o, I, o, frame, face=(0, 0, 1)); self.strip('Bits', I, o, I, -deep + .06, frame, face=inw); self.box('Bits', u - w / 2, u + w / 2, y, y + f, -deep, o, frame, 'bdlr')
        mid = y + (H - (w / 2 if ar else 0)) * .5; self.box('Bits', u - w / 2 + f, u + w / 2 - f, mid - .13, mid + .13, -deep, o - .02, frame, 'blr')
        for i in range(1, bars): v = u - w / 2 + w * i / bars; self.box('Bits', v - .06, v + .06, y + f, y + H - f, -deep, o - .1, frame, 'bdu')
        self.B.cell = int(self.B.R.integers(7)) if lit else 7; g = 'Lit' if lit else glass; oo = -deep + .06
        if ar: P = self.ring(dict(h, w=w - f, h=H - f * .5)); self.quad(g, [(p, max(q, y), oo) for p, q in P], (0, 0, 1), 'lamp' if lit else 'black')
        else: self.quad(g, [(u - w / 2, y, oo), (u + w / 2, y, oo), (u + w / 2, y + H, oo), (u - w / 2, y + H, oo)], (0, 0, 1), 'lamp' if lit else 'black')
        self.B.cell = 7
        if blind and not ar and not lit: b = y + H - (H - f) * blind; self.quad('Bits', [(u - w / 2 + f, b, oo + .03), (u + w / 2 - f, b, oo + .03), (u + w / 2 - f, y + H - f, oo + .03), (u - w / 2 + f, y + H - f, oo + .03)], (0, 0, 1), 'cream' if lit else 'sand')
    def sill(self, h, m='Trim', out=.6, t=.4, over=.35, brackets=True, uv=None):
        a, b = h['u'] - h['w'] / 2 - over, h['u'] + h['w'] / 2 + over; self.box(m, a, b, h['y'] - t, h['y'], 0, out, uv); self.quad(m, [(a, h['y'], out), (b, h['y'], out), (b, h['y'] + .04, 0), (a, h['y'] + .04, 0)], (0, 1, 0), uv)
        if brackets: [self.box(m, x - .16, x + .16, h['y'] - t - .4, h['y'] - t, 0, out * .55, uv, 'bu') for x in (a + .4, b - .4)]
    def hood(self, h, kind='flat', m='Trim', uv=None):
        u, w, t = h['u'], h['w'] / 2, h['y'] + h['h']
        if kind == 'flat': self.box(m, u - w - .4, u + w + .4, t, t + .75, 0, .28, uv); self.shelf(m, u - w - .65, u + w + .65, t + .75, .75, .42, uv)
        if kind == 'key':
            n = 5
            for i in range(n):                                       # splayed stones, the middle one taller
                a, b = -1 + 2 * i / n, -1 + 2 * (i + 1) / n; k = 1.35 if i == n // 2 else 1; o = .34 if i == n // 2 else .2; q = 1.22; P = [(u + a * (w + .15), t), (u + b * (w + .15), t), (u + b * (w + .15) * q, t + .95 * k), (u + a * (w + .15) * q, t + .95 * k)]; c = np.mean(P, 0); self.quad(m, [(*p, o) for p in P], (0, 0, 1), uv); self.strip(m, P, 0, P, o, uv, True, face=lambda r, c=c: (r[0] - c[0], r[1] - c[1], 0))
        if kind == 'pediment':
            self.box(m, u - w - .35, u + w + .35, t, t + .55, 0, .3, uv); a = w + .95; y = t + .55; self.shelf(m, u - a, u + a, y, .8, .3, uv); y += .3; p = 1.25; self.quad(m, [(u - a, y, .35), (u + a, y, .35), (u, y + p, .35)], (0, 0, 1), uv)
            for s in (1, -1): self.quad(m, [(u + s * a, y, 0), (u + s * a, y, .85), (u, y + p, .85), (u, y + p, 0)], (s, 1, 0), uv); self.quad(m, [(u + s * a, y, .85), (u + s * a, y - .02, .85), (u, y + p - .34, .85), (u, y + p, .85)], (0, 0, 1), uv); self.quad(m, [(u + s * (a - .3), y, .35), (u + s * (a - .3), y, .85), (u, y + p - .34, .85), (u, y + p - .34, .35)], (0, -1, 0), uv)
            [self.box(m, u + s * (w + .1) - .2, u + s * (w + .1) + .2, t - .55, t + .55, 0, .55, uv, 'bu') for s in (1, -1)]
        if kind == 'step': self.box(m, u - w - .9, u + w + .9, t + .15, t + .75, 0, .22, uv); self.box(m, u - w - .9, u - w - .25, t - .6, t + .15, 0, .22, uv, 'bu'); self.box(m, u + w + .25, u + w + .9, t - .6, t + .15, 0, .22, uv, 'bu')
    def shelf(self, m, a, b, y, out, t, uv=None):
        """small cornice shelf with a slanted underside"""
        P = [(0, y - .28), (out * .55, y), (out, y + .04), (out, y + t * .7), (out * .9, y + t), (0, y + t + .08)]
        for (o0, y0), (o1, y1) in zip(P, P[1:]): self.quad(m, [(a, y0, o0), (b, y0, o0), (b, y1, o1), (a, y1, o1)], (0, -(o1 - o0), y1 - y0), uv)
        for s, u in ((-1, a), (1, b)): self.quad(m, [(u, y - .28, 0), (u, y, out * .55), (u, y + .04, out), (u, y + t * .7, out), (u, y + t * .7, 0)], (s, 0, 0), uv); self.quad(m, [(u, y + t * .7, 0), (u, y + t * .7, out), (u, y + t, out * .9), (u, y + t + .08, 0)], (s, 0, 0), uv)
    def archstones(self, h, m='Trim', w=.95, n=9, out=.24, two=None):
        """separate wedge stones round an arch, as on old townhouses"""
        r = h['w'] / 2; cy = h['y'] + h['h'] - r
        for i in range(n):
            a, b = math.pi * i / n + .015, math.pi * (i + 1) / n - .015; k = w * (1.3 if i == n // 2 else 1.08 if i % 2 == 0 else .92); o = out * (1.5 if i == n // 2 else 1); A = [(-math.cos(t) * r + h['u'], math.sin(t) * r + cy) for t in (a, (a + b) / 2, b)]; Q = [(-math.cos(t) * (r + k) + h['u'], math.sin(t) * (r + k) + cy) for t in (b, (a + b) / 2, a)]; P = A + Q; c = np.mean(P, 0)
            mm = two if two and i % 2 else m; self.quad(mm, [(*A[0], o), (*A[1], o), (*Q[1], o), (*Q[2], o)], (0, 0, 1)); self.quad(mm, [(*A[1], o), (*A[2], o), (*Q[0], o), (*Q[1], o)], (0, 0, 1)); self.strip(mm, P, 0, P, o, None, True, face=lambda q, c=c: (q[0] - c[0], q[1] - c[1], 0))
    def railing(self, u0, u1, y, out0, out1, h=2.6, step=.62, fancy=True, floor=True, uv='iron'):
        """iron balcony: floor grate, bars, hand rail, small scrolls"""
        if floor: self.box('Bits', u0, u1, y - .22, y, 0, out1, uv); [self.box('Bits', x - .12, x + .12, y - .95, y - .22, 0, out1 * .7, uv, 'bu') for x in (u0 + .5, u1 - .5)]
        for yy, r in ((y + h, .11), (y + .28, .07), (y + h - .5, .06)):
            self.box('Bits', u0, u1, yy - r, yy + r, out1 - r, out1 + r, uv, ''); [self.box('Bits', x - r, x + r, yy - r, yy + r, out0, out1, uv, 'bf') for x in (u0, u1)]
        n = max(2, int(round((u1 - u0) / step)))
        for i in range(n + 1): x = u0 + (u1 - u0) * i / n; e = .10 if i in (0, n) else .045; self.box('Bits', x - e, x + e, y, y + h + (.25 if i in (0, n) else 0), out1 - e, out1 + e, uv, 'd' if i in (0, n) else 'du')
        for x in (u0, u1):
            for i in range(1, max(2, int((out1 - out0) / step))): o = out1 - i * step; self.box('Bits', x - .045, x + .045, y, y + h, o - .045, o + .045, uv, 'du')
        if fancy:
            for i in range(0, n, 2):
                c = u0 + (u1 - u0) * (i + .5) / n; r = (u1 - u0) / n * .5; K = [(c + r * math.cos(TAU * k / 8), y + h * .52 + r * 1.5 * math.sin(TAU * k / 8)) for k in range(8)]; J = [(c + (p - c) * .62, y + h * .52 + (q - y - h * .52) * .72) for p, q in K]; self.strip('Bits', K, out1, J, out1, uv, True, face=(0, 0, 1)); self.strip('Bits', K, out1 - .02, J, out1 - .02, uv, True, face=(0, 0, -1))
    def ac(self, u, y, w=2.3, h=1.7, o=1.5):
        """window air conditioner"""
        self.box('Bits', u - w / 2, u + w / 2, y, y + h, -.5, o, 'white'); self.box('Bits', u - w / 2 + .15, u + w / 2 - .15, y + .15, y + h - .15, o, o + .04, 'galv'); [self.box('Bits', u - w / 2 + .15, u + w / 2 - .15, q, q + .07, o + .04, o + .1, 'grey', 'blr') for q in np.linspace(y + .25, y + h - .32, 7)]
        [self.box('Bits', s * w * .5 + u, s * (w * .5 + .02) + u, y + .4, y + h - .4, .5, o - .2, 'grey', 'b') for s in (1, -1)]; [self.box('Bits', u + s * w * .36 - .05, u + s * w * .36 + .05, y - .5, y, 0, .9, 'darkgrey', 'bu') for s in (1, -1)]
    def pot(self, u0, u1, y, out=1.15, uv='terracotta', o0=.1): self.box('Bits', u0, u1, y, y + .8, o0, out, uv, 'bd'); self.box('Bits', u0 - .08, u1 + .08, y + .8, y + .98, o0, out + .08, uv, ''); self.box('Bits', u0, u1, y - .02, y, o0, out, uv, 'ulrfb')
    def leafcard(self, c, right, down, cell, bend=0.):
        """one card of the leaf picture, both sides; c = top middle (hang) ; right and down are full vectors in (u, y, out)"""
        c, r, d = (np.array(v, float) for v in (c, right, down)); i, j = cell % 2, cell // 2; e = .012; U = [(i * .5 + e, 1 - j * .5 - e), (i * .5 + .5 - e, 1 - j * .5 - e), (i * .5 + .5 - e, .5 - j * .5 + e), (i * .5 + e, .5 - j * .5 + e)]; n = np.cross(r, d); n /= np.linalg.norm(n); m = d * .5 + n * bend; V = [(c - r / 2, c + r / 2, c + r / 2 + m, c - r / 2 + m), (c - r / 2 + m, c + r / 2 + m, c + r / 2 + d, c - r / 2 + d)]
        for k, q in enumerate(V):
            a, b = (U[0][1], (U[0][1] + U[2][1]) / 2) if k == 0 else ((U[0][1] + U[2][1]) / 2, U[2][1]); uv = [(U[0][0], a), (U[1][0], a), (U[1][0], b), (U[0][0], b)]; soft = [(0, 1, .9)] * 4
            for s in (1, -1): self.quad('Leaf', [tuple(p) for p in q], tuple(n * s), uv, soft)
    def ivy(self, u0, u1, y, L, cell=0, out=1.0, dens=1.):
        """hanging plants: a curtain of cards that sticks out at the top and falls against the wall"""
        R = self.B.R; n = max(3, int((u1 - u0) / 1.15 * dens))
        for i in range(n):
            u = u0 + (u1 - u0) * (i + .5) / n + R.uniform(-.3, .3); w = R.uniform(2.3, 3.3); l = L * R.uniform(.55, 1.05); o = out + R.uniform(-.25, .5); a = R.uniform(-.45, .45); self.leafcard((u, y + R.uniform(0, .5), o), (w * math.cos(a), 0, w * math.sin(a)), (R.uniform(-.3, .3), -l, -.35), cell if R.random() < .85 else 1 - cell, .3)
        self.tuft((u0 + u1) / 2, y + .1, out * .8, (u1 - u0) / 2, .8, .8, int(6 + (u1 - u0) * 1.2), 2, 1.9)
    def tuft(self, u, y, o, ru, ry, ro, n, cell=2, size=2.2):
        R = self.B.R
        for i in range(n): p = (u + R.uniform(-1, 1) * ru, y + R.uniform(-.3, 1) * ry, o + R.uniform(-1, 1) * ro); a, b = R.uniform(0, TAU), R.uniform(-.5, .5); s = size * R.uniform(.8, 1.2); r = (math.cos(a) * s, 0, math.sin(a) * s); d = (math.sin(b) * math.sin(a) * s, -math.cos(b) * s, -math.sin(b) * math.cos(a) * s); self.leafcard(np.array(p) - np.array(d) / 2, r, d, cell)
    def lantern(self, u, y, out=.95, light=True):
        """wall lamp on a curved arm"""
        T = [(u, y + .5, 0), (u, y + 1.0, .35), (u, y + 1.0, .75), (u, y + .8, out)]; [self.rod('Bits', a, b, .07) for a, b in zip(T, T[1:])]; self.box('Bits', u - .18, u + .18, y + .1, y + .9, 0, .1, 'iron'); c = self.T(u, y, out); self.B.lathe('Lit', [(.17, -.55), (.30, .28)], c, 6, 'lamp'); self.B.lathe('Bits', [(.0, -.75), (.2, -.6), (.2, -.52)], c, 6); self.B.lathe('Bits', [(.42, .27), (.36, .42), (.12, .72), (.04, .9)], c, 6); [self.B.rod('Bits', c + (math.cos(a) * .2, -.55, math.sin(a) * .2), c + (math.cos(a) * .34, .28, math.sin(a) * .34), .03, n=3) for a in np.arange(6) * TAU / 6]
        if light: self.B.lights.append((*self.T(u, y - .2, out + .5), 17))
    def awning(self, u0, u1, y, out=4.2, drop=2.4, uv='awning', kind='round'):
        n = 6 if kind == 'round' else 1; P = [(out * math.sin(math.pi / 2 * i / n), y - drop + drop * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)] if kind == 'round' else [(0, y), (out, y - drop)]
        for (o0, y0), (o1, y1) in zip(P, P[1:]): self.quad('Bits', [(u0, y0, o0), (u1, y0, o0), (u1, y1, o1), (u0, y1, o1)], (0, 1, .5), uv); self.quad('Bits', [(u0, y0 - .05, o0), (u1, y0 - .05, o0), (u1, y1 - .05, o1), (u0, y1 - .05, o1)], (0, -1, -.5), uv); [self.quad('Bits', [(u, y0, o0), (u, y1, o1), (u, y - drop, o1), (u, y - drop, o0)], (s, 0, 0), uv) for u, s in ((u0, -1), (u1, 1))]
        self.box('Bits', u0, u1, y - drop - .75, y - drop, out - .04, out, uv, ''); [self.box('Bits', u, u + .04 * s, y - drop - .75, y - drop, 0, out, uv, 'b') for u, s in ((u0, 1), (u1, -1))]
    def door(self, h, col='walnut', two=True, deep=1.1, glass=True, transom=True, lit=True):
        """panelled door (one or two leaves) in an opening, fanlight above"""
        u, y, w, H, ar = h['u'], h['y'], h['w'], h['h'], h.get('arch'); A = self.ring(h); inw = lambda c: (u - c[0], 0, 0) if abs(abs(c[0] - u) - w / 2) < .02 else (u - c[0], y + H * .5 - c[1], 0); self.strip('Trim', A, 0, A, -deep, face=inw); self.quad('Trim', [(u - w / 2, y, 0), (u + w / 2, y, 0), (u + w / 2, y, -deep), (u - w / 2, y, -deep)], (0, 1, 0))
        top = y + H - (w / 2 if ar else 1.5 if transom else 0); o = -deep + .3; self.quad('Lit' if lit else 'Glass', [(p, max(q, top), -deep + .08) for p, q in A[1:-1]] if ar else [(u - w / 2, top, -deep + .08), (u + w / 2, top, -deep + .08), (u + w / 2, y + H, -deep + .08), (u - w / 2, y + H, -deep + .08)], (0, 0, 1), 'lamp')
        self.box('Bits', u - w / 2, u + w / 2, top - .18, top + .18, -deep, o + .1, col, 'blr'); I = self.ring(dict(h, w=w - .5, h=H - .25)); self.strip('Bits', A, o, I, o, col, face=(0, 0, 1)); [self.box('Bits', u + s * .9 - .05, u + s * .9 + .05, top, y + H - (.5 if ar else .1), -deep, o - .05, col, 'bdu') for s in (0, 1, -1) if w > 3.5 or s == 0]
        n = 2 if two else 1; L = (w - .5) / n
        for i in range(n):
            a = u - w / 2 + .25 + L * i; b = a + L; self.box('Bits', a + .03, b - .03, y + .05, top - .18, -deep, o - .12, col, 'bd'); q = o - .12; m = y + (top - y) * .36; g = .28 if two else .5
            for y0, y1, gl in ((y + .4, m - .2, False), (m + .2, top - .6, glass)): self.box('Bits', a + g, b - g, y0, y1, q, q + .10, col, 'b'); self.quad('Lit' if gl and lit else 'Glass' if gl else 'Bits', [(a + g + .16, y0 + .16, q + .105), (b - g - .16, y0 + .16, q + .105), (b - g - .16, y1 - .16, q + .105), (a + g + .16, y1 - .16, q + .105)], (0, 0, 1), 'lamp' if gl else col)
            k = b - .2 if i == 0 and two else a + .22; self.B.lathe('Bits', [(0, -.12), (.12, 0), (0, .12)], self.T(k, y + (top - y) * .42, q + .2), 6, 'brass')
        self.box('Bits', u - w / 2 + .25, u + w / 2 - .25, y, y + .35, -deep, o - .02, 'brass', 'blr')
    def stoop(self, u, y, w=5.2, run=None, m='Trim', post=True):
        """front steps up to height y with sloped cheek walls, round newel posts and iron hand rails"""
        n = max(2, int(round(y / .85))); t = 1.05; land = 1.6; run = land + n * t; a, b = u - w / 2, u + w / 2
        self.quad(m, [(a, y, 0), (b, y, 0), (b, y, land), (a, y, land)], (0, 1, 0))
        for i in range(n): y1 = y - y * i / n; y0 = y - y * (i + 1) / n; o = land + t * i; self.quad(m, [(a, y0, o), (b, y0, o), (b, y1, o), (a, y1, o)], (0, 0, 1)); (i < n - 1) and self.quad(m, [(a, y0, o), (b, y0, o), (b, y0, o + t), (a, y0, o + t)], (0, 1, 0)); self.box(m, a, b, y1 - .16, y1, o, o + .12, None, 'blr')
        c = .75; e = run - t * .2
        for s, x in ((-1, a - c), (1, b)):
            x0, x1 = x, x + c; S = [(y + .55, 0), (y + .55, land + .2), (1.25, e), (0, e)]; 
            for (ya, oa), (yb, ob) in zip(S, S[1:]): self.quad(m, [(x0, ya, oa), (x1, ya, oa), (x1, yb, ob), (x0, yb, ob)], (0, ob - oa, ya - yb))
            for xx, d in ((x0, -1), (x1, 1)): self.quad(m, [(xx, 0, 0), (xx, y + .55, 0), (xx, y + .55, land + .2), (xx, 1.25, e), (xx, 0, e)], (d, 0, 0))
            for (ya, oa), (yb, ob) in zip(S[:2], S[1:3]): self.quad(m, [(x0 - .12, ya + .18, oa), (x1 + .12, ya + .18, oa), (x1 + .12, yb + .18, ob), (x0 - .12, yb + .18, ob)], (0, 1, .3)); [self.quad(m, [(xx, ya - .05, oa), (xx, ya + .18, oa), (xx, yb + .18, ob), (xx, yb - .05, ob)], (d, 0, 0)) for xx, d in ((x0 - .12, -1), (x1 + .12, 1))]
            xm = (x0 + x1) / 2; self.B.lathe(m, [(.62, 0), (.62, .4), (.5, .5), (.5, 2.5), (.62, 2.6), (.6, 2.95), (.38, 3.3), (0, 3.42)], self.T(xm, 0, e + .3), 12, None) if post else None
            H = 2.2; P = [(xm, y + .55 + H, .1), (xm, y + .55 + H, land + .2), (xm, 1.25 + H, e)]; [self.rod('Bits', p, q, .09, n=5) for p, q in zip(P, P[1:])]
            for i in range(8): q = i / 7; p = np.array(P[1]) * (1 - q) + np.array(P[2]) * q; self.rod('Bits', tuple(p), (p[0], p[1] - H, p[2]), .05, n=4)
        for i in range(n): self.B.hull.append((self.T((a + b) / 2, (y - y * i / n) / 2, land + t * (i - .5) if i else land / 2), (w, y - y * i / n, t if i else land), self.side))
        for x in (a - c / 2, b + c / 2): self.B.hull.append((self.T(x, (y * .5 + 1.2) / 2, e / 2), (c, y * .5 + 1.2, e), self.side))
        return run
    def quoins(self, y0, y1, m='Trim', big=1.6, small=1.0, h=1.05, out=.2, two=None):
        n = int((y1 - y0) / h); h = (y1 - y0) / n
        for i in range(n):
            w = big if i % 2 else small
            for s in (1, -1): a, b = sorted((s * self.half, s * (self.half - w))); self.box(two if two and i % 3 == 0 else m, a - (out if s < 0 else 0), b + (out if s > 0 else 0), y0 + i * h + .06, y0 + (i + 1) * h - .06, -.05, out, None, 'b')
