#!/usr/bin/env python3
"""Probe only (coordinator 2026-12-11): the candidate with the cloak cut away, to see what the body under it carries.
LOD0 component 0 of the body primitive (cloak + hood + neck, cloak_probe.py) is split by dominant joint: triangles
whose three corners are dominated by a Head/Neck joint (the hood) stay, the rest (the cape) leave the LOD0 colour
mesh's index buffer. Only LOD0 (the viewer shows LOD0); writes a test GLB, never the export.
Usage: cloak_test.py <in glb> <out glb> [keep joint keys, default Head,Neck]"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

g = Glb(sys.argv[1])
doc = g.doc
keys = (sys.argv[3] if len(sys.argv) > 3 else 'Head,Neck').split(',')
names = [n.get('name') for n in doc['nodes']]
jn = [names[j] for j in doc['skins'][0]['joints']]
pr = doc['meshes'][0]['primitives'][0]
P = g.accessor(pr['attributes']['POSITION']).astype(float)
T = g.accessor(pr['indices']).reshape(-1, 3)
J = g.accessor(pr['attributes']['JOINTS_0'])
W = g.accessor(pr['attributes']['WEIGHTS_0']).astype(float)
dom = J[np.arange(len(J)), np.argmax(W, 1)]
key = np.round(P / 1e-5).astype(np.int64)
_, weld = np.unique(key, axis=0, return_inverse=True)
weld = weld.reshape(-1)
n = weld.max() + 1
a = np.r_[weld[T[:, 0]], weld[T[:, 1]], weld[T[:, 2]]]
b = np.r_[weld[T[:, 1]], weld[T[:, 2]], weld[T[:, 0]]]
_, lab = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n)), directed=False)
lab = lab[weld]
big = Counter(lab[T[:, 0]].tolist()).most_common(1)[0][0]
in_c = lab[T[:, 0]] == big
keepj = np.array([any(k in j for k in keys) for j in jn])
hood = keepj[dom][T].all(1)
cape = in_c & ~hood
print('component', big, 'triangles', int(in_c.sum()), 'hood kept', int((in_c & hood).sum()), 'cape cut', int(cape.sum()))
v = np.unique(T[in_c & hood])
print('hood kept y', P[v, 1].min().round(3), P[v, 1].max().round(3))
v = np.unique(T[cape])
print('cape y', P[v, 1].min().round(3), P[v, 1].max().round(3), 'joints', Counter(jn[j] for j in dom[v]).most_common(8))
g.set_accessor(pr['indices'], T[~cape].reshape(-1))
for node in doc['nodes']:
    pass
g.save(sys.argv[2])
print('WROTE', sys.argv[2])
