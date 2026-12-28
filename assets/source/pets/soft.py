"""Soft toys by formula: shapes melt into each other (distance fields -> surface nets), one mesh per figure, one small picture for all.
A vertex picks a colour cell (u) and how light it is (v: height + how open the place is), so the pictures Normal, Golden, Rainbow and Shiny fit every figure."""
import math
import numpy as np
COL = dict(black='1b1a22', white='fbfaf6', eyek='14121a', eyew='ffffff', pink='ff8fb0', blush='ff9d9d', cream='f6e6c8', grey='8f97a6', darkgrey='4c5160', silver='c9d2de', brown='8a5a3a', darkbrown='54382a', tan='d9a066', orange='f28a3c', red='e2453f', darkred='9c2a34', yellow='ffd23f', gold='f0b429', green='5fbf5a', darkgreen='2f7d4a', lime='a8e05a', mint='7fe3c0', teal='2fa8a8', cyan='5fe0ff', sky='7cc4ff', blue='3f7fe0', navy='27366e', purple='8a5ae0', darkpurple='4a2f8a', lilac='c9a8ff', magenta='e85ad0', sand='e8c98a', ice='cfeeff', irisb='3fa9ff', irisg='5fe08a', irisy='ffcf3f', irisr='ff5a5a', irisp='b07aff', bone='efe6d2', slime='6fe04a', stone='a99f8e', hot='ff6a2a', plum='6e4a7a', peach='ffc9a3', steel='6f8299')
NAMES = list(COL); NC = 8; KEEP = {'eyek', 'eyew', 'irisb', 'irisg', 'irisy', 'irisr', 'irisp'}
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255
def rot(x=0, y=0, z=0):
    a, b, c = np.radians((x, y, z)); X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]); Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]); return Y @ X @ Z
FLIP = np.diag((-1., 1, 1))
# ---- shapes: (distance function, box)
def E(x, y, z, a, b, c, R=None):
    m = np.array((x, y, z), float); r = np.array((a, b, c), float); R = np.eye(3) if R is None else R
    def f(p): q = (p - m) @ R; k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
    e = np.sqrt(((R * r) ** 2).sum(1)); return f, m - e, m + e
def C(a, b, r0, r1=None):
    a, b = np.array(a, float), np.array(b, float); r1 = r0 if r1 is None else r1; d = b - a; L = max(d @ d, 1e-9)
    def f(p): t = np.clip((p - a) @ d / L, 0, 1); return np.linalg.norm(p - a - t[..., None] * d, axis=-1) - (r0 + (r1 - r0) * t)
    r = max(r0, r1); return f, np.minimum(a, b) - r, np.maximum(a, b) + r
def B(x, y, z, a, b, c, r=.1, R=None):
    m = np.array((x, y, z), float); h = np.array((a, b, c), float) - r; R = np.eye(3) if R is None else R
    def f(p): q = np.abs((p - m) @ R) - h; return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
    e = np.abs(R) @ (h + r); return f, m - e, m + e
def T(x, y, z, big, r, R=None, arc=None):
    m = np.array((x, y, z), float); R = np.eye(3) if R is None else R
    def f(p): q = (p - m) @ R; return np.hypot(np.hypot(q[..., 0], q[..., 2]) - big, q[..., 1]) - r
    return f, m - big - r, m + big + r
def path(P, r): return [C(P[i], P[i + 1], r[i] if hasattr(r, '__len__') else r, r[i + 1] if hasattr(r, '__len__') else r) for i in range(len(P) - 1)]
def mir(*S):
    out = []
    for s in S:
        for q in (s if isinstance(s, list) else [s]):
            f, lo, hi = q; out += [q, ((lambda p, f=f: f(p * (-1, 1, 1))), np.array((-hi[0], lo[1], lo[2])), np.array((-lo[0], hi[1], hi[2])))]
    return out
def melt(S, k):
    def f(p):
        d = None
        for s in S:
            e = s[0](p)
            if d is None: d = e
            elif k > 0: h = np.clip(.5 + .5 * (e - d) / k, 0, 1); d = e + (d - e) * h - k * h * (1 - h)
            else: d = np.minimum(d, e)
        return d
    return f
