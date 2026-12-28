"""Step 4 of the mantle after panel 1 (from fit.py): the joints of ssdr.py laid clear of body, chains, arms and head, also with the head at its look limits; everything hangs on the chest. fit2.py <clips> -> work/tmp/fit_<clip>.npz"""
import sys, os
from anim import *
import scipy.linalg as sl, multiprocessing as mp
LIM = float(os.environ.get('LIMDEG', 13)); LM = float(os.environ.get('LM', 3)); ITS = int(os.environ.get('ITS', 40)); LY, LP, LD = (int(x) for x in os.environ.get('LIM', '25,10,4').split(','))
src = P / os.environ.get('CL', 'work/clips.npz'); d = dict(np.load(src)); J = np.array([ix[f'B_Mantle{x}{k}'] for x in 'ABCDEFGH' for k in (1, 2)] + [ix[x] for x in ('B_NapeCloth', 'B_CollarR', 'B_CollarF', 'B_CollarL')]); nj = len(J); REF = np.array([ix['B_Spine1']] * 20)
MV = np.flatnonzero(BASE == 'Mantle'); lut = np.full(len(r.V), -1); lut[MV] = np.arange(len(MV)); MF = lut[F[BASE[F[:, 0]] == 'Mantle']]; W = r.W[MV]
if os.environ.get('NEWW'): W = np.load(P / os.environ['NEWW'])['w']; r.W = r.W.copy(); r.W[MV] = W; vars(r).pop('I4', None)
WJ = W[:, J]; A_ = r.V[MV]
rm = {}; key = np.round(A_ / 2e-6).astype(int); _, wel = np.unique(key, axis=0, return_inverse=True); wel = wel.ravel(); U = np.unique(wel, return_index=True)[1]      # one of each welded point
fc = lambda *b: F[np.isin(BASE[F[:, 0]], b)]; BF = fc('Skin', 'Armlet', 'Chain'); BF = BF[(r.V[BF][:, :, 2].min(1) > 1.0) & ~(np.maximum(HB['L'], HB['R'])[BF].max(1) > .5)]; HF = np.vstack([fc('Head'), fc('Skin')[(r.W[fc('Skin')][:, :, ix['B_Neck']] > .5).all(1)]])
# samples of the triangles
B, I = [np.eye(3)[[0]]] * 0, []
def samples(X):
    b, i = [], []
    for k, t in enumerate(MF):
        L = max(np.linalg.norm(X[t[a]] - X[t[(a + 1) % 3]]) for a in range(3)); n = int(np.clip(np.ceil(L / .013), 1, 7)); q = np.array([(a, c, n - a - c) for a in range(n + 1) for c in range(n + 1 - a)], float) / n; q = q[(q.max(1) < 1)]; b.append(q); i.append(np.repeat(t[None], len(q), 0))
    return np.vstack([np.eye(3)[np.zeros(len(U), int)]] + b), np.vstack([np.repeat(U[:, None], 3, 1)] + i)
