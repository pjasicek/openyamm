#!/usr/bin/env python3
"""Crease normals for a part npz (the tier A hair cap). The Smart Topology cap has thin flaps and folds (braid band,
parting, lock edges) whose shared smooth normals average the two sides: a triangle facing the viewer gets corner
normals turned up to 150 degrees away, and the engine draws it near black (orchestrator review of capped_a2: black
slits and wedges at the crown and along the braid band).

Per LOD (outer surface): every triangle corner gets the area-weighted mean of the face normals of the triangles at
that (position-welded) vertex whose normal lies within --crease degrees of this triangle's normal (smooth across
gentle curvature, split at folds). Corners are then re-welded by position, UV, joints, weights and normal, so the
mesh only splits where a crease is. Positions, UVs and skin are unchanged.
Usage: fix_folds.py <in npz> <out npz> [--crease 60]"""
import argparse

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('out')
ap.add_argument('--crease', type=float, default=60.0)
a = ap.parse_args()
cos_c = np.cos(np.radians(a.crease))
z = dict(np.load(a.src))
for li in range(4):
    k = f'lod{li}_outer'
    if f'{k}_positions' not in z:
        continue
    p, t = z[f'{k}_positions'], z[f'{k}_triangles']
    fa = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    area = np.linalg.norm(fa, axis=1)
    fn = fa / np.maximum(area, 1e-12)[:, None]
    _, weld = np.unique(np.round(p / 1e-6).astype(np.int64), axis=0, return_inverse=True)
    weld = weld.reshape(-1)
    wt = weld[t]
    order = np.argsort(wt.reshape(-1), kind='stable')
    flat = wt.reshape(-1)[order]
    starts = np.searchsorted(flat, np.arange(weld.max() + 2))
    corner_n = np.zeros((len(t), 3, 3))
    for ti in range(len(t)):
        for c in range(3):
            v = wt[ti, c]
            inc = order[starts[v]:starts[v + 1]] // 3
            keep = inc[(fn[inc] @ fn[ti]) >= cos_c]
            s = (fa[keep]).sum(0)
            corner_n[ti, c] = s / max(np.linalg.norm(s), 1e-12)
    old = z[f'{k}_normals'][t]
    turned = np.degrees(np.arccos(np.clip((old * fn[:, None, :]).sum(2), -1, 1))).max(1)
    new_t = np.degrees(np.arccos(np.clip((corner_n * fn[:, None, :]).sum(2), -1, 1))).max(1)
    # per-corner attributes, then weld identical corners
    ci = t.reshape(-1)
    attrs = {at: z[f'{k}_{at}'][ci] for at in ('positions', 'uv', 'joints', 'weights')}
    attrs['normals'] = corner_n.reshape(-1, 3).astype(np.float32)
    keyarr = np.column_stack([ci, np.round(attrs['normals'] * 1e4).astype(np.int64)])
    _, first, inv = np.unique(keyarr, axis=0, return_index=True, return_inverse=True)
    for at, arr in attrs.items():
        z[f'{k}_{at}'] = arr[first].astype(z[f'{k}_{at}'].dtype)
    z[f'{k}_triangles'] = inv.reshape(-1).reshape(-1, 3).astype(z[f'{k}_triangles'].dtype)
    print(f'LOD{li}: tris {len(t)}, vertices {len(p)} -> {len(first)}; corners > 60 deg off their face: '
          f'{np.sum(turned > 60)} -> {np.sum(new_t > 60)}; max {turned.max():.0f} -> {new_t.max():.0f} deg')
np.savez(a.out, **z)
print('WROTE', a.out)
