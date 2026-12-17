import sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
A = np.load('work/asm_v1.npz'); co, tri, lab = A['co'], A['tri'], A['lab']
for zc in [float(x) for x in sys.argv[1:]]:
    ft = tri[lab[tri[:, 0]] == 1]
    below = ft[co[ft].mean(1)[:, 2] < zc]
    e = np.vstack([below[:, [0, 1]], below[:, [1, 2]], below[:, [2, 0]]])
    G = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(co), len(co)))
    n, cl = connected_components(G, directed=False)
    fc = cl[below[:, 0]]; cnt = np.bincount(fc)
    order = np.argsort(-cnt)
    print('zcut', zc, 'comps', [(int(cnt[k]), co[below[fc == k]].mean((0, 1)).round(2).tolist()) for k in order[:8] if cnt[k] > 0])
