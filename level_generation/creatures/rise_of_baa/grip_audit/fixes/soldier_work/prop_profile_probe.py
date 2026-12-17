#!/usr/bin/env python3
"""Grip fixes, soldier: the props' make-up (nodes, primitives, triangles) and how the support solver's radius profile
sees them: vertex-only bins that stay empty, and an angular profile from points sampled on the triangles.
Usage: prop_profile_probe.py <prop glb> ..."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'claude_shared' / 'floor'))
from glb_pose import Glb  # noqa: E402

for p in sys.argv[1:]:
    g = Glb(p)
    print(p)
    for i, nd in enumerate(g.json['nodes']):
        if 'mesh' in nd:
            prims = g.json['meshes'][nd['mesh']]['primitives']
            print(f'  node {i} {nd.get("name")} mesh {nd["mesh"]} prims {len(prims)} '
                  f'verts {[g.json["accessors"][pr["attributes"]["POSITION"]]["count"] for pr in prims]} '
                  f'tris {[g.json["accessors"][pr["indices"]]["count"] // 3 for pr in prims]} '
                  f't {nd.get("translation")} r {nd.get("rotation")} s {nd.get("scale")}')
    pr = g.json['meshes'][g.json['nodes'][0]['mesh']]['primitives'][0]
    P = g.accessor(pr['attributes']['POSITION']).astype(float)
    I = g.accessor(pr['indices']).astype(int).reshape(-1, 3)
    c = P.mean(0)
    u = np.linalg.eigh(np.cov((P - c).T))[1][:, -1]
    s = (P - c) @ u
    r = np.linalg.norm((P - c) - np.outer(s, u), axis=1)
    edges = np.arange(s.min(), s.max() + 0.02, 0.02)
    prof = np.zeros(len(edges))
    np.maximum.at(prof, np.clip(((s - edges[0]) / 0.02).astype(int), 0, len(edges) - 1), r)
    dil = np.maximum(prof, np.maximum(np.r_[prof[1:], 0.0], np.r_[0.0, prof[:-1]]))
    print(f'  length {s.max() - s.min():.3f} m, bins {len(edges)}, empty {int((prof == 0).sum())}, empty after '
          f'dilation {int((dil == 0).sum())}; longest edge '
          f'{max(np.linalg.norm(P[I[:, a]] - P[I[:, b]], axis=1).max() for a, b in ((0, 1), (1, 2), (2, 0))):.3f} m')
    big = np.where(dil > 0.03)[0]
    if len(big):
        print(f'  radius over 3 cm in s {edges[big[0]]:+.3f} .. {edges[big[-1]]:+.3f}, max {dil.max() * 100:.1f} cm')
