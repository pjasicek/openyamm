"""stretch.py [skin.npz]: how far the dense skin round the shoulders is pulled or squeezed in every clip against the hanging arm (Standing), and how many edges fold (neighbour faces turned over 110 degrees)"""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent)); sys.argv, args = sys.argv[:1], sys.argv[1:]
from geo import *
from posed import clip, fit
D = dict(np.load(args[0])) if args else S; v, j, w = D['vb'], D['j'], D['w']
for s, side in ((-1, 'R'), (1, 'L')):
    c = B[f'B_{side}_UpperArm']; m = (np.linalg.norm(v - c, axis=1) < 230) & (D['hk'] < .1); q = m[ST].all(1); f = ST[q]; ids, f = np.unique(f.ravel(), return_inverse=True); f = f.reshape(-1, 3); e = np.sort(np.stack([f, np.roll(f, -1, 1)], 2).reshape(-1, 2), 1); o = np.lexsort(e.T); fi = np.repeat(np.arange(len(f)), 3)[o]; e = e[o]; k = np.nonzero((e[1:] == e[:-1]).all(1))[0]; E, pa = e[k], np.c_[fi[k], fi[k + 1]]
    p, r = clip('Standing', False); b = fit.skinned(v[ids] / 1000, j[ids], w[ids], p[0], r[0]) * 1000; L0 = np.linalg.norm(b[E[:, 0]] - b[E[:, 1]], axis=1); ok = L0 > 2.5
    for role in ('Attack', 'Hit', 'Death', 'Walking', 'Sprint', 'Fidget'):
        p, r = clip(role, False); best = []
        for i in range(0, len(p), 2):
            x = fit.skinned(v[ids] / 1000, j[ids], w[ids], p[i], r[i]) * 1000; l = np.linalg.norm(x[E[:, 0]] - x[E[:, 1]], axis=1) / np.maximum(L0, 1); n = unit(fnormals(x, f)); best.append((np.percentile(l[ok], 99.5), np.percentile(l[ok], .5), ((n[pa[:, 0]] * n[pa[:, 1]]).sum(1) < -.35).sum()))
        b_ = A(best); print(f'{side} {role:8s} longest 0.5 % of edges x{b_[:, 0].max():.2f} (f{2 * b_[:, 0].argmax()})  shortest x{b_[:, 1].min():.2f}  folded edges {b_[:, 2].max():.0f} (f{2 * b_[:, 2].argmax()})  corpse/last {b_[-1, 0]:.2f} {b_[-1, 2]:.0f}')
