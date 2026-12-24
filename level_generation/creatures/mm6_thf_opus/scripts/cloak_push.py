"""Step 2f: where body or clothes stand out through the cloak on the finished, skinned mesh, the cloak's target is moved outwards there (work/sim/push.npz, read by cloak_fit.py). A sample of the body counts
when it lies outside the outer sheet, near it, faces the same way and its nearest place is not the cloak's open edge. cloak_push.py [reset | check]: reset forgets the earlier moves, check only prints what
still stands out. Run with claude_shared/gltf_venv."""
import sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); FIX = P / 'work/sim/push.npz'; old = dict(np.load(FIX)) if FIX.exists() and 'reset' not in sys.argv else {}
PT = [str(x) for x in g['parts']]; pf = g['part'][g['f'][:, 0]]; ck = np.nonzero(g['part'] == PT.index('Cloak'))[0]; nO = int(g['src'].max()) + 1; F = g['f'][np.isin(g['f'][:, 0], ck)] - ck[0]; F = F[(F < nO).all(1)]; V, W, Bp, BR = g['v'], g['w'], g['pos'], g['R']
body = g['f'][~np.isin(pf, [i for i, x in enumerate(PT) if x in ('Cloak', 'Hood', 'Skin', 'Cap', 'Beard') or x.startswith(('Dagger', 'Strand', 'Ring', 'Fringe', 'Eye', 'Hair'))])]; bp = g['part'][body[:, 0]]; e = np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1); u, inv, cnt = np.unique(e, axis=0, return_inverse=True, return_counts=True); bnd = (cnt[inv.ravel()] == 1).reshape(3, -1).T      # bnd[f, k]: edge k (k, k+1) is open
hands = np.array([x.startswith('Hand') for x in PT]); B = np.array([(a, b, 5 - a - b) for a in range(6) for b in range(6 - a)]) / 5.; BS = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [1 / 3] * 3]); fi, bi = [x.ravel() for x in np.meshgrid(np.arange(len(F)), np.arange(len(B)), indexing='ij')]; edge = (bnd[fi, 0] & (B[bi, 2] < .1)) | (bnd[fi, 1] & (B[bi, 0] < .1)) | (bnd[fi, 2] & (B[bi, 1] < .1))
NN = np.zeros((nO, nO), 'f4'); NN[u[:, 0], u[:, 1]] = NN[u[:, 1], u[:, 0]] = 1; NN /= NN.sum(1, keepdims=True)
def pose(k, f): R, p = c[k + '|R'][f], c[k + '|p'][f]; A = R @ BR.transpose(0, 2, 1); return np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ (p - np.einsum('jab,jb->ja', A, Bp))
out, tot = {}, {}
for k in [x[:-2] for x in c if x.endswith('|R') and not x.startswith('Dead')]:
    n = len(c[k + '|R']); mv = np.zeros((n, nO, 3)); bad = []; who = {}; low_ = []
    for f in range(n):
        X = pose(k, f); C = X[ck][:nO]; T = C[F]; S = np.einsum('sb,sbi->si', B[bi], T[fi]); nr = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-12; Q = X[body]; nb = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); nb /= np.linalg.norm(nb, axis=1, keepdims=True) + 1e-12; q = np.einsum('sb,fbi->fsi', BS, Q).reshape(-1, 3); nb = np.repeat(nb, len(BS), 0); pp = np.repeat(bp, len(BS))
        d, i = cKDTree(S).query(q, distance_upper_bound=.05); m = np.isfinite(d); m[m] &= ~edge[i[m]]; j = i[m]; N = nr[fi[j]]; h = ((q[m] - S[j]) * N).sum(1); ok = (h > -.004) & ((nb[m] * N).sum(1) > .3) & (h < np.where(hands[pp[m]], .014, .030)); h, N, j, w_ = h[ok], N[ok], j[ok], pp[m][ok]; bad.append(h.max() * 1000 if len(h) else 0); [who.__setitem__(PT[x], who.get(PT[x], 0) + 1) for x in w_[h > .001]]; a = np.zeros(nO); D = np.zeros((nO, 3))
        for h_, N_, j_ in zip(h, N, j):
            for v, w in zip(F[fi[j_]], B[bi[j_]]):
                s = (h_ + .007) * min(1., w * 2 + .25)
                if s > a[v]: a[v] = s; D[v] = N_ * s
        dn = np.maximum(0, .004 - C[:, 2]); D[dn > 0, 2] += dn[dn > 0]; a = np.maximum(a, np.linalg.norm(D, axis=1)); low_.append(-C[:, 2].min() * 1000)      # nothing under the floor
        for _ in range(2): sm = NN @ D; a2 = NN @ a; up = a2 * .8 > a; D[up] = sm[up] * .8; a[up] = a2[up] * .8
        mv[f] = D
    loop = k in ('Standing', 'Walk2', 'Jog', 'Running'); mo = 'wrap' if loop else 'nearest'; l = np.linalg.norm(mv, axis=2); lm = maximum_filter1d(l, 3, axis=0, mode=mo); g_ = gaussian_filter1d(mv, .8, axis=0, mode=mo); gl = np.linalg.norm(g_, axis=2); mv = g_ * np.clip(lm / np.maximum(gl, 1e-6), 1, 1.6)[..., None] * (lm > 0)[..., None]
    if loop: mv[-1] = mv[0]
    out[k] = mv + (old[k] if k in old and old[k].shape == mv.shape else 0); q_ = np.linalg.norm(out[k], axis=2, keepdims=True); out[k] = out[k] * np.minimum(1, .045 / np.maximum(q_, 1e-9)); tot[k] = (int((np.array(bad) > 1).sum()), round(max(bad)), 'floor', round(max(low_)), round(1000 * float(np.linalg.norm(out[k], axis=2).max())), dict(sorted(who.items(), key=lambda x: -x[1])[:3]))
if 'check' not in sys.argv: np.savez_compressed(FIX, **{k: v.astype('f4') for k, v in out.items()})
print('standing out: frames over 1 mm, worst mm, under the floor mm, largest push mm, parts', *tot.items(), sep='\n  ')
