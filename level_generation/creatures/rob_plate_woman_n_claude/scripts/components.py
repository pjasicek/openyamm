"""List connected components of a GLB mesh (welded by position). Args: <glb> [out npz]"""
import sys
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import importlib.util
spec = importlib.util.spec_from_file_location('c', __file__.rsplit('/', 1)[0] + '/glbmesh.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
co, tri = m.load(sys.argv[1])
u, inv = np.unique(np.round(co, 6), axis=0, return_inverse=True); inv = inv.ravel()
t = inv[tri]
e = np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
G = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(u), len(u)))
n, lab = connected_components(G, directed=False)
cnt = np.bincount(lab[t[:, 0]], minlength=n)
order = np.argsort(-cnt)
print('verts', len(co), 'welded', len(u), 'tris', len(tri), 'components', n)
for r, k in enumerate(order[:40]):
    q = u[lab == k]
    print('rank', r, 'tris', cnt[k], 'centre', q.mean(0).round(3).tolist(), 'min', q.min(0).round(3).tolist(), 'max', q.max(0).round(3).tolist())
if len(sys.argv) > 2:
    rank = np.empty(n, int); rank[order] = np.arange(n)
    np.savez(sys.argv[2], co=u, tri=t, comp=rank[lab])
