"""Knees over the feet (rule of 24 December): direction of the knee against the foot's, seen from above, on every frame.
knee.py [clips.npz]. python3. + = the knee points outwards of its foot. The knee's side is its offset from the hip-ankle line; frames with a leg almost straight (< 8 degrees) are not counted.
'shin' = how far the knee stands sideways of the ankle, in mm, measured across the foot (+ outwards)."""
import sys, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / (sys.argv[1] if len(sys.argv) > 1 else 'work/clips.npz')); ix = {str(n): i for i, n in enumerate(g['names'])}; BR = g['R']
YAW = np.radians(14.)      # the boots are built turned out by this (shape.py)
unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9)
print('KNEE clip side: knee against foot deg min..max, first frame, jump deg/frame | shin mm min..max | foot travel mm')
for name in sorted({k.split('|')[0] for k in c.files}):
    R, p = c[name + '|R'], c[name + '|p']
    for s, k in (('L', 1), ('R', -1)):
        h, kn, a = (p[:, ix[f'B_{s}_{x}']] for x in ('Thigh', 'Calf', 'Foot')); u = unit(a - h); d = kn - h; d = d - (d * u).sum(1)[:, None] * u; f0 = np.array([k * np.sin(YAW), -np.cos(YAW), 0]); f = R[:, ix[f'B_{s}_Foot']] @ BR[ix[f'B_{s}_Foot']].T @ f0
        q = np.degrees(np.arctan2(d[:, 0], -d[:, 1]) - np.arctan2(f[:, 0], -f[:, 1])); q = ((q + 180) % 360 - 180) * k; bend = np.degrees(np.arccos(np.clip((unit(kn - h) * unit(a - kn)).sum(1), -1, 1))); ok = bend > 8
        side = unit(np.c_[-f[:, 1], f[:, 0]]); sh = ((kn - a)[:, :2] * side).sum(1) * k * 1000; j = np.abs(np.diff(q)); j = j[ok[1:] & ok[:-1]]; w = np.where(ok, np.abs(q - q[0]), -1).argmax()
        print(f'KNEE {name:9s} {s}: {q[ok].min():6.1f}..{q[ok].max():6.1f}, at start {q[0]:5.1f}, farthest from it frame {w}, jump {j.max() if len(j) else 0:4.1f} | shin {sh.min():5.0f}..{sh.max():5.0f} | {np.linalg.norm(a - a[0], axis=1).max() * 1000:5.0f} | not counted {int((~ok).sum())}')
