"""blender -b --python try.py -- names : builds some cars into out/try.pkl"""
import sys, os, pickle, traceback; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import run
F = os.path.join(H, 'out', 'try.pkl'); d = pickle.load(open(F, 'rb')) if os.path.exists(F) else dict(info={}, mesh={}, paint=run.cars.P)
for n in sys.argv[sys.argv.index('--') + 1:]:
    try: o, W = run.build([n]); d['info'][n] = o[n][0]; d['mesh'].update({m['name']: m for m in o[n][1].values()}); d['mesh'].update({'Wheel_' + k: w for k, w in W.items()}); pickle.dump(d, open(F, 'wb'))
    except Exception: print('BAD', n, traceback.format_exc()[-900:])
