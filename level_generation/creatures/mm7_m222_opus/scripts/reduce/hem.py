"""hem.py: LOD3 as built: open edges of mail and sash (angle round the body, height, radius), LOD0's hem beside them"""
import sys, numpy as np; from collections import Counter
sys.argv = sys.argv[:1]; import lods as L; from lods import *
LV['LOD3'] = (750, LV['LOD3'][1]); (v, f, _, _, w, src), = got('LOD3'); pt = PT[src]; o = fitted('LOD3', v, f, pt)
def rim(X, f_, lim=None):
    U, i = np.unique(np.round(X, 5), axis=0, return_inverse=True); q = i.ravel()[f_]; q = q[(q[:, 0] != q[:, 1]) & (q[:, 1] != q[:, 2]) & (q[:, 0] != q[:, 2])]; e = Counter(map(tuple, np.sort(q[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), 1))); return U, [k for k, n in e.items() if n == 1]
for nme, X, ff, pp in (('LOD0', V, F, PT), ('LOD3', o, f, pt)):
    for q in ('mail', 'sash'):
        U, e = rim(X, ff[pp == PN.index(q)]); u = np.unique(np.array(e)); u = u[(U[u, 2] > .98) & (U[u, 2] < 1.18) & (np.abs(U[u, 0]) < .2)]; a = np.degrees(np.arctan2(U[u, 0], -U[u, 1])); s = np.argsort(a); print(nme, q, 'open edges', len(e), 'rim points', len(u)); print('   ', ' '.join('%d:z%.3f r%.3f' % (a[j], U[u[j], 2], np.hypot(*U[u[j], :2])) for j in (s if len(s) < 40 else s[::max(1, len(s) // 24)])))
    m = pp == PN.index('sash'); t = X[ff[m]]; print(nme, 'sash faces', m.sum(), 'z', t[..., 2].min().round(3), t[..., 2].max().round(3))
m = pt == PN.index('sash'); [print('sash face', np.round(o[t], 3).tolist()) for t in f[m]]
