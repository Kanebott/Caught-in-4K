"""The road network. Streets are centre lines on a grid; junctions, pavements, crossings, stop lines and lanes follow from them, so nothing can cross by accident.
Right-hand traffic: every lane belongs to the block on its right. Cars and people therefore circle one block each and never meet."""
import math
HALF, WALK, BAY, K = 28, 9, 21.6, 1.3                          # half road width, pavement width, where the parking bays begin, K = the first map was this much smaller
PARK, LANES, PATH = 24.8, (5.5, 16.2), 33.4                     # distance from the centre line: parked cars, the two lanes each way, people
V, H = [], []                                                  # (x, z0, z1) and (z, x0, x1): ends lie on the centre line of the street they meet


def v(x, z0, z1): V.append((x * K, min(z0, z1) * K, max(z0, z1) * K))      # network() is written in the old, smaller units
def h(z, x0, x1): H.append((z * K, min(x0, x1) * K, max(x0, x1) * K))
def network():
    core = (-380, -215, -92, 92, 215, 380)
    for c in core: v(c, -380, 640 if c in (-215, 215) else 380)
    for c in (-380, -215, 215, 380): h(c, -870, 870)           # avenues run right through Toon Town, downtown and Cape City
    for c in (-92, 92): h(c, -380, 380)
    for s in (1, -1):                                           # Cape City and Toon Town: main street, square with a road round it, outer boulevard
        h(0, 380 * s, 591 * s); h(0, 709 * s, 870 * s); v(650 * s, 59, 380); v(650 * s, -59, -380); v(870 * s, -380, 380)
        for d in (59, -59): h(d, 591 * s, 709 * s); v(650 * s + d, -59, 59)
        r = 49 if s < 0 else 53                                 # Haunted Side and Neon Future
        v(650 * s, -380, -650 + r); v(650 * s, -650 - r, -795)
        for d in (r, -r): h(-650 + d, 650 * s - r, 650 * s + r); v(650 * s + d, -650 - r, -650 + r)
        for z in (-505, -795): h(z, 490 * s, 810 * s)
        for x in (490, 810): v(x * s, -795, -505)
    v(0, -380, -470); v(0, 380, 640); h(500, -440, 500); v(500, 380, 500); h(640, -760, 215)   # north trail head, harbour, dock
    for x in (-760, -600, -440): v(x, 380, 640)
    v(215, 640, 762)                                            # on to the bridge
    for s in (1, -1):                                           # country roads: desert in the east, snow in the west
        h(0, 870 * s, 1660 * s); v(1180 * s, -400, 330); v(1660 * s, -400, 330); v(1420 * s, -400, 0)
        for z in (-400, 330): h(z, 1180 * s, 1660 * s)
    h(640, -870, -760); v(-870, 380, 640)                       # coast road


# ---- old places on the new map: near a street a place keeps its distance to the kerb, in between it stretches
def _shift(u, lines):
    a = []
    for c in sorted(lines):
        if not a or c - 23 > a[-1][0] + 4: a += [(c - 23, c * K - HALF - WALK), (c, c * K), (c + 23, c * K + HALF + WALK)]
    if not a: return u * K
    if u <= a[0][0]: return a[0][1] + (u - a[0][0]) * K
    for (p, q), (r, s) in zip(a, a[1:]):
        if u <= r: return q + (u - p) / (r - p) * (s - q)
    return a[-1][1] + (u - a[-1][0]) * K
def to(x, z):
    X = _shift(x, {c / K for c, a, b in V if a / K - 22 <= z <= b / K + 22}); Z = _shift(z, {c / K for c, a, b in H if a / K - 22 <= x <= b / K + 22}); return X, Z


def nodes():
    N = {}
    for x, a, b in V:
        for z, c, d in H:
            if c - .1 <= x <= d + .1 and a - .1 <= z <= b + .1:
                N[(x, z)] = set(('N',) if z - a > 1 else ()) | set(('S',) if b - z > 1 else ()) | set(('W',) if x - c > 1 else ()) | set(('E',) if d - x > 1 else ())
    return N
