#!/usr/bin/env python3
"""Lane L6: find (and optionally fix) places where an inner LOD0 piece pokes through an outer shell piece (the dark
wedges on a face: the inner piece was hidden from Meshy's views, so its paint there is dark).
For each vertex of the inner piece within --reach of the outer shell, the signed offset along the shell's normal at
the nearest shell point (from the shell's triangles). Vertices with offset > -gap are reported; with --write <in.glb>
<out.glb>, they move inward along that normal to sit gap under the shell, in every mesh primitive whose positions
match LOD0's (same vertex count and positions within 0.1 mm), keeping all other data.
Usage: l6_shell_poke.py <family> <outer piece> <inner piece> [--gap 0.0015] [--reach 0.012] [--write in out]"""
import argparse
import sys
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

CREATURES = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser()
ap.add_argument('family')
ap.add_argument('outer', type=int)
ap.add_argument('inner', type=int)
ap.add_argument('--gap', type=float, default=0.0015)
ap.add_argument('--reach', type=float, default=0.012)
ap.add_argument('--write', nargs=2)
a = ap.parse_args()
HERE = CREATURES / f'rob_{a.family}_claude'
d = np.load(HERE / 'work' / 'lod0_before.npz', allow_pickle=True)
tri, pos = d['tri'], d['pos']
weld = d['weld']
wt = weld[tri]
n = int(weld.max()) + 1
rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
_, lab = connected_components(sparse.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
tl = lab[wt[:, 0]]
# outer shell sampled densely: barycentric samples per triangle with the face normal
ot = tri[tl == a.outer]
P0, P1, P2 = pos[ot[:, 0]], pos[ot[:, 1]], pos[ot[:, 2]]
fn = np.cross(P1 - P0, P2 - P0)
fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
# orient outward: most shell normals point away from the shell's centre
if (((P0 + P1 + P2) / 3 - pos[np.unique(ot)].mean(0)) * fn).sum(1).mean() < 0:
    fn = -fn
bary = [(u, v) for u in np.linspace(0, 1, 7) for v in np.linspace(0, 1, 7) if u + v <= 1]
samp = np.concatenate([P0 + u * (P1 - P0) + v * (P2 - P0) for u, v in bary])
snrm = np.tile(fn, (len(bary), 1))
tree = cKDTree(samp)
iv = np.unique(tri[tl == a.inner])
dist, idx = tree.query(pos[iv])
near = dist < a.reach
s = ((pos[iv] - samp[idx]) * snrm[idx]).sum(1)
bad = near & (s > -a.gap)
print(f'inner {a.inner} vertices {len(iv)}, within reach of outer {a.outer}: {int(near.sum())}, '
      f'poking or closer than {1000 * a.gap:.1f} mm: {int(bad.sum())} (through: {int((near & (s > 0)).sum())})')
if bad.any():
    b = iv[bad]
    lo, hi = pos[b].min(0), pos[b].max(0)
    print('  extent', lo.round(3), hi.round(3), 'offset max', round(1000 * float(s[bad].max()), 1), 'mm')
if not a.write:
    sys.exit(0)
sys.path.insert(0, str(HERE / 'scripts'))
from glb import Glb  # noqa: E402
move = {int(v): -(s[k] + a.gap) * snrm[idx[k]] for k, v in enumerate(iv) if bad[k]}
src_pos = pos[list(move)]
delta = np.array(list(move.values()), np.float32)
g = Glb(a.write[0])
done = 0
for mi, mesh in enumerate(g.gltf['meshes']):
    for pi, prim in enumerate(mesh['primitives']):
        acc = prim['attributes']['POSITION']
        P = np.array(g.accessor(acc), np.float32)
        t = cKDTree(P)
        dd, jj = t.query(src_pos)
        ok = dd < 1e-4
        if ok.sum() == 0:
            continue
        # every primitive vertex at a moved LOD0 position (split copies on UV seams included)
        Pn = P.copy()
        for k in np.nonzero(ok)[0]:
            for j in t.query_ball_point(src_pos[k], 1e-4):
                Pn[j] = P[j] + delta[k]
        g.set_accessor(acc, Pn)
        done += 1
        print(f'  mesh {mesh.get("name")} prim {pi}: moved {int((np.abs(Pn - P).sum(1) > 0).sum())} vertices')
g.save(a.write[1])
print('WROTE', a.write[1], 'primitives', done)
