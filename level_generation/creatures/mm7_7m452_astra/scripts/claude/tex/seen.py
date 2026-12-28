"""seen.py: share of 60 directions from which each triangle of the figure can be seen, best of several poses -> work/tex/seen.npy (parts that never show get few texels)"""
from tx import *
from geo import Tree
from kit import Rig, clips
b = Rig(str(Z / 'rig.npz')); cl = clips(str(P / 'work/claude/clips.npz')); r = np.random.default_rng(1); D_ = un(r.normal(size=(60, 3))); D_ = D_[D_[:, 2] > -.75]; best = np.zeros(len(b.f))
for c, k in (('Standing', 0), ('Walking', 8), ('Walking', 25), ('Jog', 5), ('Jog', 15), ('Attack', 12), ('Attack', 24), ('Hit', 8), ('Dead', 0), ('Death', 12)):
    R, p = cl[c]; v = b.skin(R[k], p[k]); T = Tree(v, b.f); t = v[b.f]; n = un(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])); s = np.zeros(len(t))
    for w in ((.34, .33, .33), (.7, .15, .15), (.15, .7, .15), (.15, .15, .7)):
        o = np.einsum('ijk,j->ik', t, w) + n * 8e-4
        for d in D_: f = n @ d > .08; q = np.zeros(len(t)); q[f] = ~(T.ray(o[f], np.tile(d, (f.sum(), 1)), 4.)[0] < 4.); s += q
    best = np.maximum(best, s / (4 * len(D_)))
np.save(W / 'seen.npy', best); ar = np.linalg.norm(np.cross(b.v[b.f][:, 1] - b.v[b.f][:, 0], b.v[b.f][:, 2] - b.v[b.f][:, 0]), axis=1) / 2
for t in np.unique(b.tag): k = b.tag == t; print(f'{t:8s} area {ar[k].sum() * 1e4:6.0f} cm2, never seen {ar[k & (best == 0)].sum() / ar[k].sum():.2f}, seldom {ar[k & (best < .03)].sum() / ar[k].sum():.2f}')
