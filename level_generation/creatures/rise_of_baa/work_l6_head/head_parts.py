"""L6 head route probe: per connected piece of the LOD0 dump, triangles and how many are head-weighted (mean B_Head
(+ listed extra bones) weight over the corners > thr), y ranges, and for split pieces the y range of the cut edges.
Usage: head_parts.py <family> [thr 0.5] [extra bones comma list]"""
import sys
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components

C = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
family = sys.argv[1]
thr = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
extra = sys.argv[3].split(',') if len(sys.argv) > 3 and sys.argv[3] else []
d = np.load(C / f'rob_{family}_claude' / 'work' / 'lod0_before.npz', allow_pickle=True)
tri, pos, weld = d['tri'], d['pos'], d['weld']
names = list(d['joint_names'])
print('joints with head/neck:', [n for n in names if 'head' in n.lower() or 'neck' in n.lower()])
bones = [names.index('B_Head')] + [names.index(b) for b in extra]
hw = np.where(np.isin(d['joints'], bones), d['weights'], 0).sum(1)
wt = weld[tri]
n = int(weld.max()) + 1
rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
_, lab = connected_components(sparse.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
tl = lab[wt[:, 0]]
th = hw[tri].mean(1) > thr
cen = pos[tri].mean(1)
print('tris', len(tri), 'head tris', int(th.sum()))
for p in np.unique(tl[th]):
    m = tl == p
    h = m & th
    lo, hi = cen[m, 1].min(), cen[m, 1].max()
    print(f'piece {p}: tris {int(m.sum())} head {int(h.sum())} ({100 * h.sum() / m.sum():.0f} %) y {lo:.3f}-{hi:.3f} '
          f'head y {cen[h, 1].min():.3f}-{cen[h, 1].max():.3f} non-head y {cen[m & ~th, 1].min() if (m & ~th).any() else 0:.3f}'
          f'-{cen[m & ~th, 1].max() if (m & ~th).any() else 0:.3f}')
# cut edges between head and non-head triangles (welded)
e = np.concatenate([wt[:, [0, 1]], wt[:, [1, 2]], wt[:, [2, 0]]])
t3 = np.tile(np.arange(len(tri)), 3)
key = np.sort(e, 1)
order = np.lexsort((key[:, 1], key[:, 0]))
k2 = key[order]
same = (k2[1:] == k2[:-1]).all(1)
a, b = t3[order][:-1][same], t3[order][1:][same]
cut = th[a] != th[b]
wpos = np.zeros((n, 3))
wpos[weld] = pos
ce = k2[:-1][same][cut]
mid = wpos[ce].mean(1)
if len(mid):
    print('cut edges', len(mid), 'y p5/p50/p95', np.percentile(mid[:, 1], [5, 50, 95]).round(3),
          'z p5/p95', np.percentile(mid[:, 2], [5, 95]).round(3))
