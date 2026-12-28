"""Pictures for the avatars: clothes, faces, hair strands. Clear pixels show the colour of the part, so one picture works in every colour. python paint.py -> out/tex/*.png"""
import os, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, 'out', 'tex'); os.makedirs(D, exist_ok=True)
N = 1024; TF, TB, TS = (8, 8, 408, 348), (416, 8, 816, 348), (824, 8, 1016, 348); TT = (824, 360, 1016, 450)
def L(y0, y1): return (8, y0, 200, y1), (208, y0, 400, y1), (408, y0, 600, y1), (616, y0, 808, y0 + 90)
AU, AL = L(360, 576), L(588, 760); HP = (8, 8, 408, 108), (416, 8, 816, 108), (824, 8, 1016, 108); LU, LL = L(120, 320), L(332, 500)
def hx(h, a=255): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)
rng = np.random.default_rng(4)


class Pic:
    def __init__(self): self.im = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    def over(self, layer): self.im = Image.alpha_composite(self.im, layer)
    def draw(self, fn, blur=0):
        """fn(draw) at double size, scaled down, laid over"""
        q = Image.new('RGBA', (N * 2, N * 2), (0, 0, 0, 0)); fn(ImageDraw.Draw(q)); q = q.resize((N, N), Image.LANCZOS)
        if blur: q = q.filter(ImageFilter.GaussianBlur(blur))
        self.over(q); return self
    def box(self, r, col, x0=0, y0=0, x1=1, y1=1, a=255, rad=0): X = lambda u: 2 * (r[0] + (r[2] - r[0]) * u); Y = lambda v: 2 * (r[1] + (r[3] - r[1]) * v); return self.draw(lambda d: d.rounded_rectangle((X(x0), Y(y0), X(x1), Y(y1)), rad * 2, fill=hx(col, a)))
    def poly(self, r, col, pts, a=255): return self.draw(lambda d: d.polygon([(2 * (r[0] + (r[2] - r[0]) * x), 2 * (r[1] + (r[3] - r[1]) * y)) for x, y in pts], fill=hx(col, a)))
    def line(self, r, col, pts, w=2, a=255, dash=0):
        P = [(2 * (r[0] + (r[2] - r[0]) * x), 2 * (r[1] + (r[3] - r[1]) * y)) for x, y in pts]
        if not dash: return self.draw(lambda d: d.line(P, fill=hx(col, a), width=int(w * 2), joint='curve'))
        def f(d):
            for (ax, ay), (bx, by) in zip(P, P[1:]):
                l = math.hypot(bx - ax, by - ay); k = max(1, int(l / (dash * 2)))
                for i in range(0, k, 2): d.line((ax + (bx - ax) * i / k, ay + (by - ay) * i / k, ax + (bx - ax) * min(1, (i + 1) / k), ay + (by - ay) * min(1, (i + 1) / k)), fill=hx(col, a), width=int(w * 2))
        return self.draw(f)
    def dot(self, r, col, x, y, q, a=255): return self.draw(lambda d: d.ellipse([2 * (r[0] + (r[2] - r[0]) * x - q), 2 * (r[1] + (r[3] - r[1]) * y - q), 2 * (r[0] + (r[2] - r[0]) * x + q), 2 * (r[1] + (r[3] - r[1]) * y + q)], fill=hx(col, a)))
    def text(self, r, col, x, y, t, size): f = ImageFont.truetype('arialbd.ttf', size * 2); return self.draw(lambda d: d.text((2 * (r[0] + (r[2] - r[0]) * x), 2 * (r[1] + (r[3] - r[1]) * y)), t, font=f, fill=hx(col), anchor='mm'))
    def shade(self, rects, amount=.30, folds=(26, 9), edge=.30, light=.13, seed=0, grain=.0):
        """soft cloth folds plus darker seams at the rim of each face"""
        g = np.random.default_rng(seed + 11)
        for (x0, y0, x1, y1) in rects:
            h, w = y1 - y0, x1 - x0; yy, xx = np.mgrid[0:h, 0:w]; ed = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy) * 1.2); e = np.clip(1 - ed / 30, 0, 1) ** 2 * edge * .8 + .10 * (yy / h) ** 2; f = np.zeros((h, w))
            for i in range(5 if w > 250 else 3):                 # a few long soft creases that start at a side seam or the hem
                s = g.choice((-1, 1)); cx = w * (.06 if s > 0 else .94) + s * g.uniform(0, .18) * w; cy = h * g.uniform(.25, 1); L = w * g.uniform(.22, .42); an = math.radians(g.uniform(12, 46)) * s; ux, uy = math.cos(an) * s, -abs(math.sin(an)); du = (xx - cx) * ux + (yy - cy) * uy; dv = -(xx - cx) * uy + (yy - cy) * ux + (du / L) ** 2 * 9; k = np.exp(-((du / L) ** 2) * 1.6); f += -np.exp(-(dv / 6.5) ** 2) * k + .75 * np.exp(-((dv - 12) / 8) ** 2) * k
            f += .28 * np.exp(-(((xx / w - .5) / .30) ** 2 + ((yy / h - .32) / .30) ** 2)); lay = np.zeros((N, N, 4), 'u1'); q = lay[y0:y1, x0:x1]; q[..., :3] = 255; q[..., 3] = np.clip(np.clip(f, 0, 1) * light * 255, 0, 255); self.over(Image.fromarray(lay, 'RGBA')); lay = np.zeros((N, N, 4), 'u1'); q = lay[y0:y1, x0:x1]; q[..., :3] = (8, 8, 14); q[..., 3] = np.clip((np.clip(-f, 0, 1) * amount * .8 + e) * 255, 0, 255); self.over(Image.fromarray(lay, 'RGBA'))
        return self
    def save(self, name, size=N): self.im = bleed(self.im); (self.im if size == N else self.im.resize((size, size), Image.LANCZOS)).save(os.path.join(D, name + '.png')); ALL.append(name)
