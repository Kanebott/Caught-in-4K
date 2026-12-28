import pickle, os
import numpy as np
from street import add, flat, palette, HERE
from props import PROPS
palette(); I = []; Ls = []; x = 0.
for n, f in PROPS.items():
    B = f(); w = max(m['s'][0] for m in B.meshes().values()) + 1.5; add(I, B, np.eye(3), (x + w / 2, 0, 0)); x += w; print(n, sum(B.tris().values()), end=', ')
I.append((flat('w', -20, x + 20, -30, 20, 0, 16), 'Walk', 'd8cdbf', np.eye(3).tolist(), [0, 0, 0])); I.append((flat('r', -20, x + 20, 20, 90, 0, 40), 'Asphalt', 'b9b6b8', np.eye(3).tolist(), [0, 0, 0])); pickle.dump(dict(items=I), open(os.path.join(HERE, 'out', 'zoo2.pkl'), 'wb')); print(x)
