"""python glb.py : writes the two model files Kane imports once with Studio's 3D Importer (needs out/cars.pkl and out/people.pkl from export.py).
One node per mesh, vertices around the middle of their box, nodes on a grid that looks different from every side, so ids.py can tell how the importer turned things."""
import json, os, pickle, struct, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', '..', '..', 'UPLOAD TO ROBLOX', 'Models')
def place(i): return (float(i % 10) * 18 + (i // 10) * 1.5, 0.0, float(i // 10) * 22)
def write(what, file, OUT=OUT):
    M = sorted((what if isinstance(what, dict) else pickle.load(open(os.path.join(HERE, 'out', what + '.pkl'), 'rb'))['mesh']).values(), key=lambda m: m['name']); blob = bytearray(); views, acc, meshes, nodes = [], [], [], []
    def push(a, target, kind, comp, **kw):
        while len(blob) % 4: blob.append(0)
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, target=target)); blob.extend(a.tobytes()); acc.append(dict(bufferView=len(views) - 1, componentType=comp, count=len(a), type=kind, **kw)); return len(acc) - 1
    for i, m in enumerate(M):
        p = m['pos'].astype('<f4'); n = m['nrm'].astype('<f4'); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9).astype('<f4'); uv = m['uv'].astype('<f4').copy(); uv[:, 1] = 1 - uv[:, 1]      # glTF pictures start at the top
        a = dict(POSITION=push(p, 34962, 'VEC3', 5126, min=p.min(0).tolist(), max=p.max(0).tolist()), NORMAL=push(n, 34962, 'VEC3', 5126), TEXCOORD_0=push(uv, 34962, 'VEC2', 5126)); ix = push(m['idx'].astype('<u4').reshape(-1), 34963, 'SCALAR', 5125)
        meshes.append(dict(name=m['name'], primitives=[dict(attributes=a, indices=ix, material=0)])); nodes.append(dict(name=m['name'], mesh=i, translation=place(i)))
    g = dict(asset=dict(version='2.0', generator='Caught in 4K'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=[dict(name='Plain', pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=.6))], accessors=acc, bufferViews=views, buffers=[dict(byteLength=0)])
    while len(blob) % 4: blob.append(0)
    g['buffers'][0]['byteLength'] = len(blob); j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, file), 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(blob)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(blob), b'BIN\0') + blob)
    print(file, len(M), 'meshes', round(len(blob) / 1e6, 1), 'MB')
if __name__ == '__main__': write('cars', 'C4K_Cars.glb'); write('people', 'C4K_People.glb')
