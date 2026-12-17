"""The saddle horn (tack piece 2) as a bar: centreline by X bins, local radius and the old left hand's position.
Usage: python3 rider_bar.py"""
from pathlib import Path

import numpy as np

N = Path(__file__).resolve().parents[1]
D = np.load(N / 'work' / 'rider_pose_v1.npz', allow_pickle=True)
co, piece, group, gh, dom = D['co'], D['piece'], D['group'], D['graft_hand'], D['dom'].astype(str)
bar = co[(group == 2) & (piece == 2)]
print('bar verts', len(bar), 'min', bar.min(0).round(3), 'max', bar.max(0).round(3))
for x0 in np.arange(bar[:, 0].min(), bar[:, 0].max(), 0.05):
    s = bar[(bar[:, 0] >= x0) & (bar[:, 0] < x0 + 0.05)]
    if len(s) < 3:
        continue
    c = s.mean(0)
    print(f'x {x0:+.3f} n {len(s):3d} centre {c.round(3)} y {np.ptp(s[:, 1]):.3f} z {np.ptp(s[:, 2]):.3f}')
lh = co[gh == 2]
print('left graft hand verts', len(lh), 'min', lh.min(0).round(3), 'max', lh.max(0).round(3), 'mean', lh.mean(0).round(3))
for nm in ('B_L_Hand', 'B_L_Finger1', 'B_L_Finger2', 'B_L_Finger3', 'B_L_Finger4', 'B_L_Finger0'):
    s = co[dom == nm]
    if len(s):
        print(nm, len(s), s.mean(0).round(3))
