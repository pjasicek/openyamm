"""samelev.py <a.glb> <b.glb>: every mesh array by array; LOD3: are a's faces the first faces of b's"""
import sys, numpy as np; from skin import *
(d, B), (e, C) = load(sys.argv[1]), load(sys.argv[2])
for m, n in zip(d['meshes'], e['meshes']):
    r = []
    for p, q in zip(m['primitives'], n['primitives']): r += [k for k in p['attributes'] if not np.array_equal(acc(d, B, p['attributes'][k]), acc(e, C, q['attributes'][k]))] + ([] if np.array_equal(acc(d, B, p['indices']), acc(e, C, q['indices'])) else ['indices'])
    print(m['name'], 'same' if not r else 'differs: ' + ', '.join(sorted(set(r))))
    if r:
        T = lambda D, Z, M, at: np.vstack([acc(D, Z, p['attributes'][at])[acc(D, Z, p['indices']).reshape(-1, 3).astype(int)] for p in M['primitives']])
        key = lambda P_: {tuple(sorted(map(tuple, t))): i for i, t in enumerate(np.round(P_, 5).tolist())}
        a, b = key(T(d, B, m, 'POSITION')), key(T(e, C, n, 'POSITION')); print('   faces of the first that are in the second at the same place:', sum(k in b for k in a), 'of', len(a), '| new in the second', sum(k not in a for k in b)); na, nb = T(d, B, m, 'NORMAL'), T(e, C, n, 'NORMAL'); pa, pb = T(d, B, m, 'POSITION'), T(e, C, n, 'POSITION'); w = [np.abs(na[i][np.lexsort(np.round(pa[i], 5).T)] - nb[b[k]][np.lexsort(np.round(pb[b[k]], 5).T)]).max() for k, i in a.items() if k in b]; print('   largest change of a normal on them: %.4f' % max(w))
