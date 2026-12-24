"""poke.py [clips]: skin that lies under the vest at rest must not come out of it: the arm's skin sampled inside its triangles against the vest's outside, every second frame."""
import sys
import garments as G
from anim import *
from geo import tri
d = np.load(P / 'work/clips.npz'); A = F[np.isin(fp, ('Arm.L', 'Arm.R', 'Head'))]; VF = F[fp == 'Vest']; BC = np.array([(a, b, 1 - a - b) for a in np.linspace(0, 1, 5) for b in np.linspace(0, 1 - a, 5)]); q0 = np.einsum('sk,fkc->fsc', BC, r.V[A]).reshape(-1, 3); D0, i0, p0_, _, n0 = Tree(r.V, VF).near(q0, .04); u = (i0 >= 0) & (((q0 - p0_) * n0).sum(1) < -.003) & (np.repeat(r.V[A].mean(1)[:, 2], len(BC)) < 1.44); fi = np.repeat(np.arange(len(A)), len(BC))[u]; bc = np.tile(BC, (len(A), 1))[u]
for c in sys.argv[1:] or sorted({k.split('|')[0] for k in d.files}):
    w = (0, 0, None); fr = []; n = len(d[c + '|R'])
    for f in range(0, n, 2 if n < 60 else 6):
        X = r.skin(d[c + '|R'][f:f + 1], d[c + '|p'][f:f + 1])[0]; q = np.einsum('nk,nkc->nc', bc, X[A[fi]]); dd, i, p_, _, nn = Tree(X, VF).near(q, .04); s = np.where(i < 0, -1, ((q - p_) * nn).sum(1)); s = np.where(np.abs(s) < .6 * dd, -1, s); j = int(s.argmax())
        if s[j] > .0005: fr.append(f)
        if s[j] > w[0]: w = (float(s[j]), f, (str(fp[(A[fi[j]] == F).all(1).argmax()]), r.V[A[fi[j]]].mean(0).round(3).tolist()))
    print(c, 'skin out of the vest mm', round(1000 * w[0], 1), 'frame', w[1], w[2], 'frames', fr, flush=True)
