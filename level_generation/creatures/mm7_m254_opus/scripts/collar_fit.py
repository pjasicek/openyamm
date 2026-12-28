"""After panel 1, P1: the collar in the blow. The outer corner and the front edge of each side (joints B_*_Corner, B_*_Front) are moved and turned per frame so that they lie over the shoulder and beside the arm: out of cap, arm and chest, close to them, no edge stretched. Called at the end of hang.dress; both joints are leaves and may be shifted (hang.POS)."""
from scipy.optimize import minimize
from motion import *
from nb import Tree
from scipy.spatial import cKDTree
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
BC = np.array([[a, b, 2 - a - b] for a in range(3) for b in range(3 - a)]) / 2
def base(R, p, s):
    """where the two joints stand by default: the corner with its flap, the front edge half way between chest and flap"""
    c, fl, co, fo = (ix[x] for x in ('B_Spine2', f'B_{s}_Flap', f'B_{s}_Corner', f'B_{s}_Front')); n = len(R); C, F = fr(R, c), fr(R, fl); pc = p[:, fl] + np.einsum('nij,j->ni', F, Bp[co] - Bp[fl]); H = slerpR(C, F, np.full(n, .45)); a = p[:, c] + np.einsum('nij,j->ni', C, Bp[fo] - Bp[c]); b = p[:, fl] + np.einsum('nij,j->ni', F, Bp[fo] - Bp[fl]); return (co, F, pc), (fo, H, a * .55 + b * .45)
class Side:
    def __init__(s, k, CU, OT, inner):
        s.k = k; o = 1 if k == 'L' else -1; s.js = [ix[f'B_{k}_Corner'], ix[f'B_{k}_Front']]; mv = W[:, s.js].sum(1) > .04; f = CU[OT]; s.f = f[mv[f].any(1)]; s.u, i = np.unique(s.f, return_inverse=True); s.t = i.reshape(-1, 3); al = FC[mv[FC].any(1)]; e = np.unique(np.sort(np.vstack([al[:, :2], al[:, 1:], al[:, [2, 0]]]), 1), axis=0); s.e = e; s.l0 = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1); q = s.l0 > .004; s.e, s.l0 = s.e[q], s.l0[q]; s.all = np.unique(s.e); s.ie = np.searchsorted(s.all, s.e)
        und = [i for i, n in enumerate(PARTS) if n in ('ShoulderCap.' + k, 'UpperArm.' + k, 'Elbow.' + k, 'Trunk')]; uf = FC[np.isin(part[FC[:, 0]], und)]; uf = uf[(V[uf][:, :, 0].mean(1) * o > .02) & (V[uf][:, :, 2].mean(1) > 1.05)]; s.bv, i = np.unique(uf, return_inverse=True); s.bt = i.reshape(-1, 3); arm = np.isin(part[uf[:, 0]], [i for i, n in enumerate(PARTS) if n.startswith(('ShoulderCap', 'UpperArm'))]); s.ba = s.bt[arm]
        d = (BC @ V[s.f].reshape(-1, 3, 3)).reshape(-1, 3); T = Tree(V[s.bv], s.bt); c, i, r = T.near(d, 1.); s.rest = r; s.cw = (BC @ W[s.f][:, :, s.js[0]][..., None])[..., 0].reshape(-1)
