#!/usr/bin/env python3
"""Grip fixes: how bent the soldier's left fingers are in the bind pose (the support tool's OPEN pose) and in a clip
frame: the angle between consecutive finger joint segments, per finger.
Usage: bind_fingers.py <glb> [Clip:t ...]"""
import sys

import numpy as np

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model  # noqa: E402

m = Model(Glb(sys.argv[1]))
names = [n.get('name', '') for n in m.glb.json['nodes']] if hasattr(m, 'glb') else None
doc = Glb(sys.argv[1]).json
names = [n.get('name', '') for n in doc['nodes']]
chains = {}
for i, n in enumerate(names):
    if n.startswith('Bip01 L Finger') and not n.endswith('Nub'):
        f = n[len('Bip01 L Finger'):][0]
        chains.setdefault(f, []).append(i)
nubs = {n[len('Bip01 L Finger'):][0]: i for i, n in enumerate(names) if n.startswith('Bip01 L Finger') and
        n.endswith('Nub')}


def bends(W):
    out = {}
    for f, idx in sorted(chains.items()):
        idx = sorted(idx, key=lambda i: names[i])
        pts = [W[i][:3, 3] for i in idx] + ([W[nubs[f]][:3, 3]] if f in nubs else [])
        seg = [pts[j + 1] - pts[j] for j in range(len(pts) - 1)]
        ang = [float(np.degrees(np.arccos(np.clip(seg[j] @ seg[j + 1] / np.linalg.norm(seg[j]) /
                                                  np.linalg.norm(seg[j + 1]), -1, 1)))) for j in range(len(seg) - 1)]
        out[f] = [round(a) for a in ang]
    return out


print('bind', bends(m.world({})))
for a in sys.argv[2:]:
    clip, t = a.split(':')
    print(a, bends(m.world(m.sample(clip, float(t)))))
