"""The extra set pieces: python insane_plan.py -> assets/InsaneMoments.luau (same shape as src/shared/Config/WildMoments.luau; Moments.luau mixes them in).
Keys: (t, x, y, z, yaw, pitch, roll) round the spot, y = bottom of the model, below -40 = not there. Yaw 0 looks at -z, 90 at -x, -90 at +x, 180 at +z.
SPOT = (x, z, free radius) in world studs; layout.py keeps those circles clear and puts the markers down."""
import math, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'InsaneMoments.luau')
MOMENTS, SPOT = {}, {}; OFF = -60
def go(t0, a, t1, b, yaw, bob=0, n=None):                       # straight walk from a to b (x, z), bob = hop height
    if not bob: return [(t0, a[0], 0, a[1], yaw), (t1, b[0], 0, b[1], yaw)]
    n = n or max(2, int((t1 - t0) * 2)); return [(t0 + (t1 - t0) * i / (2 * n), a[0] + (b[0] - a[0]) * i / (2 * n), bob * (i % 2), a[1] + (b[1] - a[1]) * i / (2 * n), yaw) for i in range(2 * n + 1)]
def hide(t, x=0, z=0, yaw=0): return [(0, x, OFF, z, yaw), (t - .05, x, OFF, z, yaw)]
def gone(t, x=0, z=0, yaw=0): return [(t, x, OFF, z, yaw)]
def cut(t, x, y, z, yaw=0, *r): return [(t, x, y, z, yaw, *r), (t + .05, x, OFF, z, yaw, *r)]
def ring(t0, t1, x, z, r, y=0, turns=1, start=0, lean=0, face=None, n=None):       # run round in a circle, clockwise from above; face = extra yaw
    n = n or max(6, int(abs(turns) * 14)); s = 1 if turns > 0 else -1; out = []
    for i in range(n + 1): a = math.radians(start) + 2 * math.pi * turns * i / n; out.append((t0 + (t1 - t0) * i / n, x + r * math.cos(a), y(i / n) if callable(y) else y, z + r * math.sin(a), -math.degrees(a) + (180 if s > 0 else 0) + (face or 0), 0, lean))
    return out
def turn(t0, t1, x, y, z, n, yaw=0, every=.5): k = int((t1 - t0) / every); return [(t0 + (t1 - t0) * i / k, x, y, z, yaw + 360 * n * i / k) for i in range(k + 1)]
def hop(t0, t1, x, z, h, n, yaw=0, y=0): return [(t0 + (t1 - t0) * i / (2 * n), x, y + h * (i % 2), z, yaw) for i in range(2 * n + 1)]
def at(x, z, yaw=0, y=0): return [(0, x, y, z, yaw)]
def M(id, title, mood, rarity, universe, district, warning, caption, spot, subjects, actors, A, B, fx, shake, view=None):
    MOMENTS[id] = dict(title=title, mood=mood, rarity=rarity, universe=universe, district=district, warning=warning, caption=caption, subjects=subjects, actors=actors, A=A, B=B, fx=fx, shake=shake, view=view); SPOT[id] = spot

M('PlaneCatch', 'Hero Catches a Jumbo Jet', 'Awe', 'Legendary', 'CapeCity', 'SunsetDesert', 'That plane is flying VERY low...', 'Please return your tray table upright ✈️', (1387, 840, 90),
  ['PlaneHero', 'Airliner'], dict(
      Airliner=[(0, 170, 95, -4, 90, -10), (6, 90, 52, -2, 90, -13), (9.6, 34, 21, 0, 90, -13), (11, 10, 9, 0, 90, -3), (12.6, 0, 8.4, 0, 90, 0)],
      PlaneHero=[(0, -30, 0, -10, -60), (7.4, -30, 0, -10, -60), (8.6, 8, 14, -4, -90), (9.6, 16, 13.4, 0, -90), (11, -4, 1, 0, -90), (12.6, -14, 0, 0, -90)],
      Tourist=at(-20, -24, 200) + [(8, -20, 0, -24, 200), *go(8.2, (-20, -24), 10.4, (-34, -36), 60, .6)], PlanePilot=hide(1)),
  dict(Airliner=[(14, 0, 8.4, 0, 90), (16, 0, 0, 0, 90)], PlaneHero=[(14, -14, 0, 0, -90), (16, -16, 0, -8, 0), *hop(16.2, 22, -16, -8, 1.5, 4)], PlanePilot=[(16.5, OFF, OFF, 0, 0), (16.6, -12, 0, -12, 0), *hop(17, 22, -10, -12, 1, 6)], Tourist=[(14, -34, 0, -36, 200), *go(14.2, (-34, -36), 17, (-22, -20), 230, .6)]),
  dict(Airliner=[*turn(13.2, 17, 0, 10, 0, 2, 90), (18, 0, 6, 0, 810, 12), (19.4, -60, 50, 0, 810, 24), (22, -210, 130, 0, 810, 20)], PlaneHero=[(13.2, 0, 1.4, 0, -90), *turn(13.3, 17, 0, 1.4, 0, 2, -90), (18, 4, 0, 0, 90), (22, 4, 0, 0, 180)], Tourist=[(13.2, -34, 0, -36, 220)]),
  [(7.4, 'VFX_DustWave', -30, 1, -10, 1), (9.6, 'VFX_Roar', 18, 18, 0, 1.6), (11, 'VFX_DustWave', -4, 1, 0, 2.2), (12.6, 'VFX_BrickBurst', -14, 1, 0, 1.4), (16, 'VFX_DustWave', 0, 1, 0, 2, 'A'), (17, 'VFX_Confetti', -12, 10, -10, 1.4, 'A'), (18.4, 'VFX_DustWave', 0, 2, 0, 2, 'B'), (18.6, 'VFX_Firework', -40, 40, 0, 1.6, 'B')], [(9.6, .8, 1.2), (12.4, 1.3, .8), (16, .8, .5, 'A'), (18.3, 1, .6, 'B')], 900)

