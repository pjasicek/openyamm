#!/usr/bin/env python3
"""Edge stretch and split-seam gate on the export (claude_shared/floor/glb_pose.py; no Blender).
Per living clip: edge length / rest length (p99, max) over every key; the burst seams (vertices at the same rest
position on different primitives' sides of a split) must stay together in living clips (max gap, mm).
    stretch_gate.py <glb>"""
import sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parent / 'claude_shared' / 'floor'))
import glb_pose
m = glb_pose.Model(glb_pose.Glb(Path(sys.argv[1])))
rest = m.skinned_positions(m.world({}))
report = {}
for clip in m.clips:
    if clip in ('Death', 'Dead'):
        continue
    worst99, worstmax, gap = 0, 0, 0
    for t in m.clip_times(clip)[::2]:
        posed = m.skinned_positions(m.world(m.sample(clip, t)))
        for (p0, tri), (p1, _) in zip(rest, posed):
            e = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])
            l0 = np.linalg.norm(p0[e[:, 0]] - p0[e[:, 1]], axis=1)
            l1 = np.linalg.norm(p1[e[:, 0]] - p1[e[:, 1]], axis=1)
            ok = l0 > 1e-5
            r = np.maximum(l1[ok] / l0[ok], l0[ok] / np.maximum(l1[ok], 1e-9))
            worst99 = max(worst99, float(np.percentile(r, 99)))
            worstmax = max(worstmax, float(r.max()))
            key = np.round(p0, 5)
            _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
            inv = inv.ravel()
            dup = np.nonzero(cnt[inv] > 1)[0]
            if len(dup):
                order = dup[np.argsort(inv[dup])]
                g = inv[order]
                same = g[1:] == g[:-1]
                d = np.linalg.norm(p1[order[1:]][same] - p1[order[:-1]][same], axis=1)
                gap = max(gap, float(d.max()) if len(d) else 0)
    report[clip] = (round(worst99, 2), round(worstmax, 2), round(gap * 1000, 2))
    print(f'{clip:10s} stretch p99 {worst99:5.2f} max {worstmax:5.2f}  seam gap {gap * 1000:6.2f} mm', flush=True)
