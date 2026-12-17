#!/usr/bin/env python3
"""rob_prophet: cut the base's sun-ray crown (TIERS.md: the halo replaces it, as a separate attachment) from every
mesh of the base GLB: LOD0, LOD1-3 and the shadow copies. Pieces are position-welded connected parts.
- LOD0 (M174): the crown pieces found by crown_components.py (nine flat rays and the band over the skull, 1,110
  triangles; flat in z around the head's mid-plane), named by their bounding boxes in CROWN below.
- Other meshes: a piece is crown when at least 90 % of its vertices lie within 6 mm of the LOD0 crown's surface
  (sample points on its triangles) and at least 90 % lie no farther from the crown than from the kept LOD0 surface;
  then single triangles whose centre lies on the crown (< 5 mm) and off the kept surface (> 8 mm).
Unused vertices are dropped (compact attribute arrays), so the accessor bounds follow the cut.
Usage: cut_crown.py <in glb> <out glb>   (writes review/crown/cut_report.json)"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

# LOD0 crown pieces by bounding box (min, max), from review/crown/components_M174.json
CROWN = [
    ([-0.03, 1.505, -0.008], [0.016, 1.7, 0.017]),
    ([0.023, 1.48, -0.005], [0.1, 1.613, 0.015]),
    ([-0.111, 1.479, -0.005], [-0.038, 1.612, 0.016]),
    ([-0.086, 1.38, -0.01], [0.073, 1.516, 0.024]),
    ([-0.194, 1.444, -0.004], [-0.065, 1.51, 0.016]),
    ([0.049, 1.445, -0.004], [0.182, 1.509, 0.017]),
    ([-0.199, 1.405, -0.001], [-0.076, 1.447, 0.019]),
    ([0.063, 1.403, -0.001], [0.188, 1.447, 0.018]),
    ([-0.137, 1.366, 0.0], [-0.07, 1.412, 0.018]),
    ([0.058, 1.367, 0.001], [0.124, 1.411, 0.018]),
]


def pieces(pos, tri):
    key = np.round(pos, 5)
    _, weld = np.unique(key, axis=0, return_inverse=True)
    weld = weld.reshape(-1)
    parent = np.arange(weld.max() + 1)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for t in tri:
        a, b, c = (find(weld[v]) for v in t)
        parent[b] = a
        parent[find(c)] = a
    root = np.array([find(weld[t[0]]) for t in tri])
    _, comp = np.unique(root, return_inverse=True)
    return comp.reshape(-1)


def surface_points(pos, tri, n=6):
    """Points on every triangle (a barycentric grid), for distance tests."""
    pts = [pos[tri].mean(1)]
    for i in range(n + 1):
        for j in range(n + 1 - i):
            a, b = i / n, j / n
            pts.append(pos[tri[:, 0]] * a + pos[tri[:, 1]] * b + pos[tri[:, 2]] * (1 - a - b))
    return np.concatenate(pts)


src, dst = sys.argv[1:3]
g = Glb(src)
doc = g.doc
lod0 = next(i for i, m in enumerate(doc['meshes']) if m['name'] == 'M174')
pr0 = doc['meshes'][lod0]['primitives'][0]
p0 = g.accessor(pr0['attributes']['POSITION']).astype(float)
t0 = g.accessor(pr0['indices']).reshape(-1, 3)
c0 = pieces(p0, t0)
crown0 = np.zeros(len(t0), bool)
for k in range(c0.max() + 1):
    v = np.unique(t0[c0 == k])
    lo, hi = p0[v].min(0).round(3), p0[v].max(0).round(3)
    if any(np.allclose(lo, a, atol=0.002) and np.allclose(hi, b, atol=0.002) for a, b in CROWN):
        crown0 |= c0 == k
assert crown0.sum() == 1110, crown0.sum()
crown_tree = cKDTree(surface_points(p0, t0[crown0]))
keep_tree = cKDTree(surface_points(p0, t0[~crown0]))

report = {}
done = set()
masks = {}
# colour meshes first; a shadow copy (<name>_Shadow, same triangles, shrunk a few mm) takes its colour mesh's cut so
# the two keep the same triangle list (apply.py rebuilds shadows from the colour corners; v1 cut them on their own
# positions and LOD1/LOD2 shadows lost different triangles, 2026-12-11)
order = sorted(range(len(doc['meshes'])), key=lambda i: doc['meshes'][i]['name'].endswith('_Shadow'))
for mi in order:
    mesh = doc['meshes'][mi]
    for pi, pr in enumerate(mesh['primitives']):
        key = pr['indices']
        assert key not in done, 'shared index accessor'
        done.add(key)
        pos = g.accessor(pr['attributes']['POSITION']).astype(float)
        tri = g.accessor(pr['indices']).reshape(-1, 3)
        colour = masks.get((mesh['name'][:-len('_Shadow')], pi)) if mesh['name'].endswith('_Shadow') else None
        if colour is not None and len(colour) == len(tri):
            cut = colour.copy()
        else:
            comp = pieces(pos, tri)
            cut = np.zeros(len(tri), bool)
            for k in range(comp.max() + 1):
                v = np.unique(tri[comp == k])
                dc = crown_tree.query(pos[v])[0]
                dk = keep_tree.query(pos[v])[0]
                if (dc < 0.006).mean() >= 0.9 and (dc <= dk).mean() >= 0.9:
                    cut |= comp == k
            # second pass, single triangles (a reduced LOD can weld a ray stub to the skull): the centre lies on the
            # LOD0 crown (< 5 mm) and clearly off the kept LOD0 surface (> 8 mm)
            cen = pos[tri].mean(1)
            cut |= (crown_tree.query(cen)[0] < 0.005) & (keep_tree.query(cen)[0] > 0.008)
        masks[(mesh['name'], pi)] = cut
        kept = tri[~cut]
        used = np.unique(kept)
        remap = np.full(len(pos), -1, np.int64)
        remap[used] = np.arange(len(used))
        for name, ai in pr['attributes'].items():
            g.set_accessor(ai, g.accessor(ai)[used])
        g.set_accessor(pr['indices'], remap[kept].reshape(-1))
        report[f'{mesh["name"]}#{pi}'] = {'tris_before': int(len(tri)), 'tris_cut': int(cut.sum()),
                                         'verts_before': int(len(pos)), 'verts_after': int(len(used)),
                                         'top_before': round(float(pos[:, 1].max()), 3),
                                         'top_after': round(float(pos[used][:, 1].max()), 3)}
        print(mesh['name'], pi, report[f'{mesh["name"]}#{pi}'])
g.save(dst)
(HERE / 'review' / 'crown').mkdir(parents=True, exist_ok=True)
(HERE / 'review' / 'crown' / 'cut_report.json').write_text(json.dumps(report, indent=1))
print('WROTE', dst)
