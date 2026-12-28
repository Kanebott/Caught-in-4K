"""helper for blender_mcp: builds cars, keeps them in memory"""
import importlib, sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE] if HERE not in sys.path else []
import geo, auto, cars, show
for m in (geo, auto, cars, show): importlib.reload(m)
def build(names=None):
    out = {}
    for f in cars.ALL:
        if names and f.__name__ not in names: continue
        t = time.time(); c = f(); print(f.__name__, end=" "); ms = c.done(); out[f.__name__] = (c.info, {m['name'].split('_')[-1]: m for m in ms}); print(f.__name__, [len(m['idx']) for m in ms], round(time.time() - t, 1))
    W = {r: auto.rim(r) for r in {o[0]['rim'] for o in out.values()}}; return out, W
SC = r"C:\Users\richt\AppData\Local\Temp\claude\s\430362722841\scratchpad"
def views(o, W, names, tag, lens=48):
    """front and rear three-quarter plus side for each car, tiled by the caller"""
    out = []
    for n in names:
        sc = show.studio(res=(1100, 620)); show.palette(); show.car(sc, *o[n], W, cars.P[o[n][0]['paints'][0]])
        for v, e, a in (('f', (11, 5, -16), (0, 1.8, 0)), ('r', (10, 5.5, 16), (0, 1.8, 0)), ('s', (21, 2.6, 0), (0, 2, 0))): f = SC + '\\%s_%s_%s.png' % (tag, n, v); show.shoot(sc, f, e, a, 38 if n in ('Bulko', 'Ridgeway', 'Regalis', 'Brickton') else lens); out.append(f)
    return out
