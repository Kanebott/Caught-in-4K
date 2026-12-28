"""python zoo.py : all buildings beside each other -> out/zoo.pkl, sizes and triangles"""
import pickle, os, sys, time
import numpy as np
from street import add, flat, palette, HERE
import blocks
if __name__ == '__main__':
    palette(); I = []; Ls = []; x = [0., 0., 0.]; T0 = time.time(); only = sys.argv[1:]; tot = 0
    for n, f in blocks.BLOCKS.items():
        if only and n not in only: continue
        t0 = time.time(); B = f(); T = B.tris(); M = B.meshes(); lo = np.min([np.array(r['c']) - np.array(r['s']) / 2 for r in M.values()], 0); hi = np.max([np.array(r['c']) + np.array(r['s']) / 2 for r in M.values()], 0); r = 2 if B.size[1] > 80 else 1 if B.size[1] > 45 else 0; w = B.size[0]; t = (x[r] + w / 2, 0, r * 60); x[r] += w + .6; add(I, B, np.eye(3), t); Ls += [(*(np.array(l[:3]) + t), l[3]) for l in B.lights]
        print('%-14s tris %6d max %6d size %s want %s %s' % (n, sum(T.values()), max(T.values()), np.round(np.maximum(-lo, hi) * (2, 1, 2), 1), B.size, '' if max(-lo[0], hi[0]) <= B.size[0] / 2 + .35 and max(-lo[2], hi[2]) <= B.size[2] / 2 + .35 else '<<<'))
    I.append((flat('road', -100, 900, -90, 200, 0, 40), 'Asphalt', 'b9b6b8', np.eye(3).tolist(), [0, 0, 0])); pickle.dump(dict(items=I, lights=Ls), open(os.path.join(HERE, 'out', 'zoo.pkl'), 'wb')); print(x, round(time.time() - T0, 1), 's')
