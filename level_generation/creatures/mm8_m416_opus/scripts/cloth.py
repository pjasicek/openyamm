"""Sash ends, scarf ends, hair and quiver follow the body: a damped chain of points per part that keeps off the real mesh, low-passed over time. dress(R, root, loop) fills their bones."""
from anim import *
import sys; SG = .015 if 'Sprint' in sys.argv else .012      # distance of the sash ends from the legs: a little more in the sprint
CH = [('Sash', ('B_Sash_R1', 'B_Sash_R2', 'B_Sash_R3'), 'Tail.R', .15, SG), ('Sash', ('B_Sash_L1', 'B_Sash_L2'), 'Tail.L', .15, SG), ('Scarf', ('B_Scarf_L',), 'ScarfTail.L', .25, .006), ('Scarf', ('B_Scarf_R',), 'ScarfTail.R', .25, .006), ('Hair', ('B_Hair_L',), None, .12, .004), ('Hair', ('B_Hair_R',), None, .12, .004), ('Hair', ('B_Hair_M',), None, .12, .004)]
OBST = {'Sash': F[np.isin(fb, ('Trousers', 'Cuff', 'Shoe'))], 'Scarf': F[np.isin(fp, ('Vest', 'Collar', 'Hair', 'Bandanna'))], 'Hair': F[np.isin(fp, ('Vest', 'Collar', 'Arm.L', 'Arm.R'))]}
QF = F[np.isin(fp, ('Trousers', 'Cuff.R', 'Vest', 'Sash', 'Belt'))]; QS = np.nonzero(np.isin(PT, ('Quiver.Tube', 'Quiver.Band')))[0]; QV_ = r.V[QS] - Bp[ix['Quiver']]
VERT = {}
for kind, bs, part, k, gap in CH:
    for i, b in enumerate(bs): VERT[b] = np.nonzero((r.W[:, ix[b]] > (.2 if 'Hair' in b else .45)) & (r.W[:, ix[b]] == r.W[:, [ix[x] for x in bs]].max(1)))[0]
def between(a, b):
    """rotations that turn the unit vectors a into b by the shortest way"""
    v = np.cross(a, b); c = (a * b).sum(-1); s = np.linalg.norm(v, axis=-1); return Ro.from_rotvec(v / np.maximum(s, 1e-9)[:, None] * np.arctan2(s, c)[:, None]).as_matrix()