ALL = []
def blur1(a, s, ax):
    r = int(s * 2.5); k = np.exp(-np.arange(-r, r + 1) ** 2 / (2 * s * s)); k /= k.sum(); n = a.shape[ax]; F = np.fft.rfft(a, axis=ax); K = np.zeros(n); K[:r + 1] = k[r:]; K[-r:] = k[:r]; K = np.fft.rfft(K); return np.fft.irfft(F * (K[:, None] if ax == 0 else K[None]), n, axis=ax)
def blur2(a, sy, sx): return blur1(blur1(a, sy, 0), sx, 1)
def bleed(im):
    """clear pixels carry a neutral dark colour so edges stay clean when the picture gets smaller"""
    a = np.array(im); a[a[..., 3] == 0] = (20, 20, 24, 0); return Image.fromarray(a, 'RGBA')
BODY = [TF, TB, TS]; ARMS = [*AU[:3], *AL[:3]]; EVERY = BODY + ARMS + [TT, AU[3]]
def hem(p, rects, w=.05, col='000000', a=46, st=True):
    for r in rects: p.box(r, col, 0, 1 - w, 1, 1, a); (p.line(r, 'ffffff', [(0, 1 - w), (1, 1 - w)], 1, 90, 5) if st else 0)
def neck(p, col='000000', a=70, w=.17, d=.10): p.poly(TF, col, [(.5 - w, 0), (.5 + w, 0), (.5 + w * .7, d * .7), (.5, d), (.5 - w * .7, d * .7)], a); p.line(TF, '000000', [(.5 - w, 0), (.5 - w * .7, d * .7), (.5, d), (.5 + w * .7, d * .7), (.5 + w, 0)], 2, 120)
def top(name, fn, **k):
    p = Pic(); fn(p); kw = dict(seed=len(ALL)); kw.update(k); p.shade(EVERY, **kw); p.save('Top_' + name)
def tee(p): neck(p); hem(p, BODY, .04); hem(p, AU[:3], .07)
def star(p): tee(p); p.poly(TF, 'ffffff', [(.5 + (.17 if i % 2 == 0 else .07) * math.sin(math.pi * i / 5), .46 - (.20 if i % 2 == 0 else .083) * math.cos(math.pi * i / 5)) for i in range(10)]); p.line(TF, 'ffffff', [(.3, .74), (.7, .74)], 5); p.line(TF, 'ffffff', [(.38, .80), (.62, .80)], 4)
def stripe(p):
    for r in BODY: [p.box(r, 'ffffff', 0, y, 1, y + .075, 235) for y in (.18, .36, .54, .72)]
    for r in AU[:3]: [p.box(r, 'ffffff', 0, y, 1, y + .115, 235) for y in (.12, .40, .68)]
    tee(p)
def number(p):
    tee(p)
    for r in (TF, TB): p.text(r, 'ffffff', .5, .47, '07' if r is TF else '23', 150)
    for r in AU[:3]: p.box(r, 'ffffff', 0, .74, 1, .80); p.box(r, 'ffffff', 0, .84, 1, .88)
    p.box(TS, 'ffffff', .42, 0, .58, 1)
def hoodie(p):
    for r in BODY: p.box(r, '000000', 0, .90, 1, 1, 60); [p.line(r, '000000', [(x, .91), (x, 1)], 1, 60) for x in np.linspace(.02, .98, 34)]
    for r in AL[:3]: p.box(r, '000000', 0, .80, 1, 1, 60); [p.line(r, '000000', [(x, .81), (x, 1)], 1, 70) for x in np.linspace(.03, .97, 17)]
    p.poly(TF, '000000', [(.22, .88), (.78, .88), (.78, .74), (.68, .56), (.32, .56), (.22, .74)], 38); p.line(TF, '000000', [(.22, .88), (.22, .74), (.32, .56), (.68, .56), (.78, .74), (.78, .88)], 2, 150); p.line(TF, 'ffffff', [(.235, .86), (.235, .75), (.33, .585), (.67, .585), (.765, .75), (.765, .86)], 1, 90, 5); neck(p, '000000', 110, .2, .14)
