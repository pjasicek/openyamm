#!/usr/bin/env python3
"""Posture numbers of a GLB: rest and clip frames: trunk lean (pelvis -> neck from vertical, + forward), knee bend,
pelvis height, hip flexion. Args: <glb> <clip:time> ..."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1])); names = [n.get('name') for n in m.glb.json['nodes']]; ix = {n: i for i, n in enumerate(names)}


def ang(a, b):
    return np.degrees(np.arccos(np.clip(a @ b / np.linalg.norm(a) / np.linalg.norm(b), -1, 1)))


def show(tag, W):
    P = lambda n: W[ix[n]][:3, 3]
    up = P('Bip01 Neck') - P('Bip01 Pelvis')
    lean = np.degrees(np.arctan2(up[2], up[1]))          # glTF: y up, +z forward
    out = []
    for s in 'LR':
        th, ca, fo = P(f'Bip01 {s} Thigh'), P(f'Bip01 {s} Calf'), P(f'Bip01 {s} Foot')
        out.append(round(float(ang(ca - th, fo - ca)), 1))
    hip = round(float(ang(P('Bip01 L Calf') - P('Bip01 L Thigh'), -up)), 1)
    print(f'{tag:18s} lean {lean:6.1f}  knee L/R {out}  hipflex L {hip}  pelvis {P("Bip01 Pelvis")[1]:.3f}  neck {P("Bip01 Neck")[1]:.3f}')


show('rest', m.world({}))
for a in sys.argv[2:]:
    c, t = a.split(':'); show(a, m.world(m.sample(c, float(t))))