M('CatZilla', 'CATZILLA', 'Awe', 'Legendary', 'ToonTown', 'MarketDock', 'Something enormous is purring behind the market...', 'Do NOT say the word fish 🐈', (806, 682, 80),
  ['GiantCat', 'CatCar'], dict(
      GiantCat=[(0, 96, 0, 24, 90), (3, 96, 0, 24, 90), (9, 22, 0, 6, 78), (10.4, 20, 0, 4, 78)], CatCar=[(0, -14, 0, -2, 0), (10, -14, 0, -2, 0), (10.8, -22, 5, -10, 160, 0, 60), (11.6, -30, 0, -16, 200), (12.4, -28, 0, -14, 210)],
      Vendor=[*go(0, (-26, 16), .2, (-26, 16), -90), (7, -26, 0, 16, -90), *go(7.1, (-26, 16), 11, (-50, 30), 60, .8)], Tourist=at(-10, -34, 200)),
  dict(GiantCat=[(14, 20, 0, 4, 40), (22, 20, 0, 4, 40)], Tourist=[*go(14, (-10, -34), 17, (2, -24), 235, .5), *hop(17.2, 22, 2, -24, 1.4, 5, 235)], Vendor=[*go(14, (-50, 30), 18, (-14, 14), -90, .6)]),
  dict(CatCar=[(13.4, -28, 0, -14, 90), (16, -60, 0, -20, 90), (19, -110, 0, -30, 90)], GiantCat=[(13.6, 20, 0, 4, 90), (14.4, 4, 12, 0, 90, 14), (15.2, -14, 0, -6, 90, -6), (16.4, -40, 9, -14, 90, 10), (17.4, -62, 0, -20, 90), (20, -120, 0, -34, 90)], Tourist=hop(14, 20, -10, -34, 1, 6, 200)),
  [(5, 'VFX_DustWave', 70, 1, 18, 1.6), (7, 'VFX_DustWave', 46, 1, 12, 1.6), (9, 'VFX_DustWave', 22, 1, 6, 1.8), (10.5, 'VFX_BrickBurst', -14, 3, -2, 1.2), (11.6, 'VFX_Crash', -30, 1, -16, 1.2), (14.6, 'VFX_Hearts', 4, 26, -16, 3, 'A'), (17.6, 'VFX_Hearts', 2, 8, -24, 1.4, 'A'), (15.2, 'VFX_DustWave', -14, 1, -6, 2.4, 'B'), (17.4, 'VFX_DustWave', -62, 1, -20, 2.4, 'B')], [(5, .4, .3), (7, .6, .3), (9, .8, .4), (10.5, .7, .4), (15.2, 1.2, .5, 'B'), (17.4, .9, .5, 'B')], 800)

M('KaijuDuck', 'Rubber Duck Kaiju', 'Awe', 'Legendary', 'ToonTown', 'MarketDock', 'The sea is squeaking. Loudly...', 'Bath time got out of hand 🦆', (655, 946, 40),
  ['KaijuDuck', 'Fisherman'], dict(
      KaijuDuck=[(0, 30, -34, 190, 10), (3, 30, -30, 170, 10), (6, 18, -16, 110, 8), (9, 6, -14, 66, 5), (10, 4, -2, 44, 4), (12, 0, 0, 22, 0)],
      Fisherman=[(0, 12, 0, 6, 180), (7, 12, 0, 6, 180), *hop(7.1, 9, 12, 6, .8, 5, 180), *go(9.1, (12, 6), 11.5, (18, -14), 0, .8)], Lifeguard=[(0, -18, 0, 0, 180), (9, -18, 0, 0, 180), *go(9.1, (-18, 0), 11.4, (-22, -16), 0, .8)], BathMan=hide(1)),
  dict(KaijuDuck=[(14, 0, 0, 22, 0)], BathMan=[(14.4, 0, OFF, -30, 180), (14.5, 0, 0, -34, 180), *go(14.6, (0, -34), 17, (0, -6), 180, .8), *hop(17.2, 22, 0, -6, 2, 5, 180)], Fisherman=[(14, 18, 0, -14, 180), *hop(17, 22, 18, -14, 1.2, 5, 150)], Lifeguard=[(14, -22, 0, -16, 180)]),
  dict(KaijuDuck=[(13.6, 0, 0, 22, 0, 6), (14.6, 0, 0, 20, 0, -8), (17, 0, 0, 20, 0, -8), (18, 0, 0, 22, 0)], Fisherman=[(14.6, 18, 0, -14, 0), (15.6, 26, 14, -40, 200, 90), (17, 34, 0, -66, 400, 90)], Lifeguard=[(14.6, -22, 0, -16, 0), (15.6, -30, 12, -44, -200, 90), (17, -40, 0, -70, -400, 90)]),
  [(3, 'VFX_Splash', 30, -4, 170, 3), (6, 'VFX_Splash', 18, -4, 110, 4), (9, 'VFX_Splash', 6, -4, 64, 5), (10.2, 'VFX_Splash', 4, 2, 44, 5), (12, 'VFX_DustWave', 0, 1, 20, 2.4), (17, 'VFX_Hearts', 0, 12, -4, 2, 'A'), (17.4, 'VFX_Notes', 0, 40, 0, 3, 'A'), (14.6, 'VFX_Roar', 0, 34, -8, 3, 'B'), (15.4, 'VFX_Roar', 0, 34, -8, 3, 'B'), (15, 'VFX_Feathers', 0, 30, 0, 3, 'B')], [(6, .4, .4), (9, .7, .4), (12, 1, .6), (14.6, 1.4, 1.6, 'B')], 900)

M('MoneyTornado', 'It Is Raining Money. Sideways.', 'Joy', 'Legendary', 'Street', 'Homes', 'A cash truck and a storm are on the same road...', 'Finders keepers, weather weepers 💸', (-572, 950, 36),
  ['MoneyTwister', 'ArmoredTruck'], dict(
      MoneyTwister=[(0, 90, 0, 10, 0), (4, 80, 0, 10, 0), (10, 10, 0, 4, 0), (12, 0, 0, 0, 0)], ArmoredTruck=[(0, -50, 0, -4, -90), (6, -14, 0, -4, -90), (9.6, -10, 0, -4, -90), *ring(10, 13, 0, 0, 13, lambda u: 22 * u, 1, 200, 20)],
      CashGuard=[(0, -16, 0, -16, 200), (9.5, -16, 0, -16, 200), *hop(9.6, 13, -16, -16, 1, 6, 200)], CashLady=at(16, -20, 160)),
  dict(MoneyTwister=[(14, 0, 0, 0, 0), (16, 0, -20, 0, 0), (17, 0, OFF, 0, 0)], ArmoredTruck=[(14.6, -10, 16, -4, 160, 0, 10), (16, -10, 0, 2, 200)], CashLady=[*go(13.4, (16, -20), 16, (4, -14), 90, .6), *hop(16.2, 22, 4, -14, 2, 6)], CashGuard=[(14, -16, 0, -16, 200), *hop(16.4, 22, -14, -14, 1.6, 6)]),
  dict(MoneyTwister=[(14, 0, 0, 0, 0), (22, -120, 0, -40, 0)], ArmoredTruck=[(t, x - 15 * (t - 14) * (t > 14), y, z - 5 * (t - 14) * (t > 14), a, b, c) for t, x, y, z, a, b, c in ring(13.2, 22, 0, 0, 14, 24, 3, 200, 24)], CashGuard=[(13.4, -16, 0, -16, 200), *go(13.6, (-16, -16), 21, (-90, -50), 65, 1)], CashLady=[*go(14, (16, -20), 21, (-60, -46), 72, 1)]),
  [(6, 'VFX_MoneyRain', 40, 20, 8, 1.4), (9.8, 'VFX_Crash', -10, 4, -4, 1.4), (10.4, 'VFX_MoneyRain', 0, 24, 0, 2), (12, 'VFX_MoneyRain', 0, 30, -6, 2.4), (15, 'VFX_MoneyRain', 0, 26, -10, 3, 'A'), (16, 'VFX_DustWave', -10, 1, 2, 1.6, 'A'), (17.4, 'VFX_MoneyRain', 4, 22, -14, 3, 'A'), (16, 'VFX_MoneyRain', -30, 24, -10, 2, 'B'), (19, 'VFX_MoneyRain', -75, 24, -25, 2, 'B')], [(9.8, .8, .6), (12, .5, 1), (16, 1, .5, 'A')], 700)

