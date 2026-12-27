"""hair.py <name=folder:LEVEL:count[:fit]> ...: dots in the hair: pixels (3 mm) seen from behind and from the sides where another part is up to 25 mm in front of hair and most pixels around are hair; every second frame of every clip. Imports the levels of parts.py."""
import sys; specs = sys.argv[1:]; sys.argv = sys.argv[:1] + ['clips=dead', 'step=9'] + specs; from parts import *; from scipy.ndimage import uniform_filter
hi = PN.index('hair'); out = {k: Counter() for k in M}; wh = {k: Counter() for k in M}; bad = {k: (0,) for k in M}
for k in sorted({k.split('|')[0] for k in c.files if k.endswith('|R')}):
    R, p = c[k + '|R'], c[k + '|p']
    for fr in range(0, len(R), 2):
        Tm = p[fr] - np.einsum('jab,jb->ja', R[fr], H)
        for a, (v, w, f, pt) in M.items():
            X = np.einsum('vj,vja->va', w[:, :R.shape[1]], np.einsum('jab,vb->vja', R[fr], v) + Tm); hf = f[pt == hi]; mid = X[np.unique(hf)].mean(0); hd = R[fr][JN.index('B_Head')]; T = [(bvh.Tree(X, f), O_) for O_ in (0,)]; res = []
            for az in (180, 150, 210, 90, 270):
                z_ = np.radians(az); D = hd @ np.array([np.sin(z_), np.cos(z_), 0]); u = nrm(np.cross(D, hd @ np.array([0, 0, 1.]))); w_ = np.cross(u, D); q = np.stack(np.meshgrid(np.arange(-.24, .24, .003), np.arange(-.24, .24, .003)), -1); O = mid + q.reshape(-1, 2)[:, :1] * u + q.reshape(-1, 2)[:, 1:] * w_ - 2 * D; res.append((az, O, np.tile(D, (len(O), 1))))
            T = bvh.Tree(X, f); A = [T.trace(O, d, 5., 1)[:2] for _, O, d in res]; T = bvh.Tree(X, hf); B_ = [T.trace(O, d, 5., 1)[:2] for _, O, d in res]
            for (az, *_), (t, h), (t2, h2) in zip(res, A, B_):
                pa = np.where(h >= 0, pt[h], -1); vis = (pa == hi).reshape(160, 160).astype(float); dot = (pa != hi) & (h >= 0) & (h2 >= 0) & (t2 - t < .025) & (uniform_filter(vis, 17).ravel() > .6); n = int(dot.sum()); out[a][k] += n; wh[a].update(pa[dot].tolist()); bad[a] = max(bad[a], (n, k, fr, az))
for a in M: print(a, 'dots', sum(out[a].values()), dict(out[a]), {PN[i]: n for i, n in wh[a].most_common(4)}, 'worst', bad[a])
