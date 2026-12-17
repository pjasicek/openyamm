#!/usr/bin/env python3
"""Probe (coordinator 2026-12-11, cloak on tiers A/B): connected components of the body primitive of every mesh
(welded by position), size, bind-pose bounds and dominant joints; then, for the largest non-body candidates, whether
the body under them is closed: rays from the body's vertical axis outward at heights over the torso and upper arms
(every 10 deg), first hit on a non-cloak component vs only cloak hits.
Usage: cloak_probe.py <glb> [cloak component ids for the ray test, comma-separated]"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

g = Glb(sys.argv[1])
doc = g.doc
names = [n.get('name') for n in doc['nodes']]
jn = [names[j] for j in doc['skins'][0]['joints']]


def components(P, T):
    key = np.round(P / 1e-5).astype(np.int64)
    _, weld = np.unique(key, axis=0, return_inverse=True)
    weld = weld.reshape(-1)
    n = weld.max() + 1
    a = np.r_[weld[T[:, 0]], weld[T[:, 1]], weld[T[:, 2]]]
    b = np.r_[weld[T[:, 1]], weld[T[:, 2]], weld[T[:, 0]]]
    _, lab = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n)), directed=False)
    return lab[weld]


for mi, m in enumerate(doc['meshes']):
    pr = m['primitives'][0]
    P = g.accessor(pr['attributes']['POSITION']).astype(float)
    T = g.accessor(pr['indices']).reshape(-1, 3)
    J = g.accessor(pr['attributes']['JOINTS_0'])
    W = g.accessor(pr['attributes']['WEIGHTS_0']).astype(float)
    dom = J[np.arange(len(J)), np.argmax(W, 1)]
    lab = components(P, T)
    tl = lab[T[:, 0]]
    cnt = Counter(tl.tolist())
    print(f'== mesh {mi} {m["name"]} prim 0: {len(T)} tris, {len(cnt)} components')
    for c, n in cnt.most_common(40):
        v = np.unique(T[tl == c])
        lo, hi = P[v].min(0), P[v].max(0)
        top = Counter(jn[j] for j in dom[v]).most_common(3)
        print(f'  comp {c}: {n} tris, x {lo[0]:.2f}..{hi[0]:.2f} y {lo[1]:.2f}..{hi[1]:.2f} z {lo[2]:.2f}..{hi[2]:.2f} '
              f'joints {[(a, b) for a, b in top]}')
    if mi > 0:
        continue
    if len(sys.argv) < 3:
        break
    cloak = set(int(x) for x in sys.argv[2].split(','))
    is_cloak = np.isin(tl, list(cloak))
    A, B, C = (P[T[:, k]] for k in range(3))
    e1, e2 = B - A, C - A
    body_v = np.unique(T[~is_cloak])
    cx, cz = np.median(P[body_v, 0]), np.median(P[body_v, 2])
    ylo, yhi = 0.95, 1.55
    rows = []
    for y in np.arange(ylo, yhi, 0.05):
        miss = []
        for ang in range(0, 360, 10):
            d = np.array([np.cos(np.radians(ang)), 0.0, np.sin(np.radians(ang))])
            o = np.array([cx, y, cz])
            pv = np.cross(d, e2)
            det = (e1 * pv).sum(1)
            ok = np.abs(det) > 1e-12
            inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
            tv = o - A
            u = (tv * pv).sum(1) * inv
            qv = np.cross(tv, e1)
            vv = (qv * d).sum(1) * inv
            t = (e2 * qv).sum(1) * inv
            hit = ok & (u >= 0) & (vv >= 0) & (u + vv <= 1) & (t > 0)
            if not hit.any():
                miss.append(f'{ang}:none')
                continue
            first = np.flatnonzero(hit)[np.argmin(t[hit])]
            if is_cloak[first]:
                miss.append(f'{ang}:cloak@{t[first]:.3f}')
        rows.append((round(y, 2), miss))
        print(f'  y {y:.2f}: rays whose first hit is cloak or nothing: {len(miss)}/36 {miss[:8]}')
