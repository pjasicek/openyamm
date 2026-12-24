"""Step 1c: the form for the clothes: the body without head, hands and feet, bust, navel and cleft bridged as cloth does -> work/suit.npz (mesh), work/form.npz (attributes)"""
from limb import *
B = Mesh.load(P / 'work/body.npz'); rg = np.load(P / 'work/body_rig.npz'); bn = [str(x) for x in rg['bn']]; W, J = rg['W'], {n: j for n, j in zip(bn, rg['J'])}; v, f, _ = B.p['Body']; f = np.asarray(f)
g = lambda *k: W[:, [i for i, n in enumerate(bn) if any(x in n for x in k)]].sum(1)
hand, arm, foot = g('wrist', 'finger', 'metacarpal'), g('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'), g('foot', 'toe')
k = (hand[f].mean(1) < .5) & (v[f].mean(1)[:, 2] < 1.50); sv, sF, at = compact(v, f[k], np.c_[arm, foot, hand]); sF = np.array(sF); sv, sF, at = cc(sv, sF, 2, at); ed = edges(sF); T = tri(sF)
z, x, y = sv[:, 2], np.abs(sv[:, 0]), sv[:, 1]
bust = ss(1.10, 1.17, z) * ss(1.37, 1.31, z) * ss(.03, -.03, y) * ss(.6, .2, at[:, 0]); low = ss(.85, .90, z) * ss(1.14, 1.06, z) * ss(.075, .035, x) * ss(.3, .1, at[:, 0]); mk = np.maximum(bust, low)
import scipy.sparse as sp; from scipy.sparse.linalg import splu
def heat(v, r):
    """solver of one implicit smoothing step over a distance r (m), whatever the cell size"""
    t = v[T]; ar = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2; M = np.bincount(T.ravel(), np.repeat(ar / 3, 3), len(v)); I, K, C_ = [], [], []
    for i, j, k in ((0, 1, 2), (1, 2, 0), (2, 0, 1)): a_, b_ = t[:, i] - t[:, k], t[:, j] - t[:, k]; c = np.clip((a_ * b_).sum(1) / (np.linalg.norm(np.cross(a_, b_), axis=1) + 1e-12), .02, 20) / 2; I.append(T[:, i]); K.append(T[:, j]); C_.append(c)
    I, K, C_ = map(np.concatenate, (I, K, C_)); A = sp.coo_matrix((np.r_[C_, C_], (np.r_[I, K], np.r_[K, I])), (len(v),) * 2).tocsr(); L = sp.diags(np.asarray(A.sum(1)).ravel()) - A; return splu((sp.diags(M) + r * r / 4 * L).tocsc()), M[:, None]
lu, M = heat(sv, .030); q = sv + (lu.solve(M * sv) - sv) * mk[:, None]; lu, M = heat(q, .035); n = vnorm(q, T); d = np.zeros(len(q))
for i in range(6): p = q + n * d[:, None]; s_ = lu.solve(M * p); d = np.maximum(d, d + ((s_ - p) * n).sum(1) * mk)          # only ever outward: hollows fill, the tips stay
q = q + n * d[:, None]
sv = q; m = Mesh(); m.add('Suit', sv, sF, (.5, .5, .52)); m.save(P / 'work/suit.npz'); np.savez(P / 'work/form.npz', arm=at[:, 0], foot=at[:, 1], hand=at[:, 2])
