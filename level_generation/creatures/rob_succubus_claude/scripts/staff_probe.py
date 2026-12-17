"""Where would a long staff go in the witch's clips? Tracks the witch wand's axis (its butt-most and head-most rest
vertices) in every clip of a witch GLB with the wand still in it, extends it to a staff of DOWN m below and UP m above
the fist centre, and reports per clip: the axis's angle from up (median, min, max), the lowest point of the staff above
the floor, and how far the staff line goes into the body (body vertices within 1.5 cm of a staff sample, the hand
excluded: samples within 9 cm of the fist).
Usage: staff_probe.py <glb> [UP DOWN [prop butt below the fist]]"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

path = sys.argv[1]
UP = float(sys.argv[2]) if len(sys.argv) > 2 else 0.80
DOWN = float(sys.argv[3]) if len(sys.argv) > 3 else 0.18
DOWN0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.068   # the prop's own butt below the fist centre
m = Model(Glb(path))
rest = m.skinned_positions(m.world({}))
sizes = [len(p) for p, _ in rest]
wand_prim = int(np.argmin(sizes)); body_prim = int(np.argmax(sizes))
W = rest[wand_prim][0]
c = W.mean(0); u, s, vt = np.linalg.svd(W - c); ax = vt[0]
t = (W - c) @ ax
# the head is the end farther from the wrist (Bip01 L Hand at rest)
names = [n.get('name') for n in m.glb.json['nodes']]
wrist = m.world({})[names.index('Bip01 L Hand')][:3, 3]
if abs(((W - wrist) @ ax).min()) > abs(((W - wrist) @ ax).max()): ax = -ax; t = -t
ih, ib = int(np.argmax(t)), int(np.argmin(t))
L = t[ih] - t[ib]; frac = DOWN0 / L
print('WAND prim', wand_prim, 'verts', len(W), 'length', round(float(L), 3))
for clip in m.clips:
    ts = m.clip_times(clip)
    ts = np.linspace(ts[0], ts[-1], max(8, min(40, len(ts))))
    ang, low, deep, deep_t = [], 9.0, 0.0, None
    for tm in ts:
        posed = m.skinned_positions(m.world(m.sample(clip, tm)))
        Wp = posed[wand_prim][0]; B = posed[body_prim][0]
        h, b = Wp[ih], Wp[ib]; a = (h - b) / np.linalg.norm(h - b); C = b + frac * (h - b)
        ang.append(np.degrees(np.arccos(np.clip(a[1], -1, 1))))
        S = C + np.outer(np.linspace(-DOWN, UP, 60), a)
        low = min(low, float(S[:, 1].min()))
        S = S[np.linalg.norm(S - C, axis=1) > 0.09]
        d, _ = cKDTree(B).query(S)
        if (0.015 - d.min()) > deep: deep, deep_t = float(0.015 - d.min()), tm
    print(f'{clip:14s} angle from up median {np.median(ang):5.0f} min {min(ang):4.0f} max {max(ang):4.0f}  lowest {low:6.3f}'
          f'  body within 1.5 cm: {deep * 100:4.1f} cm at {deep_t}')