M('ToiletGeyser', 'The Toilet Exploded', 'Laughter', 'Rare', 'Street', 'Homes', 'The beach toilet is making volcano noises...', 'He did light a match 🚽', (-832, 944, 26),
  ['ToiletMan', 'Geyser'], dict(
      Outhouse=[*at(0, 0), (4, 0, 0, 0, 0), *[(4 + i * .2, 0, 0, 0, 0, 0, (3 + i * .3) * (-1) ** i) for i in range(20)], (8, 0, 0, 0, 0), (9.2, 8, 60, 6, 200, 60, 80), (11.4, 34, 0, 26, 500, 100, 140)], ToiletSeat=[(0, 0, OFF, 0, 0), (7.95, 0, OFF, 0, 0), (8, 0, .6, 0, 0), (9, 0, 41, 0, 90), *hop(9.2, 13, 0, 0, 2, 5, 90, 39)],
      ToiletMan=[(0, 0, OFF, 0, 0), (7.95, 0, OFF, 0, 0), (8, 0, 1.6, -.1, 0), (9, 0, 42, -.1, 90), *hop(9.2, 13, 0, 0, 2, 5, 90, 40)], Geyser=[(0, 0, -45, 0, 0), (7.6, 0, -39.5, 0, 0), (9, 0, 0, 0, 0), *hop(9.2, 13, 0, 0, -2, 5)], Lifeguard=[(0, 14, 0, -10, 45), (8, 14, 0, -10, 45), *go(8.1, (14, -10), 10, (20, -16), 40, .8)]),
  dict(Geyser=[(14, 0, 0, 0, 0), (17, 0, -39.5, 0, 0), (17.1, 0, OFF, 0, 0)], ToiletSeat=[(14, 0, 40, 0, 90), (17, 0, .4, 0, 0)], ToiletMan=[(14, 0, 41, 0, 90), (17, 0, 1.4, -.1, 0)], Lifeguard=[(17, 20, 0, -16, 60), *hop(17.2, 22, 18, -14, 1.5, 5, 60)]),
  dict(ToiletSeat=[(13.2, 0, 42, 0, 180), (14.4, 0, 62, 24, 400), (17, 0, -8, 112, 900)], ToiletMan=[(13.2, 0, 43, 0, 180), (14.4, 0, 63, 24, 400), (17, 0, -7, 112, 900), (17.1, 0, OFF, 112, 0)], Geyser=[(15, 0, 0, 0, 0), (17.6, 0, -39.5, 0, 0), (17.7, 0, OFF, 0, 0)]),
  [(5, 'VFX_Stink', 0, 6, 0, 1), (8, 'VFX_Splash', 0, 2, 0, 3), (8.1, 'VFX_BrickBurst', 0, 6, 0, 1.2), (9, 'VFX_Splash', 0, 40, 0, 3), (11, 'VFX_UpRain', 0, 20, 0, 2), (17, 'VFX_Splash', 0, 1, 0, 2, 'A'), (18, 'VFX_Confetti', 0, 8, 0, 1.4, 'A'), (17, 'VFX_Splash', 0, -4, 112, 5, 'B')], [(5, .3, 2.6), (8, 1.2, .8), (17, .7, .5, 'B')], 600)

M('StatueAlive', 'The Statue Just Stood Up', 'Surprise', 'Legendary', 'CapeCity', 'CapeCity', 'Did that statue just blink?', 'Two hundred years without a break 🗿', (632, 141, 60),
  ['BronzeMayor', 'Tourist'], dict(BronzeMayor=[(0, 0, 8, 10, 0), (8.6, 0, 8, 10, 0), (9.6, 0, 14, 2, 0), (10.4, 0, 0, -8, 0)], StatuePlinth=at(0, 10), Tourist=[(0, 14, 0, -30, 155), (9, 14, 0, -30, 155), (9.6, 14, 2, -30, 155), *go(10.5, (14, -30), 12, (22, -40), 40, .8)], OldMan=at(-22, -16, 240)),
  dict(BronzeMayor=[(14, 0, 0, -8, 0), (22, 0, 0, -8, -10)], Tourist=[*go(14, (22, -40), 16.4, (14, -20), 230, .5), (17, 14, 0, -20, 0), *hop(17.2, 22, 14, -20, 1, 5)], OldMan=[*go(14, (-22, -16), 17, (-14, -20), 280, .3), *hop(17.2, 22, -14, -20, .8, 5)]),
  dict(BronzeMayor=[*hop(13.4, 16.4, 0, -8, 3, 3), *turn(16.6, 19, 0, 0, -8, 1), *hop(19.2, 22, 0, -8, 3, 3)], Tourist=hop(14, 22, 22, -40, 1.6, 8, 220), OldMan=hop(14, 22, -22, -16, 1.2, 8, 240)),
  [(6.2, 'VFX_DustWave', 0, 9, 8, 1.2), (8, 'VFX_BrickBurst', 0, 9, 8, 1.4), (10.4, 'VFX_DustWave', 0, 1, -8, 2.6), (17, 'VFX_CameraFlash', 14, 6, -22, 1.4, 'A'), (17.6, 'VFX_Hearts', 0, 28, -10, 2, 'A'), (14.4, 'VFX_DustWave', 0, 1, -8, 2, 'B'), (15.4, 'VFX_DustWave', 0, 1, -8, 2, 'B'), (17, 'VFX_Notes', 0, 26, -10, 3, 'B'), (20.2, 'VFX_DustWave', 0, 1, -8, 2, 'B')], [(6.2, .4, .4), (10.4, 1.3, .7), (14.4, .7, .3, 'B'), (15.4, .7, .3, 'B'), (16.4, .7, .3, 'B'), (20.2, .7, .3, 'B')], 700)

