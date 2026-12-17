#!/usr/bin/env python3
"""Lane L6 (servant grip): the mesh hand's frame against the staff, per clip at a few times. Mesh frame from the bind
pose (fwd = hand -> MCP centroid, acr = little -> index MCP, palm = the curl side (towards the distal finger joints)
mesh hand); world directions at each frame, the staff axis (+Y of the socket node), and the shortest-arc angle that
turns acr onto +-staff axis. Also the staff axis point nearest the hand-part centroid, in the hand's mesh frame (cm).
Usage: l6_servant_frames.py <body glb> [--socket Staff]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

g = Glb(sys.argv[1])
sock = sys.argv[sys.argv.index('--socket') + 1] if '--socket' in sys.argv else 'Staff'
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
ni = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]
bind = np.linalg.inv(m.inverse_binds.astype(float))
head = lambda n: bind[jn.index(n)][:3, 3]  # noqa: E731
Hb = bind[jn.index('B_L_Hand')]
H = Hb[:3, 3]
mcp = np.array([head(f'B_L_Finger{i}') for i in (1, 2, 3, 4)])
kn = mcp.mean(0)
fwd = (kn - H) / np.linalg.norm(kn - H)
acr = mcp[0] - mcp[3]
acr -= fwd * (acr @ fwd)
acr /= np.linalg.norm(acr)
palm = np.cross(acr, fwd)
tipc = np.array([head(f"B_L_Finger{i}2") for i in (1, 2, 3, 4)]).mean(0)   # the curl side: where the distal joints lie
if (tipc - kn) @ palm < 0:
    palm = -palm
print("palm = curl side =", "+" if palm @ np.cross(acr, fwd) > 0 else "-", "(acr x fwd)")
Rb = Hb[:3, :3] / np.linalg.norm(Hb[:3, :3], axis=0)
loc = {k: Rb.T @ v for k, v in (('fwd', fwd), ('acr', acr), ('palm', palm))}
print('mesh frame in hand-local:', {k: v.round(3).tolist() for k, v in loc.items()})
for clip in sorted(m.clips):
    ts = m.clip_times(clip)
    for t in (ts[0], ts[len(ts) // 2]):
        W = m.world(m.sample(clip, t))
        R = W[ni['B_L_Hand']][:3, :3]
        R = R / np.linalg.norm(R, axis=0)
        S = W[ni[sock]]
        u = S[:3, :3] @ np.array([0, 1.0, 0])
        u /= np.linalg.norm(u)
        a = R @ loc['acr']
        ang = np.degrees(np.arccos(np.clip(abs(a @ u), -1, 1)))
        sgn = '+' if a @ u > 0 else '-'
        f = R @ loc['fwd']
        pm = R @ loc['palm']
        # staff axis point nearest the knuckle centroid
        K = W[ni['B_L_Hand']] @ np.r_[np.linalg.inv(Hb) @ np.r_[kn, 1]][:4]
        K = K[:3]
        c = S[:3, 3] + u * ((K - S[:3, 3]) @ u)
        d = K - c
        print(f'{clip:10s} t {t:5.2f} acr {a.round(2)} fwd {f.round(2)} palm {pm.round(2)} staff u {u.round(2)} '
              f'acr->{sgn}u {ang:5.1f} deg; knuckles from staff axis cm (acr, fwd, palm) '
              f'{np.round(np.array([d @ a, d @ f, d @ pm]) * 100, 1)}')
