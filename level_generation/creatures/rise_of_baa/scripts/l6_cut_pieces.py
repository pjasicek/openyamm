#!/usr/bin/env python3
"""Lane L6: cut LOD0 pieces (dump piece numbers from l6_head_shells.py, e.g. the devotee base's short-hair cap that
the bald scalp pokes through) from every mesh of a GLB: LOD0, the far LODs and the shadow copies. Same rules as
rob_prophet_claude/scripts/cut_crown.py:
- LOD0 (the dump's layout mesh): pieces whose vertices sit (>= 90 %) on the dump's vertices of the named pieces.
- Other meshes: a piece is cut when >= 90 % of its vertices lie within 6 mm of the cut LOD0 surface and >= 90 % lie
  no farther from it than from the kept LOD0 surface; then single triangles whose centre is < 5 mm from the cut
  surface and > 8 mm from the kept one.
Unused vertices are dropped (compacted attributes). Writes review/cut_pieces_report.json (env L6_CUT_REPORT: another path).
LOD0 may have several primitives (the 1K head set): the cut and kept surfaces are taken over all of them.
Usage: l6_cut_pieces.py <family> <in glb> <out glb> <piece> [<piece> ...]"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

CREATURES = Path(__file__).resolve().parents[2]
family, src, dst = sys.argv[1:4]
cut_ids = [int(x) for x in sys.argv[4:]]
HERE = CREATURES / f'rob_{family}_claude'
sys.path.insert(0, str(HERE / 'scripts'))
from glb import Glb  # noqa: E402


def pieces(pos, tri):
    _, weld = np.unique(np.round(pos, 5), axis=0, return_inverse=True)
    weld = weld.reshape(-1)
    wt = weld[tri]
    n = int(weld.max()) + 1
    rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
    cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
    _, lab = connected_components(sparse.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
    return lab[wt[:, 0]]


def surface_points(pos, tri, n=6):
    pts = [pos[tri].mean(1)]
    for i in range(n + 1):
        for j in range(n + 1 - i):
            a, b = i / n, j / n
            pts.append(pos[tri[:, 0]] * a + pos[tri[:, 1]] * b + pos[tri[:, 2]] * (1 - a - b))
    return np.concatenate(pts)


d = np.load(HERE / 'work' / 'lod0_before.npz', allow_pickle=True)
dl = pieces(d['pos'], d['tri'])
# the dump's piece numbers came from the dump's own weld; recompute with this script's weld and map by triangles
dump_tl = None
w = d['weld']
wt = w[d['tri']]
n = int(w.max()) + 1
rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
_, lab = connected_components(sparse.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
dump_tl = lab[wt[:, 0]]
cut_v = np.unique(d['tri'][np.isin(dump_tl, cut_ids)])
cut_tree_v = cKDTree(d['pos'][cut_v])
tex = json.loads((HERE / 'texpass.json').read_text())
lod0_names = set(tex['layout_meshes'])

g = Glb(src)
doc = g.gltf if hasattr(g, 'gltf') else g.doc
# LOD0 first: find the cut triangles there, build the reference surfaces
cut_surface = keep_surface = None
plan = []
for mi, mesh in enumerate(doc['meshes']):
    for pi, pr in enumerate(mesh['primitives']):
        plan.append((mi, pi, mesh['name'] in lod0_names))
plan.sort(key=lambda x: not x[2])
report = {}
done = set()
# LOD0 first, every primitive (with the 1K head set the LOD0 mesh has a body and a head primitive, l6_head_split.py;
# the cut pieces may sit in either): the cut and kept LOD0 surfaces over all of them
lod0_cut, cut_pts, keep_pts = {}, [], []
for mi, pi, is0 in plan:
    if not is0:
        continue
    pr = doc['meshes'][mi]['primitives'][pi]
    pos = np.asarray(g.accessor(pr['attributes']['POSITION']), float)
    tri = np.asarray(g.accessor(pr['indices'])).reshape(-1, 3)
    comp = pieces(pos, tri)
    cut = np.zeros(len(tri), bool)
    for k in range(comp.max() + 1):
        v = np.unique(tri[comp == k])
        if (cut_tree_v.query(pos[v])[0] < 5e-4).mean() >= 0.9:
            cut |= comp == k
    lod0_cut[(mi, pi)] = cut
    if cut.any():
        cut_pts.append(surface_points(pos, tri[cut]))
    if (~cut).any():
        keep_pts.append(surface_points(pos, tri[~cut]))
assert cut_pts, 'no LOD0 piece matched'
cut_surface = cKDTree(np.concatenate(cut_pts))
keep_surface = cKDTree(np.concatenate(keep_pts))
for mi, pi, is0 in plan:
    mesh = doc['meshes'][mi]
    pr = mesh['primitives'][pi]
    key = pr['indices']
    assert key not in done, 'shared index accessor'
    done.add(key)
    pos = np.asarray(g.accessor(pr['attributes']['POSITION']), float)
    tri = np.asarray(g.accessor(pr['indices'])).reshape(-1, 3)
    if is0:
        cut = lod0_cut[(mi, pi)]
    else:
        comp = pieces(pos, tri)
        cut = np.zeros(len(tri), bool)
        for k in range(comp.max() + 1):
            v = np.unique(tri[comp == k])
            dc = cut_surface.query(pos[v])[0]
            dk = keep_surface.query(pos[v])[0]
            if (dc < 0.006).mean() >= 0.9 and (dc <= dk).mean() >= 0.9:
                cut |= comp == k
        cen = pos[tri].mean(1)
        cut |= (cut_surface.query(cen)[0] < 0.005) & (keep_surface.query(cen)[0] > 0.008)
    kept = tri[~cut]
    used = np.unique(kept)
    remap = np.full(len(pos), -1, np.int64)
    remap[used] = np.arange(len(used))
    for name, ai in pr['attributes'].items():
        g.set_accessor(ai, np.asarray(g.accessor(ai))[used])
    g.set_accessor(pr['indices'], remap[kept].reshape(-1))
    report[f'{mesh["name"]}#{pi}'] = {'tris_before': int(len(tri)), 'tris_cut': int(cut.sum()),
                                     'verts_before': int(len(pos)), 'verts_after': int(len(used))}
    print(mesh['name'], pi, report[f'{mesh["name"]}#{pi}'])
g.save(dst)
import os  # noqa: E402
Path(os.environ.get('L6_CUT_REPORT', HERE / 'review' / 'cut_pieces_report.json')).write_text(json.dumps({'pieces': cut_ids, 'meshes': report}, indent=1))
print('WROTE', dst)
