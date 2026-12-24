"""Step 2e: joints for the cloak. The simulated sheet of every clip is read on the game mesh's own vertices, then skinning decomposition finds BONES joints (children of the upper spine, turning and moving)
and at most four smooth weights per vertex that follow it best in all clips together. Writes work/rig.npz and work/clips.npz (body joints + cloak joints). cloak_fit.py [iterations] [nopush] [warm]: warm starts from the weights of the last run; only=Jog,Death: the weights stay, only these clips are solved again and put into work/clips.npz and the kept file. Run with claude_shared/gltf_venv."""
import sys
from pathlib import Path
import numpy as np
from scipy.optimize import nnls
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).parent)); from clothlib import P; import cloakmesh as cm
BONES = 48; IT = int(sys.argv[1]) if len(sys.argv) > 1 else 24; g = dict(np.load(P / 'work/rig0.npz')); c = dict(np.load(P / 'work/body_clips.npz')); C = np.load(P / 'work/cloak_low.npz'); D = np.load(P / 'work/drape.npz'); ixg = D['ix']; NM = [str(x) for x in g['names']]; ck = np.nonzero(g['part'] == [str(x) for x in g['parts']].index('Cloak'))[0]; src = g['src']; nO = int(src.max()) + 1; assert len(src) == len(ck) == len(C['x']) and np.abs(g['v'][ck] - C['x']).max() < 1e-4
I, W = C['I'][:nO], C['W'][:nO]; UV = C['UV'][:nO]; SPI = NM.index('Bip01 Spine3'); BRs, Bps = g['R'][SPI], g['pos'][SPI]
def low(X):
    G = cm.smooth_sheet(X.astype(float), ixg); f = ixg.ravel() >= 0; S = np.zeros((ixg.max() + 1, 3)); S[ixg.ravel()[f]] = G.reshape(-1, 3)[f]; return (S[I] * W[..., None]).sum(1)
clips = [k[:-2] for k in c if k.endswith('|R') and not k.startswith('Dead')]; X0 = low(D['x']); print('rest off the mesh mm', round(1000 * float(np.abs(X0 - g['v'][ck][:nO]).max()), 2)); T = {k: np.stack([low(x) for x in np.load(P / f'work/sim/{k}.npy')]) for k in clips}
# in the frame of the upper spine: the joints hang there
def local(k): R, p = c[k + '|R'][:, SPI], c[k + '|p'][:, SPI]; A = R @ BRs.T; return np.einsum('fba,fvb->fva', A, T[k] - p[:, None]) + Bps, A, p
FIX = P / 'work/sim/push.npz'                              # cloak_push.py: small moves out of the body, found on the finished mesh
if FIX.exists() and 'nopush' not in sys.argv: q = np.load(FIX); [T.__setitem__(k, T[k] + q[k]) for k in clips if k in q and q[k].shape == T[k].shape]
Lc = {k: local(k) for k in clips}; use = {k: np.unique(np.linspace(0, len(T[k]) - 1, max(8, int(len(T[k]) * (.35 if k in ('Fidget',) else .12 if k == 'Standing' else 1)))).round().astype(int)) for k in clips}; Y = np.concatenate([Lc[k][0][use[k]] for k in clips]); fw = np.concatenate([np.full(len(use[k]), 1.4 if k in ('Walk2', 'Standing', 'Jog', 'Dead') else 1.) for k in clips]); print('frames in the fit', len(Y), 'vertices', nO)
def kabsch(P0, Q, w):                                     # P0 (v,3), Q (f,v,3), w (v) -> R (f,3,3), t (f,3)
    s = w.sum(); a = (w[:, None] * P0).sum(0) / s; b = np.einsum('v,fva->fa', w, Q) / s; H = np.einsum('v,va,fvb->fab', w, P0 - a, Q - b[:, None]); U, _, Vt = np.linalg.svd(H); d = np.sign(np.linalg.det(np.einsum('fba,fcb->fac', Vt, U))); E = np.repeat(np.eye(3)[None], len(Q), 0); E[:, 2, 2] = d; R = np.einsum('fba,fbc,fdc->fad', Vt, E, U); return R, b - np.einsum('fab,b->fa', R, a)
