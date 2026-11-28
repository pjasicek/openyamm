#!/usr/bin/env python3
"""Hands on the haft over every clip (30 Hz): distance from each hand's joint points (B_<s>_Hand + finger joints) to the
nearest scythe LOD0 surface point, in Socket_Scythe space; per clip the frame mean of the closest joint and the worst
frame, for two scythe GLBs side by side. hand_haft.py <body.glb> <before_scythe.glb> <after_scythe.glb>"""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parent))
import preview  # noqa: E402

body, glbs = sys.argv[1], sys.argv[2:4]
g = preview.glb_pose.Glb(body); m = preview.glb_pose.Model(g)
names = {n.get('name'): i for i, n in enumerate(g.json['nodes'])}
k = 10
i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1)); msk = i + j <= k
b = np.stack([i[msk], j[msk], k - i[msk] - j[msk]], 1) / k
trees = [cKDTree(np.einsum('sb,fbc->fsc', b, preview.attachment_tris(p, np.eye(4))).reshape(-1, 3)) for p in glbs]
sides = {s: [i for n, i in names.items() if n and n.startswith(f'B_{s}_') and ('Hand' in n or 'Finger' in n)] for s in 'LR'}
print('clip side: before mean/worst cm | after mean/worst cm')
for clip in m.clips:
    ts = m.clip_times(clip)
    rows = {s: [[], []] for s in sides}
    for t in np.arange(ts[0], ts[-1] + 1e-6, 1 / 30):
        W = m.world(m.sample(clip, t))
        S = np.linalg.inv(W[names['Socket_Scythe']])
        for s, ids in sides.items():
            pts = np.array([(S @ W[q])[:3, 3] for q in ids])
            for n, tr in enumerate(trees):
                rows[s][n].append(tr.query(pts)[0].min())
    print(clip, ' '.join(f"{s}: {np.mean(r[0])*100:.2f}/{np.max(r[0])*100:.2f} | {np.mean(r[1])*100:.2f}/{np.max(r[1])*100:.2f}"
                          for s, r in rows.items()))
