#!/usr/bin/env python3
"""rob_dragon T2R (lane B3): which membrane layer lies physically on top. For every wings triangle marked upper in
work/wings_layer.npz (normal on the dorsal side, +y in bind pose), the nearest triangle of the other layer: the share
whose other-layer neighbour lies along the upper triangle's own normal (then the "upper"-facing layer sits beneath the
other one: the shell's normals point inward, and from above one sees the layer marked underside).
Usage: wing_stack.py"""
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
lay = np.load(HERE / 'work' / 'uv_wings1.npz')
xyz = lay['xyz']
up = np.load(HERE / 'work' / 'wings_layer.npz')['upper']
assert len(up) == len(xyz), (len(up), len(xyz))
c = xyz.mean(1)
n = np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0])
n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
for name, a, b in (('upper', up, ~up), ('underside', ~up, up)):
    tree = cKDTree(c[b])
    dist, idx = tree.query(c[a])
    near = dist < 0.03
    d = np.einsum('ij,ij->i', c[b][idx] - c[a], n[a])
    print(f'{name}: {a.sum()} tris, {near.mean() * 100:.0f} % with the other layer within 3 cm; of those, the other '
          f'layer along this layer\'s normal: {(d[near] > 0).mean() * 100:.0f} %, median gap {np.median(np.abs(d[near])) * 1000:.1f} mm')
