#!/usr/bin/env python3
"""Lane B3 (T2R prep): per LOD0 colour primitive of a GLB, whether membranes are two-sided by geometry (triangles whose
three corner positions repeat in another triangle, i.e. a back copy), welded piece count and small pieces, material
doubleSided flags, and the share of area on pieces under 8 triangles. Decides texpass.json weld_split_normals.
Usage: b3_sheet_probe.py <glb> [mesh name ...]"""
import sys
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'rob_prophet_claude' / 'scripts'))
from glb import Glb  # noqa: E402

g = Glb(sys.argv[1])
doc = g.doc
names = sys.argv[2:]
lod_children = {c for m in doc['meshes'] for c in m.get('extras', {}).get('openyamm_lods', [])
                + m.get('extras', {}).get('openyamm_shadow_lods', [])}
for mi, m in enumerate(doc['meshes']):
    if names and m['name'] not in names:
        continue
    if not names and mi in lod_children:
        continue
    for pi, pr in enumerate(m['primitives']):
        p = g.accessor(pr['attributes']['POSITION']).astype(np.float64)
        f = g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64)
        key = np.round(p, 6)
        _, weld = np.unique(key, axis=0, return_inverse=True)
        weld = weld.ravel()
        wt = weld[f]
        tkey = np.sort(wt, 1)
        _, inv, cnt = np.unique(tkey, axis=0, return_inverse=True, return_counts=True)
        dup = cnt[inv.ravel()] > 1
        n = int(weld.max()) + 1
        rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
        cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
        k, lab = connected_components(sparse.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)),
                                      directed=False)
        tl = lab[wt[:, 0]]
        pc = np.bincount(tl, minlength=k)
        area = np.linalg.norm(np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]), axis=1) / 2
        small = pc[tl] < 8
        mat = doc['materials'][pr['material']]
        print(f"{m['name']}#{pi} mat {mat.get('name')} doubleSided={mat.get('doubleSided', False)}: tris {len(f)}, "
              f"back-copy tris {dup.sum()} ({area[dup].sum() / area.sum():.1%} area), pieces {k}, "
              f"pieces<8 tris {(pc < 8).sum()} ({area[small].sum() / area.sum():.2%} area)")
