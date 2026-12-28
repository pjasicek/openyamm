"""After panel 1: the collar of the corpse sinks on to chest and shoulders (collar_rest.py, now for 88 joints and called by the Death clip itself). settle(c): c holds 'Death|R', 'Death|p', 'Dead|R', 'Dead|p';
lobe, flaps and corners of the last pose are fitted to the body from the stored fit (work/collar_rest.npy), the fall blends into them when he lands."""
import hang
from hang import *
from scipy.optimize import minimize
def settle(c, hit, fast=False):
    R, p = c['Dead|R'][:1].copy(), c['Dead|p'][:1].copy(); C = fr(R, ix['B_Spine2'])[0]; o = p[0, ix['B_Spine2']]; A, t = world(R, p, 0)
    body = [i for i, n in enumerate(PARTS) if n == 'Trunk' or n.startswith(('ShoulderCap', 'UpperArm', 'Arm'))]; f_ = FC[np.isin(part[FC[:, 0]], body)]; u_, i_ = np.unique(f_, return_inverse=True); BT = Tree(pskin(u_, A, t), i_.reshape(-1, 3))
    cf = FC[np.isin(FC, COL).all(1)]; cu, ci = np.unique(cf, return_inverse=True); ci = ci.reshape(-1, 3); bx = pskin(u_, A, t); HJ = {'B_Collar_B': np.array([0, -.105, 1.395]), 'B_L_Flap': np.array([.135, -.02, 1.392]), 'B_R_Flap': np.array([-.135, -.02, 1.392]), 'B_L_Corner': np.array([.200, -.02, 1.375]), 'B_R_Corner': np.array([-.200, -.02, 1.375])}
    def pose_(js, x, A, t):
        A, t = A.copy(), t.copy()
        for n, q in zip(js, np.reshape(x, (-1, 6))): Q = rv(q[:3]); h = HJ[n]; s = q[3:] / 10; M = C @ Q; A[ix[n]] = M; t[ix[n]] = (C @ (h + s - Bp[ix['B_Spine2']]) + o) - M @ h
        for s_ in 'LR':                                    # the front edges go half with the lobe, half with their flap
            l_, f_, e_ = ix['B_Collar_B'], ix[f'B_{s_}_Flap'], ix[f'B_{s_}_Front']; H = slerpR(A[l_][None], A[f_][None], np.array([.45]))[0]; q_ = (A[l_] @ Bp[e_] + t[l_]) * .55 + (A[f_] @ Bp[e_] + t[f_]) * .45; A[e_] = H; t[e_] = q_ - H @ Bp[e_]
        return A, t
    def pts(A, t): y = pskin(cu, A, t); return np.vstack([y, y[ci].mean(1), (y[ci[:, 0]] + y[ci[:, 1]]) / 2, (y[ci[:, 1]] + y[ci[:, 2]]) / 2]), y
    rest = np.vstack([V[cu], V[cu][ci].mean(1), (V[cu][ci[:, 0]] + V[cu][ci[:, 1]]) / 2, (V[cu][ci[:, 1]] + V[cu][ci[:, 2]]) / 2]); front = rest[:, 1] < .06; rim = 1 + 5 * ss(.14, .24, np.hypot(rest[:, 0], rest[:, 1] + .02))[front]
    JS = ['B_Collar_B', 'B_L_Flap', 'B_R_Flap', 'B_L_Corner', 'B_R_Corner']; BC = np.array([[a, b, 6 - a - b] for a in range(7) for b in range(7 - a)]) / 6; dense = lambda y: np.einsum('kc,fcd->fkd', BC, y[i_.reshape(-1, 3)]).reshape(-1, 3); bm, br_ = dense(bx), dense(V[u_]); bm = bm[(br_[:, 2] > 1.12) & (br_[:, 1] < .06)]; y0 = pts(A, t)[1]; e0 = np.linalg.norm(y0[ci] - y0[ci[:, [1, 2, 0]]], axis=2)
    def cost(x, tell=False):
        a, b = pose_(JS, x, A, t); y, y_ = pts(a, b); q, i, d = BT.near(y, 1.); s = ((y - q) * BT.N[i]).sum(1); d = np.where((s < -.6 * d) & (d < .06), -d, d)[front]
        fl = np.maximum(.002 - y[:, 2], 0); e = np.linalg.norm(y_[ci] - y_[ci[:, [1, 2, 0]]], axis=2); up_ = hang.signed(Tree(pskin(CU, a, b), OT), bm, .6); up_ = up_[(np.abs(up_) < .05) & ok_]; pk = np.maximum(up_ + .013, 0).sum() / 200; st = np.maximum(np.abs(e / e0 - 1) - .22, 0).mean()
        if tell: print('through the leather: %d points, worst %.0f mm |' % ((up_ > 0).sum(), up_.max() * 1000), end=' '); print('gap mm mean %.0f p90 %.0f | in the body worst %.0f mm, points under -3 mm %d | floor %.0f | stretch max %.2f' % (d.mean() * 1000, np.percentile(d, 90) * 1000, d.min() * 1000, (d < -.003).sum(), y[:, 2].min() * 1000, np.abs(e / e0 - 1).max()))
        return (np.maximum(d - .010, 0) * rim).mean() + 14 * np.maximum(.005 - d, 0).mean() + 12 * fl.mean() + pk + 1. * st + 5e-5 * float(np.square(x).sum())
    ok_ = np.ones(len(bm), bool); q_ = hang.signed(Tree(pskin(CU, A, t), OT), bm, .6); ok_ = ~(np.nan_to_num(q_, nan=-1) > -.002) & np.isfinite(q_); print('body points under the collar', ok_.sum())
    def table(x):
        y = pts(*pose_(JS, x, A, t))[0][front]; d = BT.near(y, 1.)[2] * 1000; an = np.degrees(np.arctan2(rest[front][:, 0], -rest[front][:, 1])); o_ = np.hypot(*rest[front][:, :2].T); print('gap mm at the outer rim by angle', {a: int(d[(np.abs(an - a) < 15) & (o_ > np.percentile(o_[np.abs(an - a) < 15], 60))].mean()) for a in range(-90, 91, 30)})
    f0 = P / 'work/collar_rest2.npy'; x = np.load(f0 if f0.exists() else P / 'work/collar_rest.npy'); print('corpse collar before'); cost(x, True)
    for r_ in range(0 if fast else 2): x = minimize(cost, x, method='Powell', bounds=([(-1.2, 1.2)] * 3 + [(-.45, .45)] * 3) * 5, options=dict(maxiter=2, xtol=1e-3, ftol=1e-5)).x
    np.save(f0, x); print('corpse collar after'); cost(x, True); table(x); n = len(c['Death|R']); s = (np.arange(n) - hit + 1) / 10.; g_ = np.clip(s, 0, 1) ** 2 * (3 - 2 * np.clip(s, 0, 1)); g_ = g_ - .10 * np.sin(np.clip((s - 1) / .6, 0, 1) * np.pi)
    def apply(name, g_):
        R, p = c[name + '|R'].copy(), c[name + '|p'].copy(); CC = fr(R, ix['B_Spine2'])
        for n_, q in zip(JS, x.reshape(-1, 6)):
            i = ix[n_]; h = HJ[n_]; A0 = np.einsum('nij,nkj->nik', R[:, i], np.repeat(BR[i][None], len(R), 0)); Q0 = np.einsum('nji,njk->nik', CC, A0); v0 = Ro.from_matrix(Q0).as_rotvec(); h0 = np.einsum('nji,nj->ni', CC, np.einsum('nij,j->ni', A0, h - Bp[i]) + p[:, i] - p[:, ix['B_Spine2']]) + Bp[ix['B_Spine2']]
            v1 = v0 + g_[:, None] * (q[:3] - v0); h1 = h0 + g_[:, None] * (h + q[3:] / 10 - h0); M = CC @ rv(v1); w_ = g_ != 0; R[w_, i] = (M @ BR[i])[w_]; p[w_, i] = (np.einsum('nij,nj->ni', CC, h1 - Bp[ix['B_Spine2']]) + p[:, ix['B_Spine2']] + np.einsum('nij,j->ni', M, Bp[i] - h))[w_]
        w_ = g_ != 0
        for s_ in 'LR':
            l_, f_, e_ = ix['B_Collar_B'], ix[f'B_{s_}_Flap'], ix[f'B_{s_}_Front']; AA = lambda j: R[:, j] @ BR[j].T; at_ = lambda j: p[:, j] + np.einsum('nij,j->ni', AA(j), Bp[e_] - Bp[j]); H = slerpR(AA(l_), AA(f_), np.full(len(R), .45)); R[w_, e_] = (H @ BR[e_])[w_]; p[w_, e_] = (at_(l_) * .55 + at_(f_) * .45)[w_]
        c[name + '|R'], c[name + '|p'] = R, p
    apply('Death', g_); apply('Dead', np.ones(len(c['Dead|R'])))
