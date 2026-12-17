#!/usr/bin/env python3
"""Corrupted Elf eyes: the base head has a deep lid crease along each eye opening's lower edge; its faces turn down
and in, and with any paint (flat skin and a neutral normal map too, work/heads/hair/flat_skin.py, flat_normal.py)
it shades as a thick dark line under the eyes (orchestrator review of capped_a2/a5). The painted eyes sit lower than
the base's sockets, so that line falls under the painted eye.

In every mesh whose primitives hold the head (the loose part with most triangles above y 1.45 in the first
primitive), each head vertex inside an ellipsoid round an eye centre (radii --r) gets its normal blended toward the
area-weighted mean face normal of the head triangles within --spread of it (weight 1 at the centre, smoothstep to 0
at the ellipsoid's edge). Positions, UVs and skin are unchanged; the eyeballs (separate parts) are not touched.
Usage: smooth_eye_normals.py <in glb> <out glb> [--eyes x,y,z;x,y,z] [--r rx,ry,rz] [--spread 0.012]"""
import argparse

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import glb

ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('out')
ap.add_argument('--eyes', default='-0.032,1.454,0.114;0.018,1.453,0.115')
ap.add_argument('--r', default='0.022,0.011,0.03')
ap.add_argument('--spread', type=float, default=0.012)
a = ap.parse_args()
eyes = np.array([[float(v) for v in e.split(',')] for e in a.eyes.split(';')])
rad = np.array([float(v) for v in a.r.split(',')])
g = glb.Glb(a.src)
done = set()
for mesh in g.doc['meshes']:
    pr = mesh['primitives'][0]
    ai, ni = pr['attributes']['POSITION'], pr['attributes'].get('NORMAL')
    if ni is None or ni in done or 'indices' not in pr:
        continue
    pos = g.accessor(ai)
    nrm = g.accessor(ni).copy()
    tri = g.accessor(pr['indices']).reshape(-1, 3)
    _, weld = np.unique(np.round(pos / 1e-5).astype(np.int64), axis=0, return_inverse=True)
    weld = weld.reshape(-1)
    wt = weld[tri]
    n = weld.max() + 1
    rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
    cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
    _, lab = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
    tl = lab[wt[:, 0]]
    cen = pos[tri].mean(1)
    up = cen[:, 1] > 1.45
    if not up.any():
        continue
    head = np.bincount(tl[up]).argmax()
    ht = tri[tl == head]
    fa = np.cross(pos[ht[:, 1]] - pos[ht[:, 0]], pos[ht[:, 2]] - pos[ht[:, 0]])
    hc = pos[ht].mean(1)
    tree = cKDTree(hc)
    hv = np.unique(ht)
    w = np.zeros(len(hv))
    for e in eyes:
        q = np.sqrt((((pos[hv] - e) / rad) ** 2).sum(1))
        s = np.clip(1 - q, 0, 1)
        w = np.maximum(w, s * s * (3 - 2 * s) if True else s)
    sel = hv[w > 0]
    ws = w[w > 0]
    for v, wv in zip(sel, ws):
        near = tree.query_ball_point(pos[v], a.spread)
        sm = fa[near].sum(0)
        sm /= max(np.linalg.norm(sm), 1e-12)
        b = (1 - wv) * nrm[v] + wv * sm
        nrm[v] = b / max(np.linalg.norm(b), 1e-12)
    g.set_accessor(ni, nrm)
    done.add(ni)
    print(f'{mesh["name"]}: head part {head}, {len(sel)} eye-ring vertices re-normalled (mean weight {ws.mean():.2f})')
g.save(a.out)
print('WROTE', a.out)
