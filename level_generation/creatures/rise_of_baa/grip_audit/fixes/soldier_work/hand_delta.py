#!/usr/bin/env python3
"""Grip fixes, soldier: the left hand joint's world position in two bodies at given clip times, and the difference.
Usage: hand_delta.py <body a> <body b> Clip:t [...]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

ma, mb = Model(Glb(sys.argv[1])), Model(Glb(sys.argv[2]))
names = [n.get('name') for n in ma.glb.json['nodes']]
h = names.index('Bip01 L Hand')
for spec in sys.argv[3:]:
    clip, t = spec.split(':')
    pa = ma.world(ma.sample(clip, float(t)))[h][:3, 3]
    pb = mb.world(mb.sample(clip, float(t)))[h][:3, 3]
    print(f'{clip} {float(t):.3f}: a {np.round(pa, 3).tolist()} b {np.round(pb, 3).tolist()} b-a '
          f'{np.round((pb - pa) * 100, 1).tolist()} cm')