F_ = g['f'][np.isin(g['f'][:, 0], ck)] - ck[0]; F_ = F_[(F_ < nO).all(1)]; ed = np.unique(np.sort(np.r_[F_[:, [0, 1]], F_[:, [1, 2]], F_[:, [2, 0]]], 1), axis=0); NB = [[] for _ in range(nO)]; [(NB[a].append(b), NB[b].append(a)) for a, b in ed]
# start: clusters of vertices that lie near each other and move alike
rng = np.random.default_rng(3); sel = np.linspace(0, len(Y) - 1, 24).round().astype(int); feat = np.concatenate([X0 * 2.0, Y[sel].transpose(1, 0, 2).reshape(nO, -1) * (1 / np.sqrt(24)) * 1.2], 1); cen = [int(np.argmin(X0[:, 2]))]; dd = np.linalg.norm(feat - feat[cen[0]], axis=1)
while len(cen) < BONES: k = int(dd.argmax()); cen.append(k); dd = np.minimum(dd, np.linalg.norm(feat - feat[k], axis=1))
K = feat[cen]
for _ in range(30): lab = cKDTree(K).query(feat)[1]; K = np.stack([feat[lab == b].mean(0) if (lab == b).any() else K[b] for b in range(BONES)])
WT = np.zeros((nO, BONES)); WT[np.arange(nO), lab] = 1
if 'warm' in sys.argv: q = np.load(P / 'work/rig.npz'); q = q['w'][ck][:nO, len(NM):]; assert q.shape == WT.shape; WT = q.copy()
TR = [kabsch(X0, Y, WT[:, b] + 1e-9) for b in range(BONES)]; R, t = np.stack([x[0] for x in TR], 1), np.stack([x[1] for x in TR], 1)
ONLY = [k for x in sys.argv if x.startswith('only=') for k in x[5:].split(',')]
if ONLY: IT = 0; q = np.load(P / 'work/rig.npz')['w'][ck][:nO, len(NM):]; WT = q.copy()
def weights(R, t, WT, smooth):
    Q = np.einsum('fbij,vj->vfbi', R, X0) + t[None]; Q = Q * fw[None, :, None, None]; Z = Y.transpose(1, 0, 2) * fw[None, :, None]; ctr = np.stack([(WT[:, b, None] * X0).sum(0) / max(WT[:, b].sum(), 1e-9) for b in range(BONES)]); near = cKDTree(ctr).query(X0, 10)[1]; out = np.zeros_like(WT); lam = 30.0
    for v in range(nO):
        k = near[v]
        for r in range(2):
            A = Q[v][:, k].transpose(0, 2, 1).reshape(-1, len(k)); y = Z[v].reshape(-1); nbw = WT[NB[v]][:, k].mean(0); H = np.r_[A, np.full((1, len(k)), lam), np.eye(len(k)) * smooth]; h = np.r_[y, lam, nbw * smooth]; G = H.T @ H; m = np.linalg.cholesky(G + 1e-9 * np.eye(len(k))); w, _ = nnls(m.T, np.linalg.solve(m, H.T @ h))
            if r == 0: k = k[np.argsort(-w)[:4]]
        w[w < .02] = 0; out[v, k] = w / w.sum()
    return out
def bones(R, t, WT, n=1):
    Q = np.einsum('fbij,vj->fbvi', R, X0) + t[:, :, None]; tot = np.einsum('vb,fbvi->fvi', WT, Q)
    for _ in range(n):
        for b in range(BONES):
            w = WT[:, b]; m = np.nonzero(w > 0)[0]
            if len(m) < 3: continue
            res = Y[:, m] - (tot[:, m] - w[m][None, :, None] * Q[:, b][:, m]); r_, t_ = kabsch(X0[m], res / w[m][None, :, None], w[m] ** 2); q = np.einsum('fij,vj->fvi', r_, X0) + t_[:, None]; tot += w[None, :, None] * (q - Q[:, b]); Q[:, b] = q; R[:, b], t[:, b] = r_, t_
    return R, t, np.linalg.norm(tot - Y, axis=2)
