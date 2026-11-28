#!/usr/bin/env python3
"""Lowest point of rigid attachments over every clip (30 Hz) and the clip/time where it happens; the floor is y = 0.
    prop_floor.py <body.glb> <att.glb:node>..."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared/floor'))
import glb_pose
sys.path.insert(0, str(Path(__file__).resolve().parent))
import preview
g = glb_pose.Glb(sys.argv[1]); m = glb_pose.Model(g)
names = {n.get('name'): i for i, n in enumerate(g.json['nodes'])}
atts = []
for spec in sys.argv[2:]:
    path, node = spec.rsplit(':', 1)
    tris = preview.attachment_tris(path, np.eye(4)).reshape(-1, 3)
    atts.append((Path(path).stem, node, tris[::3]))
for clip in m.clips:
    ts = m.clip_times(clip)
    worst = {}
    for t in np.arange(ts[0], ts[-1] + 1e-6, 1 / 30):
        W = m.world(m.sample(clip, t))
        for name, node, pts in atts:
            y = (pts @ W[names[node]][:3, :3].T + W[names[node]][:3, 3])[:, 1].min()
            if name not in worst or y < worst[name][0]:
                worst[name] = (y, t)
    print(clip, ' '.join(f'{n}:{y:.3f}@{t:.2f}' for n, (y, t) in worst.items()))
