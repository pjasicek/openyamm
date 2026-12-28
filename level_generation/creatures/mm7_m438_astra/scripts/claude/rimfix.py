"""rimfix.py: the edge of the skin at the torn arm stood up to 7 mm off the flesh, one could look through between them. Edge points go down to half a millimetre over the flesh. Positions only: runs after shoulder.py, also on frozen UVs (work/body.npz and work/f2/body.npz)."""
from tx import *; from meshops import loops
for path in (W / 'body.npz', F2 / 'body.npz'):
    if not path.exists(): continue
    m = dict(np.load(path)); v = m['v'].astype(float) * 1000; f = m['f'].astype(int); pt = m['part']; q = np.unique(np.round(v, 2), axis=0, return_inverse=True)[1].ravel(); g = q[f[(pt[f] == 'R arm').all(1)]]; pos = np.zeros((q.max() + 1, 3)); pos[q] = v; T = Tree(v, f[(pt[f] == 'Stump').all(1)]); new = pos.copy()
    for l in loops(g):
        p = pos[l]
        if p[:, 2].mean() > 1300: continue
        d, i, c, _, n = T.near(p, 40); s = ((p - c) * T.fn[i]).sum(1); k = s > .5; u = unit(c[k] - p[k]); new[np.array(l)[k]] = p[k] + u * (d[k] - .5)[:, None]; print(path.parent.name, path.name, 'edge points', len(l), 'moved', k.sum(), 'at most', (d[k] - .5).max().round(1) if k.any() else 0)
    m['v'] = (new[q] / 1000).astype(m['v'].dtype); np.savez(path, **m)
