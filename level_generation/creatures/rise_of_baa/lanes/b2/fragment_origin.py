"""Lane B2: where a layout's fragment surface (UV islands under 8 triangles) comes from: islands that are whole
loose mesh pieces (a welded 3D component under 8 triangles: teeth, spike tips; no layout can join them) against
islands cut out of a larger surface (a layout matter), with the share of surface and the dominant bones of each.
Usage: fragment_origin.py <project> <layout name> [dump npz]"""
import sys
from collections import Counter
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
a3 = np.linalg.norm(np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0]), axis=1) / 2
isl = TQ.islands(uv, xyz)
_, inv, cnt = np.unique(isl, return_inverse=True, return_counts=True)
frag = cnt[inv] < 8
wt = weld[tri]
n = len(tri)
# faces adjacent through a shared welded vertex
rows = np.repeat(np.arange(n), 3)
m = coo_matrix((np.ones(3 * n), (rows, wt.ravel())), shape=(n, weld.max() + 1)).tocsr()
adj = m @ m.T
_, comp = connected_components(adj, directed=False)
csize = np.bincount(comp)
loose = csize[comp] < 8
names = dump['joint_names']
dom = dump['joints'][np.arange(len(dump['joints'])), np.argmax(dump['weights'], 1)]
# edge adjacency: pieces joined to the rest only through single vertices (feather tips on a fan) count as loose
edges = {}
for f, t in enumerate(wt):
    for k in range(3):
        edges.setdefault(tuple(sorted((t[k], t[(k + 1) % 3]))), []).append(f)
er, ec = [], []
for fs in edges.values():
    for a in fs:
        for b in fs:
            if a != b:
                er.append(a)
                ec.append(b)
eadj = coo_matrix((np.ones(len(er)), (er, ec)), shape=(n, n))
_, ecomp = connected_components(eadj, directed=False)
esize = np.bincount(ecomp)
eloose = esize[ecomp] < 8
print(f'edge-connected pieces under 8 tris: {int((esize < 8).sum())} of {len(esize)}, '
      f'{100 * a3[eloose].sum() / a3.sum():.2f} % of the surface, {100 * a3[frag & eloose].sum() / a3.sum():.2f} % '
      f'of it on fragments')
fb = Counter(names[dom[tri[f, 0]]] for f in np.nonzero(frag)[0])
total = a3.sum()
print(f'fragment surface {100 * a3[frag].sum() / total:.2f} %: whole loose pieces under 8 tris '
      f'{100 * a3[frag & loose].sum() / total:.2f} %, cut from larger surfaces {100 * a3[frag & ~loose].sum() / total:.2f} %')
print('mesh components', len(csize), 'under 8 tris', int((csize < 8).sum()))
print('fragment faces by dominant bone', fb.most_common(12))
