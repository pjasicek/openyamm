"""refit.py: new cloth motion on the SAME joints and weights (work/rig.npz stays, so UVs, textures and the LOD meshes stay): turn and place of every cloth joint per frame are fitted to work/<CLOTH>/cloth_<clip>.npy
by weighted Procrustes, all joints in turns, with a light pull to the frames beside it. Body joints come from body_clips.npz. Writes work/clips.npz and prints the fit's error."""
import os, sys, multiprocessing
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np, sim
from scipy.spatial.transform import Rotation
SHP, RID = float(os.environ.get('SHAPE', 10.)), float(os.environ.get('RID', .02))
P = sim.P; D = os.environ.get('CLOTH', '.'); g = dict(np.load(P / 'work/rig.npz')); W, V, BR, Bp = g['w'].astype(float), g['v'].astype(float), g['R'].astype(float), g['pos'].astype(float); N = [str(x) for x in g['names']]; nb = len(sim.NM); PRE = ('Skirt', 'Front', 'MantleL', 'MantleR'); cut = np.cumsum([0] + [sum(map(len, sim.IDS[k])) for k in sim.ORDER]); ROUNDS, LAM = int(os.environ.get('ROUNDS', 60)), float(os.environ.get('LAM', 2e-3))
h = (cut[3] - cut[2]) // 2; SL = dict(Skirt=slice(cut[0], cut[1]), Front=slice(cut[1], cut[2]), MantleL=slice(cut[2], cut[2] + h), MantleR=slice(cut[2] + h, cut[3]))
def one(a):
    c, k = a; Y = np.load(P / f'work/{D}/cloth_{c}.npy')[:, SL[k]].astype(float); ids = sim.ALL[SL[k]]; X = V[ids]; js = [i for i, n in enumerate(N) if n.startswith(k) and n[len(k):].isdigit()]; F = len(Y); loop = bool(sim.CL[c + '|loop']); R0, p0 = sim.CL[c + '|R'].astype(float), sim.CL[c + '|p'].astype(float); E = Y.copy(); w = W[ids]
    for j in np.flatnonzero(w[:, :nb].any(0)): A = R0[:, j] @ BR[j].T; m = w[:, j] > 0; E[:, m] -= w[m, j][None, :, None] * (np.einsum('fab,nb->fna', A, X[m] - Bp[j]) + p0[:, j][:, None])
    par = N.index('B_Chest' if k.startswith('Mantle') else 'B_Pelvis'); Rj = {j: R0[:, par] @ BR[par].T for j in js}; pj = {j: np.einsum('fab,b->fa', Rj[j], Bp[j] - Bp[par]) + p0[:, par] for j in js}; mem = {j: np.flatnonzero(w[:, j] > 1e-4) for j in js}; at = lambda j: np.einsum('fab,nb->fna', Rj[j], X[mem[j]] - Bp[j]) + pj[j][:, None]
    for j in js: E[:, mem[j]] -= w[mem[j], j][None, :, None] * at(j)
    for r in range(ROUNDS):
        for j in js:
            m, x = mem[j], w[mem[j], j]
            if len(m) < 3: continue
            rest = E[:, m] + x[None, :, None] * at(j); ww = x ** 2; c0 = (ww[:, None] * X[m]).sum(0) / ww.sum(); c1 = (x[None, :, None] * rest).sum(1) / ww.sum(); H = np.einsum('na,fnb->fab', x[:, None] * (X[m] - c0), rest - x[None, :, None] * c1[:, None])
            q = Rj[j]; nx, pv = (np.roll(q[:-1], -1, 0), np.roll(q[:-1], 1, 0)) if loop else (np.concatenate([q[1:], q[-1:]]), np.concatenate([q[:1], q[:-1]])); pull = nx + pv
            if loop: pull = np.concatenate([pull, pull[:1]])
            H = H + LAM * ww.sum() * pull.transpose(0, 2, 1); U, _, Vt = np.linalg.svd(H); Dd = np.tile(np.eye(3), (F, 1, 1)); Dd[:, 2, 2] = np.sign(np.linalg.det(Vt.transpose(0, 2, 1) @ U.transpose(0, 2, 1))); Rj[j] = Vt.transpose(0, 2, 1) @ Dd @ U.transpose(0, 2, 1); pj[j] = c1 + np.einsum('fab,b->fa', Rj[j], Bp[j] - c0); E[:, m] = rest - x[None, :, None] * at(j)
    # then the shape itself: small turns and shifts so that also the way from each point to its neighbours comes out as solved; a narrow pleat may not turn over
    SHAPE = SHP * dict(Running=4., Death=0.).get(c, 1.)      # the run's wide steps need the most, the lying cloth lies better without
    S = (13, 67) if k == 'Skirt' else (10, 33) if k.startswith('Mantle') else None; Rs, ps = np.stack([Rj[j] for j in js], 1), np.stack([pj[j] for j in js], 1)
    if S and SHAPE:
        i = np.arange(S[0] * S[1]).reshape(S); ed = np.concatenate([np.c_[i[:, :-1].ravel(), i[:, 1:].ravel()], np.c_[i[:-1].ravel(), i[1:].ravel()]]); wj = w[:, js]; T = Y - np.einsum('nj,fjab,njb->fna', w[:, :nb], R0 @ BR[:nb].transpose(0, 2, 1), X[:, None] - Bp[None, :nb]) - np.einsum('nj,fja->fna', w[:, :nb], p0)
        for f in range(F - loop):
            for it in range(6):
                r = np.einsum('jab,njb->nja', Rs[f], X[:, None] - Bp[js][None]); res = T[f] - np.einsum('nj,nja->na', wj, r + ps[f][None]); J = np.zeros((len(X), 3, len(js), 6)); a, b, c_ = (r[..., d] * wj for d in range(3)); J[:, 0, :, 1], J[:, 0, :, 2], J[:, 1, :, 0], J[:, 1, :, 2], J[:, 2, :, 0], J[:, 2, :, 1] = c_, -b, -c_, a, b, -a
                for d in range(3): J[:, d, :, 3 + d] = wj
                J = J.reshape(len(X), 3, -1); Je = J[ed[:, 0]] - J[ed[:, 1]]; re = res[ed[:, 0]] - res[ed[:, 1]]; om = 1 / (1e-3 + np.linalg.norm(T[f][ed[:, 0]] - T[f][ed[:, 1]], axis=1)) * .03; A = np.concatenate([J.reshape(-1, J.shape[2]), (Je * np.sqrt((SHAPE if k == 'Skirt' else SHAPE * .3) * om)[:, None, None]).reshape(-1, J.shape[2])]); y = np.r_[res.ravel(), (re * np.sqrt((SHAPE if k == 'Skirt' else SHAPE * .3) * om)[:, None]).ravel()]
                x = np.linalg.solve(A.T @ A + np.diag(np.tile([RID * .1] * 3 + [RID] * 3, len(js))), A.T @ y).reshape(-1, 6); Rs[f] = Rotation.from_rotvec(x[:, :3]).as_matrix() @ Rs[f]; ps[f] += x[:, 3:]
            E[f] = T[f] - np.einsum('nj,nja->na', wj, np.einsum('jab,njb->nja', Rs[f], X[:, None] - Bp[js][None]) + ps[f][None])
        if loop: Rs[-1], ps[-1], E[-1] = Rs[0], ps[0], E[0]
    e = np.linalg.norm(E, axis=2) * 1000; return c, k, js, Rs, ps, e.mean(), np.percentile(e, 99), e.max()
