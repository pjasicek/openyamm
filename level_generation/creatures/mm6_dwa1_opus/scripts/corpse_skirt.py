"""The corpse's skirt: one calm sheet over hips and thighs, solved for the last frame of Death (a turn per strip bone) and faded in while he goes down. Reads the raw Death of the last solve (work/tmp/part_Death.npz), so it may run
again and again; rewrites Death and Dead in work/clips.npz. Called by c_clips.sh full."""
import sys
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro, Slerp
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = dict(np.load(P / 'work/clips.npz')); raw = np.load(P / 'work/tmp/part_Death.npz'); V, W, B, BR = g['v'].astype(float), g['w'].astype(float), g['pos'], g['R']; NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; PN = np.array([str(x) for x in g['parts']])[g['part']]; base = np.array([x.split('.')[0] for x in PN]); F = g['f']; NS = 10
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12); rv = lambda a: Ro.from_rotvec(a).as_matrix(); lg = lambda M: Ro.from_matrix(M).as_rotvec()
R, p = raw['Death|R'].copy(), raw['Death|p'].copy(); n = len(R); sb = [[ix[f'Skirt{k}_{l}'] for l in (1, 2)] for k in range(NS)]
def skin(R_, p_, m): A = R_ @ BR.transpose(0, 2, 1); t = p_ - np.einsum('jab,jb->ja', A, B); return np.einsum('vj,jab,vb->va', W[m], A, V[m], optimize=True) + W[m] @ t
# the legs first: the fall leaves the left thigh drawn up by 64 degrees and turned by 76, which no cloth covers. Dead he lies stretched out: small bends, knees and toes on the ground
LEG = {s: [ix[f'B_{s}_{k}'] for k in ('Thigh', 'Calf', 'Foot', 'Toe0')] for s in 'LR'}; PA = g['parent'].astype(int); rel = lambda R_, j: (R_[PA[j]] @ BR[PA[j]].T).T @ R_[j] @ BR[j].T; tgt = {}
def put(R_, p_, js, ms):
    for j, m in zip(js, ms): q = R_[PA[j]] @ BR[PA[j]].T; R_[j] = q @ m @ BR[j]; p_[j] = p_[PA[j]] + q @ (B[j] - B[PA[j]])
for s, sg in (('L', 1), ('R', -1)):
    js = LEG[s]; lm = np.nonzero(np.isin(PN, [f'{k}.{s}' for k in ('Leg', 'Boot', 'BootCuff', 'BootSole')]))[0]; m0 = np.array([lg(rel(R[-1], j)) for j in js]); pri = m0 * np.array([.30, .45, .8, 1.])[:, None]; pri[0] = [np.radians(-14), sg * np.radians(-6), sg * np.radians(12)]; toe = np.isin(PN[lm], [f'Boot.{s}'])
    def fit(x, out=None):
        Q, q = R[-1].copy(), p[-1].copy(); y = x.reshape(4, 3); put(Q, q, js, [rv(v) for v in y]); X = skin(Q, q, lm); z_ = X[:, 2]
        if out is not None: out += [y, z_]
        return 4e3 * (np.maximum(0, .004 - z_) ** 2).sum() + 40 * np.sort(z_[toe])[:12].mean() + 6 * z_.mean() + ((y - pri) ** 2 * np.array([2.5, 3, 3, 40])[:, None]).sum()
    o = []; r_ = minimize(fit, pri.ravel(), method='L-BFGS-B'); fit(r_.x, o); tgt[s] = [rv(v) for v in o[0]]; print('corpse leg', s, 'thigh', np.degrees(m0[0]).round(), '->', np.degrees(o[0][0]).round(), 'calf', np.degrees(o[0][1]).round(), 'foot', np.degrees(o[0][2]).round(), 'lowest mm', round(float(o[1].min() * 1000), 1), flush=True)
