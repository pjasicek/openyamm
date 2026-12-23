"""The braids ran through the rope collar and came out as cut ends. Now each leaves the beard's flank below the collar: the first HID rows are thin and lie inside the beard, the rows from there
to z LOW run down from its flank and take the weights of the beard beside them, so they move as one. Vertices, faces and UVs stay.
braid_root.py [try | write]: work/rig_try.npz, or work/rig.npz + geo_Head.npz and both copies in work/frozen/"""
import sys; from pathlib import Path; import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import fast; from pose import Fig
G = Fig(); g = dict(np.load(P / 'work/rig.npz')); N = [str(x) for x in g['parts']]; V0 = g['v'].copy(); V = V0.copy(); W = g['w'].copy(); LOW, HID = 1.42, 5; base = np.array([p.split('.')[0] for p in G.fp]); hard = G.F[np.isin(base, ('Roll', 'Mantle', 'Collar', 'Collar_rim', 'Mantle_rim'))]; Q = {}
bv = np.flatnonzero(g['part'] == N.index('Beard')); BF = G.F[G.fp == 'Beard']
def weights(v):                                            # of the beard beside each row
    for r in v: c = V[r].mean(0); d, i = cKDTree(V0[bv]).query(c, k=8); q = 1 / (d + .004) ** 2; w = (W0[bv[i]] * q[:, None]).sum(0) / q.sum(); o = np.argsort(-w)[4:]; w[o] = 0; yield w / w.sum()
W0 = W.copy()
for s, k in (('L', 1), ('R', -1)):
    v = np.flatnonzero(g['part'] == N.index('Braid.' + s)); R = v.reshape(-1, 4); c = V0[R].mean(1)
    if c[0, 2] < c[-1, 2]: R, c = R[::-1], c[::-1]
    assert np.linalg.norm(V0[R] - c[:, None], axis=2).max() < .03 and (np.diff(c[:, 2]) < 0).all(), 'rows are not in order'
    i = np.flatnonzero(c[:, 2] > LOW)[-1] + 1; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c[HID:i + 1], axis=0), axis=1))]; t = L / L[-1]; A = np.array([.066 * k, -.158, 1.545]); B = c[i]; ln = np.linalg.norm(A - B); T1 = (c[i + 1] - c[i]) / np.linalg.norm(c[i + 1] - c[i]) * ln; T0 = np.array([.50 * k, .05, -.80]) * ln
    h = t[:, None]; q = (2 * h ** 3 - 3 * h ** 2 + 1) * A + (h ** 3 - 2 * h ** 2 + h) * T0 + (3 * h ** 2 - 2 * h ** 3) * B + (h ** 3 - h ** 2) * T1; e = np.arange(HID)[:, None] / HID; q = np.vstack([A + (1 - e) * np.array([-.024 * k, -.006, .010]), q])
    sz = np.interp(np.arange(i + 1), [0, HID - 1, HID + 3], [.35, .45, 1])[:, None, None]; V[R[:i + 1]] = q[:, None] + (V0[R[:i + 1]] - c[:i + 1, None]) * sz; Q[s] = [R, c, i, k]
FR = [(n, f, a) for n in G.names if n not in ('Dead', 'Death') for f in range(0, G.n(n), 5) for a in ((-25, 0, 25) if n in ('Standing', 'Walking') else (0,))]
for it in range(9):
    for s in Q:
        R, c, i, k = Q[s]
        for r, w in zip(R[:i + 1], weights(R[:i + 1])): a = np.clip((i - np.flatnonzero(R[:, 0] == r[0])[0]) / 5, 0, 1); W[r] = w * a + W0[r] * (1 - a)
    G.V, G.W = V, W; G.nz = [(np.flatnonzero(W[:, j]), j) for j in range(len(G.N))]; need = {s: np.zeros(len(Q[s][0])) for s in Q}; poke = 0
    for n, f, a in FR:
        X, _ = G.mesh(n, f, a or None)
        for s in Q: R = Q[s][0]; d, h = fast.nearest(X[R].reshape(-1, 3), X, hard, .06); e = np.where(h >= 0, .002 - d, 0).reshape(-1, 4).max(1); e[:HID] = 0; need[s] = np.maximum(need[s], e); d, h = fast.nearest(X[R[:HID - 1]].reshape(-1, 3), X, BF, .05); poke = max(poke, float(np.where(h >= 0, d, 0).max()))
    print('pass', it, {s: (round(float(x.max() * 1000)), int(x.argmax())) for s, x in need.items()}, 'hidden rows outside the beard mm', round(poke * 1000, 1))
    if max(x.max() for x in need.values()) < .002: break
    for s in Q: R, c, i, k = Q[s]; p = gaussian_filter1d(maximum_filter1d(need[s], 3), 1.5) * .8; p[:HID] = 0; p *= np.clip((len(R) - 1 - np.arange(len(R))) / 3, 0, 1); V[R] += (p[:, None] * np.array([.0, -1, .0]))[:, None]
o = np.argsort(-W, 1); np.put_along_axis(W, o[:, 4:], 0, 1); W /= W.sum(1)[:, None]; assert np.abs(W - W0)[~np.isin(g['part'], [N.index('Braid.L'), N.index('Braid.R')])].max() < 1e-9
for s in Q: R, c = Q[s][:2]; q = V[R].mean(1); print(s, 'moved rows', Q[s][2], 'of', len(R), 'leaves the beard at', q[HID].round(3), 'visible length mm', *(round(float(np.linalg.norm(np.diff(x[HID:], axis=0), axis=1).sum()) * 1000) for x in (c, q)))
g['v'], g['w'] = V, W
if sys.argv[1:] != ['write']: np.savez(P / 'work/rig_try.npz', **g); sys.exit()
for p in (P / 'work/rig.npz', P / 'work/frozen/rig.npz'): np.savez(p, **g)
for p in (P / 'work/geo_Head.npz', P / 'work/frozen/geo_Head.npz'):
    z = dict(np.load(p)); v = z['v'].copy(); f, ri = z['f'].ravel(), z['ri'].ravel(); assert np.abs(V0[ri] - v[f]).max() < 5e-5; v[f] = V[ri]; z['v'] = v; np.savez(p, **z)
print('written')
