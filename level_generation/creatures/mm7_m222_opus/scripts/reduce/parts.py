"""parts.py [step=1] [dirs=14] <name=folder:LEVEL:count> ...: every level (npz of the collapse) on all frames of all clips, seen from 14 directions, one ray per 9 mm.
Per level: holes (a back face in front and no front face within 25 mm behind it), and against LOD0: rays where another part is in front, where the level is missing, where it stands out."""
import sys, numpy as np, time
from collections import Counter
import lods as L; from lods import *; from skin import *
opt = dict(a.split('=', 1) for a in sys.argv[1:]); step = int(opt.pop('step', 1)); only = opt.pop('clips', None); up = opt.pop('up', None); cell = float(opt.pop('cell', .009)); c = np.load(P / 'work/frozen/clips.npz'); H = g['head']; clips = sorted({k.split('|')[0] for k in c.files if k.endswith('|R')}); clips = only.split(',') if only else clips
def level(spec):
    d, k, n, *ft = spec.split(':'); L.W = P / d; LV[k] = (int(n), LV[k][1]); o = got(k); v = np.vstack([x[0] for x in o]); w = np.vstack([x[4] for x in o]); f = []; m = 0; s = []
    for i, x in enumerate(o): f.append(x[1] + m); m += len(x[0]); s.append(x[5] + (int((~HEADF).sum()) if len(o) > 1 and i else 0))
    f = np.vstack(f).astype(int); u, j = np.unique(f, return_inverse=True); v = v[u]; f = j.reshape(-1, 3); pt = PT[np.concatenate(s)]; L.FIT.add(k); v = fitted(k, v, f, pt) if ft else v; return v, w[u][:, :WT.shape[1]], f, pt
M = {'LOD0': (V, WT, F, PT), **{k: level(s) for k, s in opt.items()}}; DR = [(r, e) for e in (-25, 15) for r in range(0, 360, 60)] + [(0, -60), (0, 60)]; DR = [x for x in DR if x[1] > 0] if up else DR; st = {k: dict(hole=Counter(), hp=Counter(), swap=Counter(), miss=Counter(), out=Counter(), worst=[]) for k in M}; rays = 0; t0 = time.time()
def shoot(X, f, O, D):
    T = bvh.Tree(X, f); n = np.cross(X[f[:, 1]] - X[f[:, 0]], X[f[:, 2]] - X[f[:, 0]]); d = np.tile(D, (len(O), 1)); t, h, _ = T.trace(O, d, 9., 0); hit = h >= 0; back = hit & ((n[h] @ D) > 0); i = np.flatnonzero(back); hole = np.zeros(len(O), bool)
    if len(i): t2, h2, _ = T.trace(O[i] + d[i] * (t[i] - .001)[:, None], d[i], .026, 1); hole[i] = h2 < 0; h[i] = np.where(h2 >= 0, h2, h[i])
    return h, hole
for k in clips:
    R, p = c[k + '|R'], c[k + '|p']
    for fr in range(0, len(R), step):
        Tm = p[fr] - np.einsum('jab,jb->ja', R[fr], H); J = R[fr].shape[0]; X = {a: np.einsum('vj,vja->va', w[:, :J], np.einsum('jab,vb->vja', R[fr], v) + Tm) for a, (v, w, f, _) in M.items()}; lo, hi = X['LOD0'].min(0) - .03, X['LOD0'].max(0) + .03
        for az, el in DR:
            z_, e_ = np.radians(az), np.radians(el); D = np.array([np.sin(z_) * np.cos(e_), np.cos(z_) * np.cos(e_), -np.sin(e_)]); u = nrm(np.cross(D, [0, 0, 1.])); w_ = np.cross(u, D); cs = np.array(np.meshgrid(*zip(lo, hi))).reshape(3, -1).T; a, b = cs @ u, cs @ w_; q = np.stack(np.meshgrid(np.arange(a.min(), a.max(), cell), np.arange(b.min(), b.max(), cell)), -1).reshape(-1, 2); O = q[:, :1] * u + q[:, 1:] * w_ + D * ((cs @ D).min() - .2); ref = None; rays += len(O)
            for m, (v, w, f, pt) in M.items():
                h, ho = shoot(X[m], f, O, D); lab_ = np.where(h >= 0, pt[h], -1); s = st[m]; s['hole'][k] += int(ho.sum()); s['hp'].update(lab_[ho].tolist())
                if ref is None: ref = lab_; continue
                x = (ref >= 0) & (lab_ >= 0) & (ref != lab_); s['swap'].update(zip(ref[x].tolist(), lab_[x].tolist())); mi = (ref >= 0) & (lab_ < 0); s['miss'].update(ref[mi].tolist()); s['out'].update(lab_[(ref < 0) & (lab_ >= 0)].tolist()); s['worst'].append((int(ho.sum()), k, fr, az, el))
print('rays %.1f M, %d frames, %.0f s' % (rays / 1e6, sum(len(range(0, len(c[k + '|R']), step)) for k in clips), time.time() - t0)); nm = lambda i: PN[i]
for m, s in st.items():
    print(f'== {m}: {len(M[m][2])} triangles, holes', sum(s['hole'].values()), dict(s['hole'].most_common(4)), {nm(i): n for i, n in s['hp'].most_common(6)}, 'worst', sorted(s['worst'], reverse=True)[:3])
    if m != 'LOD0': print('   other part', sum(s['swap'].values()), 'missing', sum(s['miss'].values()), 'stands out', sum(s['out'].values())); print('   ', ', '.join(f'{nm(i)}>{nm(j)} {n}' for (i, j), n in s['swap'].most_common(14))); print('    missing', {nm(i): n for i, n in s['miss'].most_common(8)})
