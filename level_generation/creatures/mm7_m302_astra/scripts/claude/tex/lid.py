"""lid.py: once, after the UVs were frozen. The beard's closing lid was a fan from one corner, so the beard stood 20 mm higher on his right cheek than on his left. Now: left half as it was, right half its mirror
(same weights by the mirrored vertices, the same picture mirrored), one hidden triangle between. Same number of triangles, no UV moved. frozen/geo_Head_before_lid.npz keeps the old state."""
import shutil
from pathlib import Path
import numpy as np
F = Path(__file__).resolve().parents[3] / 'work/tex/frozen'; src = F / 'geo_Head.npz'; old = F / 'geo_Head_before_lid.npz'; assert not old.exists(); shutil.copy2(src, old)
q = dict(np.load(old)); names = [str(x) for x in np.load(F / 'rig.npz')['parts']]; v = q['v']; pt = names.index('Beard'); near = lambda p: int(np.argmin(np.where(used, np.abs(v - p).sum(1), 9))); used = np.zeros(len(v), bool); used[np.unique(q['f'][q['part'] == pt])] = True
A = np.array([-.0928, -.0623, .1958 + 1]); fan = [i for i in np.flatnonzero(q['part'] == pt) if np.abs(v[q['f'][i]] - A).sum(1).min() < 3e-4 and not q['lin'][i]]; left = [i for i in fan if v[q['f'][i]][:, 0].max() < 5e-4 and v[q['f'][i]][:, 2].min() > 1.0835 and i >= 2014]
right = [i for i in np.flatnonzero(q['part'] == pt) if np.abs(v[q['f'][i]] - A).sum(1).min() < 3e-4 and v[q['f'][i]][:, 0].max() > 5e-4 and v[q['f'][i]][:, 0].max() < .1015 and i < 2027 and v[q['f'][i]][:, 2].min() > 1.0835]; M = np.array([-1, 1, 1]); print('left', left, 'right', right); dup = np.zeros(len(q['f']), bool)
mir = {tuple(np.round(x * M, 4) + 0.): k for k, x in enumerate(v) if used[k]}; toR = lambda k: near(v[k] * M)
idx = q['ri'] if np.array_equal(q['ri'], q['f']) else None; assert idx is not None, 'ri differs from f'
for a, b in zip(left, right):
    t = q['f'][a][[0, 2, 1]]; n = [toR(k) for k in t]; assert max(np.abs(v[i] - v[k] * M).sum() for i, k in zip(n, t)) < 5e-4; q['f'][b] = n; q['ri'][b] = n; q['uv'][b] = q['uv'][a][[0, 2, 1]]; q['n'][b] = q['n'][a][[0, 2, 1]] * M; q['lin'][b] = False; q['inner'][b] = q['inner'][a]; dup[b] = True
c = right[len(left)]; m = near(np.array([0, -.1746, 1.084])); l, r = near(A), near(A * M); n = np.cross(v[r] - v[m], v[l] - v[m]); n /= np.linalg.norm(n); q['f'][c] = [m, r, l]; q['ri'][c] = [m, r, l]; q['n'][c] = n; print('middle', c, 'normal', n.round(2), 'left over', right[len(left) + 1:]); q['dup'] = dup; np.savez(src, **q)
