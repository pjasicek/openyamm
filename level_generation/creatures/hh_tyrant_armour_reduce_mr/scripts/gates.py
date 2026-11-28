#!/usr/bin/env python3
"""Pose gates of the Tyrant's rigid add-ons on the installed body, every clip at 15 Hz (README "Checks" of
hh_kreegan_lords_claude): per attachment the lowest point (floor y = 0) and the deepest point inside the body
(LOD0 vertices of the add-on behind the nearest body surface, along that face's normal; count of vertices more than
5 mm inside), and the left hand on the scythe (smallest distance of the left hand and finger joints to the scythe's
LOD0 surface). Run it on the source fit and on a candidate; the numbers must match where the geometry was kept.
    gates.py <body.glb> <dir with hh_tyrant_*.glb> <out.json>"""
import json
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared/floor'))
sys.path.insert(0, str(HERE))
import glb_pose
from meshdist import closest
import preview

PARTS = {'helm': 'B_Head', 'ribcage': 'B_Spine2', 'pauldron_l': 'B_L_Pauldron', 'pauldron_r': 'B_R_Pauldron',
         'bracer_l': 'B_L_Forearm', 'bracer_r': 'B_R_Forearm', 'greave_l': 'B_L_Calf', 'greave_r': 'B_R_Calf',
         'scythe': 'Socket_Scythe'}
body, folder, out = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
g = glb_pose.Glb(body)
m = glb_pose.Model(g)
names = {n.get('name'): i for i, n in enumerate(g.json['nodes'])}
lhand = [names[n] for n in names if n and n.startswith('B_L_') and ('Finger' in n or n.endswith('Hand'))]
att = {}
for p, node in PARTS.items():
    tris = preview.attachment_tris(str(folder / f'hh_tyrant_{p}.glb'), np.eye(4)).reshape(-1, 3)
    pts, inv = np.unique(np.round(tris, 7), axis=0, return_inverse=True)
    att[p] = (node, pts, inv.reshape(-1, 3))
res = {}
for clip in m.clips:
    ts = m.clip_times(clip)
    rec = {p: {'low': 9.0, 'low_t': 0, 'inside_max': 0.0, 'inside_n': 0, 'inside_t': 0} for p in PARTS}
    hand = []
    for t in np.arange(ts[0], ts[-1] + 1e-6, 1 / 15):
        W = m.world(m.sample(clip, t))
        posed = m.skinned_positions(W)
        BV = np.concatenate([p for p, _ in posed])
        off = np.cumsum([0] + [len(p) for p, _ in posed])
        BF = np.concatenate([tr + off[i] for i, (_, tr) in enumerate(posed)])
        fn = np.cross(BV[BF[:, 1]] - BV[BF[:, 0]], BV[BF[:, 2]] - BV[BF[:, 0]])
        fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
        for p, (node, pts, tri) in att.items():
            Wn = W[names[node]]
            q = pts @ Wn[:3, :3].T + Wn[:3, 3]
            r = rec[p]
            if q[:, 1].min() < r['low']:
                r['low'], r['low_t'] = float(q[:, 1].min()), float(t)
            if p != 'scythe':
                d, f, bary = closest(q, BV, BF, k=12, exact=False)
                cp = (BV[BF[f]] * bary[:, :, None]).sum(1)
                inside = ((q - cp) * fn[f]).sum(1) < 0
                depth = np.where(inside, d, 0.0)
                n5 = int((depth > 0.005).sum())
                if depth.max() > r['inside_max']:
                    r['inside_max'], r['inside_t'] = float(depth.max()), float(t)
                r['inside_n'] = max(r['inside_n'], n5)
            else:
                hp = np.array([W[j][:3, 3] for j in lhand])
                d, _, _ = closest(hp, q, tri, k=24, exact=False)
                hand.append(float(d.min()))
    res[clip] = {'parts': rec, 'left_hand_to_scythe_max': max(hand), 'left_hand_to_scythe_median': float(np.median(hand))}
    print(clip, 'floor scythe %.3f@%.2f' % (rec['scythe']['low'], rec['scythe']['low_t']),
          'hand max %.3f med %.3f' % (max(hand), np.median(hand)),
          ' '.join(f"{p}:{r['inside_max']*1000:.0f}mm/{r['inside_n']}" for p, r in rec.items() if p != 'scythe'))
json.dump(res, open(out, 'w'), indent=1)
