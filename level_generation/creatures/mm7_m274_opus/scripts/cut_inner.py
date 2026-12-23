"""Drops the inner robe's triangles that lie hidden well behind the robe's fronts (they cut through its folds when the knees bend; the robe's own lining closes the view). Rewrites work/rig.npz and work/geo_*.npz."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; g = dict(np.load(P / 'work/rig.npz')); N = [str(x) for x in g['parts']]; V, F = g['v'], g['f']; half = .045 + .085 * np.clip((.98 - V[:, 2]) / .9, 0, 1); t = np.abs(V[:, 0]) - half
drop = (g['part'][F[:, 0]] == N.index('Inner')) & (t[F].min(1) > .012); new = np.cumsum(~drop) - 1; print('inner robe', int((g['part'][F[:, 0]] == N.index('Inner')).sum()), 'triangles, dropped', int(drop.sum()))
for k in ('f', 'mat', 'col'): g[k] = g[k][~drop]
np.savez(P / 'work/rig.npz', **g)
for s in ('Head', 'Body'):
    p = P / f'work/geo_{s}.npz'; q = dict(np.load(p)); keep = ~drop[q['fid']]
    for k in ('f', 'uv', 'n', 'part', 'ri', 'fid'): q[k] = q[k][keep]
    q['fid'] = new[q['fid']]; assert (np.sort(g['f'][q['fid']], 1) == np.sort(q['ri'], 1)).all(); np.savez(p, **q); print(s, len(q['f']))
