"""Smooth mesh kit for Caught in 4K (runs inside Blender's Python: numpy + mathutils). Space = Roblox studs: x right, y up, front = -Z.
A Geo is a face soup with one uv per corner; done() welds it, splits normals at hard edges and gives plain arrays."""
import math
import numpy as np
S, C, TAU = math.sin, math.cos, math.tau

# ---- palette: one small picture, every untinted face points at one swatch
PAL = dict(black='0c0d10', trim='1a1c21', rubber='202227', dark='2a2d34', grey='4b505b', mid='7d8592', silver='b6bdc9', chrome='dde3ec', white='f7f9fc', lamp='fffbe8', drl='ffffff', amber='ff9b1f', red='e01824', deepred='7a0b14',
           brake='c9ced8', caliper='e0241c', gold='d9a72e', yellow='ffd21f', blue='2468e0', tan='b98a5e', cream='e9dcc3', brown='5a3825', wine='6b1c28', plate='eef1f5', ink='14161c', lens='30353f', green='2f9e54', orange='f06a1c', carbon='23262c', seat='33363e', skin='f2b98c',
           wood='8a5a34', steel='9aa3b2', sole='f4f4f0', gum='b98352', pink='ff6fa8', teal='1fb8b0', purple='6b3fd0', navy='1f2f5c', taxi='16181d', glow='8fe4ff')