ul = ss(.80, 1.27, np.arange(n) / 30)      # he lands first, then the legs slide straight; half-way each thigh is raised as far as the floor asks
for s in 'LR':
    lm = np.nonzero(np.isin(PN, [f'{k}.{s}' for k in ('Leg', 'Boot', 'BootCuff', 'BootSole')]))[0]; ms = [[a_ @ rv(lg(a_.T @ b_) * ul[f]) for a_, b_ in zip([rel(R[f], j) for j in LEG[s]], tgt[s])] for f in range(n)]; th = np.zeros(n)
    def low(f, t): Q, q = R[f].copy(), p[f].copy(); put(Q, q, LEG[s], [rv([t, 0, 0]) @ ms[f][0], *ms[f][1:]]); return skin(Q, q, lm)[:, 2].min(), Q, q
    for f in np.flatnonzero(ul > 0): th[f] = next((t for t in np.radians(np.arange(0, 30, .5)) if low(f, t)[0] > .0015), .5)
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d
    th = gaussian_filter1d(maximum_filter1d(th, 5), 1.6) * (ul > 0); th[-6:] = np.minimum(th[-6:], 0); print('corpse leg', s, 'raised by degrees', np.degrees(th[20:]).round(1).tolist())
    for f in np.flatnonzero(ul > 0): _, R[f], p[f] = low(f, th[f])
LM = np.nonzero(np.isin(base, ('Leg', 'Boot', 'BootCuff', 'BootSole')))[0]; low_ = np.array([skin(R[f], p[f], LM)[:, 2].min() for f in range(n)]); print('legs, lowest per frame mm', (low_[14:] * 1000).round().astype(int).tolist())
SM = np.nonzero(PN == 'Skirt')[0]; po = np.full(len(V), -1); po[SM] = np.arange(len(SM)); _, wa, wi = np.unique(np.round(V[SM], 5), axis=0, return_index=True, return_inverse=True); wi = wi.ravel(); Fw = wi[po[F[PN[F[:, 0]] == 'Skirt']]]; VW = V[SM][wa]; WM = SM[wa]
fn0 = np.cross(VW[Fw[:, 1]] - VW[Fw[:, 0]], VW[Fw[:, 2]] - VW[Fw[:, 0]]); ce = VW[Fw].mean(1); outer = (fn0[:, :2] * (ce[:, :2] - [0, -.005])).sum(1) > 0; Fo = Fw[outer]      # the outside of the skirt
E = np.unique(np.sort(np.vstack([Fw[:, [0, 1]], Fw[:, [1, 2]], Fw[:, [2, 0]]]), 1), axis=0); Lr = np.linalg.norm(VW[E[:, 0]] - VW[E[:, 1]], axis=1); E, Lr = E[Lr > .006], Lr[Lr > .006]; qu = {}
for f_, t_ in enumerate(Fo):
    for k in range(3): qu.setdefault(tuple(sorted((t_[k], t_[k - 1]))), []).append(f_)
qp = np.array([v for v in qu.values() if len(v) == 2]); fnr = lambda X: unit(np.cross(X[Fo[:, 1]] - X[Fo[:, 0]], X[Fo[:, 2]] - X[Fo[:, 0]])); cr = (fnr(VW)[qp[:, 0]] * fnr(VW)[qp[:, 1]]).sum(1)
bc = np.array([(1, 1, 1), (1.5, 1.5, 0), (0, 1.5, 1.5), (1.5, 0, 1.5), (3, 0, 0), (2, .5, .5), (.5, 2, .5), (.5, .5, 2)]) / 3; smp = lambda X: np.einsum('bi,fic->fbc', bc, X[Fo]).reshape(-1, 3)      # points all over the cloth
Rs, ps = R[-1], p[-1]; G0 = Rs[0] @ BR[0].T; X_ = skin(Rs, ps, np.arange(len(V))); legs = [F[np.isin(PN[F[:, 0]], [f'Leg.{s}', f'BootCuff.{s}'])] for s in 'LR']; b5 = np.array([(i, j, 4 - i - j) for i in range(5) for j in range(5 - i)]) / 4
def cloud(X): o = []; [o.append((np.einsum('bi,fic->fbc', b5, X[T]).reshape(-1, 3), np.repeat(unit(np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]])), len(b5), 0))) for T in legs]; return o
def sd(X, cl, tr): d, i = tr.query(X); s = ((X - cl[0][i]) * cl[1][i]).sum(-1); return np.where(s < -.6 * d, -d, d)      # beyond an open end of the leg the offset runs along it: that is not inside
CL = cloud(X_); TR = [cKDTree(a[0]) for a in CL]; C0 = cloud(V); rest = np.min([sd(smp(VW), a, cKDTree(a[0])) for a in C0], 0); lo_ = smp(VW)[:, 2] < .72; room = np.where(lo_, np.clip(rest, .004, .009), np.minimum(rest, .004))
def pose(x):
    Ra, pa = Rs.copy(), ps.copy(); x = x.reshape(NS, 3, 3)      # per strip: turn of the upper bone, of the lower one, shift of the upper one (in 5 cm)
    for k, (a, b) in enumerate(sb): Ra[a] = G0 @ rv(x[k, 0]) @ BR[a]; pa[a] = ps[0] + G0 @ (B[a] - B[0] + .05 * x[k, 2]); Ra[b] = Ra[a] @ BR[a].T @ rv(x[k, 1]) @ BR[b]; pa[b] = pa[a] + Ra[a] @ BR[a].T @ (B[b] - B[a])
    return Ra, pa
