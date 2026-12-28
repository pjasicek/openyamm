"""Trims and plates which the coif covers in the rest pose and which come out through it in a clip."""
import sys; sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus/scripts')
import numpy as np, gate as G
r = np.load('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus/work/rig.npz', allow_pickle=True); F = r['f']; names = [str(x) for x in r['names']]; ch = names.index('B_Spine1')
part = G.part; cf = F[part[F[:, 0]] == G.PN.index('Coif')]; V0 = r['v']
def cover(o, d, X):
    """signed distance along d to the coif, nan when not met (looks 6 cm back and 12 cm out)"""
    a, b, c = X[cf[:, 0]], X[cf[:, 1]], X[cf[:, 2]]; e1, e2 = b - a, c - a; out = np.full(len(o), np.nan)
    for i in range(len(o)):
        h = np.cross(d[i], e2); det = (e1 * h).sum(1); ok = np.abs(det) > 1e-14; iv = np.where(ok, 1 / np.where(ok, det, 1), 0); s = o[i] - a; u = (s * h).sum(1) * iv; q = np.cross(s, e1); v = (q @ d[i]) * iv; t = (e2 * q).sum(1) * iv; k = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > -.06) & (t < .12)
        if k.any(): out[i] = t[k][np.argmin(np.abs(t[k]))]
    return out
if __name__ == '__main__':
    sel = [i for i in range(len(V0)) if G.PN[part[i]].startswith(('Trim.', 'Plate', 'Wing', 'Strap', 'Blade', 'Core')) and V0[i, 2] > 1.1 and V0[i, 1] > .0]; sel = np.array(sel); d0 = V0[sel] - np.array([0, .0, 0]); d0[:, 2] = 0; d0 /= np.linalg.norm(d0, axis=1)[:, None]; t0 = cover(V0[sel], d0, V0); k = t0 > .0005; sel, d0, t0 = sel[k], d0[k], t0[k]; print('covered at rest', len(sel), 'nearest mm', round(t0.min() * 1000, 1))
    for cl in ('Standing', 'Walking', 'Jog', 'Attack', 'Hit', 'Fidget', 'Death'):
        n = len(G.c[cl + '|R']); w = {}
        for f in range(0, n, 2 if n < 60 else 6):
            X = G.pose(cl, f); Rb = G.c[cl + '|R'][f][ch] @ r['R'][ch].T; d = d0 @ Rb.T; t = cover(X[sel], d, X)
            for i in np.nonzero(t < 0)[0]:
                m = G.PN[part[sel[i]]]; a = w.get(m, (0, 0, 0)); w[m] = max(a, (round(-t[i] * 1000, 1), f, 0))
        print(cl, w)
