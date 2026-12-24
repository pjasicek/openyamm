"""zones.py <old> <new> <level>: where the step to the level above grows: sum of colour difference per height zone (leaves and head, trunk, legs) of the standing views, and of the spear beside the body in the side view"""
import sys; sys.argv = [sys.argv[0], 'mm7_m218', *sys.argv[1:]]; import numpy as np
from pathlib import Path; from PIL import Image
char, a, b, l = sys.argv[1:5]; l = int(l); D = Path(__file__).resolve().parents[2] / 'work/reduce/film'; px = {1: 550, 2: 220, 3: 88}[l]
def load(t, v, k): q = [np.asarray(Image.open(D / t / f'{v}_{px}_L{k}{s}.png').convert('RGB')).astype(float) for s in ('', '_m')]; m = q[1]; z = m.reshape(-1, 3); z = z[z.max(1) > 0]; bg = np.median(np.r_[z[:3000], z[-3000:]], 0); return q[0], (np.abs(m - bg).max(2) > 12) & (m.max(2) > 0)
for v in ('sf', 'sb', 'ss', 'ab'):
    o = []
    for t in (a, b):
        A, B = load(t, v, l - 1), load(t, v, l); u = A[1] | B[1]; d = np.abs(A[0] - B[0]).mean(2) * u; ys = np.flatnonzero(u.any(1)); y0, h = ys[0], ys[-1] - ys[0]; o.append([round(d[y0 + int(p * h):y0 + int(q * h) + 1].sum() / u.sum(), 2) for p, q in ((0, .10), (.10, .20), (.20, .55), (.55, 1.))])
    print(v, 'leaves, face, trunk, legs: old', o[0], 'new', o[1])
