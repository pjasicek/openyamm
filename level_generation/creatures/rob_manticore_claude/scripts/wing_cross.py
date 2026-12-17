"""Frames where the left wing's triangles cross the right wing's (LOD0, 30 fps), beyond the root plates (triangles
whose vertices all sit within 0.25 m of their root joint in bind space are skipped).
Usage: wing_cross.py <glb> [clip ...]"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import extra_clip_gates as ecg  # noqa: E402

body = ecg.Body(sys.argv[1])
m = body.model
nb = len(m.primitives[0]['positions'])
nw = len(m.primitives[1]['positions'])
T = body.tris
bind = m.primitives[1]['positions']
WT = T[(T >= nb).all(1) & (T < nb + nw).all(1)]
side = bind[WT[:, 0] - nb, 0] >= 0
root = {True: bind[bind[:, 0] >= 0][np.argmin(np.abs(bind[bind[:, 0] >= 0, 0]))],
        False: bind[bind[:, 0] < 0][np.argmin(np.abs(bind[bind[:, 0] < 0, 0]))]}
far = np.array([np.linalg.norm(bind[t - nb] - root[s], axis=1).min() > 0.25 for t, s in zip(WT, side)])
LT, RT = WT[side & far], WT[~side & far]
clips = sys.argv[2:] or [a['name'] for a in m.glb.json['animations']]
for clip in clips:
    bad, DIST = [], []
    for t in ecg.frames(m, clip, 30):
        V = body.posed(clip, t)[0]
        cl, cr = V[LT].mean(1), V[RT].mean(1)
        rl = np.linalg.norm(V[LT] - cl[:, None], axis=2).max(1)
        rr = np.linalg.norm(V[RT] - cr[:, None], axis=2).max(1)
        lists = cKDTree(cr).query_ball_point(cl, float(rl.max() + rr.max()))
        i = np.repeat(np.arange(len(LT)), [len(x) for x in lists])
        if not len(i):
            continue
        j = np.concatenate([np.array(x, int) for x in lists])
        ok = np.linalg.norm(cl[i] - cr[j], axis=1) <= rl[i] + rr[j]
        i, j = i[ok], j[ok]
        h = ecg.seg_tri(V, LT[i], RT[j]) | ecg.seg_tri(V, RT[j], LT[i])
        if h.any():
            dl = np.linalg.norm(bind[LT[i[h]] - nb] - root[True], axis=2).min(1)
            DIST.append(float(dl.max()))
            bad.append(round(float(t), 2))
    print(f'{clip:10s} wing-wing crossing frames {len(bad)} {bad[:12]} farthest from the left root (bind m) {max(DIST) if DIST else 0:.2f}')
