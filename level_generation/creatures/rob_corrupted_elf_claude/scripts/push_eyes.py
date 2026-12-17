#!/usr/bin/env python3
"""Corrupted Elf eyes (orchestrator review of capped_a2: a pale patch with a dark top line under each eye, read as a
doubled or drooping eye). The base head's skin is closed over the eyes and carries the painted eyes; the two eyeball
parts behind it (48 triangles each in LOD0) poke 2.6-3.9 mm through the lower lids (work/heads/hair/eye_holes.py)
and show as that patch. Their texels were repainted as skin (eye_fill.py) and still read as a patch (shading, hard
intersection edge), so they are moved back behind the skin.

In every mesh, every loose part (welded by position) whose triangles all lie in --box (bind pose) and that has at
most --max-tris triangles is moved by --dz (m, along -z: back into the head). Accessors are shared by the split
primitives of hide_old_hair_a.py, so each POSITION accessor is changed once. Usage:
push_eyes.py <in glb> <out glb> [--box x0,x1,y0,y1,z0,z1] [--max-tris 80] [--dz 0.008]"""
import argparse

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

import glb

ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('out')
ap.add_argument('--box', default='-0.06,0.05,1.43,1.48,0.09,0.14')
ap.add_argument('--max-tris', type=int, default=80)
ap.add_argument('--dz', type=float, default=0.008)
a = ap.parse_args()
box = [float(v) for v in a.box.split(',')]
g = glb.Glb(a.src)
done = set()
for mesh in g.doc['meshes']:
    for pi, pr in enumerate(mesh['primitives']):
        ai = pr['attributes']['POSITION']
        if ai in done or 'indices' not in pr:
            continue
        pos = g.accessor(ai).copy()
        tri = g.accessor(pr['indices']).reshape(-1, 3)
        if not len(tri):
            continue
        _, weld = np.unique(np.round(pos / 1e-5).astype(np.int64), axis=0, return_inverse=True)
        weld = weld.reshape(-1)
        wt = weld[tri]
        n = weld.max() + 1
        rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
        cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
        _, lab = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
        tl = lab[wt[:, 0]]
        cen = pos[tri].mean(1)
        inbox = ((cen[:, 0] > box[0]) & (cen[:, 0] < box[1]) & (cen[:, 1] > box[2]) & (cen[:, 1] < box[3])
                 & (cen[:, 2] > box[4]) & (cen[:, 2] < box[5]))
        counts = np.bincount(tl, minlength=lab.max() + 1)
        parts = [c for c in np.unique(tl[inbox]) if counts[c] <= a.max_tris and np.all(inbox[tl == c])]
        if not parts:
            continue
        verts = np.unique(tri[np.isin(tl, parts)])
        pos[verts, 2] -= a.dz
        g.set_accessor(ai, pos)
        done.add(ai)
        print(f'{mesh["name"]} prim {pi}: eyeball parts {len(parts)} ({[int(counts[c]) for c in parts]} tris), '
              f'{len(verts)} vertices moved {a.dz * 1000:.0f} mm back')
g.save(a.out)
print('WROTE', a.out)
