"""The pictures of the realistic city, drawn with numpy, all seamless: python tex.py -> out/tex/C4K_City_<name>_<C|N|R>.png
C = colour (near white, the game tints it), N = normal (OpenGL, as Roblox wants it), R = roughness. Leaves carry alpha."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out', 'tex'); os.makedirs(OUT, exist_ok=True); N = 1024
RN = np.random.default_rng(1898)
def spec(beta=1.8, lo=1, hi=400, sx=1., sy=1., n=N):
    """seamless cloud noise, 0..1"""
    f = np.fft.fftfreq(n) * n; X, Y = np.meshgrid(f * sx, f * sy); r = np.hypot(X, Y); A = np.where((r >= lo) & (r <= hi), 1 / np.maximum(r, 1) ** (beta / 1.), 0); z = np.fft.ifft2(np.fft.fft2(RN.standard_normal((n, n))) * A).real; z = (z - z.mean()) / z.std(); return np.clip(.5 + z / 5, 0, 1)
def blur(a, r):
    f = np.fft.fftfreq(a.shape[0]); X, Y = np.meshgrid(np.fft.fftfreq(a.shape[1]), f); return np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (np.pi * r) ** 2 * (X * X + Y * Y))).real
def step(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mixc(a, b, t): return a * (1 - t[..., None]) + b * t[..., None]
C = lambda *v: np.array(v, float)
def save(name, col, h=None, rough=None, k=6., alpha=None):
    c = (np.clip(col, 0, 1) * 255).astype('u1'); im = Image.fromarray(c) if alpha is None else Image.fromarray(np.dstack([c, (np.clip(alpha, 0, 1) * 255).astype('u1')])); im.save(os.path.join(OUT, 'C4K_City_%s_C.png' % name), optimize=True)
    if h is not None:
        dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; n = np.dstack([-dx, dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); Image.fromarray(((n * .5 + .5) * 255).astype('u1')).save(os.path.join(OUT, 'C4K_City_%s_N.png' % name), optimize=True)
    if rough is not None: Image.fromarray((np.clip(rough, 0, 1) * 255).astype('u1')).resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, 'C4K_City_%s_R.png' % name), optimize=True)
def blocks(cols, rows, gap, bond=.5, wob=0., rnd=.0):
    """masonry: -> mask (1 on the block, 0 in the joint), random value per block, second random value, distance to the edge"""
    y, x = np.mgrid[0:N, 0:N].astype(float); x = x + wob * (spec(1.6, 2, 40) - .5) * 60; y = y + wob * (spec(1.6, 2, 40) - .5) * 40; bh = N / rows; r = np.floor(y / bh).astype(int) % rows; fy = y % bh; bw = N / cols; off = (r % 2) * bond * bw; q = (x + off) % N; c = np.floor(q / bw).astype(int) % cols; fx = q % bw
    d = np.minimum(np.minimum(fx, bw - fx), np.minimum(fy, bh - fy)); V = RN.random((rows, cols)); W = RN.random((rows, cols)); return step(d, gap * .5, gap * .5 + 2.2), V[r, c], W[r, c], d


def brick():
    m, v, w, d = blocks(11, 32, 4.2, wob=.10); g = spec(1.2, 6, 480); big = spec(2.2, 1, 10); fine = spec(.7, 40, 500); streak = spec(1.9, 1, 90, sx=1, sy=9)
    chip = step(spec(1.3, 14, 200), .66, .74) * step(9 - d, 0, 7); m = m * (1 - .8 * chip)
    t = .80 + .20 * (v - .5) * 1.5 + .22 * (g - .5) + .10 * (fine - .5); base = np.dstack([t * 1.0, t * (.985 - .05 * (w - .5)), t * (.965 - .09 * (w - .5))]); base = np.where((w > .90)[..., None], base * .70, base); base = np.where((w < .06)[..., None], base * 1.12, base)
    mortar = np.dstack([.78 + .2 * (g - .5)] * 3) * C(.86, .84, .82); col = mixc(mortar, base, m); dirt = step(big, .52, .82) * .15 + step(streak, .55, .85) * .12; col = col * (1 - dirt[..., None]); lime = step(streak, .30, .14)[..., None] * .10; col = col * (1 - lime) + lime * .95
    save('Brick', col, m * (.7 + .3 * g + .25 * (v - .5)) + .10 * fine, .80 + .14 * (1 - m) - .10 * (v - .5) + .1 * (g - .5), 3.6)
def stone():
    """smooth dressed stone with weather on it: trims, cornices, steps, plain ashlar"""
    m, v, w, d = blocks(4, 8, 3.0, wob=.04); g = spec(1.15, 8, 500); big = spec(2.1, 1, 12); vein = abs(spec(1.7, 3, 60) - .5); pits = step(spec(.9, 60, 420), .70, .80); streak = spec(1.9, 1, 80, sx=1, sy=10)
    t = .86 + .09 * (v - .5) + .20 * (g - .5) + .10 * (big - .5) - .22 * pits - .05 * step(.03 - vein, 0, .03); col = np.dstack([t, t * .988, t * .968]); col = col * (1 - .38 * (1 - m))[..., None]; dirt = step(big, .58, .86) * .12 + step(streak, .56, .84) * .13; col = col * (1 - dirt[..., None] * C(.9, 1., 1.08))
    save('Stone', col, .8 * m + .30 * g - .35 * pits + .05 * v, .72 + .2 * (g - .5) + .2 * pits, 2.6)
def rock():
    """rough hewn bands"""
    m, v, w, d = blocks(4, 8, 5, wob=.25); g = spec(1.55, 3, 300); r = 1 - abs(spec(1.6, 4, 200) - .5) * 5; t = .78 + .20 * (v - .5) + .42 * (g - .5) + .10 * (r - .5); col = np.dstack([t, t * .98, t * .955]) * (.45 + .55 * m)[..., None]
    save('Rock', col, step(d, 0, 24) * (.7 + 1.2 * (g - .5) + .25 * r) , .84 + .1 * (g - .5), 5.)
def stucco():
    g = spec(1.0, 20, 512); big = spec(2.0, 1, 14); patch = step(spec(1.7, 2, 60), .60, .66); streak = spec(1.9, 1, 90, sx=1, sy=8); crack = step(.006 - abs(spec(2.0, 2, 90) - .52), 0, .006) * step(big, .5, .6)
    t = .90 + .10 * (g - .5) + .16 * (big - .5) - .07 * patch - .30 * crack; col = np.dstack([t, t * .985, t * .955]); dirt = step(streak, .52, .84) * .13 + step(big, .62, .85) * .08; col *= (1 - dirt[..., None] * C(.85, 1, 1.12)); save('Stucco', col, .5 * g - .22 * patch - .8 * crack, .86 + .1 * (g - .5), 2.4)
def walk():
    """pavement slabs, 16 studs a picture, 4 x 4 slabs with worn joints, gum and stains"""
    m, v, w, d = blocks(4, 4, 6, bond=0, wob=.03); g = spec(.9, 30, 512); big = spec(1.9, 1, 16); crack = step(.0045 - abs(spec(2.1, 1.5, 70) - .5), 0, .0045) * (w > .55); stain = step(spec(1.8, 3, 40), .60, .74)
    t = .74 + .13 * (v - .5) + .16 * (g - .5) + .14 * (big - .5) - .13 * stain; gum = Image.new('L', (N, N)); D = ImageDraw.Draw(gum); [D.ellipse((x - r, y - r, x + r, y + r), fill=int(RN.integers(90, 200))) for x, y, r in zip(RN.uniform(10, N - 10, 60), RN.uniform(10, N - 10, 60), RN.uniform(2, 5, 60))]; gum = np.asarray(gum.filter(ImageFilter.GaussianBlur(1))) / 255.
    t = t * (1 - .35 * gum) * (1 - .5 * crack) * (.52 + .48 * m); save('Walk', np.dstack([t, t * .99, t * .972]), .9 * m + .12 * g - .5 * crack + .06 * v, .82 - .16 * stain + .1 * (g - .5), 3.)
def asphalt():
    """worn asphalt, 40 studs a picture: aggregate, tar seams, darker repair patches with pale edges, damp hollows that shine"""
    g = spec(.45, 90, 512); mid = spec(1.3, 6, 120); big = spec(2., 1, 9); im = Image.new('L', (N, N)); ed = Image.new('L', (N, N)); D, E = ImageDraw.Draw(im), ImageDraw.Draw(ed)
    for x0, y0, x1, y1 in ((90, 130, 330, 520), (560, 60, 800, 250), (640, 560, 900, 910), (150, 700, 420, 860)): p = [(x + RN.uniform(-9, 9), y + RN.uniform(-9, 9)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; D.polygon(p, fill=255); E.line(p + [p[0], p[1]], fill=255, width=9, joint='curve')
    warp = lambda a, k: a[(np.mgrid[0:N, 0:N][0] + ((spec(1.6, 3, 60) - .5) * k)).astype(int) % N, (np.mgrid[0:N, 0:N][1] + ((spec(1.6, 3, 60) - .5) * k)).astype(int) % N]
    pa = warp(np.asarray(im) / 255., 34); pe = blur(warp(np.asarray(ed) / 255., 34), 1.2) * step(spec(1.2, 8, 200), .36, .56); seam = step(.005 - abs(spec(2.1, 1.5, 60) - .5), 0, .005); wet = step(big + .16 * (mid - .5), .735, .775)
    t = .43 + .30 * (g - .5) + .12 * (mid - .5) + .10 * (big - .5) - .09 * pa + .13 * pe - .17 * seam; t = t * (1 - .36 * wet); save('Asphalt', np.dstack([t, t * .995, t * 1.01]), (.55 * g + .2 * mid + .22 * pa - .3 * seam) * (1 - .9 * wet), .84 - .10 * pa - .74 * wet + .08 * (g - .5), 2.6)
def leaf(draw, name, kinds):
    """2 x 2 sprigs on one picture; alpha is kept hard so that far away leaves do not melt"""
    S = 2; im = Image.new('RGBA', (N * S, N * S)); D = ImageDraw.Draw(im); H = N * S // 2
    for i, k in enumerate(kinds): draw(im, D, (i % 2) * H, (i // 2) * H, H, k)
    im = im.resize((N, N), Image.LANCZOS); a = np.asarray(im).astype(float) / 255; al = a[..., 3]; rgb = a[..., :3]; w = al[..., None]; f = np.dstack([blur(rgb[..., i] * al, 6) / np.maximum(blur(al, 6), .02) for i in range(3)]); rgb = np.where(w > .5, rgb, np.clip(f, 0, 1)); save(name, rgb, alpha=step(al, .3, .6)); g = rgb.mean(2); 
def one(D, x, y, L, w, a, col, vein=True):
    t = np.linspace(0, 1, 12); s = np.sin(np.pi * t ** .8) * w / 2; ca, sa = np.cos(a), np.sin(a); pts = [(x + ca * L * q - sa * r, y + sa * L * q + ca * r) for q, r in zip(t, s)] + [(x + ca * L * q + sa * r, y + sa * L * q - ca * r) for q, r in list(zip(t, s))[::-1]]; c = tuple(int(min(255, max(0, v))) for v in col); D.polygon(pts, fill=c + (255,))
    half = [(x + ca * L * q - sa * r, y + sa * L * q + ca * r) for q, r in zip(t, s)] + [(x + ca * L, y + sa * L), (x, y)]; D.polygon(half, fill=tuple(int(v * .84) for v in c) + (255,)); D.line((x, y, x + ca * L * .92, y + sa * L * .92), fill=tuple(int(min(255, v * 1.18)) for v in c) + (255,), width=3) if vein else None
def sprig(im, D, ox, oy, H, k):
    """hanging strand (ivy) or round tuft (tree): stem from the top middle"""
    kind, cols, flower = k; m = H * .06; cx = ox + H / 2
    if kind == 'hang':
        for s in range(7):
            x = cx + (s - 3) * H * .118; y = oy + m; L = H * RN.uniform(.62, .96); n = 17; px, py = x, y
            for i in range(n):
                q = i / n; nx = x + np.sin(q * 5 + s) * H * .035; ny = oy + m + L * .93 * q; D.line((px, py, nx, ny), fill=(74, 66, 34, 255), width=5); px, py = nx, ny
                for sd in (1, -1): c = np.array(cols[RN.integers(len(cols))]) * RN.uniform(.72, 1.15); l = H * RN.uniform(.075, .115) * (1.1 - .45 * q); one(D, nx, ny, l, l * .78, np.pi / 2 - sd * RN.uniform(.5, 1.25), c)
                if flower and RN.random() < .16: r = H * .020; [D.ellipse((nx + r * 1.1 * np.cos(a) - r, ny + r * 1.1 * np.sin(a) - r, nx + r * 1.1 * np.cos(a) + r, ny + r * 1.1 * np.sin(a) + r), fill=flower + (255,)) for a in np.arange(5) * 1.2566]; D.ellipse((nx - r * .6, ny - r * .6, nx + r * .6, ny + r * .6), fill=(250, 214, 90, 255))
    else:
        cy = oy + H / 2
        for i in range(300):
            a = RN.uniform(0, 2 * np.pi); r = np.sqrt(RN.random()) * H * .37; q = 1 - r / (H * .4); c = np.array(cols[RN.integers(len(cols))]) * (RN.uniform(.62, .95) + .32 * (i / 210)); l = H * RN.uniform(.075, .12); x, y = cx + r * np.cos(a), cy + r * np.sin(a); one(D, x, y, l, l * .52, a + RN.uniform(-.8, .8) + (np.pi if r < H * .16 and i % 2 else 0), c)
            if flower and RN.random() < .30: w = H * .022; [D.ellipse((x + w * 1.05 * np.cos(b) - w, y + w * 1.05 * np.sin(b) - w, x + w * 1.05 * np.cos(b) + w, y + w * 1.05 * np.sin(b) + w), fill=flower + (255,)) for b in np.arange(5) * 1.2566]
def needles():
    """two fir branches: green, and one under snow"""
    S = 2; im = Image.new('RGBA', (N * S, N * S)); D = ImageDraw.Draw(im); H = N * S // 2
    for i, (cs, snow) in enumerate((([(52, 84, 44), (66, 100, 50), (42, 70, 40)], 0), ([(58, 88, 66), (74, 104, 78), (48, 74, 58)], 1))):
        cx = i * H + H / 2
        for tw in range(-6, 7):
            a = np.pi / 2 + tw * .085; L = H * (.97 - .035 * abs(tw)); x1, y1 = cx + np.cos(a) * L, 8 + np.sin(a) * L; D.line((cx, 8, x1, y1), fill=(84, 64, 44, 255), width=7)
            for q in np.linspace(.12, 1, 46):
                x, y = cx + np.cos(a) * L * q, 8 + np.sin(a) * L * q
                for s in (1, -1): b = a - s * RN.uniform(.55, .95); l = H * RN.uniform(.055, .085); c = np.array(cs[RN.integers(3)]) * RN.uniform(.8, 1.25); c = np.array((236, 242, 250)) * RN.uniform(.9, 1) if snow and RN.random() < .42 else c; D.line((x, y, x + np.cos(b) * l, y + np.sin(b) * l), fill=tuple(int(min(255, v)) for v in c) + (255,), width=9)
    im = im.resize((N, N), Image.LANCZOS); a = np.asarray(im).astype(float) / 255; al = a[..., 3]; f = np.dstack([blur(a[..., i] * al, 6) / np.maximum(blur(al, 6), .02) for i in range(3)]); save('Needle', np.where(al[..., None] > .5, a[..., :3], np.clip(f, 0, 1)), alpha=step(al, .3, .6))
def sky(n=1024):
    """sunset as six pictures (Roblox: Ft Bk Lf Rt Up Dn): warm haze at the horizon, rose, violet, blue above, long soft clouds lit from below"""
    g = np.random.default_rng(5); O = [(g.normal(size=3) * 2 ** (o * .8 + .6), g.uniform(0, 6.28), .5 ** (o * .62)) for o in range(9) for _ in range(9)]; sun = np.array((-.72, .16, .68)); sun /= np.linalg.norm(sun)
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(1, -1, n)); one = np.ones_like(u); keys = [(0., 'f3b184'), (.05, 'f0a588'), (.14, 'dd9a9c'), (.30, 'b691b4'), (.55, '8285b6'), (1., '4d619c')]; K = np.array([[int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)] for _, c in keys]); X = [k for k, _ in keys]
    for name, d in dict(Bk=(-u, v, one), Ft=(u, v, -one), Lf=(-one, v, -u), Rt=(one, v, u), Up=(-v, one, u), Dn=(v, -one, u)).items():
        d = np.stack(d, -1); d /= np.linalg.norm(d, axis=-1, keepdims=True); h = np.clip(d[..., 1], 0, 1); c = np.stack([np.interp(h, X, K[:, i]) for i in range(3)], -1); q = np.clip(d @ sun, 0, 1)[..., None]; c = c + np.array((1, .62, .30)) * (.30 * q ** 6 + .5 * q ** 60) * (1 - h[..., None]) ** 2
        p = d[..., [0, 2]] / np.maximum(d[..., 1:2] + .16, .05); w = sum(a * np.sin(p[..., 0] * f[0] * .16 + p[..., 1] * f[1] * .55 + ph) for f, ph, a in O); w = w / 5.2; cl = np.clip((w - .10) / .55, 0, 1) * np.clip((d[..., 1] - .015) / .10, 0, 1) * np.clip(1.15 - d[..., 1], 0, 1); lit = np.array((1.0, .74, .62)) * (1 - h[..., None]) + np.array((.78, .70, .84)) * h[..., None]; shade_ = np.array((.60, .47, .60)); cc = lit * (1 - .45 * cl[..., None]) + shade_ * .45 * cl[..., None] + np.array((.3, .16, .02)) * q ** 4; c = c * (1 - .62 * cl[..., None]) + cc * .62 * cl[..., None]
        c = np.where(d[..., 1:2] < 0, K[0] * (1 + d[..., 1:2] * .35), c); Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')).save(os.path.join(OUT, 'C4K_City_Sky%s.png' % name))
def leaves():
    G = [(96, 122, 44), (122, 142, 52), (76, 104, 40), (146, 158, 62)]; Y = [(150, 156, 48), (172, 170, 62), (122, 136, 42)]; T = [(86, 124, 48), (104, 142, 54), (70, 104, 42), (128, 158, 66)]
    leaf(sprig, 'Leaf', [('hang', G, None), ('hang', Y, (236, 142, 52)), ('tuft', T, None), ('tuft', [(92, 118, 60), (110, 136, 66)], (226, 150, 186))])
def rooms():
    """eight lit rooms, 4 x 2: warm gradient, curtains, a lamp, a shelf, a plant; cell 7 is plain warm glass for doors and lanterns"""
    H = 256; im = np.zeros((512, 1024, 3)); y, x = np.mgrid[0:H, 0:H] / (H - 1.)
    for i in range(8):
        q = RN.uniform(.25, .75); lamp = np.exp(-(((x - q) / .30) ** 2 + ((y - .40) / .34) ** 2)); a = np.dstack([.80 + .20 * lamp, .46 + .36 * lamp - .16 * y, .17 + .32 * lamp - .08 * y]); a = a * (.60 + .46 * lamp + .20 * (1 - y))[..., None]
        if i == 7: a = np.dstack([.96 - .06 * y, .70 - .16 * y, .36 - .12 * y])
        else:
            if i in (0, 2, 4, 6):                                       # curtains drawn to the sides
                w = .16 + .10 * (y - .35) ** 2 + (.07 if i == 4 else 0); fold = .5 + .5 * np.sin(x * 95 + 2 * np.sin(y * 4)); c = np.dstack([.86, .56, .30]) * (.62 + .34 * fold)[..., None]; k = np.maximum(step(w - x, 0, .02), step(x - 1 + w, 0, .02)); a = mixc(a, c, k); a = mixc(a, c * .92, step(.10 - y, 0, .02))
            if i in (1, 5): a = mixc(a, np.dstack([.90, .66, .38]) * (.86 + .10 * np.sin(y * 150))[..., None], step((.42 if i == 1 else .62) - y, 0, .01))
            im2 = Image.new('L', (H, H)); D = ImageDraw.Draw(im2)
            if i in (0, 3, 5): px = int(q * H); D.rectangle((px - 3, 128, px + 3, 256), fill=190); D.polygon([(px - 34, 128), (px + 34, 128), (px + 20, 78), (px - 20, 78)], fill=60)
            if i in (2, 3): [D.rectangle((150 + j * 13, 178 - int(RN.integers(0, 22)), 160 + j * 13, 212), fill=150) for j in range(6)]; D.rectangle((140, 212, 236, 218), fill=200)
            if i in (4, 6): [D.ellipse((60 + 40 * np.cos(t) - 13, 176 + 34 * np.sin(t) - 20, 60 + 40 * np.cos(t) + 13, 176 + 34 * np.sin(t) + 20), fill=170) for t in np.arange(7) * .9]; D.rectangle((44, 210, 78, 250), fill=210)
            k = np.asarray(im2.filter(ImageFilter.GaussianBlur(1.6))) / 255.; a = a * (1 - .72 * k[..., None])
        im[(i // 4) * H:(i // 4 + 1) * H, (i % 4) * H:(i % 4 + 1) * H] = a
    save('Room', im)
if __name__ == '__main__':
    import sys; [f() for f in (brick, stone, rock, stucco, walk, asphalt, leaves, rooms, needles, sky) if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]]
    F = sorted(f for f in os.listdir(OUT) if f.endswith('.png')); im = Image.new('RGB', (6 * 380, 380 * -(-len(F) // 6)), (90, 110, 150)); [im.paste(q.resize((372, 372)), (i % 6 * 380, i // 6 * 380), q.resize((372, 372)) if q.mode == 'RGBA' else None) for i, q in enumerate(Image.open(os.path.join(OUT, f)) for f in F)]; im.save(os.path.join(HERE, 'out', 'tex.png')); print(F)
