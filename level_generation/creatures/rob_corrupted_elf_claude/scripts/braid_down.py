#!/usr/bin/env python3
"""Corrupted Elf tier A: the braid band's end on the figure's left (+x) stands up to 10 mm off the cap
(work/heads/hair/braid_gap.py) and leaves a shadowed hollow that reads as a dark wedge in the front view
(orchestrator review of a5). Pulls that end down onto the cap.

On LOD0's cap primitive (material --material in mesh M154): the main cap (the loose part with most triangles) and the
braid band (the loose part with most vertices in y 1.50-1.54 among the rest). Each braid vertex with x > --x0 whose
height over the nearest main-cap vertex (along that vertex's normal) exceeds --keep mm moves down to --keep, weighted
by a smoothstep over x --x0..--x0+--ramp. Every other cap primitive (far LODs, shadow meshes) takes the displacement
of its nearest LOD0 braid vertex within 6 mm (bind pose). Usage:
braid_down.py <in glb> <out glb> [--material Elf_hair_a] [--x0 0.035] [--ramp 0.015] [--keep 1.5]"""
import argparse

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import glb

ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('out')
ap.add_argument('--material', default='Elf_hair_a')
ap.add_argument('--x0', type=float, default=0.035)
ap.add_argument('--ramp', type=float, default=0.015)
ap.add_argument('--keep', type=float, default=1.5)
a = ap.parse_args()
g = glb.Glb(a.src)
d = g.doc


def cap_prims():
    for mesh in d['meshes']:
        for pr in mesh['primitives']:
            mi = pr.get('material')
            if mi is not None and d['materials'][mi]['name'] == a.material:
                yield mesh['name'], pr


lod0 = next(pr for name, pr in cap_prims() if name == 'M154')
pos = g.accessor(lod0['attributes']['POSITION'])
nrm = g.accessor(lod0['attributes']['NORMAL'])
tri = g.accessor(lod0['indices']).reshape(-1, 3)
_, weld = np.unique(np.round(pos / 1e-6).astype(np.int64), axis=0, return_inverse=True)
weld = weld.reshape(-1)
wt = weld[tri]
m = weld.max() + 1
rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
_, lab = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(m, m)), directed=False)
vl = lab[weld]
tl = lab[wt[:, 0]]
main = np.bincount(tl).argmax()
used = np.unique(tri)
band = used[(pos[used, 1] > 1.50) & (pos[used, 1] < 1.54) & (vl[used] != main)]
braid = np.bincount(vl[band]).argmax()
mv = np.unique(tri[tl == main])
bv = np.unique(tri[tl == braid])
tree = cKDTree(pos[mv])
_, j = tree.query(pos[bv])
nm = nrm[mv[j]] / np.linalg.norm(nrm[mv[j]], axis=1)[:, None]
h = ((pos[bv] - pos[mv[j]]) * nm).sum(1)
s = np.clip((pos[bv, 0] - a.x0) / a.ramp, 0, 1)
w = s * s * (3 - 2 * s)
move = np.where(h > a.keep / 1000, (h - a.keep / 1000), 0) * w
disp = np.zeros_like(pos)
disp[bv] = -move[:, None] * nm
print(f'braid part {braid} ({len(bv)} vertices), main {main}; moved {np.sum(move > 1e-5)} vertices, '
      f'max {move.max() * 1000:.1f} mm, mean of moved {move[move > 1e-5].mean() * 1000:.1f} mm')
moved = bv[move > 1e-5]
src_tree = cKDTree(pos[bv])
done = set()
for name, pr in cap_prims():
    ai = pr['attributes']['POSITION']
    if ai in done:
        continue
    p = g.accessor(ai).copy()
    if name == 'M154':
        p += disp
        n_moved = len(moved)
    else:
        dd, k = src_tree.query(p)
        ok = dd < 0.006
        p[ok] += disp[bv[k[ok]]]
        n_moved = int(np.sum(ok & (np.linalg.norm(disp[bv[k]], axis=1) > 1e-5)))
    g.set_accessor(ai, p)
    done.add(ai)
    print(f'{name}: {n_moved} cap vertices moved')
g.save(a.out)
print('WROTE', a.out)