def ziphood(p):
    p.poly(TF, 'f4f5f7', [(.40, 0), (.60, 0), (.57, 1), (.43, 1)]); p.poly(TF, 'c9ccd4', [(.40, 0), (.60, 0), (.56, .09), (.5, .12), (.44, .09)]); [p.line(TF, 'aeb4bf', q, 3) for q in ([(.40, 0), (.43, 1)], [(.60, 0), (.57, 1)])]; [p.line(TF, '3a3f4a', q, 1, 255, 3) for q in ([(.40, 0), (.43, 1)], [(.60, 0), (.57, 1)])]
    for s in (0, 1): m = lambda x: x if not s else 1 - x; p.line(TF, '000000', [(m(.16), .58), (m(.30), .80)], 3, 170)
    for r in BODY: p.box(r, '000000', 0, .92, 1, 1, 50) if r is not TF else (p.box(r, '000000', 0, .92, .43, 1, 50), p.box(r, '000000', .57, .92, 1, 1, 50))
    for r in AL[:3]: p.box(r, '000000', 0, .82, 1, 1, 60)
def shirt(p):
    p.box(TF, '000000', .455, 0, .545, 1, 26); [p.line(TF, '000000', [(x, 0), (x, 1)], 1, 110) for x in (.455, .545)]
    for y in (.16, .32, .48, .64, .80): p.dot(TF, 'ffffff', .5, y, 6); p.dot(TF, '9aa1ad', .5, y, 2)
    p.box(TF, '000000', .16, .28, .36, .50, 22, 4); p.line(TF, '000000', [(.16, .33), (.36, .33)], 1.5, 110); p.line(TF, '000000', [(.16, .28), (.36, .28), (.36, .47), (.26, .51), (.16, .47), (.16, .28)], 1.5, 110); hem(p, BODY, .03); neck(p, 'ffffff', 200, .13, .12)
    for r in AL[:3]: p.box(r, '000000', 0, .84, 1, 1, 36); p.line(r, '000000', [(0, .84), (1, .84)], 1.5, 120)
    p.dot(AL[1], 'ffffff', .3, .92, 5); p.line(TB, '000000', [(0, .16), (1, .16)], 1.5, 90)
def flannel(p):
    for r in EVERY[:-2]:
        w, h = r[2] - r[0], r[3] - r[1]; k = 57
        for x in np.arange(0, w, k): p.box(r, '000000', x / w, 0, min(1, (x + 22) / w), 1, 105); p.box(r, 'ffffff', min(1, (x + 38) / w), 0, min(1, (x + 41) / w), 1, 150)
        for y in np.arange(0, h, k): p.box(r, '000000', 0, y / h, 1, min(1, (y + 22) / h), 105); p.box(r, 'ffffff', 0, min(1, (y + 38) / h), 1, min(1, (y + 41) / h), 150)
    shirt(p)
def suit(p):
    p.poly(TF, 'f6f7fa', [(.36, 0), (.64, 0), (.5, .56)]); [p.poly(TF, '000000', [((.36, .64)[s], 0), ((.24, .76)[s], .05), ((.27, .73)[s], .22), ((.20, .80)[s], .25), (.5, .60), (.5, .54)], 60) for s in (0, 1)]; [p.line(TF, '000000', [((.36, .64)[s], 0), ((.24, .76)[s], .05), ((.27, .73)[s], .22), ((.20, .80)[s], .25), (.5, .60)], 2, 150) for s in (0, 1)]
    p.line(TF, '000000', [(.5, .58), (.5, 1)], 2, 190); [p.dot(TF, '14151a', .47, y, 7) for y in (.66, .80)]; [p.line(TF, '000000', [((.12, .88)[s], .78), ((.34, .66)[s], .76)], 5, 110) for s in (0, 1)]; p.poly(TF, 'ffffff', [(.68, .34), (.82, .32), (.81, .27), (.77, .31), (.74, .25), (.71, .31)], 235); p.line(TB, '000000', [(.5, .5), (.5, 1)], 2, 150)
    for r in AL[:3]: p.box(r, 'f6f7fa', 0, .93, 1, 1)
    [p.dot(AL[1], '14151a', .25, y, 4) for y in (.66, .74, .82)]