NAMES = list(PAL)
def sw(n): i = NAMES.index(n); return ((i % 8 + .5) / 8, 1 - (i // 8 + .5) / 8)


def pchip(keys, x):
    """monotone cubic through (x, y) keys"""
    k = np.array(sorted(keys), float); X, Y = k[:, 0], k[:, 1]; x = np.asarray(x, float)
    if len(X) == 1: return np.full(x.shape, Y[0])
    h = np.diff(X); d = np.diff(Y) / h; m = np.zeros(len(X)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(X) - 1):
        if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    i = np.clip(np.searchsorted(X, x) - 1, 0, len(h) - 1); t = np.clip((x - X[i]) / h[i], 0, 1)
    return (2 * t ** 3 - 3 * t ** 2 + 1) * Y[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i] + (-2 * t ** 3 + 3 * t ** 2) * Y[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1]


def fillet(P, f, n=4, seg=2):
    """polyline with corners rounded: P (k, d), f = share of the shorter neighbour edge used by each inner corner"""
    P = np.asarray(P, float); out = [P[0]]; f = [f] * len(P) if np.isscalar(f) else f; k = len(P); L = np.linalg.norm(P[1:] - P[:-1], axis=1); q = [0, *[f[i] * min(L[i - 1], L[i]) for i in range(1, k - 1)], 0]; m = [min(1, .96 * L[i] / max(q[i] + q[i + 1], 1e-9)) for i in range(k - 1)]          # neighbours never overlap, or the skin folds back on itself
    for i in range(1, len(P) - 1):
        L0, L1 = np.linalg.norm(P[i] - P[i - 1]), np.linalg.norm(P[i + 1] - P[i]); r = q[i] * min(m[i - 1], m[i]); a = P[i] + (P[i - 1] - P[i]) / max(L0, 1e-9) * r; b = P[i] + (P[i + 1] - P[i]) / max(L1, 1e-9) * r
        out += [out[-1] + (a - out[-1]) * j / seg for j in range(1, seg)] + [(1 - t) ** 2 * a + 2 * t * (1 - t) * P[i] + t * t * b for t in np.linspace(0, 1, n)]
    out += [out[-1] + (P[-1] - out[-1]) * j / seg for j in range(1, seg + 1)]; return np.array(out)


def curve(pts, n=6, closed=False):
    """Catmull-Rom through points"""
    P = np.asarray(pts, float); k = len(P); out = []
    g = (lambda i: P[i % k]) if closed else (lambda i: P[i] if 0 <= i < k else (2 * P[0] - P[1] if i < 0 else 2 * P[-1] - P[-2]))
    for i in range(k if closed else k - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for j in range(n): t = j / n; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed: out.append(P[-1])
    return np.array(out)


class Geo:
    def __init__(self): self.V, self.F, self.U = [], [], []

    def add(self, V, F, uv='black', flip=False):
        """uv: swatch name, or list per face of corner uvs, or array per vertex"""
        o = len(self.V); self.V += [tuple(map(float, v)) for v in V]; one = sw(uv) if isinstance(uv, str) else None; per = isinstance(uv, np.ndarray)
        for i, f in enumerate(F):
            f = list(f); u = [one] * len(f) if one else [tuple(uv[j]) for j in f] if per else list(uv[i])
            if flip: f.reverse(); u = u[::-1]
            self.F.append([o + j for j in f]); self.U.append(u)
        return self

    def join(self, g, R=None, t=(0, 0, 0), k=1):
        V = np.array(g.V) * k; V = V @ np.asarray(R).T if R is not None else V; o = len(self.V); self.V += [tuple(v) for v in V + np.array(t)]; self.F += [[o + j for j in f] for f in g.F]; self.U += g.U
        if (R is not None and np.linalg.det(R) < 0) or np.prod(k) < 0:
            for i in range(len(self.F) - len(g.F), len(self.F)): self.F[i] = self.F[i][::-1]; self.U[i] = self.U[i][::-1]
        return self

    def mirror(self):
        """copy to the other side of x = 0"""
        g = Geo(); g.V, g.F, g.U = list(self.V), [list(f) for f in self.F], list(self.U); return self.join(g, np.diag((-1., 1, 1)))

    # ---- solids
    def grid(self, P, uv='black', flip=False, wrap=False):
        """P (a, b, 3) surface; wrap closes the b direction"""
        P = np.asarray(P); a, b = P.shape[:2]; J = b if wrap else b - 1; F = [(i * b + j, i * b + (j + 1) % b, (i + 1) * b + (j + 1) % b, (i + 1) * b + j) for i in range(a - 1) for j in range(J)]
        return self.add(P.reshape(-1, 3), F, uv, flip)

    def rbox(self, c, s, r=.05, uv='black', n=3, R=None, taper=None, rects=None):
        """box with round edges; rects = {face: (u0, v0, u1, v1)} for front back right left top bottom; taper(v array) bends it"""
        h = np.array(s, float) / 2; r = min(r, *(h * .98)); T = np.linspace(0, math.pi / 4, n); lines = [np.concatenate([-hh + r - r * np.tan(T[::-1]), hh - r + r * np.tan(T)]) for hh in h]
        for ax in range(3):
            for sg in (1, -1):
                a, b = [i for i in range(3) if i != ax]; A, B_ = np.meshgrid(lines[a], lines[b], indexing='ij'); P = np.zeros(A.shape + (3,)); P[..., a] = A; P[..., b] = B_; P[..., ax] = h[ax] * sg
                inn = np.clip(P, -(h - r), h - r); d = P - inn; Q = inn + r * d / np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-9); flat = Q.reshape(-1, 3); m, k = A.shape
                F = [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(m - 1) for j in range(k - 1)]; flip = (sg < 0) ^ (ax == 1); u = uv
                if rects:
                    name = {(2, -1): 'front', (2, 1): 'back', (0, 1): 'right', (0, -1): 'left', (1, 1): 'top', (1, -1): 'bottom'}[(ax, sg)]; q = rects.get(name, rects.get('all')); ua, va = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[ax]
                    U = (flat[:, ua] / h[ua] + 1) / 2; W = (flat[:, va] / h[va] + 1) / 2
                    if (ax == 2 and sg < 0) or (ax == 0 and sg > 0): U = 1 - U       # as somebody in front of that face sees it
                    if q[0] > q[2]: pass
                    u = np.stack([q[0] + (q[2] - q[0]) * U, q[1] + (q[3] - q[1]) * W], 1)
                V = flat if taper is None else taper(flat)
                self.add((V @ np.asarray(R).T if R is not None else V) + np.array(c), F, u, flip)
        return self

    def lathe(self, prof, axis='y', c=(0, 0, 0), n=24, uv='black', uvs=None):
        """profile [(radius, height)] from bottom to top; uvs = swatch per ring of faces"""
        P = np.array(prof, float); t = np.linspace(0, TAU, n, endpoint=False); G = np.stack([P[:, :1] * np.cos(t), np.repeat(P[:, 1:2], n, 1), P[:, :1] * np.sin(t)], -1)
        if axis == 'x': G = G[..., [1, 0, 2]] * (1, -1, 1)
        if axis == 'z': G = G[..., [0, 2, 1]] * (1, -1, 1)
        G = G + np.array(c)
        for i in range(len(P) - 1): self.grid(G[i:i + 2], uvs[i] if uvs else uv, wrap=True, flip=True)
        return self

    def tube(self, path, r, uv='black', n=8, flat=1., up=(0, 1, 0), caps=True, uvf=None, close=False):
        """round (or flattened) tube along a path; r number or per point; uvf(i share, j share) -> uv"""
        P = np.asarray(path, float); k = len(P); r = np.full(k, r) if np.isscalar(r) else np.asarray(r, float); T = np.gradient(P, axis=0) if not close else np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
        U = np.asarray(up, float); U = np.tile(U, (k, 1)) if U.ndim == 1 else U; X = np.cross(T, U); X /= np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-9); Y = np.cross(X, T); a = np.linspace(0, TAU, n, endpoint=False)
        G = P[:, None] + r[:, None, None] * (X[:, None] * np.cos(a)[None, :, None] + Y[:, None] * np.sin(a)[None, :, None] * flat)
        if close: G = np.concatenate([G, G[:1]])
        if uvf:
            m = len(G); G = np.concatenate([G, G[:, :1]], 1); u = np.array([uvf(i / (m - 1), j / n) for i in range(m) for j in range(n + 1)]); self.grid(G, u); return self
        self.grid(G, uv, wrap=True)
        if caps and not close:
            self.add(G[0], [tuple(range(n))[::-1]], uv); self.add(G[-1], [tuple(range(n))], uv)
        return self

    def plate(self, poly, z0, z1, uv='black', axis='y', bevel=0):
        """flat polygon (convex or simple) pushed out: axis y -> points are (x, z), axis x -> (z, y), axis z -> (x, y)"""
        from mathutils.geometry import tessellate_polygon
        P = np.asarray(poly, float); a = P[:, 0] @ np.roll(P[:, 1], -1) - P[:, 1] @ np.roll(P[:, 0], -1); P = P[::-1] if a < 0 else P; k = len(P)
        def to(q, h): return {'y': (q[0], h, q[1]), 'x': (h, q[1], q[0]), 'z': (q[0], q[1], h)}[axis]
        inn = P
        if bevel:
            e = np.roll(P, -1, 0) - P; nr = np.stack([-e[:, 1], e[:, 0]], 1); nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-9); m = nr + np.roll(nr, 1, 0); m /= np.maximum((m * m).sum(1, keepdims=True) / 2, .3); inn = P + m * bevel
        tri = tessellate_polygon([[(*q, 0) for q in inn]]); L = [(inn, z0), (P, z0 + bevel), (P, z1 - bevel), (inn, z1)] if bevel else [(P, z0), (P, z1)]; V = [to(q, h) for l, h in L for q in l]; F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(L) - 1) for j in range(k)]
        T = []
        for t in tri:
            A, B_, C_ = (inn[i] for i in t); t = tuple(t) if (B_[0] - A[0]) * (C_[1] - A[1]) - (B_[1] - A[1]) * (C_[0] - A[0]) > 0 else tuple(t)[::-1]; T.append(t)
        F += [t[::-1] for t in T] + [tuple((len(L) - 1) * k + i for i in t) for t in T]; return self.add(V, F, uv, flip=axis != 'z')

    # ---- result
    def done(self, name, hard=38, ref=None):
        """-> dict(name, pos, nrm, uv, idx, c, s); pos is relative to the middle c of the box s. ref(points, normals) may replace smooth normals"""
        V = np.array(self.V); T, TU = [], []
        for f, u in zip(self.F, self.U):
            for i in range(1, len(f) - 1): T.append((f[0], f[i], f[i + 1])); TU.append((u[0], u[i], u[i + 1]))
        T = np.array(T); TU = np.array(TU); P = V[T]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); A = np.linalg.norm(n, axis=1); ok = A > 1e-9; T, TU, P, n, A = T[ok], TU[ok], P[ok], n[ok], A[ok]; fn = n / A[:, None]
        _, w = np.unique(np.round(P.reshape(-1, 3), 3), axis=0, return_inverse=True); w = w.reshape(-1); E = P[:, [1, 2, 0]] - P; E2 = P[:, [2, 0, 1]] - P; ang = np.arccos(np.clip((E * E2).sum(-1) / np.maximum(np.linalg.norm(E, axis=-1) * np.linalg.norm(E2, axis=-1), 1e-12), -1, 1)).reshape(-1)
        order = np.argsort(w, kind='stable'); cut = np.flatnonzero(np.diff(w[order])) + 1; N = np.zeros((len(w), 3)); ch = math.cos(math.radians(hard))
        for g in np.split(order, cut):
            f = fn[g // 3]; M = (f @ f.T > ch) * ang[g][None]; N[g] = M @ f
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); Q = P.reshape(-1, 3)
        if ref: N = ref(Q, N, np.repeat(fn, 3, 0))
        X = np.concatenate([np.round(Q, 4), np.round(N, 2), np.round(TU.reshape(-1, 2), 4)], 1); U, first, idx = np.unique(X, axis=0, return_index=True, return_inverse=True); lo, hi = U[:, :3].min(0), U[:, :3].max(0); c = (lo + hi) / 2
        idx = idx.reshape(-1, 3); idx = idx[(idx[:, 0] != idx[:, 1]) & (idx[:, 1] != idx[:, 2]) & (idx[:, 0] != idx[:, 2])]; idx = idx[np.sort(np.unique(np.sort(idx, 1), axis=0, return_index=True)[1])]
        return dict(name=name, pos=(U[:, :3] - c).astype('f4'), nrm=N[first].astype('f4'), uv=U[:, 6:].astype('f4'), idx=idx.reshape(-1, 3).astype('u4'), c=c.tolist(), s=(hi - lo).tolist())


