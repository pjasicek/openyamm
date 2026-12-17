#!/usr/bin/env python3
"""Sanity of the grip gate's hand frame on a body GLB at <clip> <t>: thumb root distance to the index and little MCP
(the index must be the nearer), and the palmar offset of each finger's distal skin from the wrist-MCP plane (curled
fingers fold palmar, so positive). Also prints the joint and socket positions for camera placement.
Usage: hand_sanity.py <body glb> <socket> [clip] [t]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

g = Glb(sys.argv[1])
m = Model(g)
clip = sys.argv[3] if len(sys.argv) > 3 else 'Standing'
t = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]
W = m.world(m.sample(clip, t))
J = lambda n: W[ni[n]][:3, 3]  # noqa: E731
wrist = J('B_R_Hand')
mcp = np.array([J(f'B_R_Finger{k}') for k in (1, 2, 3, 4)])
fwd = mcp.mean(0) - wrist
fwd /= np.linalg.norm(fwd)
acr = mcp[0] - mcp[3]
acr -= fwd * (acr @ fwd)
acr /= np.linalg.norm(acr)
npal = np.cross(acr, fwd)
print('thumb root to index MCP', round(float(np.linalg.norm(J('B_R_Finger0') - mcp[0])) * 100, 1), 'cm, to little MCP',
      round(float(np.linalg.norm(J('B_R_Finger0') - mcp[3])) * 100, 1), 'cm')
posed = m.skinned_positions(W)
for k, f in zip((1, 2, 3, 4), ('index', 'middle', 'ring', 'little')):
    pts = []
    for (X, _), p in zip(posed, m.primitives):
        if not p['skinned']:
            continue
        dom = p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)]
        pts.append(X[np.array([jn[d] == f'B_R_Finger{k}2' for d in dom])])
    pts = np.concatenate(pts)
    print(f, 'distal skin palmar offset', round(float(((pts - mcp.mean(0)) @ npal).mean()) * 100, 2), 'cm',
          'forward', round(float(((pts - mcp.mean(0)) @ fwd).mean()) * 100, 2), 'cm')
print('wrist', wrist.round(4), 'mcp centre', mcp.mean(0).round(4), 'palmar', npal.round(3), 'fwd', fwd.round(3),
      'across', acr.round(3))
print('socket', sys.argv[2], J(sys.argv[2]).round(4))
