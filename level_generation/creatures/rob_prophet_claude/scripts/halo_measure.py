#!/usr/bin/env python3
"""rob_prophet: measure the halo in the front master (requests/masters_a/01_front.png): the figure's alpha outline
per row (left, right), a circle fitted to the outline's upper part (the halo's top arc, above the head), the
figure's bottom row; and the head in the bind pose from the dump (B_Head-dominant vertices of the cut mesh).
Prints the numbers build_halo.py takes. Usage: halo_measure.py"""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
m = np.asarray(Image.open(HERE / 'requests' / 'masters_a' / '01_front.png').convert('RGBA'))
a = m[..., 3] > 128
rows = np.flatnonzero(a.any(1))
top, bot = rows.min(), rows.max()
print('figure rows', top, bot)
pts = []
for y in range(top, top + 140):
    xs = np.flatnonzero(a[y])
    if len(xs):
        pts += [(xs[0], y), (xs[-1], y)]
p = np.array(pts, float)
A = np.c_[2 * p, np.ones(len(p))]
sol = np.linalg.lstsq(A, (p ** 2).sum(1), rcond=None)[0]
cx, cy = sol[:2]
r = np.sqrt(sol[2] + cx ** 2 + cy ** 2)
print(f'halo circle centre ({cx:.1f}, {cy:.1f}) radius {r:.1f} px')
for y in range(int(top), int(cy + r) + 40, 10):
    xs = np.flatnonzero(a[y])
    print('row', y, 'outline', xs[0] if len(xs) else None, xs[-1] if len(xs) else None)
d = np.load(HERE / 'work' / 'lod0_before.npz', allow_pickle=True)
names = list(d['joint_names'])
hj = names.index('B_Head')
dom = d['joints'][np.arange(len(d['joints'])), d['weights'].argmax(1)]
hv = d['pos'][dom == hj]
print('head vertices', len(hv), 'min', hv.min(0).round(3), 'max', hv.max(0).round(3))
print('body min y', d['pos'][:, 1].min().round(3), 'max y', d['pos'][:, 1].max().round(3))
