"""python export.py : all meshes of the realistic city -> meshes.json, out/real.pkl and the GLB files Kane imports (UPLOAD TO ROBLOX/New - realistic city)"""
import json, os, pickle, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'voxel')]; sys.path.append(os.path.join(HERE, '..', 'mesh'))
import kit, realistic
FILES = dict(C4K_City_1_Houses=lambda n: n in ('BuildingB', 'BuildingC', 'Flats', 'FlatsTall', 'Building', 'Cottage', 'CrookedHouse', 'LoftHome', 'ApartmentHome') or n.startswith(('Toon', 'House_')) and n != 'ToonTree', C4K_City_3_Street=lambda n: n in realistic.props.PROPS or n in realistic.squares.TOWN or n == 'Gate', C4K_City_2_Towers=lambda n: True)
def run():
    models = [f() for f in realistic.ALL]; mesh = {}; J = {}; size = {}
    for n, B in realistic.TAKEN.items():
        file = next(f for f, t in FILES.items() if t(n))
        for m, r in B.meshes().items(): k = 'Real_%s_%s' % (n, m); mesh[k] = dict(r, name=k, file=file); J[k] = dict(kit.REAL[k], file=file)
    json.dump(J, open(os.path.join(HERE, 'meshes.json'), 'w'), indent=0, sort_keys=True); pickle.dump(mesh, open(os.path.join(HERE, 'out', 'real.pkl'), 'wb')); return models, mesh
if __name__ == '__main__':
    models, mesh = run(); T = {}; [T.__setitem__(k.split('_')[1] if not k.startswith('Real_House_') else '_'.join(k.split('_')[1:3]), T.get(k.split('_')[1], 0) + len(m['idx'])) for k, m in mesh.items()]; print(len(mesh), 'meshes', sum(len(m['idx']) for m in mesh.values()), 'triangles, biggest', max((len(m['idx']), k) for k, m in mesh.items()))
    if 'glb' in sys.argv:
        import glb
        for f in sorted({m['file'] for m in mesh.values()}): glb.write({k: m for k, m in mesh.items() if m['file'] == f}, f + '.glb', os.path.join(HERE, '..', '..', '..', 'UPLOAD TO ROBLOX', 'New - realistic city', 'Models'))
