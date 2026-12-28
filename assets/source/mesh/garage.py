"""all cars in one picture: blender -b --factory-startup --python garage.py -- out.png"""
import sys, os, pickle; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import show
d = pickle.load(open(os.path.join(HERE, 'out', 'cars.pkl'), 'rb')); sc = show.studio(res=(2400, 1200), ground='70767f'); show.palette(); W = {k[6:]: m for k, m in d['mesh'].items() if k.startswith('Wheel_')}
R = [['Kivo', 'Sorano', 'Marlo', 'Taxi', 'Bulko', 'Norrland'], ['Ridgeway', 'Voltera', 'Miravo', 'Brickton', 'Bavora', 'Regalis'], ['Stallord', 'Zeffen', 'Vantello', 'Nebulon', 'Orsena', 'Toroza']]
for r, row in enumerate(R):
    for i, n in enumerate(row): show.car(sc, d['info'][n], {k: d['mesh']['Car_%s_%s' % (n, k)] for k in ('Paint', 'Trim', 'Glass')}, W, d['paint'][d['info'][n]['paints'][(0 if n not in ('Sorano', 'Voltera') else 3)]], (2.5 - i) * 9.6 + r * 1.2, -r * 15.5, 28)
show.shoot(sc, sys.argv[-1], (2, 27, -100), (1.0, 0, -16), 44)