S0 = d['Standing|R'][0], d['Standing|p'][0]; XR = r.skin(S0[0][None], S0[1][None])[0]; SB, SI = samples(XR[MV]); print('samples', len(SI)); SW = np.einsum('sk,skj->sj', SB, WJ[SI]); act = SW.max(1) > .02; SB, SI, SW = SB[act], SI[act], SW[act]
at = lambda x: np.einsum('sk,skc->sc', SB, x[SI]); TB0 = Tree(XR, np.vstack([BF, HF])); D0 = TB0.signed(at(XR[MV]), .06)
nR = vn = None
Nn = np.cross(XR[MV][MF[:, 1]] - XR[MV][MF[:, 0]], XR[MV][MF[:, 2]] - XR[MV][MF[:, 0]]); MAR = np.clip(D0, -.002, .006); MARL = np.minimum(D0, .001)
HOLD = r.W[MV][:, [ix[x] for x in ('B_NapeCloth', 'B_Neck', 'B_Spine1', 'B_CollarR', 'B_CollarF', 'B_CollarL')]].sum(1); USED = np.isin(np.arange(len(MV)), MF)[:, None]
e = np.unique(np.sort(np.vstack([MF[:, [0, 1]], MF[:, [1, 2]], MF[:, [2, 0]]]), 1), axis=0)
from collections import defaultdict
op = defaultdict(list); [op[tuple(sorted((wel[t[a]], wel[t[(a + 1) % 3]])))].append(t[(a + 2) % 3]) for t in MF for a in range(3)]; bend = np.array([v for v in op.values() if len(v) == 2 and v[0] != v[1]]); ES = np.vstack([e, bend]); EW = np.r_[np.full(len(e), 1.), np.full(len(bend), .35)]; L0 = np.linalg.norm(XR[MV][ES[:, 0]] - XR[MV][ES[:, 1]], axis=1); ok = L0 > .002; ES, EW, L0 = ES[ok], EW[ok], L0[ok]
hat = lambda v: np.stack([np.zeros(len(v)), -v[:, 2], v[:, 1], v[:, 2], np.zeros(len(v)), -v[:, 0], -v[:, 1], v[:, 0], np.zeros(len(v))], 1).reshape(-1, 3, 3)
nk, hd = ix['B_Neck'], ix['B_Head']; HS = kin('B_Head'); NS = kin('B_Neck'); LKS = [(y, t) for y in (0, LY, -LY) for t in (0, -LP, LD) if (y, t) != (0, 0)]
def look(R, p, yaw, pit):
    R2, p2 = R.copy(), p.copy(); a, b = np.radians(yaw) / 2, np.radians(pit) / 2; q = rz([a])[0] @ rx([b])[0]
    for j in NS: R2[j] = q @ R[j]; p2[j] = p[nk] + q @ (p[j] - p[nk])
    c = p2[hd].copy()
    for j in HS: R2[j] = q @ R2[j]; p2[j] = c + q @ (p2[j] - c)
    return R2, p2
