"""python street.py -> out/scene.pkl : a piece of street with the houses, to look at with view.py"""
import pickle, os, sys, time
import numpy as np
from PIL import Image
from arch import Build, Face, PAL, NAMES, TILE

HERE = os.path.dirname(os.path.abspath(__file__))
def palette():
    im = np.zeros((8, 8, 3), 'u1')
    for i, n in enumerate(NAMES): im[i // 8, i % 8] = [int(PAL[n][k:k + 2], 16) for k in (0, 2, 4)]
    Image.fromarray(im).resize((64, 64), 0).save(os.path.join(HERE, 'out', 'tex', 'C4K_City_Pal_C.png')); Image.fromarray(im).resize((64, 64), 0).save(os.path.join(HERE, 'out', 'tex', 'C4K_City_Pal.png'))
def add(items, B, R=np.eye(3), t=(0, 0, 0)):
    for m, r in B.meshes().items(): tile = 'Neon' if m == 'Neon' else 'Lit' if m == 'Lit' else 'Glass' if m == 'Glass' else m if m in ('Leaf', 'Needle', 'Red') else 'Pal' if m == 'Bits' else B.tiles[m]; items.append((r, tile, dict(Neon='46d8ff', Lit='ffc779', Glass='20262e', Leaf='ffffff', Bits='ffffff', Red='ff3a24').get(m) or B.colours[m], np.asarray(R).tolist(), list(t)))
def flat(name, x0, x1, z0, z1, y, t): return dict(name=name, pos=np.array([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], 'f4'), nrm=np.array([(0, 1, 0)] * 4, 'f4'), uv=np.array([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 'f4') / t, idx=np.array([(0, 2, 1), (0, 3, 2)], 'u4'), c=[0, y, 0], s=[1, 1, 1])
if __name__ == '__main__':
    palette(); I = []; Ls = []; T0 = time.time(); import blocks; HS = [blocks.BLOCKS[n]() for n in ('Flats', 'BuildingC', 'BuildingB', 'Building', 'Cottage')]; turn = np.diag([-1., 1, -1])
    for side in (0, 1):
        x = -60.
        for B in (HS if side == 0 else HS[::-1]):
            w = B.size[0]; X = x + w / 2; x += w; t = (X, 0, 38 + 11.5) if side == 0 else (X, 0, -38 - 11.5); R = np.eye(3) if side == 0 else turn; add(I, B, R, t); Ls += [(*(R @ np.array(l[:3]) + t), l[3]) for l in B.lights]
            if side == 0: print(B.name, B.tris(), sum(B.tris().values()))
    I.append((flat('road', -200, 200, -28, 28, 0, 40), 'Asphalt', 'b9b6b8', np.eye(3).tolist(), [0, 0, 0]))
    for s in (1, -1): I.append((flat('walk%d' % s, -200, 200, *sorted((s * 28.6, s * 75)), .0, 16), 'Walk', 'd8cdbf', np.eye(3).tolist(), [0, 0, 0])); K = Build('Kerb%d' % s, 1); K.colours = dict(Trim='c9c4ba'); K.box('Trim', -200, 200, 0, .04, *sorted((s * 28, s * 28.7))); add(I, K)
    pickle.dump(dict(items=I, lights=Ls), open(os.path.join(HERE, 'out', 'scene.pkl'), 'wb')); print(len(I), round(time.time() - T0, 1), 's')