def edges(N):
    """pieces of street between junctions: (axis, line, from, to, junction at from, junction at to)"""
    out = []
    for x, a, b in V:
        s = sorted({a, b} | {z for (nx, z) in N if nx == x and a <= z <= b}); out += [('z', x, p, q, (x, p) in N, (x, q) in N) for p, q in zip(s, s[1:])]
    for z, a, b in H:
        s = sorted({a, b} | {x for (x, nz) in N if nz == z and a <= x <= b}); out += [('x', z, p, q, (p, z) in N, (q, z) in N) for p, q in zip(s, s[1:])]
    return out


def build(raw, rect, style):
    """raw(x0, x1, y0, y1, z0, z1, colour, material, collides); rect keeps things off the road; style(x, z) -> (road, pavement, line or None)"""
    N = nodes(); A, B = HALF, HALF + WALK; lights = []
    for (x, z), arms in N.items():
        road, walk, line = style(x, z); raw(x - A, x + A, -1.4, -.2, z - A, z + A, road, 'Asphalt'); rect(x - B + 3, x + B - 3, z - B + 3, z + B - 3); curb = '%02x%02x%02x' % tuple(int(int(walk[i:i + 2], 16) * .86) for i in (0, 2, 4))
        for sx in (1, -1):
            for sz in (1, -1): raw(*sorted((x + A * sx, x + B * sx)), -1.2, 0, *sorted((z + A * sz, z + B * sz)), walk, 'Pavement')
        for a, (dx, dz) in dict(N=(0, -1), S=(0, 1), W=(-1, 0), E=(1, 0)).items():
            if a not in arms:                                   # no street here: the pavement goes on
                raw(*((x - A, x + A, -1.2, 0, *sorted((z + A * dz, z + B * dz))) if dz else (*sorted((x + A * dx, x + B * dx)), -1.2, 0, z - A, z + A)), walk, 'Pavement')
            elif len(arms) > 2 and line:                        # zebra from pavement corner to pavement corner, stop line in the lane that arrives
                for i in range(10):
                    o = -24.3 + i * 5.4; c = (A + 5) * (dx + dz)
                    raw(*((x + o - 1.25, x + o + 1.25, -.3, -.15, z + c - 3, z + c + 3) if dz else (x + c - 3, x + c + 3, -.3, -.15, z + o - 1.25, z + o + 1.25)), 'f4f4f0', 'S', False)
                e = (A + 11) * (dx + dz); s = -1 if a in ('N', 'E') else 1                                    # arriving lane: right-hand side when driving towards the junction
                raw(*((*sorted((x + .8 * s, x + (BAY - .4) * s)), -.3, -.15, z + e - .6, z + e + .6) if dz else (x + e - .6, x + e + .6, -.3, -.15, *sorted((z + .8 * s, z + (BAY - .4) * s)))), 'f4f4f0', 'S', False)
        lights.append((x, z, arms))
    for ax, c, p, q, jp, jq in edges(N):
        mid = (p + q) / 2; road, walk, line = style(*((c, mid) if ax == 'z' else (mid, c))); a, b = p + (A if jp else 0), q - (A if jq else 0); w0, w1 = p + (B if jp else 0), q - (B if jq else 0)
        if b - a < 1: continue
        P = (lambda u0, u1, y0, y1, t0, t1, *k: raw(u0, u1, y0, y1, t0, t1, *k)) if ax == 'z' else (lambda u0, u1, y0, y1, t0, t1, *k: raw(t0, t1, y0, y1, u0, u1, *k))
        curb = '%02x%02x%02x' % tuple(int(int(walk[i:i + 2], 16) * .84) for i in (0, 2, 4))
        n = max(1, math.ceil((b - a) / 500))
        for i in range(n): P(c - A, c + A, -1.4, -.2, a + (b - a) * i / n, a + (b - a) * (i + 1) / n, road, 'Asphalt')
        rect(*((c - B + 3, c + B - 3, a, b) if ax == 'z' else (a, b, c - B + 3, c + B - 3)))
        if w1 > w0:
            for s in (1, -1): P(*sorted((c + A * s, c + B * s)), -1.2, 0, w0, w1, walk, 'Pavement'); P(*sorted((c + A * s, c + (A + .8) * s)), -.4, .06, w0, w1, curb, 'Concrete')
        if line:
            u0, u1 = a + (18 if jp else 2), b - (18 if jq else 2); wild = line == 'dirt'
            if u1 - u0 > 12:
                for s in (1, -1): P(c + .55 * s - .22, c + .55 * s + .22, -.3, -.165, u0, u1, line if line != LINE else 'f2b632', 'S', False); P(c + BAY * s - .2, c + BAY * s + .2, -.3, -.165, u0, u1, line, 'S', False)      # double centre line, edge of the parking bay
                n = max(1, int((u1 - u0) // 38))
                for i in range(n):
                    m = u0 + (i + .5) * (u1 - u0) / n
                    for s in (1, -1): P(c + 10.9 * s - .3, c + 10.9 * s + .3, -.3, -.165, m - 7, m + 7, line, 'S', False)
                for m, s in ((u0 + (u1 - u0) * .28, 1), (u0 + (u1 - u0) * .71, -1)): P(c + 16 * s - 1.5, c + 16 * s + 1.5, -.3, -.17, m - 1.5, m + 1.5, '3a3d47', 'DiamondPlate', False); P(c + (A - .9) * s - .7, c + (A - .9) * s + .7, -.3, -.17, m + 18, m + 22, '2c2e36', 'Metal', False)       # manhole and storm drain
    return lights


LINE = 'eef0ea'
def faces(min_side=60):
    """every block as the list of its street corners, clockwise from above"""
    N = nodes(); E = {}
    link = [((c, p), (c, q)) if ax == 'z' else ((p, c), (q, c)) for ax, c, p, q, jp, jq in edges(N) if jp and jq]
    while True:                                                 # dead ends are no part of a loop
        deg = {}
        for a, b in link: deg[a] = deg.get(a, 0) + 1; deg[b] = deg.get(b, 0) + 1
        k = [e for e in link if deg[e[0]] > 1 and deg[e[1]] > 1]
        if len(k) == len(link): break
        link = k
    for a, b in link: E.setdefault(a, []).append(b); E.setdefault(b, []).append(a)
    seen, out = set(), []; ang = lambda a, b: math.atan2(b[1] - a[1], b[0] - a[0])
    for a0 in E:
        for b0 in E[a0]:
            if (a0, b0) in seen: continue
            a, b, P = a0, b0, []
            while (a, b) not in seen:
                seen.add((a, b)); P.append(b); back = ang(b, a); nx = min((q for q in E[b] if q != a), key=lambda q: (back - ang(b, q)) % math.tau or 9)    # z points south, so this is the sharpest right turn
                a, b = b, nx
            area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(P, P[1:] + P[:1])) / 2
            if area > 0: out.append((area, [p for i, p in enumerate(P) if not ((P[i - 1][0] == p[0] == P[(i + 1) % len(P)][0]) or (P[i - 1][1] == p[1] == P[(i + 1) % len(P)][1]))]))
    return sorted(out, key=lambda f: f[0])
def inset(P, d):
    """the loop d studs inside the block"""
    n = len(P); L = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]; n1 = (-(b[1] - a[1]), b[0] - a[0]); n2 = (-(c[1] - b[1]), c[0] - b[0]); s = lambda t: (t > 0) - (t < 0)
        L.append((b[0] + d * (s(n1[0]) + s(n2[0])), b[1] + d * (s(n1[1]) + s(n2[1]))))
    return L
def soft(L, r=12):
    """round the corners with three points each"""
    out = []; n = len(L)
    for i in range(n):
        a, b, c = L[i - 1], L[i], L[(i + 1) % n]
        def to(p): d = math.dist(b, p); k = min(r, d / 2.2) / d; return (b[0] + (p[0] - b[0]) * k, b[1] + (p[1] - b[1]) * k)
        p, q = to(a), to(c); out += [p] + [((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * b[0] + t * t * q[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * b[1] + t * t * q[1]) for t in (.33, .67)] + [q]
    return out


network()
if __name__ == '__main__':
    N = nodes(); print(len(N), 'junctions', len(edges(N)), 'streets')
    for a, f in faces(): print(int(a), f)
