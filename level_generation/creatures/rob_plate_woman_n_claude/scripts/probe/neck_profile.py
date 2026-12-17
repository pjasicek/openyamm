"""Tier C neck profile per azimuth (0 = back, +-180 = front) around the neck axis, from the reduced dump: body (part 1)
median / p85 radius per height, the inner head's (part 21) radius, and the lowest part-21 point outside r. Args: <npz>"""
import sys
import numpy as np

d = np.load(sys.argv[1]); co, tri, lab = d['co'], d['tri'], d['lab']
fl = lab[tri[:, 0]]
C = np.array([0.0, 0.0926])
bv = co[np.unique(tri[fl == 1])]; hv = co[np.unique(tri[fl == 21])]
rb = np.linalg.norm(bv[:, :2] - C, axis=1); ab = np.degrees(np.arctan2(bv[:, 0], bv[:, 1] - C[1]))
rh = np.linalg.norm(hv[:, :2] - C, axis=1); ah = np.degrees(np.arctan2(hv[:, 0], hv[:, 1] - C[1]))
zs = np.arange(0.68, 0.84, 0.02)
print('az   ' + ' '.join(f'{z:.2f}     ' for z in zs) + ' | rim(r>.09) rim(r>.10)')
for a0 in range(-180, 180, 20):
    row = []
    for z in zs:
        s = (ab >= a0) & (ab < a0 + 20) & (np.abs(bv[:, 2] - z) < 0.01) & (rb < 0.14)
        t = (ah >= a0) & (ah < a0 + 20) & (np.abs(hv[:, 2] - z) < 0.01)
        row.append(f'{np.median(rb[s]) if s.any() else 0:.3f}/{np.max(rh[t]) if t.any() else 0:.3f}')
    rim = [hv[(ah >= a0) & (ah < a0 + 20) & (rh > q), 2] for q in (0.09, 0.10)]
    print(f'{a0:4d} ' + ' '.join(row) + ' | ' + ' '.join(f'{x.min() if len(x) else 0:.3f}' for x in rim))