M('SkeletonRave', 'Skeleton Rave', 'Joy', 'Rare', 'HauntedSide', 'HauntedSide', 'Bass is coming from UNDER the graveyard...', 'Dead good party 💀🪩', (-583, -1078, 34),
  ['SkeletonA', 'DiscoBall'], dict(
      Tombs=at(0, 8), DiscoBall=[*hide(8.4), (8.5, 0, 44, 0, 0), (10, 0, 2, 0, 0)], SkeletonA=[*hide(6, 0, 2), (6, 0, -7, 2, 0), (7, 0, 0, 2, 0), (8.6, 0, 0, -2, 0), *hop(9, 13, 0, -2, 1.4, 8)],
      SkeletonB=[*hide(6.6, -10, 0), (6.6, -10, -7, 0, 0), (7.6, -10, 0, 0, 0), *hop(9, 13, -9, -2, 1.4, 8, -20)], SkeletonC=[*hide(7, 10, 0), (7, 10, -7, 0, 0), (8, 10, 0, 0, 0), *hop(9, 13, 9, -2, 1.4, 8, 20)], Scared=[(0, 4, 0, -16, 180), (7, 4, 0, -16, 180), *go(7.1, (4, -16), 9, (12, -26), 30, .8)]),
  dict(Scared=[*go(13.4, (12, -26), 15.6, (4, -10), 200, .8), *hop(16, 22, 4, -10, 2, 9, 180)], SkeletonA=ring(14, 22, 0, -2, 7, 0, 2, 0, 0, 90), SkeletonB=ring(14, 22, 0, -2, 7, 0, 2, 120, 0, 90), SkeletonC=ring(14, 22, 0, -2, 7, 0, 2, 240, 0, 90)),
  dict(DiscoBall=[(13.6, 0, 2, 0, 0), (14.2, 0, -16, 0, 60), (22, 0, -16, 0, 60)], SkeletonA=[(14.2, 0, 0, -2, 0), (14.8, 0, 5, -8, 200, 60), (15.6, 0, 0, -12, 360), (18, 0, 0, -12, 360), (19.4, 0, -8, -12, 360)], SkeletonB=[(14.2, -9, 0, -2, 0), (14.8, -14, 5, -4, 200, 60), (15.6, -18, 0, -6, 360), (18.4, -18, 0, -6, 360), (19.8, -18, -8, -6, 360)], SkeletonC=[(14.2, 9, 0, -2, 0), (14.8, 14, 5, -4, -200, 60), (15.6, 18, 0, -6, -360), (18.8, 18, 0, -6, -360), (20.2, 18, -8, -6, -360)]),
  [(6, 'VFX_BrickBurst', 0, 1, 2, .8), (6.6, 'VFX_BrickBurst', -10, 1, 0, .8), (7, 'VFX_BrickBurst', 10, 1, 0, .8), (10, 'VFX_Electric', 0, 16, 0, 1.6), (11, 'VFX_Notes', 0, 8, -2, 2), (15, 'VFX_Notes', 0, 8, -2, 2.4, 'A'), (17, 'VFX_Confetti', 0, 14, -2, 2, 'A'), (19, 'VFX_Notes', 0, 8, -2, 2.4, 'A'), (14.2, 'VFX_Crash', 0, 2, 0, 2, 'B'), (14.3, 'VFX_Electric', 0, 3, 0, 2, 'B')], [(6, .5, 1.2), (14.2, 1, .6, 'B')])

M('CannonWall', 'Cannonball!', 'Laughter', 'Rare', 'ToonTown', 'ToonTown', 'Somebody is climbing into a cannon...', 'Left a me-shaped hole 💥', (-632, 141, 40),
  ['ToonFlyer', 'ToonWall'], dict(
      Cannon=[(0, -30, 0, 0, -90), (9, -30, 0, 0, -90), (9.15, -35, 1, 0, -90, 8), (9.8, -32, 0, 0, -90)], Gunner=[(0, -34, 0, -8, 220), *hop(6.2, 8.8, -34, -8, 1, 3, 240)], ToonFlyer=[(0, -14, 0, -6, 60), *go(2, (-14, -6), 5, (-22, -2), 90, .8), (6, -22, 9, 0, -90), (6.6, -26, 5, 0, -90), (9, -26, 5, 0, -90), (9.5, 12, 7, 0, -90), (9.9, 30, 4, 0, -90), (10.6, 40, 0, 0, -90, -60)],
      ToonWall=[(0, 14, 0, 0, 90), (9.5, 14, 0, 0, 90), (9.52, 14, OFF, 0, 90)], ToonWallHole=[*hide(9.5, 14, 0, 90), (9.5, 14, 0, 0, 90)], BrickBitsA=[*hide(9.5, 16), (9.5, 16, 6, -1, 0), (10.1, 27, 11, -6, 200, 100), (10.8, 36, 0, -11, 400, 200)], BrickBitsB=[*hide(9.5, 16), (9.5, 16, 8, 1, 0), (10.1, 25, 13, 6, 200, -100), (11, 33, 0, 13, 400, -200)]),
  dict(ToonFlyer=[(14, 40, 0, 0, 90), *go(14.4, (40, 0), 17, (8, 0), 90, .8), (17.4, 8, 0, -4, 0), *hop(17.6, 22, 8, -4, 2, 5)], Gunner=hop(14, 22, -34, -8, 1.6, 8, 240)),
  dict(Cannon=[(13.6, -32, 0, 0, -90), (15, -32, 0, 0, -45), (16, -32, 0, 0, 60), (16.1, -28, 1, -2, 60, 8), (17, -30, 0, -1, 60)], Gunner=[(13.6, -34, 0, -8, 240), (16, -36, 5, -3, 60), (17, -58, 26, -16, 60, 40), (18.6, -92, 0, -36, 420, 90)], ToonFlyer=[(16, 40, 0, 0, 90), *hop(17, 22, 40, 0, 1.6, 6, 90)]),
  [(9, 'VFX_Fire', -22, 8, 0, 1.6), (9.1, 'VFX_DustWave', -30, 1, 0, 1.4), (9.5, 'VFX_BrickBurst', 14, 7, 0, 2.4), (10.6, 'VFX_Dizzy', 40, 4, 0, 1.4), (17.6, 'VFX_Confetti', 8, 8, -4, 2, 'A'), (16, 'VFX_Fire', -40, 8, -5, 1.6, 'B'), (18.6, 'VFX_DustWave', -92, 1, -36, 1.4, 'B')], [(9, .8, .4), (9.5, 1, .5), (16, .8, .4, 'B')])

