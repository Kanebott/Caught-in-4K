"""All sounds, synthesised with numpy: python sfx.py -> assets/sfx/*.ogg + a contact sheet of the waveforms. One-offs are mono, district beds are 32 s stereo loops."""
import os, sys
import numpy as np, soundfile as sf
from kit import ASSETS, HERE
SR = 44100; OUT = os.path.join(ASSETS, 'sfx'); os.makedirs(OUT, exist_ok=True); SFX, BED = {}, {}
RN = np.random.default_rng(4000)
T = lambda d: np.arange(int(SR * d)) / SR
def f_(f, n): return np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(f)), f) if isinstance(f, (list, tuple)) else np.full(n, float(f)) if np.isscalar(f) else f
def osc(f, d, kind='sin', vib=0, vr=6):
    t = T(d); fr = f_(f, len(t)) * (1 + vib * np.sin(2 * np.pi * vr * t)); p = np.cumsum(fr) / SR
    if kind == 'sin': return np.sin(2 * np.pi * p)
    q = p % 1
    return {'tri': 4 * abs(q - .5) - 1, 'saw': sum(np.sin(2 * np.pi * k * p) / k for k in range(1, 9)) * .6, 'sq': sum(np.sin(2 * np.pi * k * p) / k for k in (1, 3, 5, 7)) * .9}[kind]
def env(x, a=.004, r=None, curve=3.):                          # quick attack, natural decay
    n = len(x); t = np.linspace(0, 1, n); e = np.exp(-curve * t) * np.minimum(1, (1 - t) * 12); k = max(1, int(a * SR)); e[:k] *= np.linspace(0, 1, k); return x * e
def hold(x, a=.02, r=.08): n = len(x); e = np.ones(n); a, r = max(1, int(a * SR)), max(1, int(r * SR)); e[:a] = np.linspace(0, 1, a); e[-r:] *= np.linspace(1, 0, r); return x * e
def band(x, lo, hi, soft=.35):                                 # smooth band-pass by FFT, circular, so loops stay seamless
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6; g = 1 / (1 + (lo / f) ** (2 / soft)) / (1 + (f / hi) ** (2 / soft)); return np.fft.irfft(F * g, len(x))
def noise(d, lo=20, hi=16000): x = band(RN.standard_normal(int(SR * d)), lo, hi); return x / (abs(x).max() + 1e-9)
def sweep(d, a, b, w=1.6, n=10):                               # noise whose band glides from a to b
    t = np.linspace(0, 1, int(SR * d)); out = 0
    for i in range(n): c = a * (b / a) ** (i / (n - 1)); out = out + noise(d, c / w, c * w) * np.clip(1 - abs(t * (n - 1) - i), 0, 1)
    return out
def mix(*parts):
    n = max(int(at * SR) + len(x) for at, x, g in parts); y = np.zeros(n)
    for at, x, g in parts: i = int(at * SR); y[i:i + len(x)] += x * g
    return y
def room(x, amount=.18, d=.5):                                  # small bright room
    n = int(SR * d); ir = band(RN.standard_normal(n), 300, 7000) * np.exp(-7 * np.linspace(0, 1, n)); m = len(x) + n; w = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m); w /= abs(w).max() + 1e-9; y = np.zeros(m); y[:len(x)] = x; return y + w * amount * abs(x).max()
N = lambda m: 440 * 2 ** ((m - 69) / 12)
def bell(m, d=.7, g=1): return env(osc(N(m), d) + .45 * osc(N(m) * 2.0, d) * np.exp(-6 * T(d)) + .25 * osc(N(m) * 3.01, d) * np.exp(-10 * T(d)), .002, curve=5) * g
def pluck(m, d=.4): return env(osc(N(m), d, 'tri') + .3 * osc(N(m) * 2, d), .003, curve=6)
def tune(notes, step, fn=bell, d=.7): return mix(*[(i * step, fn(m, d), .5) for i, m in enumerate(notes) if m])
def thump(f0=160, f1=42, d=.35): return env(osc([f0, f1 * 1.4, f1, f1], d), .002, curve=5)
def click(d=.03, lo=1800, hi=9000): return env(noise(d, lo, hi), .001, curve=7)
def drop(f=700, d=.09): return env(osc([f, f * 1.1, f * 2.2], d), .004, curve=3)
def voice(f, d, fm=(700, 1200), kind='saw'): x = osc(f, d, kind, .012, 5.5); return sum(band(x, c * .85, c * 1.18) * g for c, g in zip(fm, (1, .7, .4)))

