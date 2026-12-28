"""Faces seen from their back, per piece, in the exported GLB: winding.py [clip t]. 26 directions round the figure; a closed piece must have none, an open one only at its hidden rim.
Also counts directed edges used twice (neighbours wound against each other)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from collections import Counter
import read
from rast import view
A = sys.argv[1:]; ts, w = read.g.world(A[0] if A else 'Standing'); i = abs(ts - (float(A[1]) if len(A) > 1 else 0)).argmin(); n, F = read.names, read.F; X = read.sample(w, i)[:, [0, 2, 1]] * [1, -1, 1]; tot, bad, worst = Counter(), Counter(), {}
fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
for az in range(0, 360, 45):
    for el in (-30, 0, 30):
        im, idx, bc, zb = view(X, F, (1, 1, 1), az, el, [0, -60, 700], 1700, 1000, buffers=True, ss=1); t = idx.ravel(); t = t[t >= 0]; a_, e_ = np.radians([az, el]); d = np.array([np.sin(a_) * np.cos(e_), -np.cos(a_) * np.cos(e_), np.sin(e_)]); b = fn[t] @ d < 0
        for k, c in zip(*np.unique(n[F[t, 0]], return_counts=True)): tot[k] += c
        for k, c in zip(*np.unique(n[F[t[b], 0]], return_counts=True)): bad[k] += c; worst[k] = max(worst.get(k, (0, 0, 0)), (int(c), az, el))
q = np.round(read.V[:, :3], 5); _, wid = np.unique(np.c_[q, np.unique(n[:len(q)], return_inverse=True)[1]], axis=0, return_inverse=True); wid = wid.ravel(); E = Counter()
for f in F[F[:, 0] < len(q)]:
    for j in range(3): E[(n[f[0]], wid[f[j]], wid[f[(j + 1) % 3]])] += 1
dup = Counter(k[0] for k, c in E.items() if c > 1)
for k, c in tot.most_common():
    if bad[k] / c > .004 or dup[k]: print(f'{k:12s} seen from behind {100 * bad[k] / c:5.1f} %  worst {worst.get(k)}  clashing edges {dup[k]}')
