#!/usr/bin/env python3
"""Lowest point of each attachment (and of the body) over the given clips: floor_attach.py body.glb clips glb@node ..."""
import sys
import numpy as np
import scene_lib as sl
model = sl.Model(sys.argv[1])
clips = sys.argv[2].split(',')
atts = [(a.split('@')[0], a.split('@')[1]) for a in sys.argv[3:]]
pts = {}
for glb, node in atts:
    t, n, u, x = sl.static_mesh(glb, np.eye(4))
    pts[glb] = np.concatenate([a.reshape(-1, 3) for a in t])
for clip in clips:
    L = model.clip_length(clip)
    low = {}
    for f in range(int(L * 30) + 1):
        W = model.worlds(clip, min(f / 30, L))
        body = np.concatenate([t.reshape(-1, 3) for t in model.skinned_mesh(W)[0]])
        low['body'] = min(low.get('body', 9), body[:, 1].min())
        for glb, node in atts:
            m = W[model.by_name[node]]
            low[glb] = min(low.get(glb, 9), (pts[glb] @ m[:3, :3].T + m[:3, 3])[:, 1].min())
    print(clip, '  '.join('%s %.3f' % (k.split('/')[-1], v) for k, v in low.items()))
