"""T2R goatee split diagnostic: per LOD, the original vertices whose NORMAL or POSITION changed against the base
(the first N vertices are the base's own), and the corner-normal check of the faces t2r_corner_normals.py flags,
on the base as well (were they bad before the split?).
Usage: t2r_normal_diff.py <base glb> <new glb> <meta npz>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

a, b = Glb(sys.argv[1]), Glb(sys.argv[2])
meta = np.load(sys.argv[3])
for lv, name in (('0', 'Body.002'), ('1', 'Body_LOD1')):
    def arrays(g):
        names = [m['name'] for m in g.doc['meshes']]
        pr = g.doc['meshes'][names.index(name)]['primitives'][0]
        return (g.accessor(pr['attributes']['POSITION']).astype(float), g.accessor(pr['attributes']['NORMAL']).astype(float),
                g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64))
    p0, n0, t0 = arrays(a)
    p1, n1, t1 = arrays(b)
    nv = len(p0)
    moved = np.linalg.norm(p1[:nv] - p0, axis=1) > 1e-7
    renorm = np.linalg.norm(n1[:nv] - n0, axis=1) > 1e-4
    G = set(meta[f'lod{lv}_G'].tolist())
    head = [f for f in range(len(t0)) if f not in G]
    fn = np.cross(p0[t0[:, 1]] - p0[t0[:, 0]], p0[t0[:, 2]] - p0[t0[:, 0]])
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-15)
    nn0 = n0 / np.maximum(np.linalg.norm(n0, axis=1, keepdims=True), 1e-15)
    nn1 = n1 / np.maximum(np.linalg.norm(n1, axis=1, keepdims=True), 1e-15)
    d0 = (nn0[t0[head]] * fn[head][:, None]).sum(2).min(1)
    d1 = (nn1[t0[head]] * fn[head][:, None]).sum(2).min(1)
    worse = np.array(head)[(d1 < 0.5) & (d1 < d0 - 1e-3)]
    print(f'LOD{lv}: original vertices moved {int(moved.sum())} (goatee inflation), normals recomputed '
          f'{int(renorm.sum())}; head faces with a corner dot < 0.5: base {int((d0 < 0.5).sum())}, now '
          f'{int((d1 < 0.5).sum())}, made worse by the split {len(worse)}')
