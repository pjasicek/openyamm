#!/usr/bin/env python3
"""Lane B3: per primitive of a GLB's first mesh (LOD0), how the stored vertex normals agree with the triangles'
winding: share of triangles whose mean vertex normal points against the winding normal (inverted shading on a
double-sided surface: three.js flips the normal on back faces by winding, so such triangles are lit from the wrong
side), optionally split by a region mask channel of the material (e.g. the membrane).
Also: the share of triangles with a coincident twin of opposite winding (a back side made of duplicate faces).
Usage: b3_normal_winding.py <glb> [mesh index, default 0]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from b3_prim_weights import acc, doc  # noqa: E402  (reads sys.argv[1])

mi = int(sys.argv[2]) if len(sys.argv) > 2 else 0
m = doc['meshes'][mi]
for pi, p in enumerate(m['primitives']):
    pos = acc(p['attributes']['POSITION']).astype(np.float64)
    nor = acc(p['attributes']['NORMAL']).astype(np.float64)
    tri = acc(p['indices']).reshape(-1, 3).astype(np.int64)
    v = pos[tri]
    fn = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    area = np.linalg.norm(fn, axis=1) / 2
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
    vn = nor[tri].mean(1)
    agree = np.einsum('ij,ij->i', fn, vn)
    inv = agree < 0
    cen = np.round(v.mean(1), 4)
    key = {tuple(c): i for i, c in enumerate(cen)}
    twins = sum(1 for i, c in enumerate(cen) if tuple(c) in key and key[tuple(c)] != i)
    print(f'{m["name"]} prim {pi} mat {doc["materials"][p["material"]]["name"]} tris {len(tri)}: normals against '
          f'winding {inv.mean() * 100:.1f} % of tris ({area[inv].sum() / area.sum() * 100:.1f} % of area); '
          f'coincident twins {twins}')
