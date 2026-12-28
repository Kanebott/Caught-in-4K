"""blender -b --factory-startup --python export.py -- cars|people : builds meshes and keeps them in out/<what>.pkl for the pictures and for the GLB"""
import sys, os, pickle; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); what = sys.argv[-1]; os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
if what == 'cars':
    import run; o, W = run.build(); d = dict(info={k: v[0] for k, v in o.items()}, mesh={m['name']: m for v in o.values() for m in v[1].values()}); d['mesh'].update({'Wheel_' + k: w for k, w in W.items()}); d['paint'] = run.cars.P
    import geo; d['pal'] = geo.PAL
else: import body; d = dict(mesh={m['name']: m for m in body.build()})
import json; J = os.path.join(HERE, 'meshes.json'); all_ = json.load(open(J)) if os.path.exists(J) else {}; all_ = {k: v for k, v in all_.items() if k.startswith('Av_') != (what == 'people')}; all_.update({k: dict(c=[round(float(v), 4) for v in m['c']], s=[round(float(v), 4) for v in m['s']], tris=len(m['idx'])) for k, m in d['mesh'].items()}); json.dump(all_, open(J, 'w'), indent=0, sort_keys=True)
if what == 'cars': json.dump(dict(info=d['info'], paint=d['paint']), open(os.path.join(HERE, 'cars.json'), 'w'), indent=0, default=lambda v: v.tolist() if hasattr(v, 'tolist') else list(v))
pickle.dump(d, open(os.path.join(HERE, 'out', what + '.pkl'), 'wb')); print('EXPORTED', what, len(d['mesh']), 'meshes', sum(len(m['idx']) for m in d['mesh'].values()), 'triangles, biggest', max(len(m['idx']) for m in d['mesh'].values()))
