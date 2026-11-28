#!/usr/bin/env python3
"""Feature faces of a dumped part: open-boundary vertices, sharp fold edges (dihedral above a threshold), and the faces
touching them (one ring); prints shares per component. Library: feature_faces(d, angle_deg, rings) -> bool mask."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]


def edge_table(F):
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    fi = np.tile(np.arange(len(F)), 3)
    key = np.sort(e, 1)
    uniq, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    return uniq, inv.ravel(), cnt, fi


def feature_verts(V, F, angle_deg):
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-15)
    uniq, inv, cnt, fi = edge_table(F)
    border = np.zeros(len(V), bool)
    border[uniq[cnt == 1].ravel()] = True
    sharp = np.zeros(len(V), bool)
    order = np.argsort(inv, kind='stable')
    inv_s, fi_s = inv[order], fi[order]
    starts = np.searchsorted(inv_s, np.arange(len(uniq)))
    two = np.where(cnt == 2)[0]
    a, b = fi_s[starts[two]], fi_s[starts[two] + 1]
    dots = np.einsum('ij,ij->i', fn[a], fn[b])
    s = two[dots < np.cos(np.radians(angle_deg))]
    sharp[uniq[s].ravel()] = True
    return border, sharp


def grow(F, vmask, rings):
    fm = vmask[F].any(1)
    for _ in range(rings - 1):
        v = np.zeros(len(vmask), bool)
        v[F[fm].ravel()] = True
        fm = v[F].any(1)
    return fm


def feature_faces(d, angle_deg=70, rings=1, use_border=True):
    border, sharp = feature_verts(d['verts'], d['faces'], angle_deg)
    return grow(d['faces'], (border if use_border else 0) | sharp, rings)


if __name__ == '__main__':
    for part in sys.argv[1:]:
        d = dict(np.load(HERE / f'work/{part}.npz'))
        border, sharp = feature_verts(d['verts'], d['faces'], 70)
        for ang in (50, 70, 90):
            f = feature_faces(d, ang)
            fb = grow(d['faces'], border, 1)
            print(part, 'angle', ang, 'feature faces', int(f.sum()), 'of', len(f), 'border-only', int(fb.sum()),
                  'per comp', {int(c): f'{int(f[d["comp"] == c].sum())}/{int((d["comp"] == c).sum())}'
                               for c in np.unique(d['comp'])})