for i in range(IT):
    WT = weights(R, t, WT, .06); R, t, er = bones(R, t, WT, 2)
    if i % 4 == 3 or i == IT - 1: print('round', i, 'error mm mean', round(1000 * er.mean(), 2), '95%', round(1000 * np.percentile(er, 95), 1), 'max', round(1000 * er.max(), 1), flush=True)
order = np.argsort([((WT[:, b, None] * X0).sum(0) / WT[:, b].sum())[2] * -1 for b in range(BONES)]); WT = WT[:, order]; R, t = R[:, order], t[:, order]; cen = np.stack([(WT[:, b, None] * X0).sum(0) / WT[:, b].sum() for b in range(BONES)])
# every frame of every clip with the found weights; the joints' frames are the rest axes
names = [f'Cloak{b:02d}' for b in range(BONES)]; nb = len(NM); g['names'] = np.array(NM + names); g['parent'] = np.r_[g['parent'], np.full(BONES, SPI)]; g['pos'] = np.r_[g['pos'], cen]; g['R'] = np.r_[g['R'], np.repeat(np.eye(3)[None], BONES, 0)]; g['donor'] = np.r_[g['donor'], np.array([''] * BONES)]; w = np.zeros((len(g['v']), nb + BONES)); w[:, :nb] = g['w']; w[ck] = 0; w[np.ix_(ck, np.arange(nb, nb + BONES))] = WT[src]; g['w'] = w; out = {}; worst = {}
for k in [x for x in clips if not ONLY or x in ONLY]:
    Yk, A, p = Lc[k]; Y = Yk; r0, t0 = np.repeat(R[:1], len(Y), 0) * 0 + np.eye(3), np.zeros((len(Y), BONES, 3)); a = sum(len(use[q]) for q in clips[:clips.index(k)]); j = np.abs(np.arange(len(Y))[:, None] - use[k][None]).argmin(1); r0, t0 = R[a + j].copy(), t[a + j].copy(); r0, t0, er = bones(r0, t0, WT, 40 if ONLY else 6); worst[k] = (round(1000 * float(er.mean()), 1), round(1000 * float(np.percentile(er, 99)), 1), round(1000 * float(er.max())))
    if k in ('Standing', 'Walk2', 'Jog', 'Running'): r0[-1], t0[-1] = r0[0], t0[0]
    q = np.einsum('fbij,bj->fbi', r0, cen) + t0; WR = np.einsum('fij,fbjk->fbik', A, r0); WP = np.einsum('fij,fbj->fbi', A, q - Bps) + p[:, None]; out[k + '|R'] = np.concatenate([c[k + '|R'], WR], 1); out[k + '|p'] = np.concatenate([c[k + '|p'], WP], 1); out[k + '|S'] = np.concatenate([c[k + '|S'], np.ones((len(Y), BONES))], 1); out[k + '|s'] = c[k + '|s']
if ONLY:
    for f in ('work/clips.npz', 'work/sim/fit_clips.npz'):
        o = dict(np.load(P / f)); o.update(out)
        for q in 'RpS': o['Dead|' + q] = np.repeat(o['Death|' + q][-1:], 11, 0)
        np.savez_compressed(P / f, **o)
    print('only', worst); sys.exit(0)
for q in 'RpS': out['Dead|' + q] = np.repeat(out['Death|' + q][-1:], 11, 0)
out['Dead|s'] = np.array(1.0); np.savez_compressed(P / 'work/rig.npz', **g); np.savez_compressed(P / 'work/clips.npz', **out); print('per clip mm (mean, 99 %, max)', worst, 'joints', nb + BONES, 'vertices per joint', (WT > 0).sum(0).min(), (WT > 0).sum(0).max())
