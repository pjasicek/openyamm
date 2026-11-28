"""Carry the sister's (hh_overseer_claude) body/head layout onto a subset of the same winged mesh.

    carry_layout.py <lod0_before npz> <sister layout npz> <out layout npz>

Every triangle of the input LOD0 dump is matched to the sister's triangle with the same corners (welded within
1e-5 m); its corner UVs are copied. Fails if any triangle has no match (then the body needs its own layout).
"""
import sys

import numpy as np
from scipy.spatial import cKDTree

n = np.load(sys.argv[1])
o = np.load(sys.argv[2])
xyz = n['pos'][n['tri']]
corners = o['xyz'].reshape(-1, 3)
tree = cKDTree(corners)
wid = np.array([min(g) for g in tree.query_ball_point(corners, 1e-5)])
d, nn = tree.query(xyz.reshape(-1, 3))
assert d.max() < 1e-5, f'corner off the sister mesh by {d.max()}'
nid = wid[nn].reshape(-1, 3)
owid = wid.reshape(-1, 3)
key = {tuple(sorted(k)): i for i, k in enumerate(owid)}
idx = np.array([key.get(tuple(sorted(k)), -1) for k in nid])
assert (idx >= 0).all(), f'{(idx < 0).sum()} triangles without a match'
uv = np.zeros((len(xyz), 3, 2))
for i, j in enumerate(idx):
    for c in range(3):
        uv[i, c] = o['uv'][j, list(owid[j]).index(nid[i, c])]
np.savez(sys.argv[3], uv=uv, tri=n['tri'], xyz=xyz, prim=n['prim'])
print('carried', len(xyz), 'triangles ->', sys.argv[3])