def rot(rx=0, ry=0, rz=0):
    rx, ry, rz = np.radians([rx, ry, rz]); c, s = np.cos, np.sin
    return np.array([[c(ry), 0, s(ry)], [0, 1, 0], [-s(ry), 0, c(ry)]]) @ np.array([[1, 0, 0], [0, c(rx), -s(rx)], [0, s(rx), c(rx)]]) @ np.array([[c(rz), -s(rz), 0], [s(rz), c(rz), 0], [0, 0, 1]])


def cdt(poly, step, holes=()):
    """fine triangles inside a 2D polygon: -> points, faces (counter-clockwise)"""
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils import Vector
    def dense(p):
        p = np.asarray(p, float); out = []
        for a, b in zip(p, np.roll(p, -1, 0)): m = max(1, int(math.ceil(np.linalg.norm(b - a) / step))); out += [a + (b - a) * i / m for i in range(m)]
        return np.array(out)
    loops = [dense(p) for p in (poly, *holes)]; pts = np.concatenate(loops); ed = []; o = 0
    for l in loops: ed += [(o + i, o + (i + 1) % len(l)) for i in range(len(l))]; o += len(l)
    lo, hi = loops[0].min(0), loops[0].max(0); gx, gy = np.meshgrid(np.arange(lo[0] + step / 2, hi[0], step), np.arange(lo[1] + step / 2, hi[1], step)); g = np.stack([gx.ravel(), gy.ravel()], 1)
    if len(g): g = g[inside(g, loops[0]) & (np.sqrt(((g[:, None] - pts[None]) ** 2).sum(-1)).min(1) > step * .35)]
    allp = np.concatenate([pts, g]) if len(g) else pts; r = delaunay_2d_cdt([Vector(p) for p in allp], ed, [], 0, 1e-6); P = np.array([tuple(v) for v in r[0]]); F = []
    for f in r[2]:
        c = P[list(f)].mean(0)[None]
        if inside(c, loops[0])[0] and not any(inside(c, h)[0] for h in loops[1:]): F.append(tuple(f))
    return P, F
def inside(q, poly):
    x, y = q[:, 0], q[:, 1]; a = np.asarray(poly); b = np.roll(a, -1, 0); r = np.zeros(len(q), bool)
    for (x0, y0), (x1, y1) in zip(a, b):
        if y0 != y1: r ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return r
def ribbon(path, w, closed=False):
    """polyline -> thin polygon (outer ring forward, inner ring back); closed -> (outer, hole)"""
    P = np.asarray(path, float); T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); N = np.stack([-T[:, 1], T[:, 0]], 1) * w / 2
    return (P + N, P - N) if closed else np.concatenate([P + N, (P - N)[::-1]])
