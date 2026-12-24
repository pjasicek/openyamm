"""rim_weld.py: after the UV freeze: the free edge of every lining is laid exactly on the free edge of its cloth (up to 1.5 mm away before: a hair line of background round the hood's opening), position and
weights. Changes work/frozen/rig.npz, work/rig.npz and the corners in work/geo_*.npz; UVs, faces and order stay. Harmless when run again."""
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; g = dict(np.load(P / 'work/frozen/rig.npz')); V, F, W = g['v'].copy(), g['f'], g['w'].copy(); names = [str(x) for x in g['parts']]; lin = g['mat'] == [str(x) for x in g['mats']].index('lining'); part = g['part'][F[:, 0]]; tw = g['twin']; moved = 0
def rim(T):
    q = np.unique(np.round(V * 1e4).astype(int), axis=0, return_inverse=True)[1].reshape(-1); c = Counter(tuple(sorted((q[t[i]], q[t[(i + 1) % 3]]))) for t in T for i in range(3)); e = {x for k, n in c.items() if n == 1 for x in k}; return np.array([i for i in np.unique(T) if q[i] in e], int)
for p, n in enumerate(names):
    k = (part == p) & ~tw
    if not (k & lin).any() or not (k & ~lin).any(): continue
    a, b = rim(F[k & ~lin]), rim(F[k & lin])
    if not len(a) or not len(b): continue
    d, i = cKDTree(V[a]).query(V[b]); m = (d > 1e-6) & (d < .0015); V[b[m]] = V[a[i[m]]]; W[b[m]] = W[a[i[m]]]; moved += m.sum()
    if m.any(): print(n, m.sum(), 'of', len(b), 'mm', round(d[m].max() * 1000, 2))
g['v'], g['w'] = V, W; np.savez_compressed(P / 'work/frozen/rig.npz', **g); np.savez_compressed(P / 'work/rig.npz', **g)
for w in ('Body', 'Head'):
    q = dict(np.load(P / f'work/geo_{w}.npz')); v = q['v'].copy(); v[q['f'].ravel()] = V[q['ri'].ravel()]; print(w, 'corners off after', float(np.abs(v[q['f'].ravel()] - V[q['ri'].ravel()]).max())); q['v'] = v; np.savez_compressed(P / f'work/geo_{w}.npz', **q); np.savez_compressed(P / f'work/frozen/geo_{w}.npz', **q)
print('moved', moved)
