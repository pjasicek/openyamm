#!/usr/bin/env python3
"""Corrupted Elf tier A: a fold in the hair cap just above the braid band's end on the figure's left (+x) turns its
faces down under an overhang and reads as a dark wedge in the front view (orchestrator review of a5; pulling the
braid down did not change it). Fills the hollow by smoothing the cap there.

Per LOD of a part npz (outer surface): the vertices inside --box (welded by position) are moved by --iters rounds of
umbrella (Laplacian) smoothing over their welded neighbours, the box's border vertices held fixed; a vertex only moves
outward from the head (along its own normal, never in), so the hollow fills and nothing sinks into the scalp. Normals
are left for fix_folds.py to recompute. Usage: fill_hollow.py <in npz> <out npz> [--box x0,x1,y0,y1,z0,z1]
[--iters 30]"""
import argparse

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('out')
ap.add_argument('--box', default='0.03,0.095,1.505,1.545,0.0,0.12')
ap.add_argument('--iters', type=int, default=30)
a = ap.parse_args()
b = [float(v) for v in a.box.split(',')]
z = dict(np.load(a.src))
for li in range(4):
    k = f'lod{li}_outer'
    if f'{k}_positions' not in z:
        continue
    p = z[f'{k}_positions'].astype(np.float64)
    nrm = z[f'{k}_normals'].astype(np.float64)
    t = z[f'{k}_triangles']
    _, weld = np.unique(np.round(p / 1e-6).astype(np.int64), axis=0, return_inverse=True)
    weld = weld.reshape(-1)
    nw = weld.max() + 1
    wp = np.zeros((nw, 3))
    wp[weld] = p
    wn = np.zeros((nw, 3))
    np.add.at(wn, weld, nrm)
    wn /= np.maximum(np.linalg.norm(wn, axis=1), 1e-12)[:, None]
    wt = weld[t]
    e = np.concatenate([wt[:, [0, 1]], wt[:, [1, 2]], wt[:, [2, 0]]])
    e = np.unique(np.sort(e, axis=1), axis=0)
    inb = ((wp[:, 0] > b[0]) & (wp[:, 0] < b[1]) & (wp[:, 1] > b[2]) & (wp[:, 1] < b[3]) & (wp[:, 2] > b[4])
           & (wp[:, 2] < b[5]))
    # border: in-box vertices with a neighbour outside the box stay fixed
    out_nb = np.zeros(nw, bool)
    out_nb[e[:, 0][~inb[e[:, 1]]]] = True
    out_nb[e[:, 1][~inb[e[:, 0]]]] = True
    free = inb & ~out_nb
    start = wp.copy()
    for _ in range(a.iters):
        acc = np.zeros((nw, 3))
        cnt = np.zeros(nw)
        np.add.at(acc, e[:, 0], wp[e[:, 1]])
        np.add.at(acc, e[:, 1], wp[e[:, 0]])
        np.add.at(cnt, e[:, 0], 1)
        np.add.at(cnt, e[:, 1], 1)
        avg = acc / np.maximum(cnt, 1)[:, None]
        step = avg - wp
        outward = np.maximum((step * wn).sum(1), 0)          # only the component along the normal, outward
        wp[free] += (outward[:, None] * wn)[free]
    moved = np.linalg.norm(wp - start, axis=1)
    z[f'{k}_positions'] = wp[weld].astype(z[f'{k}_positions'].dtype)
    print(f'LOD{li}: {free.sum()} free vertices in the box, moved {np.sum(moved > 1e-5)}, '
          f'max {moved.max() * 1000:.1f} mm, mean of moved {moved[moved > 1e-5].mean() * 1000 if (moved > 1e-5).any() else 0:.1f} mm')
np.savez(a.out, **z)
print('WROTE', a.out)