if __name__ == '__main__':
    q = np.load(P / 'work/frozen/clips.npz'); out = {k: q[k].astype(float) if k[-1] in 'Rp' else q[k] for k in q.files}; CL = [c[:-2] for c in sim.CL if c.endswith('|R')]
    for c in CL: out[c + '|R'][:, :nb], out[c + '|p'][:, :nb] = sim.CL[c + '|R'], sim.CL[c + '|p']; assert out[c + '|R'][:, :nb].shape == sim.CL[c + '|R'].shape
    for c in CL: d = np.abs(q[c + '|p'][:, :nb] - sim.CL[c + '|p']).max(); assert d < 1e-5, (c, 'the body moved', d)
    with multiprocessing.get_context('fork').Pool(12) as pool:
        for c, k, js, R, p, a, b, m in pool.imap(one, [(c, k) for c in CL for k in PRE]): out[c + '|R'][:, js], out[c + '|p'][:, js] = R, p; print(f'{c:9s}{k:8s} error mm: mean {a:.1f}, 99 % {b:.0f}, most {m:.0f}')
    out['Dead|R'], out['Dead|p'] = out['Death|R'][[-1, -1]], out['Death|p'][[-1, -1]]; np.savez(P / 'work/clips.npz', **{k: v.astype(q[k].dtype) if hasattr(v, 'astype') else v for k, v in out.items()})