def fit(R, p, CU, OT, even=False, tell='', go=True):
    """-> {joint: (rotation (n,3,3) against rest, position (n,3))}"""
    n = len(R); out = {}; later = {}; cost_ = {}; done_ = {}; jobs = {}; writer = {}
    def one(k):
        S = SIDES.setdefault(k, None) or SIDES.__setitem__(k, Side(k, CU, OT, None)) or SIDES[k]; B = base(R, p, k); X = np.zeros((n, 12)); A = R @ BR.transpose(0, 2, 1); T = p - np.einsum('njab,jb->nja', A, Bp); C = fr(R, ix['B_Spine2']); o = 1 if k == 'L' else -1; Wb, Wu, Wa = W[S.bv], W[S.u], W[S.all]; bad = np.zeros(n)
        def frame(f): return A[f].copy(), T[f].copy(), Tree(np.einsum('vj,jab,vb->va', Wb, A[f], V[S.bv], optimize=True) + Wb @ T[f], S.bt)
        def place(f, a, t, x):
            for (j, Q, q), z in zip(B, x.reshape(2, 6)): M = C[f] @ rv(z[:3]) @ C[f].T @ Q[f]; a[j] = M; t[j] = q[f] + C[f] @ (z[3:] / 10) - M @ Bp[j]
        def parts_(f, x, a, t, tr):
            place(f, a, t, x); y = np.einsum('vj,jab,vb->va', Wu, a, V[S.u], optimize=True) + Wu @ t; d = (BC @ y[S.t]).reshape(-1, 3); c, i, r = tr.near(d, 1.); sg = ((d - c) * tr.N[i]).sum(1); h = np.where((sg < -.75 * r) & (r < .06), -r, r); arm = pts[f]; sh = Tree(y, S.t); c2, i2, r2 = sh.near(arm, 1.); g_ = ((arm - c2) * sh.N[i2]).sum(1); g_ = np.where((r2 < .04) & (np.abs(g_) > .8 * r2), g_, -1); ya = np.einsum('vj,jab,vb->va', Wa, a, V[S.all], optimize=True) + Wa @ t; l = np.linalg.norm(ya[S.ie[:, 0]] - ya[S.ie[:, 1]], axis=1) / S.l0; return h, g_, l
        def cost(x, f, a, t, tr, near_):
            h, g_, l = parts_(f, x, a, t, tr); return 22 * np.maximum(.006 - h, 0).mean() + 2.0 * np.maximum(.004 - h, 0).max() + 60 * np.maximum(g_ + .004, 0).mean() + 1.0 * max(g_.max() + .003, 0) + 1.2 * np.maximum(h - np.maximum(S.rest, .012) - .012, 0).mean() + 8 * (np.maximum(h - .012, 0) * S.cw).sum() / S.cw.sum() + .030 * (np.maximum(l - 1.10, 0) ** 1.5).mean() + .25 * max(l.max() - 1.25, 0) + 1.5 * (np.maximum(l - 1.25, 0) ** 2).mean() + .006 * (np.maximum(.72 - l, 0) ** 1.5).mean() + 2e-5 * (x * x).sum() + 4e-4 * (x[:6] ** 2).sum() + 6e-4 * ((x - near_) ** 2).sum()
        BB = np.array([[a, b, 3 - a - b] for a in range(4) for b in range(4 - a)]) / 3; pts = {}
        for f in range(n): v = np.einsum('vj,jab,vb->va', Wb, A[f], V[S.bv], optimize=True) + Wb @ T[f]; q_ = (BB @ v[S.ba]).reshape(-1, 3); y_ = np.einsum('vj,jab,vb->va', Wu, A[f], V[S.u], optimize=True) + Wu @ T[f]; pts[f] = q_[cKDTree(y_).query(q_)[0] < .075]
        z = np.zeros(12); base_ = []
        for f in range(n): a, t, tr = frame(f); h, g_, l = parts_(f, z, a, t, tr); base_.append((max(-h.min(), g_.max()) * 1000, l.max()))
        base_ = np.array(base_); need = (base_[:, 0] > 3.) & (np.arange(n) >= 6) & (np.arange(n) <= n - 9); print(tell, k, 'collar in the arm mm before', base_[:, 0].max().round(1), 'frames', np.flatnonzero(need).tolist(), 'stretch', base_[:, 1].max().round(2))
        if not need.any() or not go: out[B[0][0]] = B[0][1:]; out[B[1][0]] = B[1][1:]; return
        i = np.flatnonzero(need); lo, hi = max(i[0] - 3, 0), min(i[-1] + 5, n); last = np.zeros(12); w_ = P / f'work/collar_{tell}_{k}.npy'; warm = np.load(w_) if w_.exists() and len(np.load(w_)) == n else None; inw = lambda q, z: (-q, z) if o > 0 else (-z, q); bd = [(-.75, .75)] * 3 + [inw(.45, .05)] + [(-.45, .45)] * 2 + [(-1.3, 1.3)] * 3 + [inw(.9, .02)] + [(-.9, .9)] * 2      # beside the arm, not over it: only inwards
        BL, BH = np.array(bd).T
        def solve(f, st, near_, it): a, t, tr = frame(f); q = minimize(cost, np.clip(st, BL, BH), args=(f, a, t, tr, np.clip(near_, BL, BH)), method='Powell', bounds=bd, options=dict(maxiter=it, xtol=2e-3, ftol=1e-5)); return q.x, q.fun
        for f in range(lo, hi):
            st = ([warm[f]] if warm is not None else []) + [last] + ([np.array([0, .3 * o, 0, -.3 * o, -.1, .3, 0, 0, .5 * o, -.45 * o, -.1, .1])] if np.abs(last).max() < .05 and need[f] else []); r = [solve(f, s_, last, 3) for s_ in st]; X[f] = last = min(r, key=lambda q: q[1])[0]
            if f == lo: tot = 0.
            tot += min(q[1] for q in r)
        print(tell, k, 'sum of costs', round(float(tot), 3))
        def rest_(X, lo=lo, R=R, p=p, hi=hi, solve=solve, frame=frame, parts_=parts_, B=B, C=C, k=k):
            for _ in range(1):                                 # neighbours agree with one another
                Y_ = gaussian_filter1d(X, 1.0, axis=0, mode='nearest')
                global JOB; JOB = lambda f: solve(f, Y_[f], Y_[f], 2)[0]
                with ProcessPoolExecutor(8, mp_context=get_context('fork')) as ex: X[lo:hi] = list(ex.map(job, range(lo, hi)))
            X = gaussian_filter1d(X, .7, axis=0, mode='nearest'); X[:max(lo - 2, 0)] = 0; X[0] = X[-1] = 0; aft = []
            for f in range(n): a, t, tr = frame(f); h, g_, l = parts_(f, X[f], a, t, tr); aft.append((max(-h.min(), g_.max()) * 1000, l.max()))
            aft = np.array(aft); print(tell, k, 'after: deepest mm', aft[:, 0].max().round(1), 'at', int(aft[:, 0].argmax()), 'stretch', aft[:, 1].max().round(2), 'at', int(aft[:, 1].argmax()), 'edge mm', *(lambda f_: (lambda a, t, tr: (lambda l: (np.round(S.l0[l.argmax()] * 1000), V[S.e[l.argmax()]].round(2).tolist(), 'over 1.3:', int((l > 1.3).sum()), 'of', len(l)))(parts_(f_, X[f_], a, t, tr)[2]))(*frame(f_)))(int(aft[:, 1].argmax()))); np.save(P / f'work/collar_{tell}_{k}.npy', X)
            done_[k] = X.copy(); jobs[k] = B, C
        def write_(k, X):
            B, C = jobs[k]
            for m, (j, Q, q) in enumerate(B): z = X[:, m * 6:m * 6 + 6]; out[j] = (C @ rv(z[:, :3]) @ C.transpose(0, 2, 1) @ Q, q + np.einsum('nij,nj->ni', C, z[:, 3:] / 10))
        later[k] = (X, rest_); cost_[k] = tot; writer[k] = write_
    st_ = {k: P / f'work/collar_start_{k}.npy' for k in 'LR'}
    if go and even and all(q.exists() and len(np.load(q)) == n for q in st_.values()):      # the search is over: the kept way is used as it is (found by the search below and work/tmp/pol.py; delete the files after a change of the blow)
        C = fr(R, ix['B_Spine2'])
        for k in 'LR':
            B = base(R, p, k); X = np.load(st_[k])
            for m, (j, Q, q) in enumerate(B): z = X[:, m * 6:m * 6 + 6]; out[j] = (C @ rv(z[:, :3]) @ C.transpose(0, 2, 1) @ Q, q + np.einsum('nij,nj->ni', C, z[:, 3:] / 10))
        return out
    for k in 'LR': one(k)
    MIR = np.array([1, -1, -1, -1, 1, 1] * 2)              # the blow is even: both sides start from the better one (mirrored)
    if len(later) == 2 and even: m = later['L'][0] if cost_['L'] < cost_['R'] else later['R'][0] * MIR; later = {'L': (m, later['L'][1]), 'R': (m * MIR, later['R'][1])}
    for k, (X, go) in later.items(): go(X)
    if later:                                              # each side keeps the better of its own and the other's mirrored way
        import veil_fit
        for k in done_: st = [done_[k]] + ([done_[o] * MIR for o in done_ if o != k] if even else []); r = [veil_fit.off_shoulder(R, p, CU, OT, jobs[k][0], x.copy(), k, tell) for x in st]; X = min(r, key=lambda q: q[1])[0]; print(tell, k, 'way', int(np.argmin([q[1] for q in r]))); np.save(P / f'work/collar_{tell}_{k}.npy', X); writer[k](k, X)
    return out
JOB = None
def job(f): return JOB(f)
SIDES = {}