M('GumBubble', 'Bubble Gum Balloon', 'Laughter', 'Rare', 'ToonTown', 'ToonTown', 'That bubble is bigger than a car. And growing...', 'One more blow... 🫧', (-1012, -139, 34),
  ['Chewer', 'Bubble3'], dict(
      Chewer=[(0, 0, 0, 0, 0), (9.6, 0, 0, 0, 0), (13, 0, 14, 0, 0)], Bubble1=[*hide(5, 0, -3), (5, 0, 2.6, -3.4, 0), (7, 0, 2.6, -3.6, 0), (7.05, 0, OFF, -3, 0)], Bubble2=[*hide(7, 0, -5), (7, 0, 3.4, -5, 0), (9, 0, 5, -3, 0), (9.05, 0, OFF, -5, 0)], Bubble3=[*hide(9), (9, 0, 6, 0, 0), (9.6, 0, 6, 0, 0), (13, 0, 20, 0, 0)],
      Kid=[(0, 12, 0, -12, 145), *hop(7, 13, 12, -12, 1, 7, 145)], Parent=at(-12, -12, 215), GumSplat=[(0, 0, OFF, 0, 0)]),
  dict(Chewer=[(14, 0, 14, 0, 0), (18, 14, 44, 10, 60), (22, 60, 100, 40, 90)], Bubble3=[(14, 0, 20, 0, 0), (18, 14, 50, 10, 0), (22, 60, 106, 40, 0)], Kid=hop(14, 22, 12, -12, 2.4, 8, 170)),
  dict(Bubble3=[(13.8, 0, 26, 0, 0), (13.85, 0, OFF, 0, 0)], Chewer=[(13.8, 0, 20, 0, 0), (14.8, 0, .4, 0, 300)], GumSplat=[(13.8, 0, OFF, 0, 0), (14.7, 0, OFF, 0, 0), (14.8, 0, 0, 0, 0)], Kid=[(14, 12, 0, -12, 145), *hop(15, 22, 12, -12, 1.4, 6, 145)]),
  [(5, 'VFX_Sparkle', 0, 5, -4, .6), (7, 'VFX_Sparkle', 0, 9, -5, 1), (9, 'VFX_Sparkle', 0, 16, 0, 1.8), (16, 'VFX_Hearts', 4, 26, 4, 2, 'A'), (13.8, 'VFX_Slime', 0, 34, 0, 3.4, 'B'), (13.9, 'VFX_Roar', 0, 34, 0, 2, 'B'), (14.8, 'VFX_Slime', 0, 1, 0, 3, 'B')], [(13.8, .9, .6, 'B')], 600)

M('TrollSkate', 'Troll Skates on a Bus', 'Laughter', 'Legendary', 'MonsterWilds', 'MonsterWilds', 'A bus is coming, but nobody is driving...', 'Kickflip or it did not happen 🛹', (-385, -613, 48),
  ['Troll', 'Bus'], dict(
      Bus=[(0, 120, 0, -20, 90), (5, 90, 0, -20, 90), (7.4, 34, 0, -14, 90), *ring(8, 13, 0, 0, 26, 0, .8333, -30, 9)], Troll=[(0, 120, 8.4, -20, 90), (5, 90, 8.4, -20, 90), (7.4, 34, 8.4, -14, 90), *ring(8, 13, 0, 0, 25, 8.4, .8333, -30, 9)], BusDriver=[(0, 10, 0, 0, -90), (6, 10, 0, 0, -90), *turn(6.2, 13, 0, 0, 0, 1, -60)]),
  dict(Bus=[(14, 14, 0, -26, -90), (14.7, 25, 14, -26, -90, 0, 180), (15.4, 36, 0, -26, -90, 0, 360), (17.4, 50, 0, -24, -90, 0, 360)], Troll=[(14, 14, 8.4, -26, -90), (14.7, 25, 31, -26, -90), (15.4, 36, 8.4, -26, -90), (17.4, 50, 8.4, -24, -90)], BusDriver=[(14, 0, 0, 0, -60), *hop(16, 22, 0, 0, 2, 6, -60)]),
  dict(Bus=[(13.8, 14, 0, -26, -90), (14.6, 28, 7, -28, -110, 0, 60), (15.4, 40, 0, -26, -140, 0, 92)], Troll=[(13.8, 14, 8.4, -26, -90), (14.6, 24, 22, -30, -300, 80), (15.4, 22, 0, -34, -360)], BusDriver=[(14, 0, 0, 0, -60), *go(16, (0, 0), 18, (26, -14), -60, .8), (22, 26, 0, -14, -60)]),
  [(6, 'VFX_DustWave', 66, 1, -18, 1.4), (8, 'VFX_DustWave', 24, 1, -14, 1.6), (10, 'VFX_DustWave', -10, 1, 22, 1.6), (15.4, 'VFX_DustWave', 36, 1, -26, 2.4, 'A'), (15.8, 'VFX_Firework', 38, 32, -24, 1.6, 'A'), (15.4, 'VFX_Crash', 40, 3, -26, 2.4, 'B'), (15.5, 'VFX_DustWave', 22, 1, -34, 2.2, 'B'), (16.2, 'VFX_Dizzy', 22, 20, -34, 2, 'B')], [(6, .5, 1.6), (15.4, 1.2, .7, 'A'), (15.4, 1.3, .8, 'B')], 700)

M('MammothIce', 'The Ice Cube Woke Up', 'Surprise', 'Legendary', 'MonsterWilds', 'SnowPeaks', 'The museum ice block has a crack in it...', 'Ten thousand year nap 🦣', (-1363, -440, 60),
  ['Mammoth', 'IceCubeBig'], dict(
      Mammoth=[(0, 0, .6, 6, 0), (10.4, 0, .6, 6, 0), (11.2, 0, 0, 0, 0)], IceCubeBig=[(0, 0, 0, 4, 0), *[(6 + i * .16, .5 * (-1) ** i * i / 12, 0, 4, 0) for i in range(26)], (10.2, 0, 0, 4, 0), (10.22, 0, OFF, 4, 0)], IceBitsA=[*hide(10.2), (10.2, -4, 12, -16, 0), (11, -22, 18, -28, 200, 90), (11.9, -34, 0, -34, 400, 180)], IceBitsB=[*hide(10.2), (10.2, 6, 14, -14, 0), (11, 24, 20, -24, 200, 90), (11.9, 36, 0, -28, 400, 180)], IceBitsC=[*hide(10.2), (10.2, 0, 20, 8, 0), (11, 4, 30, 24, 200, -90), (12, 6, 0, 36, 400, -180)],
      MeteorDoc=[(0, -14, 0, -30, 200), (6.4, -14, 0, -30, 200), *hop(6.5, 10, -14, -30, .8, 6, 200), *go(10.2, (-14, -30), 12, (-20, -42), 30, .8)]),
  dict(MeteorDoc=[*go(13.6, (-20, -42), 15.6, (0, -30), 230, .6), (16, 0, 0, -28, 180), (17, 0, 20, -20, 180), (17.8, 0, 26.6, -2, 180), (22, 0, 26.6, -2, 180)], Mammoth=[(14, 0, 0, 0, 0), (17.6, 0, 0, 0, 0), *hop(18, 22, 0, 0, .8, 4)]),
  dict(Mammoth=[(13.6, 0, 0, 0, 0), (14.4, 0, 0, 2, 0), (17, 30, 0, -50, -40), (21, 110, 0, -120, -46)], MeteorDoc=[*go(13.4, (-20, -42), 20, (70, -110), -52, .9)]),
  [(7, 'VFX_IceBurst', -6, 14, -20, 1), (8.6, 'VFX_IceBurst', 6, 18, -20, 1.4), (10.2, 'VFX_IceBurst', 0, 14, -8, 3.4), (10.6, 'VFX_Roar', 0, 18, -20, 2.4), (17.8, 'VFX_Hearts', 0, 32, -4, 2, 'A'), (18.4, 'VFX_Splash', 0, 34, -14, 2, 'A'), (14.4, 'VFX_Roar', 0, 18, -20, 2.4, 'B'), (16, 'VFX_DustWave', 20, 1, -30, 2, 'B'), (18, 'VFX_DustWave', 55, 1, -70, 2, 'B')], [(6.4, .3, 3.6), (10.2, 1.4, .8), (14.6, 1, 2, 'B')], 700)

