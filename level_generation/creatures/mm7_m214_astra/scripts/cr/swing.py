"""The arrow's way from the quiver to the string, solved: directions at frames 13 to 20 and a small shift of the hand at 15 to 20, so that shaft, head and feathers keep 12 mm from bow, head and arms at every
frame and half frame, with the smoothest turn. swing.py -> work/cr/swing.json (then shot.py again)"""
import json, sys
from view import *
from scipy.spatial import cKDTree
from scipy.optimize import minimize
M = Model(face=False); c = np.load(P / 'work/cr/clips.npz'); ix = RIG.ix; R, p = c['Attack|R'], c['Attack|p']; Ar = ix['Arrow']; F = M.f[(np.isin(M.p[M.f[:, 0]], ['Bow', 'Head', 'Neck', 'Arm.L', 'Mail.L', 'Chest', 'Hand.L', 'Quiver'])) & (M.m != 'String')]
g = lambda v: (lambda T: np.concatenate([(i * T[:, 0] + j * T[:, 1] + (4 - i - j) * T[:, 2]) / 4 for i in range(5) for j in range(5 - i)]))(v[F]); V = {f: M.pose(R[f], p[f], 1.)[0] for f in range(12, 22)}; TR = {}
for f in range(13, 21):
    TR[f] = cKDTree(g(V[f])); TR[f + .5] = cKDTree(g(.5 * (V[f] + V[f + 1])))
old = json.loads((P / 'work/cr/swing.json').read_text()); tail = {f: p[f, Ar] - .386 * R[f, Ar][:, 2] - np.array(old['shift'].get(str(f), [0, 0, 0])) for f in range(12, 22)}; u = np.linspace(.01, .642, 56); rad = np.where((u > .03) & (u < .13), .019, .004); rad[-8:] = .015
d12, d21 = R[12, Ar][:, 2], R[21, Ar][:, 2]; st = [(.69, .55, -.47), (.62, .76, -.15), (.50, .83, .20), (.33, .75, .55), (.28, .40, .86), (.27, -.12, .95), (.2, -.62, .74), (.0, -.95, .3)]
def way(x):
    D = x[:24].reshape(8, 3); D = np.vstack([d12, D / np.linalg.norm(D, axis=1)[:, None], d21]); S = np.zeros((10, 3)); S[3:9] = x[24:].reshape(6, 3) * .02; return D, S
def gaps(D, S):
    o = []
    for f in range(13, 21):
        T = [tail[f + k] + S[f + k - 12] for k in (0, 1)]; a = T[0] + u[:, None] * D[f - 12]; b = T[1] + u[:, None] * D[f - 11]
        for h, s in ((0, a), (.5, .5 * (a + b))): o.append(((TR[f + h].query(s)[0] - rad)).min())
    return np.array(o)
def hand_map(fr=14):
    """how deep the rear of the arrow, held at the pinch point, sits in the drawing hand for every direction in the hand's own axes, m (0: free)"""
    import hook as K
    from scipy.interpolate import RegularGridInterpolator
    H = ix['B_R_Hand']; v = (K.skin(R[fr], p[fr]) - p[fr, H]) @ R[fr, H]; E, A_ = np.arange(-90, 91, 10), np.arange(-180, 181, 10); Z = np.zeros((len(E), len(A_)))
    for i, e in enumerate(E):
        for j, a in enumerate(A_): e_, a_ = np.radians(e), np.radians(a); d = np.array([-np.cos(e_) * np.cos(a_), np.sin(e_), np.cos(e_) * np.sin(a_)]); w = np.cross(d, [0, 1., 0] if abs(d[1]) < .95 else [1., 0, 0]); w /= np.linalg.norm(w); Z[i, j] = K.signed(K.PP - d * .006 + d * .386 + K.AP @ np.stack([w, np.cross(d, w), d]), v)[0].min()
    return RegularGridInterpolator((E, A_), np.minimum(Z + .0015, 0), bounds_error=False, fill_value=None)
HM = hand_map(); RH = R[:, ix['B_R_Hand']]
def in_hand(D): d = np.array([RH[f].T @ D[f - 12] for f in range(13, 20)]); return HM(np.c_[np.degrees(np.arcsin(np.clip(d[:, 1], -1, 1))), np.degrees(np.arctan2(d[:, 2], -d[:, 0]))])
LIM = np.array([40, 40, 40, 40, 40, 40, 36, 27, 14.])     # the arrow comes to rest on the string, it does not snap onto it
def cost(x):
    D, S = way(x); G = gaps(D, S); an = np.degrees(np.arccos(np.clip((D[1:] * D[:-1]).sum(1), -1, 1))); a2 = np.diff(D, 2, axis=0); return 4e4 * (in_hand(D) ** 2).sum() + 6e4 * (np.minimum(G[1:] - .014, 0) ** 2).sum() + 1.2 * (a2 ** 2).sum() + 6e-3 * (np.maximum(an - LIM, 0) ** 2).sum() + 220 * (S ** 2).sum() + 500 * (np.diff(S, 2, axis=0) ** 2).sum() + .05 * ((np.linalg.norm(x[:24].reshape(8, 3), axis=1) - 1) ** 2).sum()
if __name__ == '__main__':
    s0 = P / 'work/cr/swing17.json'; s0 = json.loads(s0.read_text()) if s0.exists() else None; st = [s0['way'][str(f)] for f in range(13, 21)] if s0 else st; sh = np.ravel([s0['shift'][str(f)] for f in range(15, 21)]) if s0 else np.zeros(18)
    best = None; rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 3)
    for t in range(3):
        x0 = np.r_[np.array(st).ravel(), sh / .02] + (rng.normal(0, .08, 42) * (t > 0)); q = minimize(cost, x0, method='Powell', options=dict(maxiter=7, xtol=1e-3, ftol=1e-4)); print(t, round(q.fun, 3), flush=True); best = q if best is None or q.fun < best.fun else best
    D, S = way(best.x); print('depth in the hand mm', (1000 * in_hand(D)).round(1)); print('turn per frame', np.degrees(np.arccos(np.clip((D[1:] * D[:-1]).sum(1), -1, 1))).round(0).tolist(), '\ngap mm', (1000 * gaps(D, S)).round(0).tolist(), '\n', D.round(2).tolist(), '\nshift mm', (1000 * S).round(0).tolist())
    (P / f'work/cr/swing{sys.argv[1] if len(sys.argv) > 1 else ""}.json').write_text(json.dumps(dict(cost=best.fun, way={str(f): D[f - 12].tolist() for f in range(13, 21)}, shift={str(f): S[f - 12].tolist() for f in range(15, 21)})))
