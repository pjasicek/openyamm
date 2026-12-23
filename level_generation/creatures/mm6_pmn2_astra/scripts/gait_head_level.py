#!/usr/bin/env python3
"""head_level.py <in.glb> <out.glb> <tilt goal in degrees> CLIP ... : takes part of the sideways tilt out of the head and changes nothing else (two channels per clip).
For rigs like this one, whose head joint does not sit in the head: `mixamorig:Head` lies 0.25 m above the crown and the neck joint at the waist, so claude_shared/gait_calm.py measures and turns about points in the air
(its first candidate moved the visible head more to the side than before). Here the head turns about the base of the neck, PIVOT in the bind pose, which stays where it was in every key."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared'))
from gait_calm import Rig, load, measure, mul, orth, quats, steady, tracks, world, write
from scipy.optimize import brentq
PIVOT = np.array([0, 1.50, .0])
src, dst, goal, *clips = sys.argv[1:]; goal = float(goal); assert 'assets_' not in str(Path(dst).resolve())
d, acc = load(src); rig = Rig(d); h = rig.head; sk = d['skins'][0]; IB = acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)[sk['joints'].index(h)]; c = IB[:3, :3] @ PIVOT + IB[:3, 3]; edits = {}
for i, a in enumerate(d['animations']):
    if a['name'] not in clips: continue
    t, L, ch = tracks(rig, acc, a); rig.t = t; A, R, p = world(rig, L); hip = (p[rig.thigh[0]] + p[rig.thigh[1]]) / 2
    tilt = lambda g: measure(rig, {h: steady(R[h], 1, g)}, p, hip)['tilt']; g = brentq(lambda g: tilt(g) - goal, .1, 1); R1 = steady(R[h], 1, g)
    A1 = R1 @ (R[h].transpose(0, 2, 1) @ A[h]); p1 = mul(A[h], np.repeat(c[None], len(t), 0)) + p[h] - mul(A1, np.repeat(c[None], len(t), 0)); q = rig.par[h]; iv = np.linalg.inv(A[q])
    v0, v1 = measure(rig, R, p, hip), measure(rig, {h: R1}, {h: p1}, hip); print(a['name'], f'share kept {g:.2f}, head turned back by at most {np.degrees(np.arccos(np.clip((np.einsum("nij,nij->n", R1, R[h]) - 1) / 2, -1, 1))).max():.1f} deg', ' '.join(f'{k} {v0[k]:.1f}>{v1[k]:.1f}' for k in v0))
    edits[i] = {(ch[h, 'translation'], 'translation'): mul(iv, p1 - p[q]), (ch[h, 'rotation'], 'rotation'): quats(orth(iv @ A1), acc(a['samplers'][ch[h, 'rotation']]['output']))}
write(src, dst, d, edits)
