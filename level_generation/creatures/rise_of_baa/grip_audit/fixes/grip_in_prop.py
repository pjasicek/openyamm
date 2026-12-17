#!/usr/bin/env python3
"""Where the hand holds a prop, in the prop's own space: the palm channel point (knuckle centroid 1.5 cm back) and the
index and little knuckles, mapped into the socket node's local space at <clip> t, with their axial position along the
prop's handle axis (principal axis of the prop vertices within --near of that channel point).
Usage: grip_in_prop.py <body glb> <prop glb> <socket> <hand> <index root> <little root> [clip] [t]"""
import sys

import numpy as np

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model  # noqa: E402

body, prop, sock, hand, ix, lt = sys.argv[1:7]
clip = sys.argv[7] if len(sys.argv) > 7 else 'Standing'
t = float(sys.argv[8]) if len(sys.argv) > 8 else 0.0
m = Model(Glb(body))
names = [n.get('name') for n in m.glb.json['nodes']]
W = m.world(m.sample(clip, t))
S = W[names.index(sock)]
inv = np.linalg.inv(S)
loc = lambda p: (inv @ np.r_[p, 1.0])[:3]  # noqa: E731
kids = [c for c in m.glb.json['nodes'][names.index(hand)]['children'] if 'finger0' not in names[c].lower()
        and 'thumb' not in names[c].lower() and 'finger' in names[c].lower()]
kn = np.mean([W[c][:3, 3] for c in kids], 0)
wr = W[names.index(hand)][:3, 3]
fd = (kn - wr) / np.linalg.norm(kn - wr)
ch = kn - fd * 0.015
pg = Glb(prop)
P = pg.accessor(pg.json['meshes'][pg.json['nodes'][0]['mesh']]['primitives'][0]['attributes']['POSITION']).astype(float)
cl = loc(ch)
near = P[np.linalg.norm(P - cl, axis=1) < 0.08]
c = near.mean(0)
u = np.linalg.eigh(np.cov((near - c).T))[1][:, -1]
if u[1] < 0:
    u = -u
print('socket-local channel point', np.round(cl, 4), 'handle axis', np.round(u, 3), 'centre', np.round(c, 4))
for nm, p in (('channel', ch), ('index knuckle', W[names.index(ix)][:3, 3]), ('little knuckle', W[names.index(lt)][:3, 3])):
    q = loc(p)
    print(f'{nm:15s} local {np.round(q, 4)} axial (from the origin, along u) {float(q @ u):+.4f} m')