M('PenguinHeist', 'The Penguin Heist', 'Laughter', 'Rare', 'Street', 'SnowPeaks', 'Five penguins in masks are acting VERY casual...', 'They only took the fish flavour 🐧', (-1913, 840, 44),
  ['PenguinBoss', 'Freezer'], dict(
      Freezer=[(0, 0, 0, 0, 0), (7.6, 0, 0, 0, 0), (8.4, 0, 5, 0, 0), (9, 0, 5, 0, 0), (13, -26, 5, -10, 0)], PenguinBoss=[(0, -6, 0, -14, 180), *hop(6, 8, -6, -14, 1, 3, 180), (9, -10, 0, -8, 90), *go(9.2, (-10, -8), 13, (-36, -14), 70)],
      **{'Penguin' + n: [(0, 16 * sx, 0, 8 * sz + 4, 90 * sx), (4, 16 * sx, 0, 8 * sz + 4, 90 * sx), (7, 2.4 * sx, 0, 1.3 * sz, 90), (9, 2.4 * sx, 0, 1.3 * sz, 90), (13, -26 + 2.4 * sx, 0, -10 + 1.3 * sz, 70)] for n, sx, sz in (('A', 1, 1), ('B', 1, -1), ('C', -1, 1), ('D', -1, -1))},
      IceCreamMan=[(0, 6, 0, -6, 200), (7.8, 6, 0, -6, 200), *hop(8, 9.4, 6, -6, 1, 3, 140), *go(9.5, (6, -6), 13, (-14, -8), 80, .8)]),
  dict(Freezer=[(13.6, -26, 5, -10, 0), (14.4, -26, 0, -10, 0)], IceCreamMan=[(14, -14, 0, -8, 80), *hop(15, 22, -18, -14, 1.6, 7, 120)], PenguinBoss=[(14, -36, 0, -14, 200), *hop(15, 22, -34, -16, 1.6, 8, 180)], **{'Penguin' + n: [(14, -26 + 2.4 * sx, 0, -10 + 1.3 * sz, 70), (15, -26 + 7 * sx, 0, -10 + 6 * sz, 0), *hop(15.2, 22, -26 + 7 * sx, -10 + 6 * sz, 1.6, 8)] for n, sx, sz in (('A', 1, 1), ('B', 1, -1), ('C', -1, 1), ('D', -1, -1))}),
  dict(Freezer=[(13.4, -28, 5, -11, 0), (14, -30, 0, -12, 0), (20, -140, 0, -50, 40)], PenguinBoss=[(13.4, -37, 0, -14, 70), (14, -30, 5.2, -12, 70), (20, -140, 5.2, -50, 110)], IceCreamMan=[*go(13.4, (-14, -8), 20, (-90, -36), 70, .9)], **{'Penguin' + n: [(13.4, -28 + 2.4 * sx, 0, -11 + 1.3 * sz, 70), (14.2, -34 + 5 * sx, 1.6, -13 + 5 * sz, 70, -80), (20, -146 + 7 * sx, .8, -52 + 6 * sz, 70, -80)] for n, sx, sz in (('A', 1, 1), ('B', 1, -1), ('C', -1, 1), ('D', -1, -1))}),
  [(6, 'VFX_Shock', -6, 5, -14, 1), (8.4, 'VFX_DustWave', 0, 1, 0, 1), (15, 'VFX_FoodSplat', -26, 6, -10, 1.6, 'A'), (16, 'VFX_Hearts', -26, 7, -10, 1.6, 'A'), (14, 'VFX_IceBurst', -30, 1, -12, 1.4, 'B'), (16.4, 'VFX_IceBurst', -76, 1, -28, 1.2, 'B')], [(8.4, .3, .3)])

M('GrandmaJet', 'Grandma Lifts a Private Jet', 'Awe', 'Legendary', 'Street', 'SunsetDesert', 'A very small lady is cracking her knuckles...', 'She said it was blocking her view 👵💪', (1357, -510, 66),
  ['StrongGrandma', 'PrivateJet'], dict(
      PrivateJet=[(0, 0, 0, 0, 0), (7, 0, 0, 0, 0), (9, 0, 1, 1, 0, 14), (10.6, 0, 6.6, 0, 0, 6), (11.4, 0, 6.8, 0, 0, 0)], StrongGrandma=[(0, 10, 0, -40, 220), *go(2, (10, -40), 5, (0, -28), 200, .4), (6, 0, 0, -27, 180), (9, 0, 0, -26, 180), (10.6, 0, 0, -6, 180), (11.4, 0, 0, -4, 0)], JetPilot=[(0, -14, 0, -26, 200), (8, -14, 0, -26, 200), *hop(8.2, 13, -16, -28, 1, 8, 210)], Grandpa=at(18, -36, 160)),
  dict(PrivateJet=[(14 + i * .5, 0, 6.8 + 3 * (i % 2), 0, 0) for i in range(17)], StrongGrandma=hop(14, 22, 0, -4, .4, 8), Grandpa=hop(14, 22, 18, -36, 1.4, 8, 160)),
  dict(PrivateJet=[(13.6, 0, 6.8, 0, 0), (14.4, 0, 5.4, 4, 0, -8), (15, 0, 12, -8, 0, 20), (17, 0, 60, -90, 0, 24), (20, 0, 130, -260, 0, 16)], StrongGrandma=[(14.4, 0, 0, 2, 0), (15, 0, 0, -8, 0), (22, 0, 0, -8, 0)], JetPilot=[(14, -16, 0, -28, 200), *go(15.4, (-16, -28), 20, (-10, -90), -4, 1)], Grandpa=hop(15, 22, 18, -36, 1.4, 8, 160)),
  [(6, 'VFX_Shock', 0, 5, -28, 1), (9, 'VFX_SandBurst', 0, 1, -24, 1.6), (11.4, 'VFX_SandBurst', 0, 1, -4, 2.4), (14.2, 'VFX_Sparkle', 0, 8, -10, 1.6, 'A'), (17, 'VFX_Hearts', 0, 9, -10, 1.6, 'A'), (20, 'VFX_Confetti', 0, 14, -14, 2, 'A'), (15, 'VFX_SandBurst', 0, 1, -8, 3, 'B'), (15.2, 'VFX_Roar', 0, 14, -20, 2, 'B'), (18, 'VFX_Firework', 0, 80, -140, 2, 'B')], [(9, .5, 1.6), (11.4, .9, .5), (15, 1.2, .6, 'B')], 800)