def leather(p):
    p.poly(TF, 'e9ebf0', [(.38, 0), (.62, 0), (.58, 1), (.44, 1)]); p.poly(TF, 'b9bec9', [(.40, 0), (.60, 0), (.5, .10)]); [p.poly(TF, '000000', q, 90) for q in ([(.38, 0), (.20, .06), (.26, .30), (.42, .34)], [(.62, 0), (.80, .06), (.74, .30), (.59, .34)])]; [p.line(TF, 'cfd5df', q, 3) for q in ([(.38, 0), (.44, 1)], [(.62, 0), (.58, 1)], [(.14, .50), (.30, .44)], [(.12, .84), (.30, .72)], [(.88, .84), (.70, .72)])]; [p.dot(TF, 'cfd5df', x, y, 5) for x, y in ((.24, .09), (.76, .09), (.27, .27), (.73, .27))]
    for r in AU[:3]: [p.line(r, '000000', [(0, y), (1, y)], 3, 130) for y in (.62, .72, .82, .92)]
    for r in BODY[1:]: p.box(r, '000000', 0, .88, 1, 1, 80); p.dot(r, 'cfd5df', .5, .94, 6)
    p.line(AL[1], 'cfd5df', [(.3, .55), (.3, 1)], 3)
def puffer(p):
    for r in BODY + list(AU[:3]) + list(AL[:3]):
        h = r[3] - r[1]
        for y in np.arange(56, h, 56): p.line(r, '000000', [(0, y / h), (1, y / h)], 5, 150); p.line(r, 'ffffff', [(0, (y - 38) / h), (1, (y - 38) / h)], 12, 46); p.box(r, '000000', 0, max(0, (y - 14) / h), 1, y / h, 50)
    p.line(TF, 'dfe4ec', [(.5, 0), (.5, 1)], 5); p.line(TF, '3a3f4a', [(.5, 0), (.5, 1)], 1.5, 255, 3); p.box(TF, 'ffffff', .66, .20, .82, .27, 235, 3)
def varsity(p):
    for r in AU[:3] + AL[:3]: p.box(r, 'f3ead6')
    p.box(AU[3], 'f3ead6')
    for r, y in [(r, .88) for r in BODY] + [(r, .78) for r in AL[:3]]: p.box(r, '14161c', 0, y, 1, 1, 200); p.box(r, 'ffffff', 0, y + (1 - y) * .28, 1, y + (1 - y) * .42); p.box(r, 'ffffff', 0, y + (1 - y) * .60, 1, y + (1 - y) * .74)
    p.line(TF, '000000', [(.5, 0), (.5, .88)], 2, 150); [p.dot(TF, 'ffffff', .5, y, 7) for y in (.14, .32, .50, .68)]; p.text(TF, 'ffffff', .73, .34, 'C', 92); p.text(TB, 'ffffff', .5, .36, 'CLIP', 84); p.text(TB, 'ffffff', .5, .60, 'CLUB', 84); neck(p, '14161c', 220, .2, .09)
