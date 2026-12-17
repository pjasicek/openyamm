"""Lane B2: shape of a layout's fragment triangles against the rest: area relative to the median triangle, sliver
ratio (longest edge^2 / (2 area)), the dihedral to their neighbours (sharp folds such as feather or fin edges) and how
many fragment islands each mesh component holds. Usage: fragment_shape.py <project> <layout name> [dump npz]"""
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared'))
import texture_quality as TQ  # noqa: E402

proj = Path(sys.argv[1])
dump = np.load(proj / (sys.argv[3] if len(sys.argv) > 3 else 'work/lod0_before.npz'))
lay = np.load(proj / 'work' / f'{sys.argv[2]}.npz')
uv, xyz, tri, weld = lay['uv'], lay['xyz'], dump['tri'], dump['weld']
n = len(tri)
cr = np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0])
a3 = np.linalg.norm(cr, axis=1) / 2
fn = cr / np.maximum(np.linalg.norm(cr, axis=1, keepdims=True), 1e-12)
isl = TQ.islands(uv, xyz)
_, inv, cnt = np.unique(isl, return_inverse=True, return_counts=True)
frag = cnt[inv] < 8
L = np.stack([np.linalg.norm(xyz[:, (k + 1) % 3] - xyz[:, k], axis=1) for k in range(3)], 1)
sliver = L.max(1) ** 2 / np.maximum(2 * a3, 1e-15)
wt = weld[tri]
edges = {}
for f, t in enumerate(wt):
    for k in range(3):
        edges.setdefault(tuple(sorted((t[k], t[(k + 1) % 3]))), []).append(f)
fold = np.zeros(n)
nonmanifold = np.zeros(n, bool)
for fs in edges.values():
    if len(fs) > 2:
        nonmanifold[fs] = True
    for a in fs:
        for b in fs:
            if a < b:
                ang = np.degrees(np.arccos(np.clip(fn[a] @ fn[b], -1, 1)))
                fold[a] = max(fold[a], ang)
                fold[b] = max(fold[b], ang)
med = np.median(a3)
for name, sel in (('fragments', frag), ('rest', ~frag)):
    print(f'{name}: {int(sel.sum())} tris, area/median p50 {np.median(a3[sel]) / med:.2f}, sliver p50 '
          f'{np.median(sliver[sel]):.1f} p90 {np.percentile(sliver[sel], 90):.1f}, max fold p50 '
          f'{np.median(fold[sel]):.0f} deg, share with a fold > 90 deg {100 * (fold[sel] > 90).mean():.0f} %, '
          f'on non-manifold edges {100 * nonmanifold[sel].mean():.0f} %')
rows = np.repeat(np.arange(n), 3)
m = coo_matrix((np.ones(3 * n), (rows, wt.ravel())), shape=(n, weld.max() + 1)).tocsr()
_, comp = connected_components(m @ m.T, directed=False)
fi = np.unique(inv[frag])
per = {}
for i in fi:
    c = comp[np.nonzero(inv == i)[0][0]]
    per[c] = per.get(c, 0) + 1
size = np.bincount(comp)
top = sorted(per.items(), key=lambda kv: -kv[1])[:8]
print('fragment islands per component (component tris):', [(int(c), k, int(size[c])) for c, k in top])
