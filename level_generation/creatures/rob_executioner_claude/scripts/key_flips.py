#!/usr/bin/env python3
"""Rotation keys of a clip whose neighbours turn more than LIMIT degrees (or flip sign). Args: <glb> <clip> [limit]"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb
g = Glb(sys.argv[1]); doc = g.json; lim = float(sys.argv[3]) if len(sys.argv) > 3 else 20
an = next(a for a in doc['animations'] if a['name'] == sys.argv[2])
for ch in an['channels']:
    if ch['target']['path'] != 'rotation': continue
    s = an['samplers'][ch['sampler']]; t = g.accessor(s['input'])[:, 0]; q = g.accessor(s['output']).astype(float)
    d = np.einsum('ij,ij->i', q[1:], q[:-1]) / np.linalg.norm(q[1:], axis=1) / np.linalg.norm(q[:-1], axis=1)
    ang = np.degrees(2 * np.arccos(np.clip(np.abs(d), 0, 1)))
    bad = np.nonzero((ang > lim) | (d < 0))[0]
    if len(bad):
        print(doc['nodes'][ch['target']['node']]['name'], [(round(float(t[i]), 3), round(float(ang[i]), 1), bool(d[i] < 0)) for i in bad[:6]])
