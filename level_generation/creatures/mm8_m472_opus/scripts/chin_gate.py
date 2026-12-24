"""The neck against the jaw of the same skin: how deep neck points come through the lower face (mm), and how far the head nods and turns against the plate; straight and at the look limits. chin_gate.py; exit 1 over 4 mm."""
import sys, multiprocessing; import numpy as np; import fast; from pose import Fig; from scipy.spatial.transform import Rotation as Ro
G = Fig(); V, W, F, ix = G.V, G.W, G.F, G.ix; sk = np.char.startswith(G.fp.astype(str), 'Skin'); vs = np.char.startswith(G.vp.astype(str), 'Skin'); H = W[:, ix['B_Head']]
JAW = F[sk & (V[F].mean(1)[:, 2] > 1.478) & (V[F].mean(1)[:, 1] < -.055) & (H[F].min(1) > .9)]; e = np.sort(np.concatenate([JAW[:, [0, 1]], JAW[:, [1, 2]], JAW[:, [2, 0]]]), 1); q, k = np.unique(e, axis=0, return_counts=True); ed = np.unique(q[k == 1]); op = np.isin(JAW, ed).any(1); NK = np.flatnonzero(vs & (H < .9) & (V[:, 2] > 1.42) & (V[:, 2] < 1.56) & ~np.isin(np.arange(len(V)), ed))
def one(a):
    c, lk = a; o = (0., 0)
    for f in range(G.n(c)):
        X = G.mesh(c, f, lk); d, h = fast.nearest(X[NK], X, JAW, .05); z = np.where((h >= 0) & ~op[np.maximum(h, 0)], -d, -1).max() * 1000; o = max(o, (round(float(z), 1), f))
    return c, lk, o
if __name__ == '__main__':
    J = [(c, lk) for c in G.names for lk in ((0, 0), (0, 15), (25, 15), (-25, 15)) if c != 'Dead' and (lk == (0, 0) or c not in ('Death',))] if hasattr(G, 'names') else []
    with multiprocessing.get_context('fork').Pool(4) as pool: R = pool.map(one, J, chunksize=1)
    bad = 0; r0 = G.B[ix['B_Spine']]; h0 = G.B[ix['B_Head']]
    for c in dict.fromkeys(j[0] for j in J):
        A = G.c[c + '|R'][:, ix['B_Spine']] @ r0.T; B = G.c[c + '|R'][:, ix['B_Head']] @ h0.T; a = Ro.from_matrix(A.transpose(0, 2, 1) @ B).as_euler('zxy', degrees=True); m = {lk: o for d, lk, o in R if d == c}; bad += max(v[0] for v in m.values()) > 4
        print(f'{c:9s} neck in the jaw mm (frame): ' + ', '.join(f'{k} {v[0]:.0f} (f{v[1]})' for k, v in m.items()) + f' | head against plate: nod {a[:, 1].min():.0f}..{a[:, 1].max():.0f} turn {a[:, 0].min():.0f}..{a[:, 0].max():.0f}, at the end {a[-1].round().tolist()}')
    print('CHIN', f'{bad} over their limits' if bad else 'clean'); sys.exit(bool(bad))
