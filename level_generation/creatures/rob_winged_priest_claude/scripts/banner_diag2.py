#!/usr/bin/env python3
"""Banner chain points against the body's back surface at one key: per banner bone origin (and chain end) its
position in Socket_Back's rest frame and its clearance (body back-surface z minus point z; negative = inside), and the
banner vertices most inside with their skin weights; with the keys file of banner_add.py also the simulated chain
points of the left banner at the nearest key. Usage: banner_diag2.py <glb> <clip> <time> [sim keys npz]"""
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

CELL, X0, X1, Y0, Y1 = 0.03, -0.9, 0.9, -0.3, 2.3
g = Glb(Path(sys.argv[1]))
m = Model(g)
clip, t = sys.argv[2], float(sys.argv[3])
names = [n.get('name') for n in g.json['nodes']]
jn = [names[j] for j in m.joints]
sbi = names.index('Socket_Back')
W_rest = m.world({})[sbi]
W = m.world(m.sample(clip, t))
posed = m.skinned_positions(W)
S = W[sbi] @ np.linalg.inv(W_rest)
Si = np.linalg.inv(S)
loc = lambda P: P @ Si[:3, :3].T + Si[:3, 3]
qb, qn = loc(posed[0][0]), loc(posed[1][0])
nx, ny = int((X1 - X0) / CELL) + 1, int((Y1 - Y0) / CELL) + 1
f = np.full((nx, ny), np.inf)
ix = np.clip(((qb[:, 0] - X0) / CELL).astype(int), 0, nx - 1)
iy = np.clip(((qb[:, 1] - Y0) / CELL).astype(int), 0, ny - 1)
np.minimum.at(f, (ix, iy), qb[:, 2])
f = ndimage.minimum_filter(f, size=3, mode='nearest')
look = lambda q: f[np.clip(((q[..., 0] - X0) / CELL).astype(int), 0, nx - 1),
                   np.clip(((q[..., 1] - Y0) / CELL).astype(int), 0, ny - 1)]
for i, n in enumerate(names):
    if n and n.startswith('Banner_L'):
        p = loc(W[i][:3, 3][None])[0]
        print(f'{n:13s} {np.round(p, 3)} clearance {float(look(p[None])[0] - p[2]) * 100:6.1f} cm')
d = qn[:, 2] - look(qn)
pr = m.primitives[1]
for vi in np.argsort(-d)[:6]:
    js = [(jn[pr['joints'][vi][k]], round(float(pr['weights'][vi][k]), 2)) for k in range(4) if pr['weights'][vi][k] > 0]
    print('inside', round(float(d[vi]) * 100, 1), 'cm rest', np.round(pr['positions'][vi], 3), 'now', np.round(qn[vi], 3), js)
if len(sys.argv) > 4:
    K = np.load(sys.argv[4])[clip]
    ki = int(np.argmin(np.abs(np.array(m.clip_times(clip)) - t)))
    for c in range(K.shape[2]):
        for k in range(K.shape[3]):
            p = K[ki, 0, c, k]
            node = names.index(f'Banner_L{c}_{min(k, K.shape[3] - 2)}')
            if k < K.shape[3] - 1:
                q = loc(W[node][:3, 3][None])[0]
            else:
                pass
                q = None
            print(f'sim L{c} p{k} {np.round(p, 3)} clearance {float(look(p[None])[0] - p[2]) * 100:6.1f}'
                  + ('' if q is None else f'  bone {np.round(q, 3)}'))