M('BabyMech', 'A Baby Stole a Mech', 'Suspense', 'Legendary', 'NeonFuture', 'NeonFuture', 'A giant robot is giggling...', 'Who left the keys in it? 🍼🤖', (1107, -1080, 38),
  ['BabyMech', 'MechNanny'], dict(
      BabyMech=[(0, 60, 0, 6, 90), (3, 60, 0, 6, 90), (9, 8, 0, 4, 90), (10, 6, 0, 4, 20)], ToyTaxi=[(0, -8, 0, -4, 0), (10, -8, 0, -4, 0), (11.4, -2, 20, -6, 60, 20), (12.2, -2, 27, -6, 80, 0, 30), (13, -2, 20, -6, 100, -20)], MechNanny=[(0, 20, 0, -14, 200), *go(7, (30, -12), 10, (4, -20), 90, .8), *hop(10.2, 13, 4, -20, 1, 5, 180)], Citizen=[(0, -18, 0, -12, 250), (9, -18, 0, -12, 250), *go(9.1, (-18, -12), 11.6, (-30, -26), 40, .9)]),
  dict(ToyTaxi=[(14, -2, 20, -6, 100), (15.4, -12, 0, -8, 90)], BabyMech=[(15.6, 6, 0, 4, 20), (22, 6, 0, 4, 0)], MechNanny=[*go(14, (4, -20), 16, (4, -14), 180, .4), *hop(16.4, 22, 4, -14, 1.4, 6, 180)]),
  dict(ToyTaxi=[(13.6, -2, 24, -6, 100), (14.4, -2, 60, -30, 400, 200), (16.4, -10, 0, -84, 700, 360)], BabyMech=[(13.6, 6, 0, 4, 20), *hop(14.4, 18, 6, 4, 4, 4, 0), (22, 30, 0, 14, -90)], MechNanny=[(13.6, 4, 0, -20, 180), *go(14, (4, -20), 16, (-14, -30), 60, .9), (22, -14, 0, -30, 210)]),
  [(5, 'VFX_DustWave', 42, 1, 5, 1.6), (7, 'VFX_DustWave', 26, 1, 5, 1.6), (9, 'VFX_DustWave', 8, 1, 4, 1.8), (10.4, 'VFX_Electric', -4, 6, -4, 1.4), (15.4, 'VFX_Sparkle', -12, 4, -8, 1.6, 'A'), (16.4, 'VFX_Hearts', 4, 28, -4, 3, 'A'), (14, 'VFX_Roar', 6, 24, -8, 2, 'B'), (15, 'VFX_DustWave', 6, 1, 4, 2, 'B'), (16.4, 'VFX_Crash', -10, 2, -84, 2.4, 'B'), (16.8, 'VFX_DustWave', 6, 1, 4, 2, 'B')], [(5, .5, .3), (7, .7, .3), (9, .9, .4), (14.8, .9, .4, 'B'), (16.4, 1, .5, 'B')], 700)

M('SharkJump', 'Shark Jumps the Fire Ring', 'Surprise', 'Legendary', 'Street', 'Harbor', 'Is that a shark... on a jet ski?', 'Ten out of ten, would bite again 🦈🔥', (-26, 955, 40),
  ['Shark', 'FireRing'], dict(
      Shark=[(0, -112, -5.5, 48, -90), (6, -100, -5.5, 48, -90), (9.6, -26, -5, 48, -90), (10.1, -14, -1, 48, -90, 34), (10.8, 0, 3.6, 48, -90, 4), (11.6, 16, -1, 48, -90, -30), (12.2, 28, -5.5, 48, -90, 0), (13, 44, -5.5, 48, -90)], SkiRamp=at(-20, 48, -90, -6), FireRing=at(0, 48, 90, -6), ScoreTable=at(0, 12, 180), JudgeA=at(-3, 9, 180), JudgeB=at(3, 9, 180), Lifeguard=[(0, 18, 0, 10, 180), *hop(8, 13, 18, 10, 1, 7, 180)]),
  dict(Shark=[(14.6, 60, -5.5, 58, 60), (17, 30, -5.5, 62, 90), (18, 12, -5.5, 42, 20), (22, 12, -5.5, 42, 10)], JudgeA=hop(14, 22, -3, 9, 1.6, 8, 180), JudgeB=hop(14.2, 22, 3, 9, 1.6, 8, 180)),
  dict(Shark=[(14.4, 58, -5.5, 46, 40), (15.4, 36, -4, 44, 60), (16, 26, 8, 30, 60, 30), (16.8, 18, 0, 8, 400, 0, 20), (17.4, 14, 0, 0, 420)], Lifeguard=[(15, 18, 0, 10, 180), *go(15.6, (18, 10), 17, (34, -6), -50, .9)], JudgeA=[(15.6, -3, 0, 9, 180), *go(15.8, (-3, 9), 17.4, (-18, -8), 40, .8)], JudgeB=[(15.6, 3, 0, 9, 180), *go(15.8, (3, 9), 17.4, (-10, -12), 40, .8)], ScoreTable=[(16.6, 0, 0, 12, 180), (17.2, -8, 4, 2, 300, 0, 70), (17.8, -14, 0, -4, 400, 0, 90)]),
  [(9.6, 'VFX_Splash', -26, -4, 48, 2.4), (10.8, 'VFX_Fire', 0, 7, 48, 2.4), (12.2, 'VFX_Splash', 28, -4, 48, 3), (14.4, 'VFX_Confetti', 0, 8, 10, 2, 'A'), (18, 'VFX_Firework', 0, 26, 46, 2, 'A'), (16.8, 'VFX_SandBurst', 18, 1, 8, 2.4, 'B'), (17.2, 'VFX_Crash', 0, 3, 8, 1.4, 'B'), (17.6, 'VFX_Dizzy', 14, 8, 0, 1.6, 'B')], [(10.8, .5, .5), (16.8, 1, .6, 'B')], 700)