def hang(RR, rr, TR, bs, gap, floor, sub=6):
    """a hanging end as a chain of points: gravity, damping, fixed lengths, limited bend, pushed off the real mesh by its own cloth vertices"""
    n = len(RR); js = [ix[b] for b in bs]; m = len(js); pj = r.par[js[0]]; p0 = r.fk(RR, rr)[:, js[0]]; Q0 = RR[:, pj] @ BR[pj].T; L = [np.linalg.norm(Bp[js[i + 1]] - Bp[js[i]]) for i in range(m - 1)]; Y = [r.V[VERT[b]] - Bp[j] for b, j in zip(bs, js)]; D0 = np.array([-BR[j][:, 0] for j in js]); L.append(np.abs(Y[-1] @ D0[-1]).max()); out = np.zeros((n, m, 3, 3)); G_ = np.array([0, 0, -9.8]) / (30 * sub) ** 2
    def turn(a, b): return between(a[None], b[None])[0]
    def limit(d, a, deg):
        c = float(np.clip(d @ a, -1, 1)); w = math.radians(deg)
        if math.acos(c) <= w: return d
        u = unit(d - c * a + 1e-9); return a * math.cos(w) + u * math.sin(w)
    X = [p0[0]]
    for i in range(m): X.append(X[-1] + Q0[0] @ D0[i] * L[i])
    X = np.array(X); O = X.copy()
    for f in range(n):
        for k in range(sub):
            a = p0[max(f - 1, 0)] * (1 - (k + 1) / sub) + p0[f] * (k + 1) / sub; V = (X - O) * .975; O = X.copy(); X = X + V + G_; X[0] = a
            for i in range(m): X[i + 1] += (X[i] + unit(Q0[f] @ D0[i]) * L[i] - X[i + 1]) * (0 if floor else .003)      # the cloth remembers how it was tied
            for it in range(3):
                Rp = Q0[f]; hit = False
                for i in range(m):
                    d = unit(X[i + 1] - X[i]); rest = unit(Rp @ D0[i]); d = limit(d, rest, 80 if i == 0 else 45); X[i + 1] = X[i] + d * L[i]; Ri = turn(rest, d) @ Rp; y = Y[i] @ Ri.T + X[i]; dd, t_, q, _, nn = TR[f].near(y, .06); h = y - q; so = np.where(t_ < 0, .06, np.where((h * nn).sum(1) < 0, -dd, dd)); e = np.maximum(gap - so, 0) * (t_ >= 0)
                    if floor: fl = np.maximum(.004 - y[:, 2], 0); nn = np.where((fl > e)[:, None], [0, 0, 1.], nn); e = np.maximum(e, fl)
                    if e.max() > 1e-5:
                        w = e ** 2; lv = np.clip((y - X[i]) @ d / L[i], .3, 1); c = unit((w[:, None] * nn).sum(0) + 1e-12) * (e / lv).max(); X[i + 1] = X[i] + unit(X[i + 1] + c * .8 - X[i]) * L[i]; O[i + 1] += (X[i + 1] - O[i + 1]) * .25; Ri = turn(rest, unit(X[i + 1] - X[i])) @ Rp; hit = True
                    out[f, i] = Ri; Rp = Ri
                if not hit: break
    return np.stack([out[:, i] @ BR[j] for i, j in enumerate(js)], 1)
REST = P / 'work/cloth_rest.npz'; CB = [x for c in CH for x in c[1]] + ['Quiver']
def home(R):
    """local rotations of the hanging bones"""
    return np.stack([np.einsum('nji,njk->nik', R[:, r.par[ix[b]]], R[:, ix[b]]) for b in CB], 1)