def place(R, p): return r.skin(R[None], p[None])[0]
WISH = {}; N0, N1 = int(os.environ.get('N0', 14)), int(os.environ.get('N1', 12)); RAMP = lambda it: min(max((it - N0) / N1, 0), 1) ** 2      # first the cloth's shape, then the contact
ROLL = 0
def call(a): return ONE(a)
def solve(name, wc=float(os.environ.get('WC', 60)), we=float(os.environ.get('WE', 2)), wa=float(os.environ.get('WA', 8)), wf=float(os.environ.get('WF', .4)), wt=float(os.environ.get('WT', 1.5)), sg=float(os.environ.get('SG', 1.5)), wv=float(os.environ.get('WV', 12))):
    R, p = d[name + '|R'].copy(), d[name + '|p'].copy(); n = len(R); Rs, ps = R.copy(), p.copy(); fix = {0} if name == 'Death' else {0, n - 1}; T, H = [], []
    for f in range(n):
        X = place(R[f], p[f]); T.append(Tree(X, np.vstack([BF, HF]))); H.append([] if name == 'Death' else [Tree(place(*look(R[f], p[f], y, t)), HF) for y, t in LKS])
    for k, j in enumerate(J):      # the wish: the simulated cloth, seen from the chest, without its jerks
        rel = Rs[:, REF[k]].transpose(0, 2, 1) @ Rs[:, j]; q = Ro.from_matrix(rel).as_quat(); q *= np.where(np.cumprod(np.r_[1, np.sign((q[1:] * q[:-1]).sum(1) + 1e-12)]) < 0, -1, 1)[:, None]; Rs[:, j] = Rs[:, REF[k]] @ Ro.from_quat(gaussian_filter1d(q, sg, axis=0, mode='nearest')).as_matrix()
    wish = None; w_ = P / f'work/tmp/sim_{name}.npz'; RAMP = globals()['RAMP'] if w_.exists() else (lambda it: 1.)
    if w_.exists():      # the cloth of drape.py; toward the end of a clip that returns to the stand it goes over into the standing cloth
        wish = gaussian_filter1d(np.load(w_)['X'], float(os.environ.get('SW', .8)), axis=0, mode='nearest'); X_ = r.skin(Rs, ps)[:, MV]; k_ = ss(n - 9, n - 1, np.arange(n)) if name in ('Attack', 'Hit', 'Fidget') else np.zeros(n); wish = np.concatenate([wish[ROLL:-1], wish[:ROLL + 1]]) if ROLL else wish; k_ = k_[:, None] * np.ones(len(MV)); wish = wish * (1 - k_)[..., None] + X_ * k_[..., None]; WISH[name] = wish
    loc = np.stack([r.BR[r.par[j]].T @ (r.Bp[j] - r.Bp[r.par[j]]) for j in J]); prow = {j: k for k, j in enumerate(J)}; gap0 = np.stack([np.einsum('fba,fb->fa', R[:, r.par[j]], p[:, j] - p[:, r.par[j]]) for j in J], 1); gap0 = gaussian_filter1d(gap0, 1., axis=0, mode='nearest'); m = 6 * nj; hist = []
    def one(a_):
        f, Rf, pf, wc = a_
        Dg_, g_, worst = np.zeros((m, m)), np.zeros(m), 0.
        if f in fix: return np.eye(m) * 1e9, g_, 0.
        A = Rf[J] @ r.BR[J].transpose(0, 2, 1); jp = pf[J]; xj = np.einsum('jab,vjb->vja', A, A_[:, None] - r.Bp[J][None]); X = place(Rf, pf)[MV]
        def cols(b, i, w, dr):      # rows dr . d(point): turn about the joint, shift
            arm = np.einsum('sk,skj,skjc->sjc', b, WJ[i], xj[i]); return np.concatenate([np.cross(arm, dr[:, None]), w[:, :, None] * dr[:, None]], 2).reshape(len(b), m)
        q = at(X); lim_ = MAR if name != 'Death' else np.minimum(MAR, .004)
        for k, Tr in enumerate([T[f]] + H[f]):
            q = at(X) if k == 0 else at(r.skin(*[z_[None] for z_ in look(Rf, pf, *LKS[k - 1])], MV)[0]); dd, i, near, _, nn = Tr.near(q, .06); u = q - near; pr = (u * nn).sum(1); so = np.where(pr < 0, -1., 1.); v = so * dd; want = lim_ if k == 0 else MARL; on = (i >= 0) & (v < want + .003) & ((pr > 0) | (-pr > .6 * dd))
            if wc == 0 or not on.any(): continue
            dr = np.where((dd > 4e-4)[:, None], so[:, None] * u / np.maximum(dd, 1e-9)[:, None], nn)[on]; need = (want - v)[on]; w = wc * np.where(need > 0, 1., .0); G = cols(SB[on], SI[on], SW[on], dr); G *= w[:, None]; Dg_ += G.T @ G; g_ += G.T @ (w * need); worst = max(worst, (need - want[on]).max()) if k == 0 else worst
        q = at(X)
        if name == 'Death': on = q[:, 2] < .002; G = cols(SB[on], SI[on], SW[on], np.tile([0, 0, 1.], (on.sum(), 1))) * wc; Dg_ += G.T @ G; g_ += G.T @ (wc * (.002 - q[on, 2]))
        a, b = X[ES[:, 0]], X[ES[:, 1]]; L = np.linalg.norm(a - b, axis=1); dr = (a - b) / np.maximum(L, 1e-6)[:, None]; one = np.ones((len(ES), 1)); G = cols(one, ES[:, :1], WJ[ES[:, 0]], dr) - cols(one, ES[:, 1:], WJ[ES[:, 1]], dr); w = we * EW * np.where(L > L0, 1.6, .7); G *= w[:, None]; Dg_ += G.T @ G; g_ += G.T @ (w * (L0 - L))
        if wish is not None:
            o_ = np.ones((len(MV), 1)); i_ = np.arange(len(MV))[:, None]; dv = (wish[f] - X) * USED
            for ax_ in np.eye(3): G = cols(o_, i_, WJ, np.tile(ax_, (len(MV), 1))) * wv; Dg_ += G.T @ G; g_ += G.T @ (wv * (dv @ ax_))
        for k, j in enumerate(J):      # links joined; near the simulated cloth
            s_ = slice(6 * k, 6 * k + 6); pj = r.par[j]; at_ = Rf[pj] @ gap0[f, k]; gap = pf[pj] + at_ - pf[j]; G = np.zeros((3, m)); G[:, 6 * k + 3:6 * k + 6] = np.eye(3)
            if pj in prow: q_ = prow[pj]; G[:, 6 * q_ + 3:6 * q_ + 6] = -np.eye(3); G[:, 6 * q_:6 * q_ + 3] = hat(at_[None])[0]
            wa_ = wa * (1. if k < 16 else 1.); Dg_ += wa_ ** 2 * G.T @ G; g_ += wa_ ** 2 * G.T @ gap; off = Ro.from_matrix(Rf[j] @ Rs[f, j].T).as_rotvec(); i3 = np.arange(6 * k, 6 * k + 3); Dg_[i3, i3] += wf ** 2 + LM; g_[i3] -= wf ** 2 * off; Dg_[i3 + 3, i3 + 3] += 2. + 100 * LM
        return Dg_, g_, worst
    global ONE; ONE = one; pool = mp.get_context('fork').Pool(int(os.environ.get('NP', 6)))
    for it in range(ITS):
        Of = np.zeros((n - 1, m, m))
        res = pool.map(call, [(f, R[f], p[f], wc * RAMP(it)) for f in range(n)], 1); Dg = np.stack([q[0] for q in res]); g = np.stack([q[1] for q in res]); worst = max(q[2] for q in res)
        for f in range(n - 1):
            C = R[f + 1, REF] @ R[f, REF].transpose(0, 2, 1); s = Ro.from_matrix(R[f + 1, J] @ (C @ R[f, J]).transpose(0, 2, 1)).as_rotvec(); a = np.degrees(np.linalg.norm(s, axis=1)); w = wt * (.2 + .8 * RAMP(it)) * (1 + np.maximum(a - LIM * .7, 0) / 2.5); gp = lambda f: np.einsum('jab,jb->ja', R[f, REF].transpose(0, 2, 1), 0 * p[f, J])
            for k in range(nj):
                a3 = slice(6 * k, 6 * k + 3); w2 = w[k] ** 2; Dg[f + 1][a3, a3] += w2 * np.eye(3); Dg[f][a3, a3] += w2 * np.eye(3); Of[f][a3, a3] -= w2 * C[k].T; g[f + 1][a3] -= w2 * s[k]; g[f][a3] += w2 * C[k].T @ s[k]
            for k in range(1, 16, 2):      # the outer link against the inner one: only the excess over the limit counts
                C1_ = R[f + 1, J[k - 1]] @ R[f, J[k - 1]].T; s1 = Ro.from_matrix(R[f + 1, J[k]] @ (C1_ @ R[f, J[k]]).T).as_rotvec(); a1 = math.degrees(np.linalg.norm(s1)); w2 = (wt * RAMP(it) * max(a1 - LIM * 1.2, 0) / 2.5) ** 2
                if w2 > 0:
                    A3, B3 = slice(6 * k, 6 * k + 3), slice(6 * k - 6, 6 * k - 3); E3 = np.eye(3); rows1, rows0 = ((A3, E3), (B3, -E3)), ((A3, -C1_), (B3, C1_))
                    for (i1, m1) in rows1:
                        g[f + 1][i1] -= w2 * m1.T @ s1
                        for (i2, m2) in rows1: Dg[f + 1][i1, i2] += w2 * m1.T @ m2
                    for (i1, m1) in rows0:
                        g[f][i1] -= w2 * m1.T @ s1
                        for (i2, m2) in rows0: Dg[f][i1, i2] += w2 * m1.T @ m2
                        for (i2, m2) in rows1: Of[f][i1, i2] += w2 * m1.T @ m2
        # block Thomas
        x = np.zeros((n, m)); K = [None] * n; y = [None] * n; E_ = [None] * n; D1, g1 = Dg[0], g[0]
        for f in range(n):
            if f: D1 = Dg[f] - Of[f - 1].T @ E_[f - 1]; g1 = g[f] - Of[f - 1].T @ y[f - 1]
            c = sl.cho_factor(D1, check_finite=False); y[f] = sl.cho_solve(c, g1, check_finite=False)
            if f < n - 1: E_[f] = sl.cho_solve(c, Of[f], check_finite=False)
        x[-1] = y[-1]
        for f in range(n - 2, -1, -1): x[f] = y[f] - E_[f] @ x[f + 1]
        x[list(fix)] = 0; x = x.reshape(n, nj, 6); tr = np.linalg.norm(x[..., :3], axis=2, keepdims=True); sc = np.minimum(1, .35 / np.maximum(tr, 1e-9)); x[..., :3] *= sc; ts = np.linalg.norm(x[..., 3:], axis=2, keepdims=True); x[..., 3:] *= np.minimum(1, .03 / np.maximum(ts, 1e-9)); x *= .7
        for k, j in enumerate(J): R[:, j] = Ro.from_rotvec(x[:, k, :3]).as_matrix() @ R[:, j]; p[:, j] += x[:, k, 3:]
        if it % 8 == 7 or it == ITS - 1: st = max(np.degrees(np.linalg.norm(Ro.from_matrix(R[f + 1, J] @ (R[f + 1, REF] @ R[f, REF].transpose(0, 2, 1) @ R[f, J]).transpose(0, 2, 1)).as_rotvec(), axis=1)).max() for f in range(n - 1)); print(f'{name} round {it + 1}: deepest {worst * 1e3:.1f} mm, step to the chest {st:.0f} deg, change {np.degrees(tr.max()):.2f} deg', flush=True)
    pool.terminate(); d[name + '|R'], d[name + '|p'] = R, p; pj = r.par[J]; gap = np.linalg.norm(p[:, pj] + np.einsum('fjab,jb->fja', R[:, pj], loc) - p[:, J], axis=2); X = np.stack([place(R[f], p[f])[MV] for f in range(n)]); L = np.linalg.norm(X[:, e[:, 0]] - X[:, e[:, 1]], axis=2) / np.linalg.norm(XR[MV][e[:, 0]] - XR[MV][e[:, 1]], axis=1); print('off the wish mm p50/p95', (np.percentile(np.linalg.norm(X - wish, axis=2), [50, 95]) * 1e3).round()) if wish is not None else None; print(f'{name}: links apart at most {gap.max() * 1e3:.0f} mm, edges {np.percentile(L, 1):.2f}..{np.percentile(L, 99):.2f} of rest')
if __name__ == '__main__':
    out = P / os.environ.get('OUT', 'work/clips.npz'); ROLL = 0
    for c in sys.argv[1:]:
        solve(c)
        if c in ('Walk2', 'Jog', 'Sprint'):      # a loop: once more, cut open in its middle, so that its seam is an ordinary frame
            n_ = len(d[c + '|R']); ROLL = n_ // 2; keep = d[c + '|R'].copy(), d[c + '|p'].copy(); d[c + '|R'], d[c + '|p'] = (np.concatenate([x[ROLL:-1], x[:ROLL + 1]]) for x in keep); solve(c); b = n_ - 1 - ROLL; R_, p_ = d[c + '|R'], d[c + '|p']; d[c + '|R'], d[c + '|p'] = (np.concatenate([x[b:-1], x[:b + 1]]) for x in (R_, p_)); w0 = max(np.abs(R_[0] - R_[-1]).max(), np.abs(p_[0] - p_[-1]).max()); print(c, 'cut in the middle differs by', round(float(w0), 4)); ROLL = 0
        np.savez(P / f'work/tmp/fit_{c}.npz', R=d[c + '|R'], p=d[c + '|p'])