def one_offs():
    S = SFX
    # camera and menus
    S['Shutter'] = room(mix((0, click(.02), .9), (.012, thump(300, 120, .05), .5), (.075, click(.03, 1200, 7000), .8), (.08, thump(240, 90, .06), .5)), .08, .2)
    S['RecordStart'] = mix((0, hold(osc(880, .09), .004, .03), .6), (.12, hold(osc(1320, .14), .004, .06), .6)); S['RecordStop'] = mix((0, hold(osc(1320, .09), .004, .03), .6), (.12, hold(osc(880, .16), .004, .08), .6))
    S['MomentAlert'] = room(mix((0, tune([79, 84, 88], .075, bell, .6), 1), (0, click(), .3), (.22, bell(91, .9), .55)), .2)
    S['UploadSuccess'] = room(mix((0, sweep(.35, 500, 5000) * np.linspace(.2, 1, int(SR * .35)), .22), (.25, tune([72, 76, 79, 84], .08, bell, .8), 1), (.57, bell(88, 1.1) + bell(91, 1.1), .45), (.57, thump(180, 60), .5)), .22)
    S['Click'] = mix((0, env(osc([900, 620], .045), .001, curve=5), .7), (0, click(.012), .35)); S['Buy'] = room(mix((0, click(.03, 2500, 9000), .5), (.05, bell(88, .5), .6), (.13, bell(93, .8), .7)), .15)
    S['LevelUp'] = room(mix((0, tune([67, 71, 74, 79, 83, 86], .07, pluck, .5), .9), (.42, bell(91, 1.3) + bell(86, 1.3) + bell(83, 1.3), .4), (.42, thump(150, 50, .4), .5)), .25); S['Error'] = mix((0, hold(osc(220, .1, 'sq'), .004, .03), .35), (.13, hold(osc(165, .18, 'sq'), .004, .08), .35))
    # moment endings, same names as the effects
    S['Payoff'] = room(mix((0, thump(260, 60, .3), .9), (0, noise(.16, 600, 9000) * np.exp(-26 * T(.16)[:int(SR * .16)]), .7), (.03, tune([76, 81, 88], .045, bell, .5), .6)), .2)
    S['Confetti'] = room(mix((0, thump(420, 110, .14), 1), (0, click(.09, 500, 9000), .8), *[(.12 + RN.random() * .8, click(.02, 3000, 11000), .12 + .1 * RN.random()) for _ in range(34)], (.1, tune([72, 76, 79, 84], .06, pluck), .5)), .18)
    S['Hearts'] = room(tune([72, 76, 79, 83, 86], .1, bell, 1.0), .3, .8); S['Slam'] = room(mix((0, thump(190, 30, .8), 1.2), (0, env(noise(.7, 40, 900), .001, curve=6), .9), (.015, env(noise(.25, 700, 6000), .001, curve=8), .5), *[(.2 + RN.random() * .6, thump(260 * (1 + RN.random()), 140, .06), .15) for _ in range(9)]), .25, .7)
    S['Crash'] = room(mix((0, env(noise(.5, 200, 8000), .001, curve=6), .9), (0, thump(170, 45, .4), .9), *[(.03 + i * .06 + RN.random() * .04, env(sum(osc(q * (1 + .1 * RN.random()), .35) for q in (523, 1187, 1893, 2741)), .001, curve=8), .16 * (1 - i / 11)) for i in range(9)]), .2)
    S['Splash'] = room(mix((0, env(sweep(.7, 900, 3500), .012, curve=4), .9), (0, thump(240, 80, .16), .6), *[(.12 + RN.random() * .7, drop(500 + 900 * RN.random()), .22) for _ in range(16)]), .2); S['Slime'] = mix((0, env(sweep(.3, 1800, 260), .004, curve=3), .8), (.02, env(osc([420, 130, 210, 90], .32, 'saw'), .01, curve=3), .35), *[(.2 + i * .09 + .03 * RN.random(), drop(180 + 160 * RN.random(), .1), .5) for i in range(6)])
    S['Stink'] = mix((0, hold(osc([92, 118, 84, 100, 62], .75, 'saw', .05, 24) * (.6 + .4 * np.sign(osc(31, .75))), .02, .15), .55), (.1, env(noise(.9, 200, 1500), .1, curve=3), .3)); S['Fire'] = room(mix((0, env(sweep(1.2, 200, 1400), .05, curve=2.6), 1), (0, env(noise(1.4, 30, 300), .02, curve=3), 1), *[(.1 + RN.random() * 1.1, click(.02, 900, 7000), .35 * RN.random()) for _ in range(40)]), .15)
    S['Notes'] = room(tune([72, 74, 76, 79, 76, 79, 84], .11, pluck, .5), .25); S['Feathers'] = mix(*[(i * .075 + .02 * RN.random(), env(noise(.07, 500, 4200), .02, curve=3), .75 * (1 - i / 15)) for i in range(13)], (0, env(osc([900, 1500, 800], .16, 'saw'), .01), .18), (.24, env(osc([1000, 1500, 780], .15, 'saw'), .01), .14))
    S['Coins'] = room(mix(*[(i * .055 + .025 * RN.random(), bell(94 + RN.integers(0, 9), .3), .3) for i in range(17)], (0, thump(200, 80, .1), .3)), .14); S['Petals'] = room(tune([79, 83, 86, 90, 95], .09, bell, 1.1), .32, .9)
    S['Tears'] = room(mix(*[(i * .34, hold(voice([N(m), N(m), N(m) * q], d), .03, .12), .9) for i, (m, d, q) in enumerate(((62, .3, 1), (61, .3, 1), (60, .3, 1), (59, .95, .92)))]), .16); S['Shock'] = room(mix((0, hold(sum(osc(N(m), .8, 'saw', .01) for m in (57, 58, 63, 64)) * np.exp(-3 * T(.8)), .003, .2), .35), (0, thump(120, 35, .5), .9), (0, env(noise(.2, 800, 7000), .001, curve=7), .35)), .28, .8)
    S['Anger'] = mix((0, hold(voice([150, 230, 190, 120], .55, (520, 1100, 2300)), .02, .12), 1.1), (0, env(noise(.5, 1800, 6500), .08, curve=2), .25), (.5, thump(170, 55, .25), .8)); S['Sparkle'] = room(mix(*[(i * .05 + .02 * RN.random(), bell(84 + [0, 4, 7, 11, 12, 16, 19][RN.integers(0, 7)], .6), .26) for i in range(20)], (0, hold(osc(N(60), 1.4) + osc(N(67), 1.4), .4, .6), .16)), .35, 1)
    z = osc([1900, 300, 1500, 180], .5, 'sq', .3, 47); S['Electric'] = mix((0, env(z, .002, curve=3), .4), (0, env(noise(.45, 1500, 10000) * (RN.random(int(SR * .45)) > .35), .001, curve=4), .6), (.02, thump(120, 50, .3), .6))
    S['FoodSplat'] = mix((0, env(sweep(.24, 3200, 400), .002, curve=3.4), 1), (0, thump(210, 70, .15), .9), (.12, drop(300, .1), .4), (.22, drop(240, .11), .35), (.36, drop(330, .08), .22)); S['Dizzy'] = room(mix((0, env(osc([180, 420, 200, 380, 220, 330, 240], .75, 'tri'), .004, curve=2.4), .8), (.3, tune([88, 91, 88, 91, 86], .1, bell, .4), .4)), .15)
    S['UpRain'] = room(mix(*[(i * .05 + .03 * RN.random(), drop(420 * 2 ** (i / 13), .1), .35) for i in range(26)], (0, sweep(1.4, 500, 4500) * np.linspace(0, 1, int(SR * 1.4)) ** 2, .16)), .25); S['Firework'] = room(mix((0, env(osc([600, 1500, 2100], .55, vib=.02), .05, curve=.4), .14), (.55, thump(150, 32, .9), 1.1), (.55, env(noise(.7, 60, 2500), .001, curve=5), .9), *[(.75 + RN.random() * 1.1, click(.03, 1500, 9000), .4 * RN.random()) for _ in range(60)]), .3, 1)
    # tools, traffic, people and animals
    S['AirHorn'] = hold(sum(osc(q, .95, 'saw') for q in (466, 587, 698)), .015, .12) * .5; S['CarHorn'] = hold(sum(osc(q, .32, 'sq') for q in (392, 494)), .01, .05) * .5; S['CarHornLong'] = mix((0, hold(sum(osc(q, .16, 'sq') for q in (370, 466)), .01, .04), .5), (.24, hold(sum(osc(q, .55, 'sq') for q in (370, 466)), .01, .08), .5))
    S['Pigeon'] = mix(*[(at, hold(osc([420, 480, 400], d, 'tri', .05, 26), .04, .06), .5) for at, d in ((0, .22), (.3, .16), (.5, .34))]); S['Gull'] = room(mix(*[(i * .3, hold(voice([950, 1500, 1150], .24, (1500, 2900, 4200)), .02, .08), 1.2 * (1 - .15 * i)) for i in range(4)]), .3, .8); S['Dog'] = room(mix(*[(at, env(voice([330, 520, 260], .15, (650, 1300, 2500)), .008, curve=2.5), 1.3) for at in (0, .26)]), .15)
    S['Jump'] = env(osc([300, 720], .16, 'tri'), .004, curve=2); S['Step'] = mix((0, thump(150, 80, .05), .5), (0, click(.03, 700, 3500), .3)); S['Whoosh'] = env(sweep(.38, 400, 2600), .12, curve=2)
    S['Drone'] = hold(osc(210, 2, 'saw') * .4 + osc(214, 2, 'saw') * .4 + osc(420, 2) * .2, .001, .001); S['Engine'] = hold(osc(62, 2, 'saw') * .6 + osc(31, 2, 'sq') * .3 + band(noise(2), 60, 700) * .5, .001, .001)