def dress(R, root, loop=False, quiet=False, floor=False):
    n0 = len(R); R = R.copy()
    for b in [x for c in CH for x in c[1]] + ['Quiver']: j = ix[b]; R[:, j] = R[:, r.par[j]] @ BR[r.par[j]].T @ BR[j]
    rep = lambda A: np.concatenate([A[:-1]] * 4 + [A[-1:]]) if loop else np.concatenate([np.repeat(A[:1], 40, 0), A]); cut = lambda A: A[3 * n0 - 3:4 * n0 - 3] if loop else A[40:]; RR, rr = rep(R), rep(root); n = len(RR); p = r.fk(RR, rr); X = r.skin(RR, p); out = {}
    T = {k: [Tree(X[f], o) for f in range(n)] for k, o in OBST.items()}; log = {}
    for kind, bs, part, stiff, gap in CH:
        pr = ix[bs[0]]; par = r.par[pr]; up = None
        if kind == 'Sash' or (floor and kind == 'Scarf'):
            H = hang(RR, rr, T[kind], bs, gap, floor); H = np.stack([np.einsum('nij,njk->nik', RR[:, r.par[ix[bs[0]]]], smoothR(np.einsum('nji,njk->nik', RR[:, r.par[ix[bs[0]]]], H[:, i]), .8)) for i in range(len(bs))], 1)
            for i, b in enumerate(bs): RR[:, ix[b]] = H[:, i]
            continue
        for b in bs:                                             # each bone in turn: wanted direction = between the body's own and straight down, delayed; then turned until its cloth is clear
            j = ix[b]; pj = r.par[j]; RR[:, j] = RR[:, pj] @ BR[pj].T @ BR[j]; p = r.fk(RR, rr); d0 = -RR[:, j][:, :, 0]; down = np.array([0, 0, -1.]); want = unit(d0 * (1 - stiff) + down * stiff)
            acc = np.zeros((n, 3)); q = gaussian_filter1d(p[:, j], 1.5, axis=0, mode='nearest'); acc[1:-1] = (q[2:] - 2 * q[1:-1] + q[:-2]) * 900; want = unit(want - np.clip(acc, -12, 12) * (.022 if kind != 'Hair' else .010)); d = want.copy(); v = np.zeros(3)
            for f in range(1, n): v = v * .62 + (want[f] - d[f - 1]) * .24; d[f] = unit(d[f - 1] + v)             # lags behind and settles
            RR[:, j] = between(d0, d) @ RR[:, j]; vs = VERT[b]; w_ = r.W[vs, j]; Y0 = r.V[vs] - Bp[j]; push = np.zeros((n, 3)); base = RR[:, j].copy(); Lb = np.abs(Y0 @ BR[j][:, 0]).max()
            for it in range(45 if floor else 30):
                Y = np.einsum('nij,vj->nvi', RR[:, j] @ BR[j].T, Y0) + p[:, j][:, None]; worst = 0.; add = np.zeros((n, 3))
                for f in range(n):
                    dd, i_, _, _, nn = T[kind][f].near(Y[f], .05); so = np.where(i_ < 0, .05, dd); hit = Y[f] - T[kind][f].near(Y[f], .05)[2]; so = np.where((hit * nn).sum(1) < 0, -np.abs(so), np.abs(so)); a = np.maximum(gap - so, 0) * (i_ >= 0); fl = np.maximum(.003 - Y[f][:, 2], 0) if floor else 0 * a; nn = np.where((fl > a)[:, None], [0, 0, 1.], nn); a = np.maximum(a, fl); lever = np.clip(np.abs(Y0 @ BR[j][:, 0]) / Lb, .25, 1)
                    if a.max() > 0: m = a / lever; w = m ** 2; add[f] = unit((w[:, None] * nn).sum(0) + 1e-12) * m.max(); worst = max(worst, a.max())
                push = push + add * ((.1, 1, 1) if kind == 'Hair' and floor else (1, 1, 1)); s_ = gaussian_filter1d(push, 1.4, axis=0, mode='nearest') * 1.12; dn = unit(-base[:, :, 0] * Lb + s_); RR[:, j] = between(-base[:, :, 0], dn) @ base
                if worst < .001: break
            log[b] = round(1000 * worst, 1)
            q = Ro.from_matrix(np.einsum('nji,njk->nik', RR[:, pj], RR[:, j])); RR[:, j] = np.einsum('nij,njk->nik', RR[:, pj], smoothR(q.as_matrix(), 1.0))
    if floor:                                                  # lying on her back: the hair spreads on the floor beside and behind the head, one attitude that is clear of floor, collar and arm on every frame after the landing
        k0 = n - n0; w = np.r_[np.zeros(k0), ss(16, 27, np.arange(n0))]; jh = ix['B_Head']; HB = RR[:, jh] @ BR[jh].T; late = np.arange(k0 + 30, n, 4)
        for b, sx in (('B_Hair_L', 1), ('B_Hair_M', 0), ('B_Hair_R', -1)):
            j = ix[b]; p = r.fk(RR, rr); vs = np.nonzero(r.W[:, j] > .3)[0]; Y0 = r.V[vs] - Bp[j]; best = None
            for back in range(-10, 81, 10):
                for side in range(-10, 61, 10) if sx else (0,):
                    M = Ro.from_euler('xy', [back, -sx * side], degrees=True).as_matrix(); c = 0.
                    for f in late:
                        y = Y0 @ (HB[f] @ M).T + p[f, j]; dd, i_, q, _, nn = T['Hair'][f].near(y, .05); so = np.where(i_ < 0, .05, np.where(((y - q) * nn).sum(1) < 0, -dd, dd)); c += np.maximum(.002 - so, 0).max() * 3 + np.maximum(.002 - y[:, 2], 0).max() * 4 + max(np.quantile(y[:, 2], .5) - .02, 0) * .35
                    if best is None or c < best[0]: best = (c, back, side, M)
            print('   hair on the floor', b, best[1:3], round(1000 * best[0] / len(late), 1)); RR[:, j] = mix(RR[:, j], HB @ best[3] @ BR[j], w); lift = np.zeros(n); L_ = np.linalg.norm(Y0, axis=1).max(); base = RR[:, j].copy(); d0 = -base[:, :, 0]
            for _ in range(12):                                # no strand under the floor on the way there
                z = (np.einsum('nij,vj->nvi', RR[:, j] @ BR[j].T, Y0) + p[:, j][:, None])[..., 2].min(1); e = np.maximum(.004 - z, 0); lift += maximum_filter1d(e, 3)
                if e.max() < .001: break
                RR[:, j] = between(d0, unit(d0 * L_ + np.outer(gaussian_filter1d(lift, .8, mode='nearest') * 1.2, [0, 0, 1]))) @ base
    # quiver: hangs from the belt, swings a little, rides on the thigh
    j = ix['Quiver']; pj = r.par[j]; p = r.fk(RR, rr); B0 = RR[:, pj] @ BR[pj].T; d0 = -B0[:, :, 2]; want = unit(.45 * d0 + .55 * np.array([0, 0, -1.])); d = want.copy(); v = np.zeros(3)
    for f in range(1, n): v = v * .6 + (want[f] - d[f - 1]) * .25; d[f] = unit(d[f - 1] + v)
    B = between(d0, d) @ B0; TQ = [Tree(X[f], QF) for f in range(n)]; push = np.zeros((n, 3)); L_ = .45
    for it in range(45 if floor else 30):
        dn = unit(-B[:, :, 2] * L_ + gaussian_filter1d(push, 1.6, axis=0, mode='nearest') * 1.1); Q = between(-B[:, :, 2], dn) @ B; Y = np.einsum('nij,vj->nvi', Q, QV_) + p[:, j][:, None]; worst = 0.
        for f in range(n):
            dd, i_, q, _, nn = TQ[f].near(Y[f], .05); so = ((Y[f] - q) * nn).sum(1); so = np.where(i_ < 0, .05, np.where(so < 0, -dd, dd)); a = np.maximum(.004 - so, 0) * (i_ >= 0); fl = np.maximum(.003 - Y[f][:, 2], 0) if floor else 0 * a; nn = np.where((fl > a)[:, None], [0, 0, 1.], nn); a = np.maximum(a, fl)
            if a.max() > 0: w = a ** 2; push[f] += unit((w[:, None] * nn).sum(0) + 1e-12) * a.max() / .8; worst = max(worst, a.max())
        if worst < .001: break
    log['Quiver'] = round(1000 * worst, 1); RR[:, j] = Q
    if not quiet: print('   cloth, mm short of the gap:', log, flush=True)
    for b in [x for c in CH for x in c[1]] + ['Quiver']: R[:, ix[b]] = cut(RR[:, ix[b]])
    if loop:                                                   # the round before runs into its own end = this round's start, so the loop closes exactly
        H = home(R); R0 = RR[2 * n0 - 2:3 * n0 - 2]; H0 = home(R0); w = ss(.35 * (n0 - 1), n0 - 1, np.arange(n0))
        for i, b in enumerate(CB): j = ix[b]; R[:, j] = R[:, r.par[j]] @ mix(H[:, i], H0[:, i], w)
    if loop and n0 == 91: np.savez(REST, q=home(R)[0])
    elif not loop and REST.exists():                          # one-shots start and end with the cloth as it hangs in the stand
        q = np.load(REST)['q']; H = home(R); tt = np.arange(n0); w = ss(5, 0, tt) if floor else np.maximum(ss(3, 0, tt), ss(n0 - 8, n0 - 1, tt))
        for i, b in enumerate(CB): j = ix[b]; R[:, j] = R[:, r.par[j]] @ mix(H[:, i], np.repeat(q[i][None], n0, 0), w)
    return follow(R)