def nets(f, lo, hi, h):
    """surface nets: smooth quads round the zero level of f"""
    lo = np.array(lo) - 2 * h; n = np.ceil((np.array(hi) + 2 * h - lo) / h).astype(int) + 1; G = np.stack(np.meshgrid(*[lo[i] + h * np.arange(n[i]) for i in range(3)], indexing='ij'), -1); D = f(G); I = D < 0
    cor = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; at = lambda A, o: A[o[0]:n[0] - 1 + o[0], o[1]:n[1] - 1 + o[1], o[2]:n[2] - 1 + o[2]]
    cnt = sum(at(I, o).astype(int) for o in cor); act = (cnt > 0) & (cnt < 8); idx = np.full(act.shape, -1); idx[act] = np.arange(act.sum()); acc = np.zeros((act.sum(), 3)); w = np.zeros(act.sum()); base = np.argwhere(act)
    for a in cor:
        for ax in range(3):
            if a[ax]: continue
            b = list(a); b[ax] = 1; da, db = at(D, a)[act], at(D, tuple(b))[act]; c = (da < 0) != (db < 0); t = np.where(c, da / np.where(c, da - db, 1), 0); q = np.tile(np.array(a, float), (len(da), 1)); q[:, ax] = t; acc += q * c[:, None]; w += c
    V = lo + h * (base + acc / w[:, None]); F = []
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3; s = [slice(None)] * 3; s2 = [slice(None)] * 3; s[ax] = slice(0, -1); s2[ax] = slice(1, None); X = I[tuple(s)] != I[tuple(s2)]
        for e in np.argwhere(X):
            if e[u] < 1 or e[v] < 1 or e[u] >= n[u] - 1 or e[v] >= n[v] - 1: continue
            q = []
            for du, dv in ((0, 0), (-1, 0), (-1, -1), (0, -1)): c = e.copy(); c[u] += du; c[v] += dv; q.append(idx[tuple(c)])
            if not I[tuple(e)]: q = q[::-1]
            F += [(q[0], q[2], q[1]), (q[0], q[3], q[2])]
    F = np.array(F)[:, ::-1]; g = grad(f, V); V = V - g * f(V)[:, None] * .8; g = grad(f, V); nn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    if (nn * g[F].sum(1)).sum() < 0: F = F[:, ::-1]
    return V, g, F
def grad(f, V, e=.01):
    g = np.stack([f(V + d) - f(V - d) for d in np.eye(3) * e], -1); return g / np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-9)
