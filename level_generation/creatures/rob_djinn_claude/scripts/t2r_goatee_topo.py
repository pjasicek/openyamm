"""T2R goatee split check: topology of the goatee shell and the cap per LOD (boundary loops, open edges, Euler
characteristic, non-manifold edges) and the head surface's open edges around the chin before and after.
Usage: t2r_goatee_topo.py <glb> <meta npz>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
import t2r_goatee_split as S  # noqa: E402

g = Glb(sys.argv[1])
meta = np.load(sys.argv[2])
doc = g.doc
names = [m['name'] for m in doc['meshes']]


def loops(wt):
    e = np.concatenate([wt[:, [0, 1]], wt[:, [1, 2]], wt[:, [2, 0]]])
    s = np.sort(e, 1)
    u, cnt = np.unique(s, axis=0, return_counts=True)
    open_e = u[cnt == 1]
    nonman = int((cnt > 2).sum())
    if not len(open_e):
        return 0, 0, nonman
    from scipy import sparse
    from scipy.sparse.csgraph import connected_components
    n = wt.max() + 1
    A = sparse.coo_matrix((np.ones(len(open_e)), (open_e[:, 0], open_e[:, 1])), shape=(n, n))
    _, lab = connected_components(A, directed=False)
    return len(np.unique(lab[open_e[:, 0]])), len(open_e), nonman


for lv, name in (('0', 'Body.002'), ('1', 'Body_LOD1')):
    pr = doc['meshes'][names.index(name)]['primitives'][0]
    pos = g.accessor(pr['attributes']['POSITION']).astype(np.float64)
    tri = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
    w = S.weld_ids(pos)
    G = meta[f'lod{lv}_G']
    c0 = int(meta[f'lod{lv}_cap_face_start'])
    for label, faces in (('goatee', tri[G]), ('cap', tri[c0:])):
        wt = w[faces]
        nl, ne, nm = loops(wt)
        V = len(np.unique(wt))
        E = len(np.unique(np.sort(np.concatenate([wt[:, [0, 1]], wt[:, [1, 2]], wt[:, [2, 0]]]), 1), axis=0))
        print(f'LOD{lv} {label}: faces {len(faces)} boundary loops {nl} open edges {ne} non-manifold {nm} '
              f'Euler {V - E + len(faces)}')
    cen = pos[tri].mean(1)
    near = (np.abs(cen[:, 0]) < 0.1) & (cen[:, 1] > 1.66) & (cen[:, 1] < 1.86) & (cen[:, 2] > 0.0)
    head_like = np.ones(len(tri), bool)
    head_like[G] = False
    nl, ne, nm = loops(w[tri[head_like & near]])
    print(f'LOD{lv} head+cap near chin (box, not the goatee): open edges inside the box are its box border and '
          f'the mouth: loops {nl}, open edges {ne}, non-manifold {nm}')
