"""The mantle after panel 1, step 2: the simulated cloth of all clips (work/tmp/sim_*.npz) put onto the 20 mantle joints: joint motion and skin weights solved in turns (each point at most four joints; outer layer and lining share their weights).
-> work/ssdr.npz: w (mantle points x joints, for seat_in.py), V (bind points that give the standing shape), <clip>|M, <clip>|m (motion of each joint against its standing pose). ssdr.py [rounds]"""
import os, sys
from anim import *
from geo import edges
from scipy.optimize import nnls
CL = ('Standing', 'Walk2', 'Jog', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death'); STEP = dict(Standing=30, Fidget=3); d = dict(np.load(P / 'work/clips.npz')); MV = np.flatnonzero(BASE == 'Mantle'); hz = np.load(P / 'work/mantle_holes.npz'); nn_, h = int(hz['nn']), len(hz['uv']); io = np.r_[np.arange(nn_), 2 * nn_ + np.arange(h - nn_)]; ii = np.r_[nn_ + np.arange(nn_), nn_ + h + np.arange(h - nn_)]
J = [i for i, n in enumerate(NM) if n.startswith(('B_Mantle', 'B_Collar', 'B_Nape'))]; BD = [ix[x] for x in ('B_Spine1', 'B_L_Clavicle', 'B_R_Clavicle', 'B_L_UpperArm', 'B_R_UpperArm')]; K = BD + J; nb, nk = len(BD), len(K); Rs, ps = d['Standing|R'][0], d['Standing|p'][0]; XS = r.skin(Rs[None], ps[None])[0][MV]; x0 = XS[io]
from lining import lining
lm = np.full(len(r.V), -1); lm[MV] = np.arange(len(MV)); XS = lining(XS, lm[F[BASE[F[:, 0]] == 'Mantle']], io, ii)
lut = np.full(len(r.V), -1); lut[MV[io]] = np.arange(h); TO = lut[F[BASE[F[:, 0]] == 'Mantle']]; TO = TO[(TO >= 0).all(1)]; E = np.unique(np.sort(np.vstack([TO[:, [0, 1]], TO[:, [1, 2]], TO[:, [2, 0]]]), 1), axis=0); used = np.isin(np.arange(h), TO)
X, Mb, mb, who = [], [], [], []
for c in CL:
    fs = np.arange(0, len(d[c + '|R']), STEP.get(c, 1)); X.append(np.load(P / f'work/tmp/sim_{c}.npz')['X'][fs][:, io]); A = d[c + '|R'][fs][:, BD] @ Rs[BD].transpose(0, 2, 1); Mb.append(A); mb.append(d[c + '|p'][fs][:, BD] - np.einsum('fjab,jb->fja', A, ps[BD])); who += [(c, f) for f in fs]
X, Mb, mb = np.concatenate(X), np.concatenate(Mb), np.concatenate(mb); nf = len(X); print('frames', nf, 'points', h, 'joints', nk); fq = np.array([1.5 if c in ('Attack', 'Standing') else 1. for c, f in who])
# start: nearest joints
jp = ps[K]; D2 = ((x0[:, None] - jp[None]) ** 2).sum(2); W = np.exp(-D2 / .06 ** 2 / 2) + 1e-9; W[:, :nb] *= .05; W /= W.sum(1, keepdims=True); M = np.zeros((nf, nk, 3, 3)); m = np.zeros((nf, nk, 3)); M[:, :nb], m[:, :nb] = Mb, mb
def rigid(w, a, B):      # best turn and shift of the points a (v,3) onto B (f,v,3), weights (v)
    s = w.sum(); ca = (w[:, None] * a).sum(0) / s; cb = np.einsum('v,fvc->fc', w, B) / s; C = np.einsum('v,fva,vb->fab', w, B - cb[:, None], a - ca); U, _, Vt = np.linalg.svd(C + 1e-9 * np.eye(3)); D = np.ones((len(B), 3)); D[:, 2] = np.sign(np.linalg.det(U @ Vt)); R_ = (U * D[:, None]) @ Vt; return R_, cb - R_ @ ca
for j in range(nb, nk): M[:, j], m[:, j] = rigid(W[:, j] * used, x0, X)
Y = lambda M, m: np.einsum('fjab,vb->fvja', M, x0) + m[:, None]
LA = float(os.environ.get('LA', .10)); EPS = float(os.environ.get('EPS', .04)); ad = [[] for _ in range(h)]; [(ad[a].append(b), ad[b].append(a)) for a, b in E]; g_ = np.sqrt(fq)
err = lambda: np.linalg.norm(np.einsum('vj,fvja->fva', W, Y(M, m)) - X, axis=2)[:, used] * 1e3; N = int(sys.argv[1]) if len(sys.argv) > 1 else 14
for it in range(N):
    y = Y(M, m)      # weights
    W2 = W.copy()
    for v in np.flatnonzero(used):
        js = np.argsort(D2[v][nb:])[:9] + nb; js = np.r_[np.arange(nb), js]; A = (y[:, v][:, js] * g_[:, None, None]).transpose(0, 2, 1).reshape(-1, len(js)); b = (X[:, v] * g_[:, None]).ravel(); la = LA * math.sqrt(nf) * .3; mean = W[ad[v]].mean(0)[js] if ad[v] else W[v, js]; w = nnls(np.vstack([A, 1e2 * np.ones((1, len(js))), la * np.eye(len(js))]), np.r_[b, 1e2, la * mean])[0]
        if it >= N // 3: k = np.argsort(-w)[:4]; q = nnls(np.vstack([A[:, k], 1e2 * np.ones((1, 4)), la * np.eye(4)]), np.r_[b, 1e2, la * mean[k]])[0]; w = np.zeros(len(js)); w[k] = q
        w[w < .015] = 0; W2[v] = 0; W2[v, js] = w / w.sum()
    W = W2
    for sweep in range(3):
        y = Y(M, m); tot = np.einsum('vj,fvja->fva', W, y)
        for j in range(nb, nk):
            w = W[:, j] * used
            if w.max() < .02: continue
            k = w > 1e-4; own = y[:, k, j]; q = X[:, k] - (tot[:, k] - w[k][None, :, None] * own); tgt = q / w[k][None, :, None]; near = np.exp(-D2[:, j] / .07 ** 2 / 2) * used; a = np.vstack([x0[k], x0]); B = np.concatenate([tgt, X], 1); ww = np.r_[w[k] ** 2, EPS * near * w.max() ** 2]; M[:, j], m[:, j] = rigid(ww, a, B); new = np.einsum('fab,vb->fva', M[:, j], x0) + m[:, None, j]; tot += W[None, :, j, None] * (new - y[:, :, j]); y[:, :, j] = new
    e = err(); print(it, 'off mm p50 p95 p99 max', np.percentile(e, [50, 95, 99, 100]).round(1), flush=True)
cl = np.array([c for c, f in who]); print({c: np.percentile(e[cl == c], [50, 95, 100]).round(1).tolist() for c in CL})
# every frame of every clip with the final weights
o = {}
for c in CL:
    Xc = np.load(P / f'work/tmp/sim_{c}.npz')['X'][:, io]; A = d[c + '|R'][:, BD] @ Rs[BD].transpose(0, 2, 1); M = np.zeros((len(Xc), nk, 3, 3)); m = np.zeros((len(Xc), nk, 3)); M[:, :nb] = A; m[:, :nb] = d[c + '|p'][:, BD] - np.einsum('fjab,jb->fja', A, ps[BD]); X = Xc
    for j in range(nb, nk): M[:, j], m[:, j] = rigid(np.exp(-D2[:, j] / .06 ** 2 / 2) * used, x0, X)
    for sweep in range(14):
        y = Y(M, m); tot = np.einsum('vj,fvja->fva', W, y)
        for j in range(nb, nk):
            w = W[:, j] * used
            if w.max() < .02: continue
            k = w > 1e-4; own = y[:, k, j]; q = X[:, k] - (tot[:, k] - w[k][None, :, None] * own); near = np.exp(-D2[:, j] / .07 ** 2 / 2) * used; M[:, j], m[:, j] = rigid(np.r_[w[k] ** 2, EPS * near * w.max() ** 2], np.vstack([x0[k], x0]), np.concatenate([q / w[k][None, :, None], X], 1)); new = np.einsum('fab,vb->fva', M[:, j], x0) + m[:, None, j]; tot += W[None, :, j, None] * (new - y[:, :, j]); y[:, :, j] = new
    if c in ('Attack', 'Hit', 'Fidget', 'Standing'): M[0], m[0] = np.eye(3), 0; 
    if c in ('Attack', 'Hit', 'Fidget'): M[-1], m[-1] = np.eye(3), 0
    ang = np.degrees(np.linalg.norm(Ro.from_matrix((M[1:, nb:] @ M[:-1, nb:].transpose(0, 1, 3, 2)).reshape(-1, 3, 3)).as_rotvec(), axis=1)).reshape(-1, nk - nb); print(c, 'off mm', np.percentile(np.linalg.norm(np.einsum('vj,fvja->fva', W, Y(M, m)) - X, axis=2)[:, used] * 1e3, [50, 95, 100]).round(1), 'joints turn at most deg a frame', ang.max().round(), NM[J[int(ang.max(0).argmax())]], int(ang.max(1).argmax())); o[c + '|M'], o[c + '|m'] = M[:, nb:], m[:, nb:]
w = np.zeros((len(MV), len(NM))); w[np.ix_(io, K)] = W; w[np.ix_(ii, K)] = W; w[~np.isfinite(w).all(1)] = 0; z = w.sum(1) < .5; w[z] = 0; w[z, ix['B_Spine1']] = 1; o.update(w=w, joints=np.array(J), X0=XS); np.savez(P / 'work/ssdr.npz', **o); print('weight per joint', {NM[j]: round(float(w[:, j].sum()), 1) for j in K})
