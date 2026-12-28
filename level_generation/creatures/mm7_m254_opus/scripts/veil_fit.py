"""After panel 2, Q1: the head cloth in the blow. Side flaps and back panel are laid over the collar as one cloth: per frame the three joints B_Cloth_* start swung well out, above rim, studs and shoulders, and sink until they lie on them; they pull back to the hanging cloth, their edges keep their lengths. Called after collar_fit; the joints are leaves and may be shifted (hang.POS)."""
from motion import *
from nb import Tree
J3 = [ix[f'B_Cloth_{b}'] for b in 'BLR']; HD = ix['B_Head']; BC = np.array([[a, b, 2 - a - b] for a in range(3) for b in range(3 - a)]) / 2
m_ = isp('HeadCloth') & (W[:, J3].sum(1) > .03); T_ = FC[m_[FC].all(1)]; U, T = np.unique(T_, return_inverse=True); T = T.reshape(-1, 3); c_ = V[T_].mean(1); n_ = np.cross(V[T_[:, 1]] - V[T_[:, 0]], V[T_[:, 2]] - V[T_[:, 0]]); LIN = T[(n_ * (c_ - [0, 0, 0]) * [1, 1, 0]).sum(1) < 0]            # the lining: looks to the neck
E_ = np.unique(np.sort(np.vstack([T[:, :2], T[:, 1:], T[:, [2, 0]]]), 1), axis=0); L0 = np.linalg.norm(V[U][E_[:, 0]] - V[U][E_[:, 1]], axis=1); E_, L0 = E_[L0 > .006], L0[L0 > .006]; WU = W[U]; LOW = WU[:, J3].sum(1)
OB = {k: np.flatnonzero(isp(*n)) for k, n in dict(collar=('Collar',), studs=('Studs',), arm=('ShoulderCap', 'UpperArm')).items()}; MARG = dict(collar=.004, studs=.0015, arm=.008)
def fit(R, p, CU, OT, tell='', mg=1., win=None):
    n = len(R); A = R @ BR.transpose(0, 2, 1); t = p - np.einsum('njab,jb->nja', A, Bp); H = A[:, HD]; pose = lambda sel, f: np.einsum('vj,jab,vb->va', W[sel], A[f], V[sel], optimize=True) + W[sel] @ t[f]
    cf = FC[isp('Collar')[FC].all(1)]; 
    def place(f, x):                                       # skinned cloth and its derivatives (points, 18, 3)
        a, b = A[f].copy(), t[f].copy(); D = np.zeros((len(U), 18, 3))
        for i, j in enumerate(J3):
            z = x[i * 6:i * 6 + 6]; q = rv(z[:3]); o = H[f] @ (Bp[j] + z[3:] / 10) + t[f, HD]; a[j] = H[f] @ q; b[j] = o - a[j] @ Bp[j]; l = V[U] - Bp[j]; w = WU[:, j]
            for k in range(3): d = np.zeros(3); d[k] = 1e-4; D[:, i * 6 + k] = w[:, None] * (l @ (H[f] @ (rv(z[:3] + d) - q) / 1e-4).T); D[:, i * 6 + 3 + k] = w[:, None] * H[f][:, k] / 10
        return np.einsum('vj,jab,vb->va', WU, a, V[U], optimize=True) + WU @ b, D
    def world_(f):
        ob = {k: pose(s, f) for k, s in OB.items()}; ct = Tree(pose(CU, f), OT); s = OB['collar']; tri = np.searchsorted(s, cf); mid = (BC @ ob['collar'][tri]).reshape(-1, 3); aT = FC[isp('ShoulderCap', 'UpperArm')[FC].all(1)]; ob['collar'] = mid; s2 = OB['arm']; return ob, ct, Tree(ob['arm'], np.searchsorted(s2, aT)), np.einsum('vj,jab,vb->va', np.eye(NJ)[np.full(len(U), HD)] * 1., A[f], V[U], optimize=True) + t[f, HD]
    def resid(f, x, near_, w_, kn):
        y, D = place(f, x); ob, ct, at, hang_ = w_; r, J = [], []; deep = 0.
        def add(v, j): r.append(v); J.append(j)
        lin = Tree(y, LIN)
        for k, q in ob.items():                            # collar, studs, shoulders against the lining
            c, i, d = lin.near(q, 1.); s = ((q - c) * lin.N[i]).sum(1); g_ = (d < .05) & (np.abs(s) > .97 * d) & (s < MARG[k] * mg)
            if not g_.any(): continue
            c, i, s = c[g_], i[g_], s[g_]; tr = LIN[i]; e0, e1, e2 = y[tr[:, 1]] - y[tr[:, 0]], y[tr[:, 2]] - y[tr[:, 0]], c - y[tr[:, 0]]; d00, d01, d11, d20, d21 = [(a * b).sum(1) for a, b in ((e0, e0), (e0, e1), (e1, e1), (e2, e0), (e2, e1))]; dn = np.maximum(d00 * d11 - d01 ** 2, 1e-18); b1 = (d11 * d20 - d01 * d21) / dn; b2 = (d00 * d21 - d01 * d20) / dn; bc = np.c_[1 - b1 - b2, b1, b2]; N = lin.N[i]; Dc = np.einsum('nk,nkpc->npc', bc, D[tr]); add(6 * (MARG[k] * mg - s), 6 * np.einsum('npc,nc->np', Dc, N)); deep = max(deep, -s.min() * 1000)
        yl = np.einsum('kc,fcd->fkd', BC, y[LIN]).reshape(-1, 3); Dl = None
        for tr_, m in ((ct, .004 * mg), (at, .008 * mg)):  # the lining against the collar's outer sheet and the shoulders
            c, i, d = tr_.near(yl, 1.); s = ((yl - c) * tr_.N[i]).sum(1); g_ = (d < .05) & (np.abs(s) > .8 * d) & (s < m)
            if g_.any(): k = np.flatnonzero(g_); Dk = np.einsum('nk,nkpc->npc', BC[k % len(BC)], D[LIN[k // len(BC)]]); add(4 * (m - s[k]), -4 * np.einsum('npc,nc->np', Dk, tr_.N[i[k]])); deep = max(deep, -s[k].min() * 1000)
        g0 = .10 * LOW / math.sqrt(len(U)) * 6; add((g0[:, None] * (y - hang_)).ravel(), np.moveaxis(g0[:, None, None] * D, 1, 2).reshape(-1, 18))
        dv = y[E_[:, 1]] - y[E_[:, 0]]; l = np.linalg.norm(dv, axis=1); q = l / L0 - 1; ws = np.where(q > .12, .045, np.where(q < -.25, .060, .012)); add(ws * q, (ws / L0 / l)[:, None] * np.einsum('nc,npc->np', dv, D[E_[:, 1]] - D[E_[:, 0]]))
        rg = np.tile([.004] * 3 + [.050] * 3, 3); add(rg * x, np.diag(rg)); add(kn * (x - near_), kn * np.eye(18)); return np.concatenate(r), np.vstack(J), deep, (l / L0)
    def solve(f, x, near_, kn, it=22):
        w_ = world_(f); r, J, dp, l = resid(f, x, near_, w_, kn); lam = 1e-4
        for _ in range(it):
            S = np.linalg.solve(J.T @ J + lam * np.eye(18), -J.T @ r); m = np.abs(S).max(); S *= min(1, .12 / max(m, 1e-9)); z = x + S; r2, J2, d2, l2 = resid(f, z, near_, w_, kn)
            if (r2 @ r2) < (r @ r) * 1.02: x, r, J, dp, l = z, r2, J2, d2, l2; lam = max(lam * .5, 1e-6)
            else: lam *= 6
            if lam > 10 or np.abs(S).max() < 5e-4: break
        return x, r @ r, dp, l
    OUT_ = np.r_[.95, 0, 0, 0, .1, 0, 0, -.95, 0, .1, 0, 0, 0, .95, 0, -.1, 0, 0]; X = np.zeros((n, 18)); res = []
    for f in range(n): X[f], *q = solve(f, OUT_.copy(), np.zeros(18), 0., 40); res.append(q)
    print(tell, 'cloth over the collar: swing deg B L R', [np.degrees(np.linalg.norm(X[:, i * 6:i * 6 + 3], axis=1)).round().astype(int).tolist() for i in range(3)]); print('   deep mm', [round(q[1]) for q in res], 'edges %.2f..%.2f' % (min(q[2].min() for q in res), max(q[2].max() for q in res)))
    for sg in (1.6, 1.2):
        Y = gaussian_filter1d(X, sg, axis=0, mode='nearest'); res = []
        for f in range(n): X[f], *q = solve(f, Y[f].copy(), Y[f], .02, 12); res.append(q)
    X = gaussian_filter1d(X, .8, axis=0, mode='nearest')
    if win:                                                # outside the blow the cloth hangs as in the other clips
        B0 = np.concatenate([np.c_[Ro.from_matrix(np.einsum('nji,njk->nik', H, A[:, j])).as_rotvec(), np.zeros((n, 3))] for j in J3], 1); a, b, c, d = win; k = ss(a, b, np.arange(n)) * ss(d, c, np.arange(n)); X = B0 + k[:, None] * (X - B0)
    res = [resid(f, X[f], X[f], world_(f), 0.)[2:] for f in range(n)]
    print(tell, 'after: swing deg', [np.degrees(np.linalg.norm(X[:, i * 6:i * 6 + 3], axis=1)).round().astype(int).tolist() for i in range(3)]); print('   deep mm', [round(q[0]) for q in res], 'edges %.2f..%.2f' % (min(q[1].min() for q in res), max(q[1].max() for q in res)), 'shift mm', (np.abs(X.reshape(n, 3, 6)[:, :, 3:]).max() * 100).round())
    return {j: (H @ rv(X[:, i * 6:i * 6 + 3]), np.einsum('nab,nb->na', H, Bp[j] + X[:, i * 6 + 3:i * 6 + 6] / 10) + t[:, HD]) for i, j in enumerate(J3)}
def off_shoulder(R, p, CU, OT, base, X, side, tell='', rounds=4):
    """The collar's corner and front edge of one side, taken from the search of collar_fit (X: 12 values per frame about base = [(joint, Q, q), ...]): Newton steps bring the leather out of cap, arm and chest, keep its edges' lengths and stay near X."""
    n = len(R); A0 = R @ BR.transpose(0, 2, 1); t0 = p - np.einsum('njab,jb->nja', A0, Bp); C = fr(R, ix['B_Spine2']); js = [b[0] for b in base]; o = 1 if side == 'L' else -1
    m = isp('Collar') & (W[:, js].sum(1) > .03); F_ = FC[isp('Collar')[FC].all(1)]; F_ = F_[m[F_].any(1)]; U_, T2 = np.unique(F_, return_inverse=True); T2 = T2.reshape(-1, 3); WU_ = W[U_]; out_ = {tuple(sorted(x)) for x in CU[OT].tolist()}; lin_ = T2[[tuple(sorted(x)) not in out_ for x in F_.tolist()]]
    e = np.unique(np.sort(np.vstack([T2[:, :2], T2[:, 1:], T2[:, [2, 0]]]), 1), axis=0); l0 = np.linalg.norm(V[U_][e[:, 0]] - V[U_][e[:, 1]], axis=1); e, l0 = e[l0 > .006], l0[l0 > .006]
    bodies = {k: FC[np.isin(part[FC[:, 0]], [i for i, x in enumerate(PARTS) if x in nm])] for k, nm in dict(arm=(f'ShoulderCap.{side}', f'UpperArm.{side}', f'Elbow.{side}'), trunk=('Trunk',)).items()}; bodies['trunk'] = bodies['trunk'][(V[bodies['trunk']].mean(1)[:, 0] * o > .02) & (V[bodies['trunk']].mean(1)[:, 2] > 1.05)]; BU = {k: np.unique(f, return_inverse=True) for k, f in bodies.items()}
    BB = np.array([[a, b, 3 - a - b] for a in range(4) for b in range(4 - a)]) / 3
    rest_ = {k: np.minimum(.004, np.maximum(Tree(V[u], i.reshape(-1, 3)).near((BC @ V[U_][T2]).reshape(-1, 3), 1.)[2] - .001, .0005)) for k, (u, i) in BU.items()}
    def place(f, x):
        a, b = A0[f].copy(), t0[f].copy(); D = np.zeros((len(U_), 12, 3))
        for i, (j, Q, q) in enumerate(base):
            z = x[i * 6:i * 6 + 6]; M = C[f] @ rv(z[:3]) @ C[f].T @ Q[f]; a[j] = M; b[j] = q[f] + C[f] @ (z[3:] / 10) - M @ Bp[j]; l = V[U_] - Bp[j]; w = WU_[:, j]
            for k in range(3): d = np.zeros(3); d[k] = 1e-4; M2 = C[f] @ rv(z[:3] + d) @ C[f].T @ Q[f]; D[:, i * 6 + k] = w[:, None] * (l @ ((M2 - M) / 1e-4).T); D[:, i * 6 + 3 + k] = w[:, None] * C[f][:, k] / 10
        return np.einsum('vj,jab,vb->va', WU_, a, V[U_], optimize=True) + WU_ @ b, D
    def world_(f): r = {}; [r.__setitem__(k, (lambda y: (Tree(y, i.reshape(-1, 3)), (BB @ y[i.reshape(-1, 3)]).reshape(-1, 3)))(np.einsum('vj,jab,vb->va', W[u], A0[f], V[u], optimize=True) + W[u] @ t0[f])) for k, (u, i) in BU.items()]; return r
    def resid(f, x, near_, w_, kn):
        y, D = place(f, x); r, J = [kn * (x - near_)], [kn * np.eye(12)]; deep = 0.; sheet = Tree(y, lin_); mid = (BC @ y[T2]).reshape(-1, 3)
        for k, (tr_, pts) in w_.items():
            c, i, d = tr_.near(mid, 1.); s = ((mid - c) * tr_.N[i]).sum(1); g_ = (d < .055) & (np.abs(s) > .7 * d) & (s < rest_[k])
            if g_.any(): q = np.flatnonzero(g_); Dk = np.einsum('nk,nkpc->npc', BC[q % len(BC)], D[T2[q // len(BC)]]); r.append(3 * (rest_[k][q] - s[q])); J.append(-3 * np.einsum('npc,nc->np', Dk, tr_.N[i[q]])); deep = max(deep, -s[q].min() * 1000)
            if k == 'trunk': continue
            c, i, d = sheet.near(pts, 1.); s = ((pts - c) * sheet.N[i]).sum(1); g_ = (d < .045) & (np.abs(s) > .95 * d) & (s < .003)      # the lining looks at the arm
            if g_.any(): c, i, s = c[g_], i[g_], s[g_]; tr = lin_[i]; e0, e1, e2 = y[tr[:, 1]] - y[tr[:, 0]], y[tr[:, 2]] - y[tr[:, 0]], c - y[tr[:, 0]]; d00, d01, d11, d20, d21 = [(a * b).sum(1) for a, b in ((e0, e0), (e0, e1), (e1, e1), (e2, e0), (e2, e1))]; dn = np.maximum(d00 * d11 - d01 ** 2, 1e-18); b1 = (d11 * d20 - d01 * d21) / dn; b2 = (d00 * d21 - d01 * d20) / dn; bc = np.c_[1 - b1 - b2, b1, b2]; Dc = np.einsum('nk,nkpc->npc', bc, D[tr]); r.append(3 * (.003 - s)); J.append(3 * np.einsum('npc,nc->np', Dc, sheet.N[i])); deep = max(deep, -s.min() * 1000)
        dv = y[e[:, 1]] - y[e[:, 0]]; l = np.linalg.norm(dv, axis=1); q = l / l0 - 1; ws = np.where(q > .15, .040, np.where(q < -.3, .030, .006)); r.append(ws * q); J.append((ws / l0 / l)[:, None] * np.einsum('nc,npc->np', dv, D[e[:, 1]] - D[e[:, 0]])); return np.concatenate(r), np.vstack(J), deep, l / l0
    def solve(f, x, near_, kn, it):
        w_ = world_(f); r, J, dp, l = resid(f, x, near_, w_, kn); lam = 1e-4
        for _ in range(it):
            S = np.linalg.solve(J.T @ J + lam * np.eye(12), -J.T @ r); m_ = np.abs(S).max(); S *= min(1, .10 / max(m_, 1e-9)); z = x + S; r2, J2, d2, l2 = resid(f, z, near_, w_, kn)
            if (r2 @ r2) < (r @ r): x, r, J, dp, l = z, r2, J2, d2, l2; lam = max(lam * .5, 1e-6)
            else: lam *= 6
            if lam > 10 or np.abs(S).max() < 5e-4: break
        return x, dp, l
    say = lambda X, w: (lambda q: print(tell, side, w, 'deep mm', [round(a[0]) for a in q], 'edges %.2f..%.2f' % (min(a[1].min() for a in q), max(a[1].max() for a in q))))([resid(f, X[f], X[f], world_(f), 0.)[2:] for f in range(n)]); say(X, 'collar before'); on = np.flatnonzero(np.abs(X).max(1) > .02)
    for k in range(rounds):
        Y = gaussian_filter1d(X, 1.1, axis=0, mode='nearest') if k else X.copy()
        for f in on: X[f] = solve(f, Y[f].copy(), Y[f], .010 if k == 0 else .018, 25)[0]
        if k > rounds - 3: continue
        cost_ = lambda f, x: (lambda r: r @ r)(resid(f, x, Y[f], world_(f), .010)[0]); have = {f: cost_(f, X[f]) for f in on}
        for way in (on, on[::-1]):                         # a frame that is stuck takes over the way of its neighbour
            for a_, f in zip(way[:-1], way[1:]):
                if have[f] < .004: continue
                x = solve(f, X[a_].copy(), Y[f], .010, 25)[0]; c = cost_(f, x)
                if c < have[f] * .9: X[f], have[f] = x, c
    X = gaussian_filter1d(X, .6, axis=0, mode='nearest'); X[0] = X[-1] = 0; say(X, 'collar after'); q = [(lambda r: r @ r)(resid(f, X[f], X[f], world_(f), 0.)[0]) for f in range(n)]; print('   cost', round(sum(q) * 1e4, 1), 'worst', round(max(q) * 1e4, 1), 'at', int(np.argmax(q))); return X, sum(q) + 3 * max(q)
if __name__ == '__main__':                                 # on finished clips: veil_fit.py in.npz out.npz clip
    import sys, hang
    C = dict(np.load(sys.argv[1])); k = sys.argv[3]; R, p = C[k + '|R'], C[k + '|p']
    for j, (Q, q) in fit(R, p, hang.CU, hang.OT, k).items(): R[:, j] = Q @ BR[j]; p[:, j] = q
    np.savez_compressed(sys.argv[2], **C)