def cost(x, w=1., say=None):
    X = skin(*pose(x), WM); Y = smp(X); pen = np.max([np.maximum(0, room - sd(Y, a, t)) for a, t in zip(CL, TR)], 0); fl = np.maximum(0, .003 - X[:, 2]); l = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) / Lr; N = fnr(X); bend = np.maximum(0, cr - (N[qp[:, 0]] * N[qp[:, 1]]).sum(1) - .05); y = x.reshape(NS, 3, 3)
    if say: print('death skirt', say, 'in the legs mm', round(float((pen - room).max() * 1000), 1), 'points in', int((pen > room).sum()), 'under the floor', round(float(fl.max() * 1000), 1), 'stretch', round(float(l.max()), 2), 'shortest', round(float(l.min()), 2), 'creases over 90 deg', int((bend > .95).sum()), 'mean', round(float(bend.mean()), 3), flush=True)
    return w * 3e3 * (pen ** 2).sum() + 3e4 * (fl ** 2).sum() + 12 * (np.maximum(0, l - 1.35) ** 2).sum() + 6 * (np.maximum(0, .6 - l) ** 2).sum() + 4 * (bend ** 2).sum() + 2. * ((y - np.roll(y, 1, 0)) ** 2).sum() + .02 * (x ** 2).sum() + 6 * (np.maximum(0, np.linalg.norm(y[:, 2], axis=1) - .7) ** 2).sum() + 150 * np.maximum(X[:, 2] - .02, 0).mean()
x0 = np.concatenate([np.concatenate([lg(G0.T @ Rs[a] @ BR[a].T), lg((Rs[a] @ BR[a].T).T @ Rs[b] @ BR[b].T), np.zeros(3)]) for a, b in sb]); cost(x0, say='before'); best = None
def solve(a):
    nm, s = a
    for w in (.2, 1, 6): s = minimize(cost, s, args=(w,), method='L-BFGS-B', options=dict(maxiter=60, maxfun=6000)).x
    return cost(s, 6, nm), s
from multiprocessing import get_context
with get_context("fork").Pool(4) as pool: best = min(pool.map(solve, (('as it was', x0), ('half', x0 * .5), ('rest', x0 * 0), ('smooth', np.mean([np.roll(x0.reshape(NS, 3, 3), k, 0) for k in (-1, 0, 1)], 0).ravel()))), key=lambda q: q[0])
cost(best[1], say='chosen'); Rb, pb = pose(best[1]); t = np.arange(n) / 30; ub = ul; hA = R[:, 0] @ BR[0].T
for a, b in sb:
    for i in (a, b): m = np.einsum('nji,njk->nik', hA, R[:, i]); d = lg(np.einsum('nji,jk->nik', m, G0.T @ Rb[i])); R[:, i] = hA @ m @ rv(d * ub[:, None])
    for i, j in ((a, 0), (b, a)): q = p[:, j] + np.einsum('nij,j->ni', R[:, j] @ BR[j].T, B[i] - B[j] + (G0.T @ (pb[a] - ps[0]) - (B[a] - B[0]) if i == a else 0)); p[:, i] = p[:, i] * (1 - ub[:, None]) + q * ub[:, None]
c['Death|R'], c['Death|p'] = R, p; c['Dead|R'], c['Dead|p'] = np.repeat(R[-1:], 31, 0), np.repeat(p[-1:], 31, 0); np.savez(P / 'work/clips.npz', **c); print('CORPSE SKIRT done')
