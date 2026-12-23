"""Shape repair after the UV freeze (same topology, same UVs): the neck cords ended cut off in the air under the skull; their top rings go up into the skull base. Changes the vertex
places in work/rig.npz and work/geo_Body.npz; run once after rig.py (does nothing the second time)."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; g = dict(np.load(P / 'work/rig.npz')); q = dict(np.load(P / 'work/geo_Body.npz')); N = [str(x) for x in g['parts']]; V, F = g['v'], g['f']; fp = g['part'][F[:, 0]]
c = np.unique(F[fp == N.index('Sinew.neck')]); top = c[V[c, 2] > V[c, 2].max() - .004]; T = V[F[np.isin(fp, [i for i, n in enumerate(N) if n in ('Skull', 'Neck.v9')])]]
def up(o):                                                 # first skull face above o
    a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; d = np.array([0, 0, 1.]); h = np.cross(d, e2); det = (e1 * h).sum(1); ok = np.abs(det) > 1e-12; det = np.where(ok, det, 1); s = o - a; u = (s * h).sum(1) / det; k = np.cross(s, e1); v = (k @ d) / det; t = (e2 * k).sum(1) / det; m = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0); return t[m].min() if m.any() else None
if V[top, 2].max() > 1.63: raise SystemExit('already done')
left = set(top.tolist()); new = V.copy()
while left:
    s = min(left); r = sorted(left, key=lambda i: np.linalg.norm(V[i] - V[s]))[:3]; left -= set(r); o = V[r].mean(0); goal = o + [0, -.004 * np.sign(o[1] - .02), 0]; t = up(goal * [.8, 1, 1] + [0, 0, 0]); goal = goal * [.8, 1, 1]; t = .045 if t is None else min(t + .006, .055); new[r] += goal + [0, 0, t] - o; print('cord', o.round(3), 'up mm', round(t * 1000))
moved = np.abs(new - V).max(1) > 0; ri, f = q['ri'], q['f']; m = moved[ri]; q['v'] = q['v'].copy(); q['v'][f[m]] = new[ri[m]].astype(q['v'].dtype); g['v'] = new.astype(V.dtype); np.savez(P / 'work/rig.npz', **g); np.savez(P / 'work/geo_Body.npz', **q); print('moved', moved.sum(), 'error', np.abs(g['v'][ri] - q['v'][f]).max())
