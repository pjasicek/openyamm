#!/usr/bin/env python3
"""Rest-pose loss per small source piece (teeth, tongue): for every source vertex of a piece, the distance to the
candidate surface of the same group (closest point over the 24 nearest candidate triangles); prints the worst pieces
and the share of teeth whose tip moved more than 2 mm. Usage: piece_err.py <tag> [visible]  (work/mesh_r<tag>.npz; visible: only vertices of faces not buried, hidden_faces.py)"""
import sys, collections
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, __import__('os').path.dirname(__file__))
from group_weights import closest_on_triangles  # noqa: E402


tag = sys.argv[1]
s = np.load('work/mesh_in.npz'); sv, sf = s['verts'], s['faces']
sg = np.load('work/groups.npy'); piece = np.load('work/face_piece.npy'); kind = np.load('work/regions.npz')['kind']
c = np.load(f'work/mesh_r{tag}.npz'); cv, cf, cg = c['verts'], c['faces'], c['group']
rows = []
VISIBLE = len(sys.argv) > 2 and sys.argv[2] == 'visible'
hidden = np.load('work/hidden.npy')
for p in np.unique(piece[np.isin(kind, ['teeth', 'tongue'])]):
    fids = np.flatnonzero(piece == p); g = sg[fids[0]]
    vis = fids[~hidden[fids]] if VISIBLE else fids
    if not len(vis):
        continue
    vid = np.unique(sf[vis]); pts = sv[vid]
    cids = np.flatnonzero(cg == g); tree = cKDTree(cv[cf[cids]].mean(1)); k = min(24, len(cids))
    _, near = tree.query(pts, k); near = near.reshape(len(pts), -1); best = np.full(len(pts), np.inf)
    for j in range(near.shape[1]):
        tri = cf[cids[near[:, j]]]
        b = closest_on_triangles(pts, cv[tri[:, 0]], cv[tri[:, 1]], cv[tri[:, 2]])
        best = np.minimum(best, np.linalg.norm((b[:, :, None] * cv[tri]).sum(1) - pts, axis=1))
    ext = np.linalg.norm(pts.max(0) - pts.min(0))
    rows.append((best.max() * 1000, p, g, len(fids), ext * 1000, pts.mean(0)))
rows.sort(key=lambda r: -r[0])
for r in rows[:12]:
    print(f'piece {r[1]} group {r[2]} faces {r[3]} size {r[4]:.1f} mm  worst loss {r[0]:.2f} mm  at {r[5].round(3)}')
print('pieces', len(rows), 'loss > 2 mm', sum(r[0] > 2 for r in rows), '> 1 mm', sum(r[0] > 1 for r in rows))
