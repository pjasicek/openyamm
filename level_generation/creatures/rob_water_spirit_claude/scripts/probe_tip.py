"""Where the cut body's tail ends in the rest pose (glTF coords), and the head's centre: for placing the parts.
Usage: probe_tip.py <glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
import glb_pose as gp  # noqa: E402

m = gp.Model(gp.Glb(sys.argv[1]))
P = np.concatenate([p['positions'] for p in m.primitives])
d = np.linalg.norm(P[:, [0, 2]], axis=1)
far = P[d > d.max() - 0.12]
print('tail tip (farthest 12 cm from the body axis): mean', far.mean(0).round(3), 'n', len(far))
near = P[(d > d.max() - 0.5) & (d < d.max() - 0.3)]
print('tail 30-50 cm before the tip: mean', near.mean(0).round(3))
head = P[P[:, 1] > 1.55]
print('head (y > 1.55): min', head.min(0).round(3), 'max', head.max(0).round(3), 'mean', head.mean(0).round(3))
hip = P[(P[:, 1] > 0.7) & (P[:, 1] < 0.95) & (np.abs(P[:, 2]) < 0.5)]
print('hips (y 0.7-0.95, |z| < 0.5): min', hip.min(0).round(3), 'max', hip.max(0).round(3))
