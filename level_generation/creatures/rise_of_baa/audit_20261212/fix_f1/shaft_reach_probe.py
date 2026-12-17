#!/usr/bin/env python3
"""Lane F1 probe: per frame of a clip, the left shoulder's (Bip01 L UpperArm) distance to the held shaft's line, as a
share of the left arm length (upper arm + forearm), and the model-space vector from the shaft line to the shoulder.
The shaft: the principal axis of the prop's LOD0 vertices in the socket's frame.
Usage: shaft_reach_probe.py <body glb> <prop glb> <socket> <clip> [t0 t1]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

body, prop, socket, clip = sys.argv[1:5]
t0, t1 = (float(sys.argv[5]), float(sys.argv[6])) if len(sys.argv) > 6 else (0.0, 99.0)
g = Glb(body)
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
pg = Glb(prop)
mesh = pg.json['meshes'][0]['primitives'][0]
V = pg.accessor(mesh['attributes']['POSITION'])[:, :3].astype(float)
c = V.mean(0)
u = np.linalg.svd(V - c)[2][0]
for t in m.clip_times(clip):
    if not t0 <= t <= t1:
        continue
    W = m.world(m.sample(clip, t))
    S = W[ni[socket]]
    cw = S[:3, :3] @ c + S[:3, 3]
    uw = S[:3, :3] @ u
    uw /= np.linalg.norm(uw)
    sh = W[ni['Bip01 L UpperArm']][:3, 3]
    fo = W[ni['Bip01 L Forearm']][:3, 3]
    ha = W[ni['Bip01 L Hand']][:3, 3]
    L = np.linalg.norm(fo - sh) + np.linalg.norm(ha - fo)
    d = sh - cw
    perp = d - uw * (uw @ d)
    rh = W[ni['Bip01 R Hand']][:3, 3]
    print(f'{t:.3f} line/L {np.linalg.norm(perp) / L:.3f} vec {np.round(perp, 3)} R hand {np.round(rh, 3)} '
          f'shaft dir {np.round(uw, 2)}')
