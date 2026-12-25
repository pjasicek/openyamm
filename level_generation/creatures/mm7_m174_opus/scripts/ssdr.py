"""Step 2d: the solved cloth gets joints. For each cloth free rigid joints (turn and place per frame) and ONE set of weights (at most 4, body joints near the seam included) are fitted to all clips at once
(smooth skinning decomposition: weights by non-negative least squares, joint motion by weighted Procrustes). Linings, rims and back sheets copy the weights of the point they follow.
Writes work/rig.npz and work/clips.npz (the files every later tool reads)."""
import os, sys, multiprocessing
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np
from scipy.optimize import nnls
import sim
P, V, W, NM, Bp, BR = sim.P, sim.V.astype(float), sim.W.astype(float), sim.NM, sim.Bp, sim.BR; CLIPS = [k[:-2] for k in sim.CL if k.endswith('|R')]; R_, p_ = ({c: sim.CL[f'{c}|{k}'] for c in CLIPS} for k in 'Rp'); N = {c: len(R_[c]) for c in CLIPS}
ITER = int(os.environ.get('ITER', 24)); COUNT = dict(Skirt=22, Front=5, Mantle=12); PAR = dict(Skirt='B_Pelvis', Front='B_Pelvis', Mantle='B_Chest'); BODY = dict(Skirt=('B_Pelvis', 'B_Spine', 'B_Chest'), Front=('B_Pelvis', 'B_Spine', 'B_Chest'), Mantle=('B_Chest', 'B_{s}_Clavicle', 'B_{s}_UpperArm'))
cut = np.cumsum([0] + [sum(map(len, sim.IDS[k])) for k in sim.ORDER])
SETS = [('Skirt', '', sim.IDS['Skirt'][0], slice(cut[0], cut[1])), ('Front', '', np.concatenate(sim.IDS['Front']), slice(cut[1], cut[2]))]; h = (cut[3] - cut[2]) // 2; SETS += [('Mantle', s, sim.IDS['Mantle'][i], slice(cut[2] + i * h, cut[2] + (i + 1) * h)) for i, s in enumerate('LR')]
FR = [(c, f) for c in CLIPS for f in range(N[c])]; fw = np.concatenate([np.full(N[c], {'Standing': .5, 'Fidget': .8, 'Cast': 1.3, 'Death': 1.6, 'Running': 1.5, 'Walking': 1.3}.get(c, 1.)) for c in CLIPS]); first = np.array([f == 0 for c, f in FR])
def fit(a):
    k, s, ids, sl = a; X0 = V[ids]; Y = np.concatenate([np.load(P / f'work/cloth_{c}.npy')[:, sl] for c in CLIPS]).astype(float); F, n = len(Y), len(ids); pin = sim.B['stiff'][ids] >= 1; K = COUNT[k]; rng = np.random.default_rng(1)
    imp = np.ones(n)                                         # where the mantle lies over elbow and forearm the joints have to follow it most closely
    if k == 'Mantle': r_, c_ = np.divmod(np.arange(n), int(sim.gC)); imp = 1 + 4 * np.exp(-((c_ - 13) / 4.5) ** 2) * (r_ >= 3)
    bj = [NM.index(b.format(s=s)) for b in BODY[k]]; Rb = np.concatenate([np.einsum('fjab,jcb->fjac', R_[c][:, bj], BR[bj]) for c in CLIPS]); tb = np.concatenate([p_[c][:, bj] for c in CLIPS]) - np.einsum('fjab,jb->fja', Rb, Bp[bj]); nb = len(bj)
    # motion against the parent joint, so that the fit looks at the cloth and not at the body's travel
    seeds = [int(np.argmax(np.linalg.norm(X0 - X0[~pin].mean(0), axis=1) * ~pin))]; f_ = np.linspace(0, F - 1, 60).astype(int); T = np.concatenate([X0, *[(Y[f] - Y[f].mean(0)) * .35 for f in f_[::4]]], 1); d = np.full(n, 1e9)
    for _ in range(K - 1): d = np.minimum(d, np.linalg.norm(T - T[seeds[-1]], axis=1)); d[pin] = 0; seeds.append(int(d.argmax()))
    ctr = T[seeds]; 
    for _ in range(12): lab = np.linalg.norm(T[:, None] - ctr[None], axis=2).argmin(1); ctr = np.array([T[(lab == j) & ~pin].mean(0) if ((lab == j) & ~pin).any() else ctr[j] for j in range(K)])
    w = np.zeros((n, nb + K)); w[np.arange(n), nb + lab] = 1; w[pin] = 0; w[pin, :nb] = W[np.ix_(ids[pin], bj)]; w[pin] /= w[pin].sum(1)[:, None]; Rj = np.tile(np.eye(3), (F, K, 1, 1)); tj = np.zeros((F, K, 3)); near = [np.argsort(np.linalg.norm(X0 - X0[i], axis=1))[:9] for i in range(n)]
    def motion(Rj, tj, rounds, lam, sel=slice(None)):
        Rb_, tb_, Y_, fs = Rb[sel], tb[sel], Y[sel], first[sel]; f3 = lambda R, t, i: X0[i] @ R.transpose(0, 2, 1) + t[:, None]
        E = Y_ - sum(w[:, k_][None, :, None] * f3(Rb_[:, k_], tb_[:, k_], slice(None)) for k_ in range(nb)); mem = [np.flatnonzero(w[:, nb + j] > 1e-4) for j in range(K)]
        for j in range(K): E[:, mem[j]] -= w[mem[j], nb + j][None, :, None] * f3(Rj[:, j], tj[:, j], mem[j])
        for _ in range(rounds):
            for j in range(K):
                m = mem[j]
                if len(m) < 3: continue
                wj = w[m, nb + j]; rest = E[:, m] + wj[None, :, None] * f3(Rj[:, j], tj[:, j], m); ww = imp[m] * wj ** 2; c0 = (ww[:, None] * X0[m]).sum(0) / ww.sum(); c1 = ((imp[m] * wj)[None, :, None] * rest).sum(1) / ww.sum(); H = (((imp[m] * wj)[:, None] * (X0[m] - c0)).T)[None] @ (rest - wj[None, :, None] * c1[:, None])
                prev = np.concatenate([Rj[:1, j], Rj[:-1, j]]); prev[fs] = Rj[fs, j]; H = H + lam * ww.sum() * (Rj[:, j] * .3 + prev * .7).transpose(0, 2, 1)      # a nearly flat or thin patch keeps the turn of the frame before
                U, _, Vt = np.linalg.svd(H); D = np.tile(np.eye(3), (len(H), 1, 1)); D[:, 2, 2] = np.sign(np.linalg.det(Vt.transpose(0, 2, 1) @ U.transpose(0, 2, 1))); Rj[:, j] = Vt.transpose(0, 2, 1) @ D @ U.transpose(0, 2, 1); tj[:, j] = c1 - Rj[:, j] @ c0; E[:, m] = rest - wj[None, :, None] * f3(Rj[:, j], tj[:, j], m)
        return Rj, tj
    thin = np.concatenate([np.arange(N[c]) % {'Standing': 5, 'Fidget': 3, 'Cast': 2}.get(c, 1) == 0 for c in CLIPS]); Yf, Rbf, tbf, fwf, Ff = Y[thin], Rb[thin], tb[thin], fw[thin], int(thin.sum()); Rj, tj = Rj[thin], tj[thin]; Rj, tj = motion(Rj, tj, 1, 1e-5, thin)
    for it in range(ITER):
        A = np.concatenate([np.einsum('fjab,nb->njfa', Rbf, X0) + tbf.transpose(1, 0, 2)[None], np.einsum('fjab,nb->njfa', Rj, X0) + tj.transpose(1, 0, 2)[None]], 1) * np.sqrt(fwf)[None, None, :, None]; B_ = Yf.transpose(1, 0, 2) * np.sqrt(fwf)[None, :, None]
        c0 = np.concatenate([Bp[bj], np.array([(w[:, nb + j:nb + j + 1] * X0).sum(0) / max(w[:, nb + j].sum(), 1e-9) for j in range(K)])])
        old = w.copy()
        for i in range(n):
            if pin[i]: continue
            a_ = A[i].reshape(nb + K, -1); e = np.einsum('jx->j', (a_ - B_[i].ravel()) ** 2) + 1e-3 * Ff * np.r_[np.zeros(nb), np.linalg.norm(c0[nb:] - X0[i], axis=1) ** 2]; cand = np.argsort(e)[:8]
            for _ in range(2):
                M = (a_[cand] - B_[i].ravel()).T; G = M.T @ M; reg = np.where(cand < nb, 2e-5, 2e-4 * np.linalg.norm(c0[cand] - X0[i], axis=1) ** 2) * Ff; mean = old[near[i]][:, cand].mean(0); mu = (4e-5 if k == 'Mantle' else 6e-6) * Ff * (it > 6); L = np.linalg.cholesky(G + np.diag(reg + mu + 1e-9)); q = np.vstack([L.T, 1e2 * np.sqrt(Ff) * .01 * np.ones(len(cand))]); r = np.r_[np.linalg.solve(L, mu * mean), 1e2 * np.sqrt(Ff) * .01]; x = nnls(q, r)[0]; x /= max(x.sum(), 1e-9); keep = np.argsort(-x)[:4]; keep = keep[x[keep] > .015]; cand = cand[keep]; x = x[keep]
            w[i] = 0; w[i, cand] = x / x.sum()
        dead = [j for j in range(K) if (w[:, nb + j] > .05).sum() < 4]
        Z = np.einsum('nj,njfa->nfa', w, A) / np.sqrt(fwf)[None, :, None]; er = np.linalg.norm(Z - Yf.transpose(1, 0, 2), axis=2)
        for j in dead[:3]:                             # a joint nobody uses moves to the worst place
            if it > ITER - 8: break
            i = int((er ** 2).mean(1).argmax()); m = near[i]; w[m] *= .3; w[m, nb + j] += .7; er[m] = 0
        if it < ITER - 1: Rj, tj = motion(Rj, tj, 2, 3e-4, thin)
    full = np.tile(np.eye(3), (F, K, 1, 1)); ft = np.zeros((F, K, 3)); i = np.maximum(np.cumsum(thin) - 1, 0); full[:], ft[:] = Rj[i], tj[i]; Rj, tj = motion(full, ft, 12, 3e-4)
    return k, s, w, Rj, tj, bj, dead
