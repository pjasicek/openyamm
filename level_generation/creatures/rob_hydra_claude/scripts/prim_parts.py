"""Read only: connected parts (shared vertex index) of a GLB mesh's primitives, with bounds and triangle counts, and
the joints that carry them, to place add_region.py bounds boxes.

    prim_parts.py <model.glb> [mesh index, default 0] [min triangles, default 50]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
import add_region as ar  # noqa: E402
import xeen_tiers as xt  # noqa: E402

doc, binary = xt.read(sys.argv[1])
mesh_i = int(sys.argv[2]) if len(sys.argv) > 2 else 0
min_tris = int(sys.argv[3]) if len(sys.argv) > 3 else 50
skin = doc['skins'][0]
names = [doc['nodes'][j].get('name', str(j)) for j in skin['joints']]
for pi, prim in enumerate(doc['meshes'][mesh_i]['primitives']):
    pos = ar.accessor(doc, binary, prim['attributes']['POSITION'])
    tri = ar.accessor(doc, binary, prim['indices']).reshape(-1, 3).astype(np.int64)
    joints = ar.accessor(doc, binary, prim['attributes']['JOINTS_0']) if 'JOINTS_0' in prim['attributes'] else None
    weights = ar.accessor(doc, binary, prim['attributes']['WEIGHTS_0']) if 'WEIGHTS_0' in prim['attributes'] else None
    # union-find over welded positions (vertices split at UV seams share a position)
    key = np.round(pos, 4)
    _, weld = np.unique(key, axis=0, return_inverse=True)
    weld = weld.ravel()
    parent = np.arange(weld.max() + 1)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for t in weld[tri]:
        ra, rb, rc = find(t[0]), find(t[1]), find(t[2])
        parent[rb] = ra
        parent[find(rc)] = ra
    roots = np.array([find(weld[t[0]]) for t in tri])
    print(f'prim {pi}: {len(tri)} triangles, bounds {pos.min(0).round(2)} {pos.max(0).round(2)}')
    for r in np.unique(roots):
        sel = tri[roots == r]
        if len(sel) < min_tris:
            continue
        v = np.unique(sel)
        p = pos[v]
        top = ''
        if joints is not None:
            w = np.zeros(len(names))
            np.add.at(w, joints[v].astype(int).ravel(), weights[v].astype(np.float64).ravel())
            top = ', '.join(f'{names[j]} {w[j] / w.sum():.2f}' for j in np.argsort(-w)[:3])
        print(f'  part {len(sel):5d} tris  min {p.min(0).round(2)} max {p.max(0).round(2)}  {top}')
