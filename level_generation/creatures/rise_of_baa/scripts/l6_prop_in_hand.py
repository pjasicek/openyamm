#!/usr/bin/env python3
"""Lane L6 grip fixes: where a held prop's handle lies in the hand, per clip at a few times: the handle axis (principal
axis of the prop vertices within --near of the socket origin) and its centre, in the hand joint's frame, and the hand
frame's axes (fwd = wrist -> finger-root centroid, across = little -> index root, palmar = by hand side) in world.
Usage: l6_prop_in_hand.py <body glb> <prop glb> <socket> <side L|R> [--near 0.12]"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('body')
ap.add_argument('prop')
ap.add_argument('socket')
ap.add_argument('side')
ap.add_argument('--near', type=float, default=0.12)
a = ap.parse_args()
g = Glb(a.body)
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
pg = Glb(a.prop)
P = pg.accessor(pg.json['meshes'][0]['primitives'][0]['attributes']['POSITION']).astype(float)
near = P[np.linalg.norm(P, axis=1) < a.near]
c = near.mean(0)
u = np.linalg.eigh(np.cov((near - c).T))[1][:, -1]
u = u if u[1] >= 0 else -u
s = a.side
for clip in m.clips:
    for t in (0.0, m.clip_times(clip)[-1] / 2):
        W = m.world(m.sample(clip, t))
        H = W[ni[f'B_{s}_Hand']]
        Hr = H[:3, :3] / np.linalg.norm(H[:3, :3], axis=0)
        S = W[ni[a.socket]]
        cw = S[:3, :3] @ c + S[:3, 3]
        uw = S[:3, :3] @ u
        uw /= np.linalg.norm(uw)
        mcp = np.array([W[ni[f'B_{s}_Finger{i}']][:3, 3] for i in (1, 2, 3, 4)])
        kn = mcp.mean(0)
        fwd = kn - H[:3, 3]
        fwd /= np.linalg.norm(fwd)
        acr = mcp[0] - mcp[3]
        acr -= fwd * (acr @ fwd)
        acr /= np.linalg.norm(acr)
        nrm = np.cross(acr, fwd) * (1 if s == 'R' else -1)
        d = cw - kn
        print(f'{clip:9s} t={t:5.3f} handle axis . (fwd, across, palmar) = {np.round([uw @ fwd, uw @ acr, uw @ nrm], 3)}'
              f'  handle centre - MCP centroid (fwd, across, palmar) cm = {np.round([d @ fwd, d @ acr, d @ nrm], 3) * 100}'
              f'  world: handle {np.round(uw, 2)} fwd {np.round(fwd, 2)} palmar {np.round(nrm, 2)}')
