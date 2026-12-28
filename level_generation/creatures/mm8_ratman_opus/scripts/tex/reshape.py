"""reshape.py: the changes of shape after review panel 1, on the frozen mesh (same points, same triangles, same UVs) -> work/frozen/rig_1.npz, from which mend.py goes on. Always starts from rig_0.npz.
Arms fuller with a round elbow, two more twist joints per forearm, waist wider, crotch higher, left calf and right boot fuller, right knee less deep, tail fuller, the laces laid anew. Numbers against the sprite: review/panel1/panel.md (P2, P3, P8, P9, P12)."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import body as B
from scipy.interpolate import PchipInterpolator
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[2]; Z = P / 'work/frozen'; r = dict(np.load(Z / 'rig_0.npz')); F, fp, mat = r['f'], r['fpart'].astype(str), r['mat'].astype(str); v0 = r['v'].astype(float); v = v0.copy(); w = r['w'].astype(float); nm = [str(x) for x in r['names']]
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); un = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12); of = lambda *n: np.unique(F[np.isin(fp, n)]); back = lambda q, sg: q * np.c_[sg, -np.ones(len(q)), np.ones(len(q))]; key = lambda x, *k: PchipInterpolator(*np.array(k, float).T)(np.clip(x, k[0][0], k[-1][0]))
def lap(u, tri, x, it, lam):
    """evens out a surface, points held by lam (n) = 0"""
    e = np.unique(np.sort(np.vstack([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), 1), axis=0); e = np.searchsorted(u, e); A = coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(len(u),) * 2).tocsr(); n = np.maximum(np.asarray(A.sum(1)), 1)
    for _ in range(it): x = x + lam[:, None] * (A @ x / n - x)
    return x
# ---- arms: a middle line with a rounded elbow; every point goes away from it by the wanted share
L1, L2 = np.linalg.norm(B.E_ - B.S_), np.linalg.norm(B.H_ - B.E_); t = np.linspace(-.10, L1 + L2 + .12, 900); raw = np.where((t < L1)[:, None], B.S_ + np.outer(t, B.ua), np.where((t < L1 + L2)[:, None], B.E_ + np.outer(t - L1, B.fa), B.H_ + np.outer(t - L1 - L2, B.HX))); from scipy.ndimage import gaussian_filter1d
line = gaussian_filter1d(raw, .020 / (t[1] - t[0]), axis=0, mode='nearest'); line[[0, -1]] = raw[[0, -1]]; TL = cKDTree(line)
u = of('Arms', 'Vest', 'Head'); q = B.sp(v0[u]); sg = np.where(v0[u][:, 0] >= 0, 1., -1.); d, i = TL.query(q); s = t[i]; c = line[i]; tg = un(np.gradient(line, axis=0))[i]; rad = q - c; rad -= (rad * tg).sum(1)[:, None] * tg
E_ = L1; k = key(s, (-.10, .10), (-.03, .15), (.04, .185), (.12, .23), (.22, .235), (E_ - .03, .19), (E_ + .03, .17), (E_ + .08, .20), (E_ + .16, .215), (E_ + .24, .19), (E_ + .30, .15), (E_ + .33, .11), (E_ + .36, .05), (E_ + .40, 0), (E_ + .45, 0))
da = B.arm(q) - B.trunk(q); a = ss(.060, -.025, da) * ss(.115, .165, q[:, 0]) * ss(-.13, .02, s); arms = np.isin(u, of('Arms')); a = np.where(arms & (s > .10), 1., a); dq = rad * (k * a)[:, None]
h = (q - B.H_) @ B.HAND.T; bk = ss(.004, .016, h[:, 2]) * ss(-.02, .02, h[:, 0]) * ss(.105, .075, h[:, 0]) * arms; dq += np.outer(bk * .0030, B.HAND[2])                # the back of the hand, not its palm: the grip stays
v[u] += back(dq, sg); print('arms: points moved', int((np.linalg.norm(dq, axis=1) > 1e-3).sum()), 'most mm', (np.linalg.norm(dq, axis=1).max() * 1e3).round(1))
A = of('Arms'); qa = B.sp(v[A]); ia = TL.query(qa)[1]; sa = t[ia]; ro = np.linalg.norm(qa - line[ia], axis=1); lam = .6 * ss(.095, .04, np.abs(sa - L1)); r2 = lap(A, F[fp == 'Arms'], ro[:, None], 6, lam)[:, 0]; r2 *= 1 + (np.average(ro, weights=lam) / np.average(r2, weights=lam) - 1) * lam / .6; v[A] = back(line[ia] + (qa - line[ia]) * (r2 / ro)[:, None], np.where(v0[A][:, 0] >= 0, 1., -1.)); print('elbow rounded (only outwards and inwards), most mm', (np.abs(r2 - ro).max() * 1e3).round(1))      # the points keep their place along the arm and round it, so the paint does not slide
# ---- two more twist joints in each forearm, and a wider bend at the elbow
SHARE = dict(T1=.28, T=.55, T2=.80); par, pos, R = list(r['parent']), list(r['pos']), list(r['R']); NW = {}
for side, kx in (('L', 1), ('R', -1)):
    f_ = nm.index(f'B_{side}_Forearm')
    for x, at in (('ForearmTwist1', .30), ('ForearmTwist2', .76)): nm.append(f'B_{side}_{x}'); par.append(f_); pos.append(back(((B.E_ + (B.H_ - B.E_) * at))[None], np.array([kx]))[0]); R.append(R[f_]); w = np.c_[w, np.zeros(len(w))]
    m = np.flatnonzero((np.isin(np.arange(len(v)), A)) & (np.sign(v0[:, 0]) == kx)); q = B.sp(v0[m]); ix = lambda n: nm.index(f'B_{side}_{n}'); hand = [j for j, n in enumerate(nm) if n.startswith((f'B_{side}_Hand', f'B_{side}_Finger'))]; U, UT, FA, T0, T1, T2 = (ix(n) for n in ('UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist', 'ForearmTwist1', 'ForearmTwist2'))
    up, fo = w[m][:, [U, UT]].sum(1), w[m][:, [FA, T0]].sum(1); tot = up + fo; bis = un(B.ua + B.fa); e = ((q - B.E_) @ bis); el = ss(-.050, .046, e); el = np.where(np.abs(e) < .09, el, fo / np.maximum(tot, 1e-9)); tw = w[m, UT] / np.maximum(up, 1e-9); tw = np.where(up > .02, tw, 0.)
    f = np.clip((q - B.E_) @ B.fa / L2, 0, 1); hat = np.zeros((len(m), 4)); N_ = np.array([.10, .34, .56, .80]); j = np.clip(np.searchsorted(N_, f) - 1, 0, 2); g = ss(0, 1, np.clip((f - N_[j]) / (N_[j + 1] - N_[j]), 0, 1)) * .4 + .6 * np.clip((f - N_[j]) / (N_[j + 1] - N_[j]), 0, 1); hat[np.arange(len(m)), j] = 1 - g; hat[np.arange(len(m)), j + 1] = g
    w[m, U], w[m, UT] = tot * (1 - el) * (1 - tw), tot * (1 - el) * tw; w[np.ix_(m, [FA, T1, T0, T2])] = (tot * el)[:, None] * hat
r['names'], r['parent'], r['pos'], r['R'] = np.array(nm), np.array(par), np.array(pos), np.array(R)
# ---- waist: the vest over the lower ribs; what lies under it goes along
u = of('Vest', 'Head', 'Belt', 'StrapEnd'); x = v0[u]; zz = x[:, 2]; yc = np.interp(zz, [.90, 1.0, 1.10, 1.20, 1.30], [.115, .105, .085, .035, -.03]); on = np.where(np.isin(u, of('Belt', 'StrapEnd')), .35, 1.); kx = key(zz, (.86, .035), (.93, .075), (1.0, .125), (1.08, .135), (1.17, .095), (1.26, .035), (1.32, 0)) * on; ky = key(zz, (.86, .03), (.93, .06), (1.0, .095), (1.08, .095), (1.17, .06), (1.26, .02), (1.32, 0)) * on; v[u] += np.c_[x[:, 0] * kx, (x[:, 1] - yc) * ky, 0 * zz]
# ---- trousers: the crotch goes up, the pull is spread over the inner legs; left calf wider, right knee less deep
u = of('Trousers'); x = v0[u]; zz = x[:, 2]; CR = .635; up = np.where(zz < CR, key(zz, (.33, 0), (.45, .018), (.55, .050), (CR, .070)), key(zz, (CR, .070), (.72, .046), (.82, .016), (.92, 0))); mid = ss(.125, .035, np.abs(x[:, 0])); v[u, 2] += up * mid; v[u, 0] -= np.sign(x[:, 0]) * np.minimum(up * mid * .55 * ss(.80, .64, zz), np.maximum(np.abs(x[:, 0]) - .004, 0) * .6)      # and inwards by what the legs spread below, so that the thighs keep their breadth
for sgn, zk, amt in ((1, (.24, .30, .38, .47, .56), .17), (-1, (.24, .30, .38, .47, .56), 0.)):
    kk = ss(.03, .06, x[:, 0] * sgn); cx = sgn * np.interp(zz, [.11, .49, .86], [.1798, .1713, .1000]); p = key(zz, (.20, .75), (.30, 1.), (.40, 1.), (.50, .45), (.60, 0)); v[u, 0] += (x[:, 0] - cx) * amt * p * kk
kk = ss(.03, .06, -x[:, 0]); cy = -np.interp(zz, [.11, .49, .86], [-.117, .062, -.105]); p = np.exp(-((zz - .50) / .085) ** 2); v[u, 1] += (x[:, 1] - cy) * -.12 * p * kk
# ---- right boot: shaft and ankle fuller
u = of('Boots', 'Laces'); x = v0[u]; zz = x[:, 2]; kk = (x[:, 0] < 0); cx = -np.interp(zz, [.11, .49], [.1798, .1713]); cy = -np.interp(zz, [.05, .11, .49], [-.105, -.100, .062]); p = .16 * ss(.045, .115, zz) * ss(.40, .30, zz); d = np.c_[x[:, 0] - cx, x[:, 1] - cy]; v[u, :2] += d * (p * kk)[:, None]; BT = u
# ---- tail
u = of('Tail'); x = v0[u] * [1, -1, 1]; c = B.TAILT.c; i = cKDTree(c).query(x)[1]; f = i / (len(c) - 1); rad = x - c[i]; p = key(f, (0, .20), (.25, .23), (.5, .28), (.75, .23), (.92, .12), (1, 0)); v[u] += rad * p[:, None] * [1, -1, 1]
# ---- laces: even crosses between two rows of holes, from the cuff down to the instep; same strips, laid anew
for sd in (1, -1):
    T = F[(fp == 'Boots')]; T = T[v0[T].mean(1)[:, 0] * sd > 0]; n = np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]]); n = un(n); g = np.array([[1 - a - b, a, b] for a in np.linspace(0, 1, 9) for b in np.linspace(0, 1, 9) if a + b <= 1.0001]); S = np.einsum('kc,fcx->kfx', g, v[T]).reshape(-1, 3); fi = np.tile(np.arange(len(T)), len(g)); fw = np.array([B.FD[0] * sd, -B.FD[1], 0]); rt = np.array([B.FD[1], B.FD[0] * sd, 0]); ok = n[fi] @ (fw + [0, 0, .4]) > .25; S, fi = S[ok], fi[ok]
    cx = lambda z: np.c_[sd * np.interp(z, [.05, .11, .49], [.190, .1798, .1713]), -np.interp(z, [.05, .11, .49], [-.06, -.117, .062]), z]
    tr2 = cKDTree(np.c_[S @ rt, S[:, 2]])
    def on(a, z, lift):                                    # the front of the leather at a metres beside its middle line, height z
        m0 = cx(np.atleast_1d(z)); q = np.c_[m0 @ rt + a, z]; dd, i = tr2.query(q, 12); best = i[np.arange(len(q)), (S[i] @ fw - 3 * dd).argmax(1)]; nn = un(np.array([np.mean(n[fi[j]], 0) for j in i])); return S[best] + nn * np.reshape(lift, (-1, 1)), nn
    G = np.unique(F[(fp == 'Laces')]); G = G[v0[G][:, 0] * sd > 0].reshape(16, 9); hw = lambda z: .0165 + .0075 * ss(.12, .29, z); zs = np.linspace(.306, .118, 8); strips = [(zs[i], zs[i + 1], q_) for i in range(7) for q_ in (1, -1)] + [(zs[0], zs[0], 1), (zs[7], zs[7], 1)]
    for W_, (za, zb, q_) in zip(G, strips):
        z = np.array([za, (za + zb) / 2, zb]); a = np.array([-hw(za), 0, hw(zb)]) * q_; mid_ = .0034 if q_ > 0 else .0016; flat = za == zb; c, nn = on(a, z, [-.0024, mid_, -.0024]); tt = un(np.gradient(c, axis=0)); wd = np.array([.0036, .0044, .0036]); hh = np.array([.0022, .0026, .0022])
        for j in range(3): n_ = un(nn[j] - (nn[j] @ tt[j]) * tt[j]); b = np.cross(tt[j], n_); v[W_[j * 3:j * 3 + 3]] = [c[j] - b * wd[j] - n_ * .0022, c[j] + n_ * hh[j], c[j] + b * wd[j] - n_ * .0022]
        tri = F[(F[:, 0][:, None] == W_).any(1)]; fn = np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]]).sum(0)
        if fn @ nn[1] < 0: v[W_] = v[W_][[2, 1, 0, 5, 4, 3, 8, 7, 6]]
    tb = np.unique(T); j = cKDTree(v0[tb]).query(v[G.ravel()])[1]; w[G.ravel()] = w[tb[j]]
# ---- four influences
for i in range(len(w)):
    if (w[i] > 0).sum() > 4: o = np.argsort(w[i])[:-4]; w[i][o] = 0
w[w < .004] = 0; w /= w.sum(1)[:, None]; r['v'], r['w'] = v.astype(r['v'].dtype), w.astype(r['w'].dtype); np.savez(Z / 'rig_1.npz', **r); print('joints', len(nm), 'moved most mm by part', {p_: round(float(np.linalg.norm(v[of(p_)] - v0[of(p_)], axis=1).max() * 1e3), 1) for p_ in np.unique(fp)})
k = dict(np.load(P / 'work/rig.npz')); k.update({x: r[x] for x in ('v', 'w', 'names', 'parent', 'pos', 'R')}); np.savez_compressed(P / 'work/rig.npz', **k)
