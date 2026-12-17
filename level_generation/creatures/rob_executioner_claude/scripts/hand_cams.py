#!/usr/bin/env python3
"""Viewer close-up shot specs of a hand (Archdevil, copy of the devil's hand_cams.py): for each clip:time:tag:side, the hand centre (wrist -> middle knuckle midpoint,
glTF metres) and cameras at DIST from the front, the side (+x, the figure's right) and below.
Prints name:clip:time:view:focus:cam:target entries for viewer_shots.mjs. Args: <glb> <dist> <clip:t[:tag]> ..."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1])); dist = float(sys.argv[2])
names = [n.get('name') for n in m.glb.json['nodes']]; ix = {n: i for i, n in enumerate(names)}
out = []
for item in sys.argv[3:]:
    p = item.split(':'); clip, t = p[0], float(p[1]); tag = p[2] if len(p) > 2 else clip.lower(); s = p[3] if len(p) > 3 else 'R'
    W = m.world(m.sample(clip, t))
    c = 0.5 * (W[ix[f'Bip01 {s} Hand']][:3, 3] + W[ix[f'Bip01 {s} Middle1']][:3, 3])
    for v, d in (('front', (0, 0.15, 1)), ('side', (-1 if s == 'R' else 1, 0.1, 0.05)), ('top', (0.3, 1, 0.4))):
        d = np.array(d, float); d /= np.linalg.norm(d)
        cam = c + d * dist
        out.append(f"{tag}_{v}:{clip}:{t}:front:arms:{','.join(f'{x:.4f}' for x in cam)}:{','.join(f'{x:.4f}' for x in c)}")
print(' '.join(out))