L = 32.
def bed(*layers):                                              # wraps around, so the loop has no seam; every layer gets its own place left to right
    n = int(L * SR); y = np.zeros((n, 2))
    for i, (x, g, p) in enumerate(layers): x = np.resize(x, n) if len(x) < n and False else np.pad(x, (0, max(0, n - len(x))))[:n]; y += np.stack([x * g * (1 - p), x * g * p], 1)
    return y
def scatter(fn, count, g=(.3, 1)):                             # events at random moments, wrapping over the end
    n = int(L * SR); y = np.zeros(n)
    for _ in range(count): x = fn(); at = RN.integers(0, n); idx = (at + np.arange(len(x))) % n; y[idx] += x * RN.uniform(*g)
    return y
def swell(lo, hi, k=(2, 5), depth=.5):                         # noise that breathes, whole cycles only
    t = T(L); x = noise(L, lo, hi); m = sum(np.sin(2 * np.pi * (q * t / L + RN.random())) for q in k) / len(k); return x * (1 - depth + depth * (.5 + .5 * m))
def pad(chord, k=3): t = T(L); return sum(np.sin(2 * np.pi * round(N(m) * L) / L * t) * (.6 + .4 * np.sin(2 * np.pi * ((k + i) * t / L + i / 5))) for i, m in enumerate(chord)) / len(chord)
def car(): d = RN.uniform(3, 5); x = noise(d, 80, 900) * np.sin(np.pi * T(d)[:int(SR * d)] / d) ** 2; return x
def chirp(lo=2600, hi=4600): return np.concatenate([np.concatenate([hold(osc([RN.uniform(lo, hi), RN.uniform(lo, hi)], RN.uniform(.05, .1)), .01, .03), np.zeros(int(SR * .05))]) for _ in range(RN.integers(2, 6))])
def cricket(): return np.tile(np.concatenate([hold(osc(4300, .022), .004, .008), np.zeros(int(SR * .02))]), 10)
def loop_tune(seq, step, fn, d): return lambda: tune(seq, step, fn, d)
def grid(notes, bpm, fn, d):                                    # a quiet pattern that fits the loop exactly
    n = int(L * SR); y = np.zeros(n); k = round(L * bpm / 60 * 2)
    for i in range(k):
        m = notes[i % len(notes)]
        if m: x = fn(m, d); idx = (int(i * n / k) + np.arange(len(x))) % n; y[idx] += x
    return y