if __name__ == '__main__':
    with multiprocessing.get_context('fork').Pool(4) as pool: res = pool.map(fit, SETS, chunksize=1)
    names, par, pos, donor = list(NM), list(sim.B['parent']), list(Bp), [str(x) for x in sim.B['donor']]; R = [*BR]; nj0 = len(names); JW = {}; newR, newp = {c: [R_[c]] for c in CLIPS}, {c: [p_[c]] for c in CLIPS}; o = np.cumsum([0] + [N[c] for c in CLIPS])
    tot = nj0 + sum(r[3].shape[1] for r in res); w2 = np.zeros((len(V), tot)); w2[:, :nj0] = W; at = nj0
    for (k, s, w, Rj, tj, bj, dead), (_, _, ids, _) in zip(res, SETS):
        K = Rj.shape[1]; w2[ids] = 0; w2[np.ix_(ids, bj)] = w[:, :len(bj)]; w2[np.ix_(ids, range(at, at + K))] = w[:, len(bj):]
        for j in range(K): x = w[:, len(bj) + j]; c = (x[:, None] * V[ids]).sum(0) / max(x.sum(), 1e-9); names.append(f'{k}{s}{j + 1:02d}'); par.append(NM.index(PAR[k])); pos.append(c); R.append(np.eye(3)); donor.append('')
        c0 = np.array(pos[at:at + K]); q = np.einsum('fjab,jb->fja', Rj, c0) + tj
        for i, c in enumerate(CLIPS): newR[c].append(Rj[o[i]:o[i + 1]]); newp[c].append(q[o[i]:o[i + 1]])
        at += K
    foll = sim.foll; cl = np.isin(foll, sim.ALL); w2[cl] = w2[foll[cl]]; dome = np.flatnonzero(sim.part == 'SkirtIn')[-1]; w2[dome] = w2[foll[np.flatnonzero(sim.part == 'SkirtIn')[:sim.nu]]].mean(0); t = np.argsort(w2[dome])[:-4]; w2[dome, t] = 0; w2[dome] /= w2[dome].sum()
    out = {}
    for c in CLIPS: out |= {c + '|R': np.concatenate(newR[c], 1), c + '|p': np.concatenate(newp[c], 1), c + '|s': sim.CL[c + '|s'], c + '|v': sim.CL[c + '|v'], c + '|loop': sim.CL[c + '|loop']}
    out |= {'Dead|R': out['Death|R'][[-1, -1]], 'Dead|p': out['Death|p'][[-1, -1]], 'Dead|s': 1 / 30, 'Dead|v': 0., 'Dead|loop': False}
    B = dict(sim.B); B.update(w=w2, names=np.array(names), parent=np.array(par), ride=np.array(par), pos=np.array(pos), R=np.array(R), donor=np.array(donor)); np.savez_compressed(P / 'work/rig.npz', **B); np.savez(P / 'work/clips.npz', **out)
    print('RIG', len(names), 'joints, influences', np.bincount((w2 > 0).sum(1)).tolist(), 'idle', [r[6] for r in res])
    for c in CLIPS:
        Rn, pn = out[c + '|R'], out[c + '|p']; A = np.einsum('njab,jcb->njac', Rn, np.array(R)); tt = pn - np.einsum('njab,jb->nja', A, np.array(pos)); Yc = np.load(P / f'work/cloth_{c}.npy'); Z = np.einsum('vj,njab,vb->nva', w2[sim.ALL], A, V[sim.ALL], optimize=True) + np.einsum('vj,nja->nva', w2[sim.ALL], tt, optimize=True); e = np.linalg.norm(Z - Yc, axis=2) * 1000
        t_ = np.degrees(np.arccos(np.clip((np.einsum('fjab,fjab->fj', Rn[1:, nj0:], Rn[:-1, nj0:]) - 1) / 2, -1, 1))); print(f'{c:9s} error mm: ' + ', '.join(f'{k} mean {e[:, cut[i]:cut[i + 1]].mean():.1f} worst {e[:, cut[i]:cut[i + 1]].max():.0f}' for i, k in enumerate(sim.ORDER)) + f' | most a cloth joint turns in a frame {t_.max():.0f} deg')
