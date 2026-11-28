#!/usr/bin/env python3
"""Detached-parts / stretch gate on every clip of a GLB: edges longer than 2x (and shorter than 0.4x) their rest length,
sampled at 10 frames per clip, with the worst clip/time. Usage: stretch_gate.py <glb> [rest clip]"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
import glb_pose
m = glb_pose.Model(glb_pose.Glb(Path(sys.argv[1])))
rest_clip = sys.argv[2] if len(sys.argv) > 2 else 'Standing'
rest = m.skinned_positions(m.world(m.sample(rest_clip, 0.0)))
edges = []
for p0, tri in rest:
    e = np.unique(np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), axis=1), axis=0)
    edges.append((e, np.linalg.norm(p0[e[:, 0]] - p0[e[:, 1]], axis=1)))
worst = 0
for clip in [a['name'] for a in m.glb.json['animations']]:
    T = m.clip_times(clip)[-1]
    peak = (0, 0.0)
    for t in np.linspace(0, T, 10):
        posed = m.skinned_positions(m.world(m.sample(clip, t)))
        n = 0
        for (p1, _), (e, l0) in zip(posed, edges):
            r = np.linalg.norm(p1[e[:, 0]] - p1[e[:, 1]], axis=1) / np.maximum(l0, 1e-6)
            n += int(((r > 2.0) | (r < 0.4))[l0 > 1e-4].sum())
        if n > peak[0]:
            peak = (n, t)
    worst = max(worst, peak[0])
    print(f'{clip:12s} stretched edges max {peak[0]:5d} at {peak[1]:.2f} s')
print('GATE', 'OK' if worst == 0 else f'{worst} stretched edges')
