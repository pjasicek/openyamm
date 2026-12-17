"""Wing bones against membrane from the geometry (reviewers: the bones are barely darker than the membrane, so no
colour classes): per vertex of the wing mesh, the distance to the nearest vertex on the other side (normal facing the
other way) is the local thickness; finger bones are the thick ridges. Prints the distribution and writes a per-vertex
npz (positions, UVs, thickness) for wing_regions.py. Usage: wing_thickness.py <skinned glb> <out npz>"""
import sys
import os
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import Glb

G = Glb(sys.argv[1])
d = G.doc
node = next(n for n in d['nodes'] if 'mesh' in n and d['meshes'][n['mesh']].get('name') == 'Wings')
p = d['meshes'][node['mesh']]['primitives'][0]
P = G.accessor(p['attributes']['POSITION']).astype(np.float64)
N = G.accessor(p['attributes']['NORMAL']).astype(np.float64)
UV = G.accessor(p['attributes']['TEXCOORD_0']).astype(np.float64)
tri = G.accessor(p['indices']).reshape(-1, 3)
N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
tree = cKDTree(P)
thick = np.full(len(P), np.nan)
dist, idx = tree.query(P, k=48)
for i in range(len(P)):
    cand = idx[i][(N[idx[i]] @ N[i]) < -0.3]
    if len(cand):
        # distance along the normal to the opposite surface
        dd = (P[i] - P[cand]) @ N[i]
        lat = np.linalg.norm((P[cand] - P[i]) - np.outer((P[cand] - P[i]) @ N[i], N[i]), axis=1)
        ok = lat < 0.03
        if ok.any():
            thick[i] = float(np.abs(dd[ok]).min())
print('VERTS', len(P), 'measured', int(np.isfinite(thick).sum()))
q = np.nanpercentile(thick, [5, 25, 50, 75, 90, 95, 99])
print('THICK percentiles 5..99 (mm)', np.round(q * 1000, 1))
np.savez(sys.argv[2], P=P, N=N, UV=UV, tri=tri, thick=thick)
