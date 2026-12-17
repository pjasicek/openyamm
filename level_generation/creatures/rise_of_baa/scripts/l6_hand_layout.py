#!/usr/bin/env python3
"""Lane L6 (servant grip): where a mitten-weighted hand's fingers and thumb are in bind space. Hand frame: origin the
hand joint, fwd = hand -> finger-root (MCP 1-4) centroid, acr = little -> index MCP (orthogonalised), pal = mesh
curl side (the side the fingers' skin beyond the MCPs leans to). Prints the finger and thumb joint heads in
(acr, fwd, pal) cm, and for LOD0 hand vertices (> 0.5 on B_<s>_Hand, within --radius) histograms of acr in 5 mm bins
for depth bands of fwd, plus the vertices near the thumb chain.
Usage: l6_hand_layout.py <body glb> <side L|R> [--radius 0.16]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

g = Glb(sys.argv[1])
s = sys.argv[2]
radius = float(sys.argv[sys.argv.index('--radius') + 1]) if '--radius' in sys.argv else 0.16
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
pal = np.cross(acr, fwd)
p = next(pr for pr in m.primitives if pr['skinned'])
hj = jn.index(f'B_{s}_Hand')
w = np.where(p['joints'] == hj, p['weights'], 0).sum(1)
X = p['positions']
sel = (w > 0.5) & (np.linalg.norm(X - H, axis=1) < radius)
L = np.c_[(X - H) @ acr, (X - H) @ fwd, (X - H) @ pal]
beyond = sel & (L[:, 1] > (kn - H) @ fwd)
if L[beyond, 2].mean() < 0:
    pal = -pal
    L[:, 2] *= -1
print('pal = mesh curl side; bind frame axes acr', acr.round(3), 'fwd', fwd.round(3), 'pal', pal.round(3))
C = lambda v: np.round(np.r_[(v - H) @ acr, (v - H) @ fwd, (v - H) @ pal] * 100, 2)  # noqa: E731
for n in jn:
    if n.startswith(f'B_{s}_Finger'):
        print(f'  {n:16s} head (acr, fwd, pal) cm', C(head(n)))
edges = np.arange(-6, 9.01, 0.5)
print('acr bins cm', ' '.join(f'{e:5.1f}' for e in edges[:-1]))
for lo in np.arange(4, 16, 1.0):
    b = sel & (L[:, 1] * 100 >= lo) & (L[:, 1] * 100 < lo + 1)
    h = np.histogram(L[b, 0] * 100, edges)[0]
    pm = L[b, 2].mean() * 100 if b.any() else 0
    print(f'fwd {lo:4.1f}-{lo + 1:4.1f} n{int(b.sum()):4d} pal {pm:5.1f}', ' '.join(f'{x:5d}' if x else '    .' for x in h))
print('vertices with fwd < 4 cm:', int((sel & (L[:, 1] < 0.04)).sum()))
for lo in np.arange(-6, 9, 1.0):
    b = sel & (L[:, 0] * 100 >= lo) & (L[:, 0] * 100 < lo + 1)
    if b.any():
        print(f'acr {lo:4.1f}: n {int(b.sum()):3d} fwd {L[b, 1].min() * 100:5.1f}..{L[b, 1].max() * 100:5.1f} pal '
              f'{L[b, 2].min() * 100:5.1f}..{L[b, 2].max() * 100:5.1f}')