M('RocketChair', 'Office Chair Rocket', 'Laughter', 'Rare', 'Street', 'Downtown', 'A man in a suit is taping fireworks to his chair...', 'Meeting cancelled, forever 🪑🚀', (-4, 55, 24),
  ['RocketBoss', 'RocketChair'], dict(
      RocketChair=[(0, 0, 0, 0, 0), *[(6 + i * .16, .12 * (-1) ** i, 0, 0, 0) for i in range(12)], (8, 0, 0, 0, 0), (9.4, 0, 14, 0, 40), (11, 6, 24, 0, 220), (13, 0, 30, 0, 540)], RocketBoss=[(0, 0, 1, -.1, 0), *[(6 + i * .16, .12 * (-1) ** i, 1, -.1, 0) for i in range(12)], (8, 0, 1, -.1, 0), (9.4, 0, 15, 0, 40), (11, 6, 25, 0, 220), (13, 0, 31, 0, 540)],
      LateMan=[(0, 9, 0, -7, 130), (7.6, 9, 0, -7, 130), *go(7.8, (9, -7), 9.2, (14, -14), 40, .8)], CashLady=[(0, -9, 0, -7, 230), *hop(8, 13, -11, -9, 1, 7, 230)], Parachute=hide(1)),
  dict(RocketChair=[(14, 0, 34, 0, 540), (15, -14, 60, 10, 700, 100), (18, -40, 160, 40, 1200, 300)], RocketBoss=[(14, 0, 34, 0, 540), (14.6, 2, 38, 0, 540), (21, 0, 0, -4, 720)], Parachute=[(14.5, 0, OFF, 0, 0), (14.6, 2, 42, 0, 0), (21, 0, 4, -4, 180), (22, 0, .4, 2, 180, -40)], LateMan=hop(14.6, 22, 14, -14, 1.2, 8, 130)),
  dict(RocketChair=[(13.6, 0, 30, 0, 540), (15, 16, 16, -10, 700, -30), (16.2, -14, 12, -8, 900, 20), (17.6, 0, 40, 0, 1100, 60), (21, 20, 220, 30, 1500, 60)], RocketBoss=[(13.6, 0, 31, 0, 540), (15, 16, 17, -10, 700, -30), (16.2, -14, 13, -8, 900, 20), (17.6, 0, 41, 0, 1100, 60), (21, 20, 221, 30, 1500, 60)], LateMan=[(14, 14, 0, -14, 130), *go(14.6, (14, -14), 17, (26, -26), 45, .9)], CashLady=[(14, -11, 0, -9, 230), *go(15.6, (-11, -9), 17.4, (-24, -22), 40, .9)]),
  [(6, 'VFX_Fire', 0, 1, 0, .6), (8, 'VFX_Fire', 0, 1, 0, 1.6), (8.1, 'VFX_DustWave', 0, 1, 0, 1.4), (11, 'VFX_Firework', 6, 22, 0, 1), (16, 'VFX_Firework', -20, 90, 16, 2, 'A'), (21, 'VFX_Confetti', 0, 8, -4, 1.4, 'A'), (15, 'VFX_Fire', 16, 14, -10, 1, 'B'), (16.2, 'VFX_Fire', -14, 10, -8, 1, 'B'), (20, 'VFX_Firework', 14, 170, 24, 3, 'B')], [(8, .7, .6)], 700)


def lua():
    n = lambda v: ('%.2f' % v).rstrip('0').rstrip('.') if abs(v) > .004 else '0'
    row = lambda k: '{ %s }' % ', '.join(n(v) for v in (list(k)[:5] if len(k) < 6 or not any(k[5:]) else k))
    s = lambda v: '"%s"' % v
    def path(ks, base=False):                                  # one time never runs backwards; a base key right on the payoff would be dropped by MomentPath
        out = []
        for k in ks:
            k = (k[0], *k[1:]) if len(k) > 4 else (*k, 0)
            if base and k[0] >= 13: k = (12.98, *k[1:])
            if out and k[0] < out[-1][0] - 1e-6: raise ValueError((k, out[-1]))
            out.append(k)
        return '{ %s }' % ', '.join(row(k) for k in out)
    L = ['-- Written by assets/source/voxel/insane_plan.py (art side). Same shape as WildMoments.luau; Moments.luau mixes these in.', '-- keys: { seconds, x, y, z, yaw [, pitch, roll] }, below y = -40 the actor is not there. Actors have models of their own in assets/models.', 'return {']
    for id, m in MOMENTS.items():
        fxs = lambda e: [f for f in m['fx'] if (f[6] if len(f) > 6 else None) == e]; shk = lambda e: [f for f in m['shake'] if (f[3] if len(f) > 3 else None) == e]
        L += ['\t%s = {' % id, '\t\ttitle = %s, mood = %s, rarity = %s, universe = %s, district = %s,' % tuple(s(m[k]) for k in ('title', 'mood', 'rarity', 'universe', 'district')), '\t\twarning = %s, caption = %s,' % (s(m['warning']), s(m['caption'])),
              '\t\twild = true, duration = 22, hook = 6, payoff = 13,%s' % (' view = %d,' % m['view'] if m['view'] else ''), '\t\tspot = { x = %g, z = %g, yaw = 0 },' % SPOT[id][:2], '\t\tsubjects = { %s },' % ', '.join(map(s, m['subjects']))]
        rows = lambda e, t: [t + 'effects = { %s },' % ', '.join('{ %s, "%s", %s, %s, %s, %s }' % (n(f[0]), f[1], *(n(v) for v in f[2:6])) for f in sorted(fxs(e), key=lambda f: f[0])), t + 'shake = { %s },' % ', '.join('{ %s, %s, %s }' % tuple(n(v) for v in f[:3]) for f in shk(e))]
        L += rows(None, '\t\t') + ['\t\tactors = {'] + ['\t\t\t%s = %s,' % (a, path(k, True)) for a, k in m['actors'].items()] + ['\t\t},', '\t\tendings = {']
        for e in 'AB': L += ['\t\t\t%s = {' % e] + rows(e, '\t\t\t\t') + ['\t\t\t\t%s = %s,' % (a, path(k)) for a, k in m[e].items()] + ['\t\t\t},']
        L += ['\t\t},', '\t},']
    open(OUT, 'w', encoding='utf8', newline='\n').write('\n'.join(L + ['}']) + '\n')


if __name__ == '__main__':
    for id, m in MOMENTS.items(): assert all(x in m['actors'] for x in m['subjects'] + list(m['A']) + list(m['B'])), id
    lua(); print(len(MOMENTS), 'moments', sorted({a for m in MOMENTS.values() for a in m['actors']}))
