import json, os, pickle, sys
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, 'out'); D = pickle.load(open(os.path.join(O, 'pets.pkl'), 'rb')); N = [n for n in D if n.startswith('Pet_')]; J = []; looks = ['Normal', 'Golden', 'Rainbow', 'Shiny']
for k in range(3): J.append(dict(out=os.path.join(O, '_r%d.png' % k), w=1900, h=430, tex=os.path.join(O, 'C4K_Pets_%s.png'), items=[(os.path.join(O, 'pets.pkl'), n, (i - 4.5) * 4.2, 0, 0, 22) for i, n in enumerate(N[k * 10:k * 10 + 10])], eye=(0, 7, -40), at=(0, 1.5, 0), lens=33))
for k, look in enumerate(looks[1:]): J.append(dict(out=os.path.join(O, '_r%d.png' % (3 + k)), w=1900, h=430, tex=os.path.join(O, 'C4K_Pets_%s.png'), items=[(os.path.join(O, 'pets.pkl'), n, (i - 4.5) * 4.2, 0, 0, 22, look) for i, n in enumerate((N[1], N[4], N[6], N[10], N[11], N[13], N[15], N[21], N[25], N[29]))], eye=(0, 7, -40), at=(0, 1.5, 0), lens=33))
json.dump(J, open(os.path.join(O, 'jobs.json'), 'w'))
