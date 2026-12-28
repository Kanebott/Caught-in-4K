"""python build.py [names] : meshes -> out/pets.pkl + meshes.json, pictures of the four looks"""
import json, os, pickle, sys, time
import numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out')
def one(n):
    import pets, stands
    if n in pets.P: f, s = pets.P[n]; return 'Pet_' + n, f().mesh(s)
    return n, stands.ALL[n]().mesh(0)
if __name__ == '__main__':
    import pets, soft, stands; soft.pictures(OUT); N = sys.argv[1:] or list(pets.P) + list(stands.ALL); F = os.path.join(OUT, 'pets.pkl'); D = pickle.load(open(F, 'rb')) if sys.argv[1:] and os.path.exists(F) else {}
    with Pool(4) as p:
        for n, m in p.imap(one, N): D[n] = m; print(n, len(m['idx']), [round(float(v), 2) for v in m['s']], end=' | ')
    pickle.dump(D, open(F, 'wb')); print('\n', len(D), 'meshes', sum(len(m['idx']) for m in D.values()))
