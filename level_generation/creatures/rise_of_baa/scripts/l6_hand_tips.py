#!/usr/bin/env python3
"""Lane L6 (servant grip): fingertips of a mitten-weighted hand by geodesics. On the largest small-triangle connected
part of the hand-weighted skin (l6_hand_parts.py; the sleeve flaps are the other part), the geodesic distance (mesh
edges, welded) from the wrist ring (the part's vertices nearest the hand joint along fwd); tips are vertices that
are the farthest within --nbhd cm geodesically. Prints the tips in (acr, fwd, pal) cm and their geodesic distances,
and writes a debug PNG (three projections; colour = geodesic distance, tips marked) if an out path is given.
Usage: l6_hand_tips.py <body glb> <side L|R> [out png] [--nbhd 2.5]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

args = [a for a in sys.argv[1:] if not a.startswith('--')]
nbhd = float(sys.argv[sys.argv.index('--nbhd') + 1]) / 100 if '--nbhd' in sys.argv else 0.025
if '--nbhd' in sys.argv:
    args.remove(sys.argv[sys.argv.index('--nbhd') + 1])
g = Glb(args[0])
s = args[1]
out = args[2] if len(args) > 2 else None
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
jn = [names[j] for j in m.joints]
bind = np.linalg.inv(m.inverse_binds.astype(float))
head = lambda n: bind[jn.index(n)][:3, 3]  # noqa: E731
H = head(f'B_{s}_Hand')
mcp = np.array([head(f'B_{s}_Finger{i}') for i in (1, 2, 3, 4)])
kn = mcp.mean(0)
fwd = (kn - H) / np.linalg.norm(kn - H)
acr = mcp[0] - mcp[3]
acr -= fwd * (acr @ fwd)
acr /= np.linalg.norm(acr)
pal = -np.cross(acr, fwd)
p = next(pr for pr in m.primitives if pr['skinned'])
hj = jn.index(f'B_{s}_Hand')
w = np.where(p['joints'] == hj, p['weights'], 0).sum(1)
X = p['positions']
key = np.round(X / 1e-4).astype(np.int64)
_, inv = np.unique(key, axis=0, return_inverse=True)
inv = inv.ravel()
nU = inv.max() + 1
UX = np.zeros((nU, 3))
UX[inv] = X
T = inv[p['triangles'][(w[p['triangles']] > 0).all(1)]]
area = 0.5 * np.linalg.norm(np.cross(UX[T[:, 1]] - UX[T[:, 0]], UX[T[:, 2]] - UX[T[:, 0]]), axis=1)
e = np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]
A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(nU, nU))
n, lab = connected_components(A, directed=False)
best = None
for c in set(lab[T[:, 0]]):
    tm = lab[T[:, 0]] == c
    if best is None or area[tm].mean() < best[1]:
        best = (c, area[tm].mean())
part = lab == best[0]
T = T[part[T[:, 0]]]
e = np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]
d = np.linalg.norm(UX[e[:, 0]] - UX[e[:, 1]], axis=1)
G = coo_matrix((d, (e[:, 0], e[:, 1])), shape=(nU, nU)).tocsr()
G = G.maximum(G.T)
L = np.c_[(UX - H) @ acr, (UX - H) @ fwd, (UX - H) @ pal]
vid = np.flatnonzero(part)
wrist = vid[L[vid, 1] < L[vid, 1].min() + 0.01]
D = dijkstra(G, indices=wrist, min_only=True)
nb = dijkstra(G, indices=vid, limit=nbhd)
tips = []
for k, v in enumerate(vid):
    close = np.isfinite(nb[k])
    if D[v] >= D[close].max() - 1e-9 and D[v] > 0.06:
        tips.append(v)
print('part verts', len(vid), 'wrist ring', len(wrist), 'max geodesic cm', round(float(D[vid].max() * 100), 1))
for v in sorted(tips, key=lambda v: L[v, 0]):
    print(f'  tip {v:5d} (acr, fwd, pal) cm {np.round(L[v] * 100, 1)} geodesic {D[v] * 100:5.1f} bind {",".join(f"{x:.4f}" for x in UX[v])}')
if out:
    S = 420
    views = [('acr-fwd (from pal)', 0, 1), ('pal-fwd (side)', 2, 1), ('acr-pal (from tips)', 0, 2)]
    im = Image.new('RGB', (S * 3, S + 20), (30, 30, 30))
    dr = ImageDraw.Draw(im)
    lo, hi = L[vid].min(0), L[vid].max(0)
    span = (hi - lo).max() * 1.1
    for k, (title, a, b) in enumerate(views):
        cx, cy = (lo[a] + hi[a]) / 2, (lo[b] + hi[b]) / 2
        P = lambda v: (k * S + S / 2 + (L[v, a] - cx) / span * S, 20 + S / 2 - (L[v, b] - cy) / span * S)  # noqa: E731
        for t in T:
            dr.polygon([P(t[0]), P(t[1]), P(t[2])], outline=(90, 90, 90))
        for v in vid:
            c = int(255 * D[v] / D[vid].max())
            x, y = P(v)
            dr.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(c, 80, 255 - c))
        for v in tips:
            x, y = P(v)
            dr.ellipse([x - 5, y - 5, x + 5, y + 5], outline=(255, 255, 0))
        for nm in jn:
            if nm.startswith(f'B_{s}_Finger'):
                q = np.array([(head(nm) - H) @ acr, (head(nm) - H) @ fwd, (head(nm) - H) @ pal])
                x, y = k * S + S / 2 + (q[a] - cx) / span * S, 20 + S / 2 - (q[b] - cy) / span * S
                dr.rectangle([x - 2, y - 2, x + 2, y + 2], fill=(255, 0, 255) if '0' in nm[len(f'B_{s}_Finger'):][:1] else (255, 40, 40))
        dr.text((k * S + 6, 4), title, fill=(255, 255, 0))
    im.save(out)
    print('wrote', out)