def knit(p):
    for r in EVERY[:-2]:
        w, h = r[2] - r[0], r[3] - r[1]
        for y in range(0, h, 9): p.line(r, '000000', [(x / w, min(1, max(0, (y + (4 if (x // 6) % 2 else 0)) / h))) for x in range(0, w + 1, 6)], 1, 60)
    for r in BODY: [p.line(r, 'ffffff', [(i / 10, y + (.05 if i % 2 else 0)) for i in range(11)], 7, 235) for y in (.28, .44)]; p.line(r, 'ffffff', [(0, .41), (1, .41)], 3, 235)
    for r in AU[:3]: p.line(r, 'ffffff', [(i / 6, .42 + (.09 if i % 2 else 0)) for i in range(7)], 7, 235)
    hoodcuff(p); neck(p, '000000', 80, .18, .08)
def hoodcuff(p):
    for r, y in [(r, .92) for r in BODY] + [(r, .84) for r in AL[:3]]: p.box(r, '000000', 0, y, 1, 1, 46); [p.line(r, '000000', [(x, y), (x, 1)], 1, 80) for x in np.linspace(.03, .97, 20)]
def hivis(p):
    for r in BODY + list(AU[:3]): p.box(r, 'd8ff3a', 0, .34, 1, .56); p.box(r, 'e9edf2', 0, .40, 1, .50)
    p.box(TF, 'e9edf2', .20, 0, .28, .40); p.box(TF, 'e9edf2', .72, 0, .80, .40); p.box(TB, 'e9edf2', .20, 0, .28, .40); p.box(TB, 'e9edf2', .72, 0, .80, .40); p.line(TF, '2a2d34', [(.5, 0), (.5, 1)], 3); hem(p, BODY, .04); neck(p)
def hero(p):
    [p.draw(lambda d, q=q: d.line([(2 * (TF[0] + 400 * x), 2 * (TF[1] + 340 * y)) for x, y in q], fill=hx('000000', 90), width=12, joint='curve'), 4) for q in ([(.08, .30), (.2, .46), (.38, .50), (.5, .44), (.62, .50), (.8, .46), (.92, .30)], [(.5, .06), (.5, .95)], [(.30, .66), (.70, .66)], [(.32, .82), (.68, .82)], [(.28, .54), (.33, .95)], [(.72, .54), (.67, .95)])]; [p.draw(lambda d, q=q: d.line([(2 * (TB[0] + 400 * x), 2 * (TB[1] + 340 * y)) for x, y in q], fill=hx('000000', 80), width=12, joint='curve'), 4) for q in ([(.5, .05), (.5, .95)], [(.15, .2), (.4, .5)], [(.85, .2), (.6, .5)])]
def overall(p):
    c = '3f66a8'; p.poly(TF, c, [(.24, .34), (.76, .34), (.82, .62), (1, .66), (1, 1), (0, 1), (0, .66), (.18, .62)]); [p.poly(r, c, [(0, .66), (1, .66), (1, 1), (0, 1)]) for r in (TS,)]; p.poly(TB, c, [(.3, .40), (.7, .40), (.8, .66), (1, .66), (1, 1), (0, 1), (0, .66), (.2, .66)]); [p.poly(TF, c, [(a, 0), (a + .09, 0), (a + .09, .40), (a, .40)]) for a in (.24, .67)]; [p.poly(TB, c, [(a, 0), (a + .09, 0), (a + .13 * q + .09, .44), (a + .13 * q, .44)]) for a, q in ((.24, .6), (.67, -.6))]
    [p.dot(TF, 'f0c24a', x, .38, 9) for x in (.285, .715)]; p.box(TF, '000000', .34, .44, .66, .64, 40, 5); p.line(TF, 'f3d9a0', [(.355, .455), (.355, .62), (.645, .62), (.645, .455), (.355, .455)], 1, 230, 5); p.line(TF, 'f3d9a0', [(.26, .36), (.74, .36)], 1, 230, 5); p.line(TF, 'f3d9a0', [(0, .69), (.17, .65)], 1, 230, 5); neck(p); hem(p, AU[:3], .07)
def track(p):
    for r in (AU[1], AL[1]): [p.box(r, 'ffffff', x, 0, x + .10, 1) for x in (.28, .45, .62)]
    p.line(TF, 'ffffff', [(.5, 0), (.5, 1)], 3); p.line(TF, '3a3f4a', [(.5, 0), (.5, 1)], 1, 255, 3); [p.box(r, 'ffffff', 0, .10, 1, .14) for r in BODY]; p.poly(TF, 'ffffff', [(.68, .26), (.80, .26), (.74, .36)]); hoodcuff(p); neck(p, 'ffffff', 220, .15, .07)
def camo(p):
    a = blur2(np.random.default_rng(3).normal(size=(N, N)), 15, 22); b = blur2(np.random.default_rng(5).normal(size=(N, N)), 14, 20); im = np.zeros((N, N, 4), 'u1'); im[a > a.std() * .5] = (20, 26, 16, 130); im[b > b.std() * .9] = (235, 225, 180, 90); m = np.zeros((N, N), bool)
    for r in EVERY: m[r[1]:r[3], r[0]:r[2]] = 1
    im[~m] = 0; p.over(Image.fromarray(im, 'RGBA')); uniform(p)
def uniform(p):
    [p.box(TF, '000000', x, .26, x + .24, .52, 40, 5) for x in (.12, .64)]; [p.line(TF, '000000', [(x, .33), (x + .12, .37), (x + .24, .33)], 2, 160) for x in (.12, .64)]; [p.dot(TF, 'f0c24a', x + .12, .345, 4) for x in (.12, .64)]; p.line(TF, '000000', [(.5, 0), (.5, 1)], 2, 150); [p.dot(TF, 'f0c24a', .5, y, 4) for y in (.18, .36, .54, .72)]; p.poly(AU[1], 'f0c24a', [(.3, .2), (.7, .2), (.7, .42), (.5, .54), (.3, .42)]); neck(p, '000000', 80, .15, .09); hem(p, BODY, .03)
def chef(p): [p.dot(TF, '1b1d23', x, y, 8) for x in (.36, .62) for y in (.18, .36, .54, .72)]; p.line(TF, '000000', [(.72, 0), (.68, 1)], 2, 110); neck(p, '000000', 40, .16, .08); [p.box(r, 'ffffff', 0, .84, 1, 1, 160) for r in AL[:3]]; [p.line(r, '000000', [(0, .84), (1, .84)], 1.5, 120) for r in AL[:3]]
def blouse(p): neck(p, 'ffffff', 235, .22, .10); [p.dot(TF, 'ffffff', .30 + .05 * i, .05 + .07 * math.sin(i / 8 * math.pi), 9) for i in range(9)]; [p.dot(TF, 'ffffff', .12 + .19 * (i % 5) + (.095 if (i // 5) % 2 else 0), .32 + .15 * (i // 5), 7, 200) for i in range(20) if .12 + .19 * (i % 5) + (.095 if (i // 5) % 2 else 0) < .95]; [p.dot(TB, 'ffffff', .12 + .19 * (i % 5) + (.095 if (i // 5) % 2 else 0), .17 + .15 * (i // 5), 7, 200) for i in range(25) if .12 + .19 * (i % 5) + (.095 if (i // 5) % 2 else 0) < .95]; [p.dot(r, 'ffffff', x, .93, 8) for r in AU[:3] for x in np.linspace(.05, .95, 9)]
def vest(p):                                                   # waistcoat over a white shirt
    for r in AU[:3] + AL[:3]: p.box(r, 'f6f7fa')
    p.box(AU[3], 'f6f7fa'); p.poly(TF, 'f6f7fa', [(.30, 0), (.70, 0), (.5, .50)]); p.line(TF, '000000', [(.30, 0), (.5, .50), (.5, 1)], 2, 170); p.line(TF, '000000', [(.70, 0), (.5, .50)], 2, 170); [p.dot(TF, 'f0c24a', .47, y, 5) for y in (.60, .72, .84)]; [p.line(TF, '000000', [(a, .70), (a + .16, .68)], 3, 120) for a in (.14, .70)]
for n, f, k in (('Tee', tee, {}), ('Star', star, {}), ('Stripe', stripe, {}), ('Number', number, {}), ('Hoodie', hoodie, dict(amount=.36)), ('ZipHood', ziphood, dict(amount=.36)), ('Shirt', shirt, {}), ('Flannel', flannel, {}), ('Suit', suit, dict(amount=.24)), ('Leather', leather, dict(amount=.3, light=.24)), ('Puffer', puffer, dict(amount=.2)), ('Varsity', varsity, {}), ('Knit', knit, {}), ('HiVis', hivis, {}), ('Hero', hero, dict(amount=.12)), ('Overall', overall, {}), ('Track', track, {}), ('Camo', camo, {}), ('Uniform', uniform, {}), ('Chef', chef, {}), ('Blouse', blouse, {}), ('Vest', vest, {})): top(n, f, **k)

# ---- trousers
LEGS = [*HP, *LU[:3], *LL[:3]]
def low(name, fn, **k):
    p = Pic(); fn(p); kw = dict(seed=len(ALL) + 40); kw.update(k); p.shade(LEGS, **kw); p.save('Low_' + name, 512)
def pocket(p, col='f3d9a0'): [p.line(HP[0], col, [(a, .30), (b, .95)], 2, 220, 6) for a, b in ((.22, .04), (.78, .96))]; p.line(HP[0], '000000', [(.5, .2), (.5, 1)], 3, 140); [p.box(HP[1], '000000', a, .42, a + .30, 1, 40, 4) for a in (.12, .58)]
def denim(p, seed=1):
    g = np.random.default_rng(seed); q = np.zeros((N, N, 4)); w = blur2(g.normal(size=(N, N)), .8, 5); w /= np.abs(w).max(); q[..., 3] = np.abs(w) * .16; q[..., :3] = np.where(w[..., None] > 0, 1, 0); m = np.zeros((N, N), bool)
    for r in LEGS: m[r[1]:r[3], r[0]:r[2]] = 1
    for r in (LU[0], LL[0], LU[2]): yy, xx = np.mgrid[0:r[3] - r[1], 0:r[2] - r[0]]; f = np.exp(-(((xx / (r[2] - r[0]) - .5) / .26) ** 2 + ((yy / (r[3] - r[1]) - .55) / .5) ** 2)) * .20; b = q[r[1]:r[3], r[0]:r[2]]; b[..., :3] = np.where((f > b[..., 3])[..., None], 1, b[..., :3]); b[..., 3] = np.maximum(b[..., 3], f)
    q[~m] = 0; p.over(Image.fromarray((np.clip(q, 0, 1) * 255).astype('u1'), 'RGBA'))
    for r in (LU[1], LL[1]): [p.line(r, 'f0c98a', [(x, 0), (x, 1)], 2, 230, 6) for x in (.46, .54)]
    for r in LL[:3]: p.box(r, 'ffffff', 0, .88, 1, 1, 50); p.line(r, 'f0c98a', [(0, .88), (1, .88)], 2, 230, 6)
    pocket(p); p.box(HP[0], '000000', 0, 0, 1, .16, 40); p.dot(HP[0], 'f0c24a', .5, .12, 6)
def jeans(p): denim(p)
def ripped(p):
    denim(p, 2)
    for r, x, y, w in ((LU[0], .5, .70, .30), (LL[0], .42, .22, .34), (LL[0], .6, .62, .2), (LU[0], .35, .3, .16)):
        p.poly(r, 'e8edf4', [(x - w, y), (x - w * .5, y - .07), (x + w * .6, y - .05), (x + w, y + .02), (x + w * .4, y + .08), (x - w * .6, y + .07)], 235); [p.line(r, '9fb0c8', [(x - w * .8, y + d), (x + w * .8, y + d + .01)], 1.5, 255) for d in (-.03, 0, .035)]
    for r, x, y, s in ((LU[1], .5, .5, .24), (LL[2], .5, .4, .26), (LL[1], .4, .5, .2), (LU[2], .6, .6, .2)): p.poly(r, 'ffffff', [(x + (s if i % 2 == 0 else s * .42) * math.sin(math.pi * i / 5), y - (s if i % 2 == 0 else s * .42) * math.cos(math.pi * i / 5)) for i in range(10)], 190)
def slacks(p): [p.line(r, '000000', [(.5, 0), (.5, 1)], 2, 110) for r in (LU[0], LL[0], LU[2], LL[2])]; pocket(p, '000000')
def cargo(p):
    pocket(p, '000000'); r = LU[1]; p.box(r, '000000', .16, .36, .84, .96, 46, 6); p.box(r, '000000', .12, .34, .88, .52, 60, 5); p.dot(r, 'd9dde4', .5, .47, 6); [p.line(r, '000000', q, 2, 170) for q in ([(.16, .52), (.16, .96), (.84, .96), (.84, .52)], [(.12, .52), (.88, .52)])]; p.line(LL[0], '000000', [(0, .1), (1, .14)], 2, 90); [p.box(q, '000000', 0, .88, 1, 1, 60) for q in LL[:3]]
def trackp(p):
    for r in (HP[2], LU[1], LL[1]): [p.box(r, 'ffffff', x, 0, x + .10, 1) for x in (.28, .45, .62)]
    [p.box(q, '000000', 0, .84, 1, 1, 50) for q in LL[:3]]; p.box(HP[0], '000000', 0, 0, 1, .3, 40); [p.line(HP[0], 'ffffff', [(x, .1), (x + d, .9)], 3) for x, d in ((.48, -.02), (.52, .02))]
def shorts(p): pocket(p, '000000'); [p.box(q, '000000', 0, .88, 1, 1, 46) for q in LU[:3]]; [p.line(q, 'ffffff', [(0, .88), (1, .88)], 1.5, 120, 5) for q in LU[:3]]
for n, f in (('Jeans', jeans), ('Ripped', ripped), ('Slacks', slacks), ('Cargo', cargo), ('Track', trackp), ('Shorts', shorts)): low(n, f)

# ---- strands: u across a lock, v from tip to root; dark roots, light middle
def strands(name, n, k, dark, light):
    g = np.random.default_rng(n); a = blur2(g.normal(size=(512, 512)), 60, 1.6); a /= np.abs(a).max() * .6; v = np.linspace(1, 0, 512)[:, None]; s = np.clip(a * k, -1, 1) + .55 * np.exp(-((v - .52) / .13) ** 2) - .75 * np.clip((v - .72) / .28, 0, 1) - .35 * np.clip((.22 - v) / .22, 0, 1); q = np.zeros((512, 512, 4)); q[..., 3] = np.where(s < 0, np.clip(-s, 0, 1) * dark, np.clip(s, 0, 1) * light); q[..., :3] = np.where((s < 0)[..., None], .02, 1); Image.fromarray((q * 255).astype('u1'), 'RGBA').save(os.path.join(D, name + '.png')); ALL.append(name)
strands('Strands', 3, .9, .5, .22)
g = np.random.default_rng(8); a = blur2(g.normal(size=(512, 512)), 40, 9); a /= np.abs(a).max() * .6; q = np.zeros((512, 512, 4)); q[..., 3] = np.where(a < 0, -a * .34, a * .14).clip(0, 1); q[..., :3] = np.where(a[..., None] < 0, .02, 1); Image.fromarray((q * 255).astype('u1'), 'RGBA').save(os.path.join(D, 'Cloth.png')); ALL.append('Cloth')

# ---- faces: four per picture
FACES = ['happy-smile', 'happy-grin', 'happy-open', 'happy-lash', 'worry-open', 'worry-sad', 'worry-smile', 'worry-wow', 'wow-open', 'wow-wow', 'sly-grin', 'sly-smile', 'angry-open', 'angry-grit', 'angry-grin', 'happy-grit',
         'cool-smile', 'freckle-smile', 'wink-grin', 'cat-smile', 'sleepy-smile', 'lash-grin', 'lash-wow', 'plain-none']
def face(d, name, K):
    mood, mouth = name.split('-'); X = lambda x: K * (.5 + x); Y = lambda y: K * (1 - y); ink = (22, 20, 28, 255); w = lambda v: int(K * v)
    def el(x, y, a, b, c): d.ellipse((X(x - a), Y(y + b), X(x + a), Y(y - b)), fill=c)
    ey = .56; big = 1.18 if mood == 'wow' else .9 if mood in ('angry', 'sly') else 1; lash = mood in ('lash',) or mouth == 'lash'; mouth = 'smile' if mouth == 'lash' else mouth
    if mood != 'plain':
        for s in (1, -1):
            x = .155 * s
            if mood == 'wink' and s < 0 or mood == 'sleepy': d.arc((X(x - .06), Y(ey + .05), X(x + .06), Y(ey - .05)), 200 if mood == 'wink' else 20, 340 if mood == 'wink' else 160, fill=ink, width=w(.020)); continue
            el(x, ey, .042 * big, .078 * big, ink); el(x - .012, ey + .034, .015, .021, (255, 255, 255, 255)); el(x + .014, ey - .034, .008, .011, (255, 255, 255, 190))
            if mood == 'wow': pass
            if lash: [d.line((X(x + .036 * s), Y(ey + .05 + q * .018), X(x + (.078 + .006 * q) * s), Y(ey + .07 + q * .032)), fill=ink, width=w(.013)) for q in (0, 1)]
            if mood in ('sly', 'cool'): d.rectangle((X(x - .055), Y(ey + .095), X(x + .055), Y(ey + .038)), fill=(0, 0, 0, 0)); d.line((X(x - .058), Y(ey + .038), X(x + .058), Y(ey + .038)), fill=ink, width=w(.016))
        t = dict(angry=(-.045, .035), worry=(.04, -.02), sly=(-.02, .02), wow=(.02, .02), cool=(-.01, .012)).get(mood, (0, .006)); by = ey + (.155 if mood == 'wow' else .125 if mood != 'angry' else .115)
        for s in (1, -1): d.line([(X(.09 * s), Y(by + t[0])), (X(.155 * s), Y(by + .014 + (t[0] + t[1]) / 2)), (X(.225 * s), Y(by + t[1] - .006))], fill=(22, 20, 28, 235), width=w(.024), joint='curve')
    m = .345; red, tongue, white = (112, 26, 38, 255), (255, 120, 134, 255), (255, 255, 255, 255)
    if mouth == 'smile' and mood != 'cat': d.arc((X(-.115), Y(m + .10), X(.115), Y(m - .055)), 18, 162, fill=ink, width=w(.018))
    elif mood == 'cat': [d.arc((X(-.045 + .045 * s), Y(m + .05), X(.045 + .045 * s), Y(m - .03)), 10, 170, fill=ink, width=w(.016)) for s in (1, -1)]
    elif mouth == 'sad': d.arc((X(-.10), Y(m + .045), X(.10), Y(m - .09)), 198, 342, fill=ink, width=w(.018))
    elif mouth in ('grin', 'open'): h = .115 if mouth == 'open' else .085; d.chord((X(-.14), Y(m + h + .02), X(.14), Y(m - h)), 0, 180, fill=red, outline=ink, width=w(.010)); d.chord((X(-.118), Y(m + .055), X(.118), Y(m - .02)), 0, 180, fill=white); (el(0, m - h * .62, .062, .026, tongue) if mouth == 'open' else None)
    elif mouth == 'wow': el(0, m - .005, .055, .075, ink); el(0, m - .010, .043, .062, red); el(0, m - .045, .03, .02, tongue)
    elif mouth == 'grit': d.rounded_rectangle((X(-.125), Y(m + .045), X(.125), Y(m - .045)), w(.03), fill=white, outline=ink, width=w(.014)); [d.line((X(x), Y(m + .04), X(x), Y(m - .04)), fill=ink, width=w(.007)) for x in (-.062, 0, .062)]; d.line((X(-.12), Y(m), X(.12), Y(m)), fill=ink, width=w(.007))
    if mood in ('freckle',): [el(x * s, y, .009, .009, (120, 60, 30, 150)) for s in (1, -1) for x, y in ((.20, .455), (.235, .47), (.225, .43), (.17, .44))]
    if mood in ('happy', 'lash', 'freckle', 'cat', 'worry') : [el(.245 * s, .44, .045, .024, (255, 96, 96, 62)) for s in (1, -1)]
for i in range(0, len(FACES), 4):
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    for j, n in enumerate(FACES[i:i + 4]): q = Image.new('RGBA', (1536, 1536), (0, 0, 0, 0)); face(ImageDraw.Draw(q), n, 1536); im.paste(q.resize((512, 512), Image.LANCZOS), ((j % 2) * 512, (j // 2) * 512))
    bleed(im).save(os.path.join(D, 'Face_%d.png' % (i // 4))); ALL.append('Face_%d' % (i // 4))
sys.path.insert(0, HERE); import geo
im = Image.new('RGBA', (256, 256), (255, 255, 255, 255)); d = ImageDraw.Draw(im)
for i, k in enumerate(geo.NAMES): d.rectangle((i % 8 * 32, i // 8 * 32, i % 8 * 32 + 31, i // 8 * 32 + 31), fill=hx(geo.PAL[k]))
im.save(os.path.join(D, 'Palette.png')); ALL.append('Palette'); print(len(ALL), 'pictures', ALL)
