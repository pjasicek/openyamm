#!/usr/bin/env python3
"""Lane L6 grip fixes: which finger/thumb skin lies inside the held prop (review-viewer GLB, the prop merged rigid on
its joint) at a clip time: per finger segment (dominant joint) the vertex count inside and the deepest depth, by two
tests: nearest prop surface sample's normal (as l6_socket_sweep.py) and ray parity (a ray along +x, +y and +z through
the prop's triangles; inside when all three cross an odd number of times; depth = exact distance to the triangles).
Optional socket offset in hand-local metres. Usage: l6_inside_detail.py <viewer glb> <hand> <prop> <finger> <clip> <t>
[dx,dy,dz]"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from l6_grip_measure import GripMeasure, BARY  # noqa: E402

glb, hand, prop, finger, clip, t = sys.argv[1:7]
gm = GripMeasure(glb, hand=hand, prop=prop, finger=finger)
if len(sys.argv) > 7:
    t0 = np.array(gm.g.json['nodes'][gm.ni[prop]].get('translation', [0, 0, 0]), float)
    gm.over = {gm.ni[prop]: {'translation': t0 + np.array([float(x) for x in sys.argv[7].split(',')])}}
P, W = gm.posed(clip, float(t))
TRI = gm.PROP_TRI
pts = (P[TRI][:, None, :, :] * BARY[None, :, :, None]).sum(2).reshape(-1, 3)
n = np.cross(P[TRI[:, 1]] - P[TRI[:, 0]], P[TRI[:, 2]] - P[TRI[:, 0]])
n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
nr = np.repeat(n, len(BARY), axis=0)
ids = np.concatenate([gm.fing[f] for f in range(5)])
X = P[ids]
d, k = cKDTree(pts).query(X)
s = np.einsum('ij,ij->i', X - pts[k], nr[k])
in_n = (s < 0) & (d < 0.015)


def parity(X, axis):
    A, B, C = P[TRI[:, 0]], P[TRI[:, 1]], P[TRI[:, 2]]
    o = [a for a in range(3) if a != axis]
    cnt = np.zeros(len(X), int)
    for i, x in enumerate(X):
        # 2D point in triangle on the plane normal to axis, then hit beyond x along +axis
        a, b, c = A[:, o], B[:, o], C[:, o]
        p = x[o]
        den = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
        ok = np.abs(den) > 1e-14
        w0 = np.where(ok, ((b[:, 1] - c[:, 1]) * (p[0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (p[1] - c[:, 1])) / np.where(ok, den, 1), -1)
        w1 = np.where(ok, ((c[:, 1] - a[:, 1]) * (p[0] - c[:, 0]) + (a[:, 0] - c[:, 0]) * (p[1] - c[:, 1])) / np.where(ok, den, 1), -1)
        w2 = 1 - w0 - w1
        hit = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        z = w0 * A[:, axis] + w1 * B[:, axis] + w2 * C[:, axis]
        cnt[i] = int(np.sum(hit & (z > x[axis])))
    return cnt % 2 == 1


def tri_dist(x):
    """Exact distance from x to the nearest prop triangle (closest point on each triangle, Ericson's regions)."""
    A, B, C = P[TRI[:, 0]], P[TRI[:, 1]], P[TRI[:, 2]]
    ab, ac, ap_ = B - A, C - A, x - A
    d1, d2 = (ab * ap_).sum(1), (ac * ap_).sum(1)
    bp = x - B
    d3, d4 = (ab * bp).sum(1), (ac * bp).sum(1)
    cp = x - C
    d5, d6 = (ab * cp).sum(1), (ac * cp).sum(1)
    va = d3 * d6 - d5 * d4
    vb = d5 * d2 - d1 * d6
    vc = d1 * d4 - d3 * d2
    den = np.where(np.abs(va + vb + vc) > 1e-18, va + vb + vc, 1e-18)
    v = vb / den
    w = vc / den
    Q = A + ab * v[:, None] + ac * w[:, None]
    e_ab = (vc <= 0) & (d1 >= 0) & (d3 <= 0)
    t = np.clip(d1 / np.where(d1 - d3 != 0, d1 - d3, 1), 0, 1)
    Q = np.where(e_ab[:, None], A + ab * t[:, None], Q)
    e_ac = (vb <= 0) & (d2 >= 0) & (d6 <= 0)
    t = np.clip(d2 / np.where(d2 - d6 != 0, d2 - d6, 1), 0, 1)
    Q = np.where(e_ac[:, None], A + ac * t[:, None], Q)
    e_bc = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0)
    t = np.clip((d4 - d3) / np.where((d4 - d3) + (d5 - d6) != 0, (d4 - d3) + (d5 - d6), 1), 0, 1)
    Q = np.where(e_bc[:, None], B + (C - B) * t[:, None], Q)
    Q = np.where(((d1 <= 0) & (d2 <= 0))[:, None], A, Q)
    Q = np.where(((d3 >= 0) & (d4 <= d3))[:, None], B, Q)
    Q = np.where(((d6 >= 0) & (d5 <= d6))[:, None], C, Q)
    return float(np.linalg.norm(Q - x, axis=1).min())


near = d < 0.03
in_p = np.zeros(len(X), bool)
if near.any():
    in_p[near] = parity(X[near], 0) & parity(X[near], 1) & parity(X[near], 2)
# the parity column's depth is the exact distance to the prop's triangles (the sample distance d overstates it on a
# low-poly shaft, whose long triangles have their samples centimetres apart)
for i in np.flatnonzero(in_p):
    d[i] = tri_dist(X[i])
names = gm.dname[ids]
for nm in sorted(set(names)):
    k_ = names == nm
    print(f'{nm:18s} normal-test inside {int((in_n & k_).sum()):3d} deepest {d[in_n & k_].max() * 1000 if (in_n & k_).any() else 0:5.1f} mm'
          f' | parity inside {int((in_p & k_).sum()):3d} deepest {d[in_p & k_].max() * 1000 if (in_p & k_).any() else 0:5.1f} mm')
