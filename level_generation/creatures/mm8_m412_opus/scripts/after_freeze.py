"""Shape fixes made after the UV freeze (UVs untouched), always from work/frozen/: the open eye's ball is fitted to the rim of its lids."""
import shutil
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
P = Path(__file__).resolve().parents[1]; F = P / 'work/frozen'; F.mkdir(exist_ok=True)
for n in ('rig.npz', 'geo_Head.npz', 'geo_Body.npz'):
    if not (F / n).exists(): shutil.copy2(P / 'work' / n, F / n)
g = dict(np.load(F / 'rig.npz')); q = dict(np.load(F / 'geo_Head.npz')); PT = [str(x) for x in g['parts']]; v = g['v'].copy(); f = g['f'][g['part'][g['f'][:, 0]] == PT.index('Skin')]; e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); p = v[np.unique(u[c == 1])]
rim = p[(p[:, 0] > .0215) & (p[:, 0] < .0485) & (p[:, 2] > 1.6655) & (p[:, 2] < 1.6765) & (p[:, 1] < -.1355)]; R = .0150; s = least_squares(lambda x: np.linalg.norm(rim - x, axis=1) - R - .0006, [.0345, -.130, 1.671]).x; gap = np.linalg.norm(rim - s, axis=1) - R; print('eye centre', s.round(4), 'rim points', len(rim), 'gap mm', (gap * 1000).round(1).min(), (gap * 1000).round(1).max(), 'rim centre', ((rim.min(0) + rim.max(0)) / 2).round(4))
for a in (g, q):
    m = a['part'] == PT.index('Eye.L'); w = a['v'][m]; old = np.array([(w[:, 0].min() + w[:, 0].max()) / 2, w[:, 1].min() + .0125, (w[:, 2].min() + w[:, 2].max()) / 2]); a['v'][m] = (w - old) * R / .0125 + s
np.savez(P / 'work/rig.npz', **g); np.savez(P / 'work/geo_Head.npz', **q); np.save(P / 'work/eye.npy', np.r_[s, R, (rim.min(0) + rim.max(0)) / 2])
