"""taper.py: once. The upper end of every beard lock was a blunt quad, like a sawn branch. Its last ring closes to a point and dips into the beard; positions only, no UV, weight or triangle changes.
Old states: frozen/*_before_taper.npz, work/claude/shape_before_taper.npz."""
import shutil
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
P = Path(__file__).resolve().parents[3]; F = P / 'work/tex/frozen'; S = P / 'work/claude/shape.npz'; files = [F / 'rig.npz', F / 'geo_Head.npz', S]
for f in files:
    b = f.with_name(f.stem + '_before_taper.npz'); assert not b.exists(); shutil.copy2(f, b)
r = dict(np.load(F / 'rig.npz', allow_pickle=True)); names = [str(x) for x in r['parts']]; v = r['v'].copy(); L = names.index('Locks'); fk = r['f'][r['part'][r['f'][:, 0]] == L]; key = np.round(v * 1e5).astype(int); _, w = np.unique(key, axis=0, return_inverse=True); w = w.ravel()
g = coo_matrix((np.ones(3 * len(fk)), (w[fk].ravel(), w[np.roll(fk, 1, 1)].ravel())), shape=(len(v),) * 2); c = connected_components(g, directed=False)[1][w]; I = np.unique(fk); moved = 0; n = 0
for k in np.unique(c[I]):
    i = I[c[I] == k]; X = v[i]; h = X[:, 2].max() - X[:, 2].min()
    if h < .04: continue
    lev = np.unique(np.round(X[:, 2], 3))[::-1]; top = X[:, 2] > X[:, 2].max() - min(.010, .12 * h); m = X[top].mean(0); e = np.array([m[0] / .10 ** 2, (m[1] + .10) / .09 ** 2, 0]); e /= np.linalg.norm(e); v[i[top]] = m + (X[top] - m) * .08 - e * .007; moved += int(top.sum()); n += 1
print('locks', n, 'vertices moved', moved, 'largest move mm', (np.linalg.norm(v - r['v'], axis=1).max() * 1000).round(1)); r['v'] = v; np.savez(F / 'rig.npz', **r)
q = dict(np.load(F / 'geo_Head.npz')); assert q['v'].shape == v.shape; q['v'] = v; np.savez(F / 'geo_Head.npz', **q)
s = dict(np.load(S, allow_pickle=True)); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); s['v'] = v[:len(s['v'])] @ C.T * 1000; np.savez(S, **s)
