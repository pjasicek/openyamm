#!/usr/bin/env python3
"""toe_drag.py <glb> <clip>:<stride m> [...]: does the swinging foot leave the floor? (found by the ghoul's final reviewer, 26 December 2026)

Reads the skinned foot vertices at 30 fps. A foot swings while it moves forward over the ground faster than 40 % of the walking speed.
Prints per foot: length dragged with the lowest point under 6 mm, highest clearance of the lowest point, largest rise of the heel in one frame.
Accepted walks: 2 to 8 cm of drag. Over 15 cm: look at the film; a deliberate shamble may drag one foot, never by accident. Heel snap over 40 mm in one frame: look too.
"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import fk

g = fk.G('x', sys.argv[1])
mi = next(i for i, n in enumerate(g.n) if 'mesh' in n and 'skin' in n)
sk = g.j['skins'][g.n[mi]['skin']]
IB = g.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
JN = [g.n[k]['name'] for k in sk['joints']]
V, J, W = [], [], []
for q in g.j['meshes'][g.n[mi]['mesh']]['primitives']:
    a = q['attributes']
    V.append(g.acc(a['POSITION'])); J.append(g.acc(a['JOINTS_0']).astype(int)); W.append(g.acc(a['WEIGHTS_0']).astype(float))
V, J, W = map(np.concatenate, (V, J, W))
W /= W.sum(1, keepdims=True)
dom = np.array(JN)[J[np.arange(len(V)), W.argmax(1)]]
for item in sys.argv[2:]:
    clip, stride = item.split(':')
    t, w = g.world(clip)
    n = round(t[-1] * 30); speed = float(stride) / t[-1]
    ix = [int(np.abs(t - t[-1] * k / n).argmin()) for k in range(n + 1)]
    for s, long in (('R', 'Right'), ('L', 'Left')):
        m = np.array([('Foot' in x or 'Toe' in x) and (f'_{s}_' in x or x.startswith(long)) for x in dom])
        if not m.any():
            print(clip, s, 'no foot vertices'); continue
        Vh = np.c_[V[m], np.ones(m.sum())]; X = []
        for f in ix:
            M = np.stack([w[b][f] @ IB[i] for i, b in enumerate(JN)])
            X.append(np.einsum('nij,nj->ni', (M[J[m]] * W[m][..., None, None]).sum(1), Vh)[:, :3])
        X = np.stack(X); v = np.diff(X, axis=0) * n / t[-1]
        low = X[:, :, 1].min(1); k = X[:-1, :, 1].argmin(1)
        slip = v[np.arange(n), k, 2] + speed
        swing = v[:, :, 2].mean(1) + speed > .4 * speed
        drag = swing & (low[:-1] < .006)
        heel = V[m][:, 2].argmin()
        rise = np.diff(X[:, heel, 1])
        cm = 100 * slip[drag].sum() * t[-1] / n
        print(f"{clip:10s} {s} drag {cm:5.0f} cm  {'LOOK' if cm > 15 else 'ok  '}  clearance {low.max()*1000:4.0f} mm  heel rise per frame {rise.max()*1000:4.0f} mm at {rise.argmax()/30:.2f} s")
