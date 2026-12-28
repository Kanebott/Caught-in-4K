"""Sounds of the big effects (VFX_DustWave ...). A file of its own with its own random numbers, so the uploaded sounds of sfx.py never change."""
import os, numpy as np, soundfile as sf, sfx
from sfx import *
sfx.RN = RN = np.random.default_rng(77); S = {}
rumble = lambda d, lo=30, hi=220, c=2.5: env(noise(d, lo, hi), .01, curve=c)
S['DustWave'] = room(mix((0, thump(110, 26, 1.1), 1.3), (0, rumble(1.6), 1.1), (.04, env(sweep(1.3, 3200, 220), .02, curve=2.6), .55), *[(.25 + RN.random() * .9, thump(180 + 160 * RN.random(), 90, .07), .16) for _ in range(12)]), .3, .9)
S['BrickBurst'] = room(mix((0, env(noise(.22, 300, 7000), .001, curve=6), 1), (0, thump(210, 38, .5), 1.2), *[(.05 + RN.random() ** 1.6 * 1.1, env(osc([420 + 500 * RN.random(), 240], .06, 'tri'), .001, curve=6) + .5 * click(.0600, 900, 5000)[:int(SR * .06)], .3) for _ in range(26)]), .22, .6)
r = hold(voice([88, 150, 132, 96, 62], 1.7, (420, 900, 1900)), .09, .55); S['Roar'] = room(mix((0, r * (1 + .5 * osc(27, 1.7)), 1.2), (0, hold(voice([58, 98, 86, 64, 42], 1.7, (260, 700, 1500)), .12, .55), .9), (.03, hold(noise(1.6, 300, 2600), .15, .7) * (.6 + .4 * osc(31, 1.6)), .3)), .32, 1.1)
S['MoneyRain'] = room(mix(*[(i * .05 + .03 * RN.random(), env(noise(.07, 1800, 7500), .012, curve=3), .28) for i in range(28)], *[(.1 + i * .11 + .04 * RN.random(), bell(91 + int(RN.integers(0, 8)), .35), .26) for i in range(11)], (0, tune([76, 83, 88], .07, bell, .7), .7)), .22)
S['IceBurst'] = room(mix((0, env(noise(.18, 1500, 12000), .001, curve=6), 1), (0, thump(260, 60, .3), .8), *[(.03 + RN.random() ** 1.5 * .9, env(osc(1900 + 3200 * RN.random(), .18) , .001, curve=7), .2) for _ in range(24)]), .34, .9)
S['SandBurst'] = room(mix((0, thump(140, 34, .8), 1.1), (0, env(sweep(1.2, 700, 4200), .02, curve=2.4), .9), (.35, env(noise(1.3, 1500, 7000), .3, curve=2.2), .4), (0, rumble(1.), .7)), .15, .4)
for n, x in S.items(): x = x / abs(x).max() * .8; sf.write(os.path.join(OUT, n + '.ogg'), x.astype('float32'), SR, format='OGG', subtype='VORBIS'); print(n, round(len(x) / SR, 2), 's', 'nan' if np.isnan(x).any() else 'ok', 'mean', round(float(np.sqrt((x**2).mean())), 3))
