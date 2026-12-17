#!/usr/bin/env python3
"""Posed bounds of the body (first skinned mesh's primitives) at Standing 0 s, for the viewer focuses (the bind-pose
estimate RRV.build uses is off on MM9 rigs whose bind pose is not the standing pose). Prints the bounds and suggested
rob.json "focuses" (x, y, z, distance) for body, head, shoulders, arms, skirt and feet.
Usage: posed_bounds.py <glb> [clip]"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

glb = Glb(Path(sys.argv[1]))
clip = sys.argv[2] if len(sys.argv) > 2 else 'Standing'
model = Model(glb)
P = model.primitives
USE = [k for k, pr in enumerate(P) if pr['node'] == P[0]['node'] and pr['skinned']]
w = model.world(model.sample(clip, 0.0))
sp = model.skinned_positions(w)
pts = np.concatenate([sp[k][0] for k in USE])
lo, hi = pts.min(0), pts.max(0)
h = hi[1] - lo[1]
cz = float((lo[2] + hi[2]) / 2)
print('bounds', np.round(lo, 3).tolist(), np.round(hi, 3).tolist(), 'height', round(float(h), 3))


def f(frac, dist):
    return [0.0, round(float(lo[1] + frac * h), 4), round(cz, 4), round(float(dist * h), 4)]


focuses = {'body': f(0.5, 1.45), 'head': f(0.88, 0.55), 'shoulders': f(0.75, 0.95), 'arms': f(0.6, 1.1),
           'skirt': f(0.4, 0.9), 'feet': f(0.08, 0.75)}
print(json.dumps(focuses))