class Toy:
    __bool__ = lambda s: False      # so that 'a or b' in the lists draws both
    def __init__(s, name, h=.145): s.name, s.h, s.P, s.S = name, h, [], []; s.head = None
    def add(s, col, V, N, F): s.P.append((col, np.asarray(V, float), np.asarray(N, float), np.asarray(F, int))); return s
    def blob(s, col, *S, k=.18, h=None):
        L = []; [L.extend(q) if isinstance(q, list) else L.append(q) for q in S]; f = melt(L, k); lo = np.min([q[1] for q in L], 0); hi = np.max([q[2] for q in L], 0); V, N, F = nets(f, lo, hi, min(h or s.h, max(.04, min((q[2] - q[1]).min() for q in L) / 2.0))); s.S.append(f); return s.add(col, V, N, F)
    def ball(s, col, c, r, R=None, n=10):
        r = np.array(r if hasattr(r, '__len__') else (r,) * 3, float); R = np.eye(3) if R is None else R; m = max(4, n // 2); V, F = [(0, 1, 0)], []
        for i in range(1, m): V += [(math.sin(math.pi * i / m) * math.cos(2 * math.pi * j / n), math.cos(math.pi * i / m), math.sin(math.pi * i / m) * math.sin(2 * math.pi * j / n)) for j in range(n)]
        V.append((0, -1, 0)); L = len(V) - 1; q = lambda i, j: 1 + i * n + j % n
        for j in range(n): F.append((0, q(0, j + 1), q(0, j))); F.append((L, q(m - 2, j), q(m - 2, j + 1))); [F.extend([(q(i, j), q(i, j + 1), q(i + 1, j + 1)), (q(i, j), q(i + 1, j + 1), q(i + 1, j))]) for i in range(m - 2)]
        V = np.array(V); N = V / r @ R.T; return s.add(col, V * r @ R.T + np.array(c, float), N / np.linalg.norm(N, axis=1, keepdims=True), F)
    def lathe(s, col, prof, c=(0, 0, 0), R=None, n=12, flat=False):
        """turned shape: prof = [(radius, height)] from bottom to top"""
        R = np.eye(3) if R is None else R; V, N, F = [], [], []
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            q = np.array((y1 - y0, r0 - r1)); q = q / max(np.linalg.norm(q), 1e-9); b = len(V)
            for j in range(n + 1): a = 2 * math.pi * j / n; V += [(r0 * math.cos(a), y0, r0 * math.sin(a)), (r1 * math.cos(a), y1, r1 * math.sin(a))]; N += [(q[0] * math.cos(a), q[1], q[0] * math.sin(a))] * 2
            for j in range(n): i = b + 2 * j; F += ([(i, i + 1, i + 3)] if r1 > 1e-6 else []) + ([(i, i + 3, i + 2)] if r0 > 1e-6 else []) if r1 > 1e-6 else [(i, i + 1, i + 2)]
        return s.add(col, np.array(V) @ R.T + np.array(c, float), np.array(N) @ R.T, F)
    def slab(s, col, pts, z, t, c=(0, 0, 0), R=None):
        """flat shape with an edge (star, bolt, sign): outline in x, y, thickness t round z"""
        R = np.eye(3) if R is None else R; P = np.array(pts, float); A = P - P.mean(0); area = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))); P = P if area > 0 else P[::-1]; n = len(P); V, N, F = [], [], []; m = P.mean(0)
        for s_ in (1, -1):
            b = len(V); V += [(*m, z + s_ * t)] + [(*p, z + s_ * t * .72) for p in P]; N += [(0, 0, s_)] * (n + 1); F += [(b, b + 1 + i, b + 1 + (i + 1) % n)[::s_] for i in range(n)]
        for i in range(n): p, q = P[i], P[(i + 1) % n]; b = len(V); V += [(*p, z - t * .72), (*q, z - t * .72), (*q, z + t * .72), (*p, z + t * .72)]; N += [(q[1] - p[1], p[0] - q[0], 0)] * 4; F += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
        N = np.array(N, float); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); return s.add(col, np.array(V) @ R.T + np.array(c, float), N @ R.T, F)
    def rbox(s, col, x, y, z, a, b, c, r=.2, R=None):
        """box with cut edges and soft shading, 44 triangles"""
        R = np.eye(3) if R is None else R; V, N, I = [], [], {}
        for sx in (1, -1):
            for sy in (1, -1):
                for sz in (1, -1):
                    for ax in range(3): q = np.array((sx * (a - r), sy * (b - r), sz * (c - r)), float); q[ax] += (sx, sy, sz)[ax] * r; I[sx, sy, sz, ax] = len(V); V.append(q); n = np.array((sx, sy, sz), float) * .25; n[ax] = (sx, sy, sz)[ax]; N.append(n / np.linalg.norm(n))
        F = []
        for q in range(3):
            for d in (1, -1):
                k = [v for v in I if v[3] == q and v[q] == d]; o = [k[0], k[1], k[3], k[2]]; F.append([I[v] for v in o])
            u, w = [i for i in range(3) if i != q]
            for d in (1, -1):
                for e in (1, -1): m = lambda g, ax: I[tuple([(g if i == q else d if i == u else e) for i in range(3)] + [ax])]; F.append([m(1, u), m(-1, u), m(-1, w), m(1, w)])
        T_ = [t for f in F for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))] + [tuple(I[(*g, ax)] for ax in range(3)) for g in {v[:3] for v in I}]; V = np.array(V); T_ = [t if np.dot(np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]]), V[list(t)].mean(0)) < 0 else (t[0], t[2], t[1]) for t in T_]; m = np.array((x, y, z), float); T_ = [(t[0], t[2], t[1]) for t in T_]
        s.S.append(B(x, y, z, a, b, c, r, R)[0]); return s.add(col, V @ R.T + m, np.array(N) @ R.T, T_)
    # ---- faces: places on the head by angles (yaw right, pitch up), the head is (middle, radii)
    def on(s, yaw, pitch, out=0., head=None):
        c, r = head or s.head; a, b = math.radians(yaw), math.radians(pitch); u = np.array((math.sin(a) * math.cos(b), math.sin(b), -math.cos(a) * math.cos(b))); c, r = np.array(c, float), np.array(r, float); p = c + u * r; n = u / r; n /= np.linalg.norm(n); x = np.cross((0, 1, 0), n); x /= np.linalg.norm(x); return p + n * out, np.stack([x, np.cross(n, x), n], 1)
    def disc(s, col, yaw, pitch, a, b, t=.05, out=0., dx=0., dy=0., n=12, head=None, turn=0): p, R = s.on(yaw, pitch, out, head); return s.ball(col, p + R @ np.array((dx, dy, 0)), (a, b, t), R @ rot(0, 0, turn), n)
    def eyes(s, yaw=24, pitch=2, r=.24, iris='irisb', tall=1.18, white=False, glow=False, lid=None, n=12, one=False):
        for g in ((1, -1) if not one else (0,)):
            y = yaw * g
            if white: s.disc('eyew', y, pitch, r * 1.15, r * tall * 1.12, .07, 0, n=n)
            s.disc('eyek' if not glow else iris, y, pitch, r, r * tall, .09, .01 + .03 * white, n=n)
            if not glow: s.disc(iris, y, pitch, r * .74, r * tall * .56, .05, .075 + .03 * white, 0, -r * tall * .34, n=n); s.disc('eyek', y, pitch, r * .36, r * .40, .05, .095 + .03 * white, 0, -r * tall * .06, n=8)
            s.disc('eyew', y, pitch, r * .32, r * .36, .05, .115 + .03 * white, r * .30, r * tall * .42, n=8); s.disc('eyew', y, pitch, r * .15, r * .16, .04, .12 + .03 * white, -r * .34, -r * tall * .42, n=6)
            if lid: s.disc(lid, y, pitch, r * 1.2, r * .34, .13, .0, 0, r * tall * .86, turn=-14 * g)
        return s
    def cheeks(s, yaw=44, pitch=-18, r=.15, col='blush'): [s.disc(col, yaw * g, pitch, r, r * .62, .035, .005, n=8) for g in (1, -1)]; return s
    def smile(s, pitch=-20, w=.12, col='eyek', r=.03):
        P = [s.on(a, pitch + 5 * abs(math.sin(math.radians(a * 9))) * 0 + .022 * a * a * (.12 / w) ** 2 * 1.2, .02)[0] for a in np.linspace(-w * 75, w * 75, 7)]; s.blob(col, path(P, r), k=0, h=.045); return s
    def mesh(s, size=3.):
        """one mesh, feet at y 0, middle at 0"""
        V = np.concatenate([p[1] for p in s.P]); lo, hi = V.min(0), V.max(0); o = np.array(((lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2)) if size else np.zeros(3); un = melt([(f, 0, 0) for f in s.S], 0) if s.S else None; pos, nrm, uv, idx, b = [], [], [], [], 0
        for col, v, n, f in s.P:
            H = (v[:, 1] - lo[1]) / (hi[1] - lo[1]); ao = np.ones(len(v))
            if un is not None:
                for d, w in ((.12, .34), (.3, .34), (.6, .32)): ao -= w * np.clip(1 - un(v + n * d) / d, 0, 1)
            l = np.clip(.10 + .50 * H + .28 * ao + .10 * n[:, 1], .02, .98); i = NAMES.index(col); q = np.stack([np.full(len(v), (i % NC + .5) / NC), 1 - (i // NC + .04 + .92 * (1 - l)) / NR], -1); pos.append(v); nrm.append(n); uv.append(q); idx.append(f + b); b += len(v)
        P = np.concatenate(pos) - o; k = size / P[:, 1].max() if size else 1.; P *= k; c = (P.min(0) + P.max(0)) / 2; o2 = o * k; return dict(name=s.name, o=o2, pos=(P - c).astype('f4'), nrm=np.concatenate(nrm).astype('f4'), uv=np.concatenate(uv).astype('f4'), idx=np.concatenate(idx).astype('u4'), c=c, s=P.max(0) - P.min(0))
NR = -(-len(NAMES) // NC)
def pictures(out):
    """the four looks: every colour cell is a ramp from its shade to its light"""
    import colorsys, os
    from PIL import Image
    cw, ch = 32, 512 // NR; l = np.linspace(1, 0, ch); hsv = lambda c: colorsys.rgb_to_hsv(*c); back = lambda *a: np.array(colorsys.hsv_to_rgb(*a)); ims = {k: np.zeros((ch * NR, cw * NC, 3)) for k in ('Normal', 'Golden', 'Rainbow', 'Shiny')}
    for i, n in enumerate(NAMES):
        c = rgb(COL[n]); h, sa, v = hsv(c); lum = c @ (.3, .59, .11); y, x = (i // NC) * ch, (i % NC) * cw
        for k, im in ims.items():
            for j, t in enumerate(l):
                if n in KEEP: q = c
                elif k == 'Normal': q = back((h + (.03 if .05 < h < .5 else -.03) * (t - .5)) % 1, min(1, sa * (1.16 - .34 * t) + (.06 if lum > .8 and t < .4 else 0) * (1 - t)), min(1, v * (.52 + .58 * t)))
                elif k == 'Golden': g = .30 + .55 * lum; w = np.clip(g * .75 + .5 * t - .1, 0, 1); q = np.array([np.interp(w, (0, .3, .55, .8, 1), a) for a in ((.36, .72, .97, 1., 1.), (.17, .42, .70, .88, .98), (.05, .06, .13, .36, .80))])
                elif k == 'Rainbow': q = back((t * 1.05 + .08 * lum) % 1, .78 - .5 * max(0, lum - .6) / .4, min(1, (.55 + .5 * lum) * (.82 + .3 * t) + .12))
                else: q = back((h + .42) % 1, min(1, sa * .9 + .10), min(1, v * (.62 + .5 * t) + .10)); q = q * .8 + .2 * back((.5 + t * .4) % 1, .35, 1.)
                im[y + j, x:x + cw] = np.clip(q, 0, 1)
    for k, im in ims.items(): Image.fromarray((im * 255).astype('u1')).save(os.path.join(out, 'C4K_Pets_%s.png' % k))
