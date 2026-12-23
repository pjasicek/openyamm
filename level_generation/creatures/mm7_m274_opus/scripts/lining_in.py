"""The cape's lining is coarser than the cape: its straight edges cut out through the troughs of the folds. Pulls the lining's inner vertices into the cape (rest pose, along the
cape's own inward normal) until its faces stay behind the outer sheet in every pose. Vertices, faces, weights and UVs stay. lining_in.py [check | write]. write: work/rig.npz, work/frozen/rig.npz, geo_Body.npz (both)"""
import sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import fast; from pose import Fig
G = Fig(); mode = sys.argv[1] if len(sys.argv) > 1 else 'check'; V0 = G.V.copy(); CI = G.F[G.fp == 'CapeIn']; CO = G.F[G.fp == 'Cape']; MARGIN, CAP = .0025, .024
uni, inv = np.unique(V0.round(6), axis=0, return_inverse=True); inv = inv.ravel(); onC = np.zeros(len(uni), bool); onC[inv[np.unique(CO)]] = True      # a vertex on the cape's border belongs to both sheets
oth = np.zeros(len(uni), bool); oth[inv[np.unique(G.F[G.fp != 'CapeIn'])]] = True; vi = np.unique(CI); mov = vi[~oth[inv[vi]]]
e = np.sort(np.concatenate([inv[CI][:, [0, 1]], inv[CI][:, [1, 2]], inv[CI][:, [2, 0]]]), 1); q, c = np.unique(e, axis=0, return_counts=True); rim = np.zeros(len(uni), bool); rim[np.unique(q[c == 1])] = True; mov = mov[~rim[inv[mov]]]; M = np.zeros(len(V0), bool); M[mov] = True
nc = fast.vnormals(uni, inv[CO]); inn = np.zeros_like(V0); d_, h_ = fast.nearest(V0[mov], V0, CO, .2); tri = CO[h_]; fnn = np.cross(V0[tri[:, 1]] - V0[tri[:, 0]], V0[tri[:, 2]] - V0[tri[:, 0]]); axis = np.array([0, 0, 0.]); L = fast.vnormals(uni, inv[CI])[inv]; inn[mov] = L[mov]      # the lining's own normal looks into the cape
print('lining faces', len(CI), 'vertices', len(vi), 'may move', len(mov), 'rest distance to the cape mm', np.percentile(d_ * 1000, [0, 50, 100]).round(1))
ue = inv[CO]; ed = np.sort(np.concatenate([ue[:, [0, 1]], ue[:, [1, 2]], ue[:, [2, 0]]]), 1); q, c = np.unique(ed, axis=0, return_counts=True); BO = np.isin(ue, np.unique(q[c == 1])).any(1)      # at an open border inside and outside are not defined
k = 7; B = np.array([(i, j, k - i - j) for i in range(k + 1) for j in range(k + 1 - i)]) / k; FR = [(c, f) for c in G.names if c not in ('Dead', 'Death') for f in range(0, G.n(c), 3)]; push = np.zeros(len(V0)); own = M[CI].any(1); S = CI[own]
def pass_(frames, fix):
    worst = np.zeros(len(V0)); st = {}
    for c, f in frames:
        X, _ = G.mesh(c, f); Y = np.einsum('kc,tcd->tkd', B, X[S]); d, h = fast.nearest(Y.reshape(-1, 3), X, CO, .06); h0 = h
        fn = np.cross(X[S[:, 1]] - X[S[:, 0]], X[S[:, 2]] - X[S[:, 0]]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-12; Q = Y + fn[:, None] * .045; n_ = Y.shape[0] * Y.shape[1]; hit = fast.pierce(np.vstack([(Y + fn[:, None] * -.0002).reshape(-1, 3), Q.reshape(-1, 3)]), np.c_[np.arange(n_), np.arange(n_) + n_], X, CO)      # really outside: the cape lies on the lining's inner side
        real = hit & (h0 >= 0) & ~BO[np.maximum(h0, 0)] & (d > -.0002) & (d < .040); d = np.where(real, d, -1).reshape(len(S), -1); d[:, (B * 1.).max(1) > 2] = -1; d = np.where(np.einsum('kj,tj->tk', B, M[S] * 1.) < .34, -1, d); v = np.where(d > -.5, d + MARGIN, 0); r = st.setdefault(c, [0, 0, 0]); r[0] = max(r[0], d.max() * 1000); r[1] += int((d > .0005).sum()); r[2] += d.size
        for j in range(3):
            w = B[:, j]; m = np.where(w > .12, v * (.4 + .6 * w), 0).max(1); np.maximum.at(worst, S[:, j], m)
    if not fix: return st
    u = np.zeros(len(uni)); np.maximum.at(u, inv, np.maximum(worst, 0)); return u[inv] * M
say = lambda t, st: print(t, {c: f'{r[0]:.0f} mm, {100 * r[1] / r[2]:.2f} %' for c, r in st.items()})
say('before', pass_(FR, False))
if mode == 'write':
    for it in range(45):
        a = pass_(FR, True); new = np.minimum(push * .94 + a * .6, CAP)      # it slides back out wherever the folds leave room, so it does not press into the robe
        it % 9 == 8 and print('  pass', it, 'max push mm', round(new.max() * 1000, 1), 'moved by', round(np.abs(new - push).max() * 1000, 2)); push, old = new, push; G.V = V0 + inn * push[:, None]
        pass
    say('after', pass_(FR, False)); g = dict(np.load(P / 'work/rig.npz')); g['v'] = G.V; print('moved', int((push > 1e-4).sum()), 'push mm', np.percentile(push[mov] * 1000, [50, 75, 90, 100]).round(1))
    for p in (P / 'work/rig.npz', P / 'work/frozen/rig.npz'): np.savez(p, **g)
    for p in (P / 'work/geo_Body.npz', P / 'work/frozen/geo_Body.npz'):
        z = dict(np.load(p)); v = z['v'].copy(); f, ri = z['f'].ravel(), z['ri'].ravel(); assert np.abs(V0[ri] - v[f]).max() < 5e-5; v[f] = G.V[ri]; assert np.abs(G.V[ri] - v[f]).max() < 5e-5; z['v'] = v; np.savez(p, **z)
    print('written')