def beds():
    hum = lambda: swell(60, 420, (2, 3), .3); wind = lambda a=200, b=900: swell(a, b, (1, 3), .7); far_horn = lambda: band(np.pad(SFX['CarHorn'], (0, 4000)), 200, 900)
    BED['Downtown'] = bed((hum(), .32, .5), (scatter(car, 9), .5, .3), (scatter(car, 9), .5, .7), (scatter(far_horn, 4), .16, .75), (scatter(chirp, 7), .05, .25), (scatter(lambda: SFX['Pigeon'], 5), .08, .6))
    BED['Harbor'] = bed((swell(120, 1400, (4, 5), .85), .5, .4), (swell(300, 2600, (5, 7), .9), .26, .65), (scatter(lambda: SFX['Gull'], 5), .12, .7), (scatter(lambda: room(env(sum(osc(q, 1.6) for q in (740, 1108, 1660)), .002, curve=5), .3), 4), .05, .25), (scatter(lambda: hold(osc(110, 2.4, 'saw'), .3, .6), 1), .05, .8))
    BED['MarketDock'] = bed((hum(), .22, .5), (swell(120, 1200, (4, 6), .8), .2, .3), *[(scatter(lambda: band(hold(voice([RN.uniform(130, 240), RN.uniform(130, 240)], RN.uniform(.12, .35), (RN.uniform(400, 800), RN.uniform(1000, 2000))), .03, .06), 200, 2200), 130), .11, p) for p in (.25, .5, .75)], (scatter(lambda: SFX['Coins'][:SR // 2], 6), .06, .6))
    BED['Homes'] = bed((wind(300, 2200), .16, .5), (scatter(chirp, 26), .1, .25), (scatter(chirp, 20), .09, .78), (scatter(lambda: SFX['Dog'], 2), .07, .8), (pad((60, 64, 67, 71)), .05, .5))
    BED['CapeCity'] = bed((hum(), .26, .5), (wind(400, 1800), .2, .3), (scatter(lambda: band(hold(osc([600, 950] * 5 + [600], 4.5), 1.2, 1.5), 200, 1500), 2), .05, .75), (pad((48, 55, 60, 64, 67), 2), .16, .5), (scatter(lambda: SFX['Whoosh'], 4), .12, .6))
    BED['ToonTown'] = bed((wind(500, 3000), .07, .5), (grid([72, 0, 76, 79, 0, 76, 74, 0, 77, 0, 81, 79, 0, 76, 72, 0], 105, pluck, .35), .13, .42), (grid([48, 0, 55, 0], 105, pluck, .3), .16, .55), (scatter(chirp, 14), .06, .75), (scatter(lambda: SFX['Dizzy'][:SR], 3), .06, .25))
    BED['MonsterWilds'] = bed((wind(150, 1200), .22, .5), (scatter(cricket, 60), .035, .3), (scatter(cricket, 50), .035, .72), (scatter(lambda: chirp(900, 1900), 10), .08, .8), (scatter(lambda: band(hold(osc([95, 130, 70], 1.6, 'saw', .04, 18), .2, .5), 40, 500), 3), .2, .25), (scatter(lambda: drop(RN.uniform(300, 700), .1), 30), .06, .55))
    BED['HauntedSide'] = bed((wind(180, 700), .36, .35), (swell(500, 900, (3, 4), 1), .14, .7), (pad((45, 51, 57, 58), 2), .2, .5), (scatter(lambda: room(hold(osc([420, 520, 400], 1.8, vib=.02), .5, .8), .5, 1), 3), .06, .7), (scatter(lambda: room(bell(57, 2.4) + bell(63, 2.4), .4, 1), 2), .09, .3))
    BED['NeonFuture'] = bed((pad((36, 43, 48), 2), .34, .5), (pad((60, 63, 67, 70), 4), .1, .5), (grid([60, 0, 0, 67, 0, 63, 0, 0], 90, lambda m, d: pluck(m + 12, d), .5), .06, .7), (swell(3000, 9000, (3, 6), .8), .03, .3), (scatter(lambda: hold(osc([200, 420, 180], 2.6, 'saw'), .9, 1.2), 4), .05, .25), (scatter(lambda: tune([96, 91, 98], .06, bell, .2), 8), .035, .8))


if __name__ == '__main__':
    one_offs(); beds()
    for n, x in SFX.items(): x = x / abs(x).max() * .8; sf.write(os.path.join(OUT, n + '.ogg'), x.astype('float32'), SR, format='OGG', subtype='VORBIS')
    for n, x in BED.items():
        x = x / np.sqrt((x ** 2).mean()) * .09; x = np.tanh(x * 1.1); jump = abs(x[0] - x[-1]).max(); path = os.path.join(OUT, 'Bed_%s.ogg' % n)
        with sf.SoundFile(path, 'w', SR, 2, format='OGG', subtype='VORBIS') as f: [f.write(x[i:i + 65536].astype('float32')) for i in range(0, len(x), 65536)]
        print('%-14s peak %.2f seam %.3f %d KB' % (n, abs(x).max(), jump, os.path.getsize(path) // 1024))
    from PIL import Image, ImageDraw
    A = [(n, x) for n, x in SFX.items()]; im = Image.new('RGB', (1500, 130 * -(-len(A) // 6)), (24, 26, 40)); d = ImageDraw.Draw(im)
    for i, (n, x) in enumerate(A):
        ox, oy = i % 6 * 250, i // 6 * 130; F = np.log1p(abs(np.stack([np.fft.rfft(np.pad(x, (0, 2048))[k:k + 2048] * np.hanning(2048))[:512] for k in range(0, len(x), max(1, len(x) // 230))])) / abs(x).max()); F = (F / F.max() * 255).astype('uint8'); im.paste(Image.merge('RGB', [Image.fromarray(np.uint8(np.minimum(255, F.T[::-1] * k))).resize((236, 100)) for k in (1., .8, .3)]), (ox + 6, oy + 22)); d.text((ox + 8, oy + 5), '%s  %.2fs' % (n, len(x) / SR), 'white')
    im.save(os.path.join(HERE, 'out', 'sfx.png')); print(len(SFX), 'one-offs', len(BED), 'beds')
