"""Connected components (welded by position) of C's head-set triangles (work/head_tris_c.npz), with size, bbox and
the share facing front. Args: none"""
import numpy as np
from pathlib import Path
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parents[2]
D = np.load(HERE / 'work' / 'head_tris_c.npz')
P, N, PT, HD = D['p'], D['n'], D['part'], D['head'].astype(bool)
ids = np.nonzero(HD)[0]
T = P[ids]
key = np.round(T.reshape(-1, 3) / 2e-4).astype(np.int64)
_, vid = np.unique(key, axis=0, return_inverse=True)
vid = vid.reshape(-1, 3)
nv = vid.max() + 1
# triangle-vertex incidence -> triangle adjacency through shared vertices
rows = np.repeat(np.arange(len(T)), 3); cols = vid.ravel()
inc = coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(T), nv)).tocsr()
adj = inc @ inc.T
k, lab = connected_components(adj, directed=False)
print('head tris', len(T), 'components', k, 'parts', np.unique(PT[ids]))
sizes = np.bincount(lab)
for c in np.argsort(-sizes)[:25]:
    m = lab == c; pts = T[m].reshape(-1, 3)
    fn = N[ids][m].mean(1); front = (fn[:, 1] < -0.3).mean()
    print('comp %3d tris %5d  x %.3f..%.3f  y %.3f..%.3f  z %.3f..%.3f  front %.2f' % (
        c, sizes[c], pts[:, 0].min(), pts[:, 0].max(), pts[:, 1].min(), pts[:, 1].max(), pts[:, 2].min(),
        pts[:, 2].max(), front))
np.save(HERE / 'work' / 'probe' / 'c_head_comp.npy', lab)
