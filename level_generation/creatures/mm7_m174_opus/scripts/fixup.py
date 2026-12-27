"""Step 2e: what the joint fit lost. Finds every contact on the skinned game mesh (contact.py) and moves the cloth's joints by the smallest turn and shift, smooth in time, that clears it. Works on
work/rig.npz and work/clips.npz (ssdr.py writes them fresh). fixup.py [rounds]"""
import os, sys, multiprocessing
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as Ro
import contact; from contact import G, V, W, ix
contact.PAD = float(os.environ.get('PAD', .004))
P = contact.fast.H_.parent; ROUNDS = int(sys.argv[1]) if len(sys.argv) > 1 else 14; GAP = .004; BEND = float(os.environ.get('BEND', .08)); CW = float(os.environ.get('CW', 3.)); SM = float(os.environ.get('SM', 1.6))      # corrections are smooth in time and nothing else, so that they never shake the cloth (user, 25 December)
SETS = [np.array([i for i, n in enumerate(G.N) if n.startswith(k) and n[-1].isdigit()]) for k in ('Skirt', 'Front', 'MantleL', 'MantleR')]; ID = [np.flatnonzero((W[:, s] > 0).any(1) & contact.own) for s in SETS]; SMALL = [i[::3] for i in ID]
EDGE = []
for i_ in ID:                                              # neighbours: a correction may bend the sheet only softly, so it makes no fold
    e_ = np.concatenate([G.F[:, [0, 1]], G.F[:, [1, 2]]]); e_ = e_[np.isin(e_, i_).all(1)]; e_ = np.unique(np.sort(e_, 1), axis=0); EDGE.append(e_[::3])
def jac(X, p, ids, js, w):
    """Motion of points by a small turn (3) and shift (3) of each joint: (n, 3, 6 J)."""
    r = X[:, None] - p[js][None]; J = np.zeros((len(X), 3, len(js), 6)); x, y, z = r[..., 0] * w, r[..., 1] * w, r[..., 2] * w; J[:, 0, :, 1], J[:, 0, :, 2], J[:, 1, :, 0], J[:, 1, :, 2], J[:, 2, :, 0], J[:, 2, :, 1] = z, -y, -z, x, y, -x
    for a in range(3): J[:, a, :, 3 + a] = w
    return J.reshape(len(X), 3, -1)
def one(c, ROUNDS=ROUNDS, floor=6, hold=None):
    """ROUNDS on every contact, then `floor` rounds on the floor alone; frames from `hold` on stay as they are."""
    R, p = G.c[c + '|R'].copy(), G.c[c + '|p'].copy(); n = len(R); loop = bool(G.c[c + '|loop']); m = n - 1 if loop else n; log = []; best = (1e9, None, None); G.c[c + '|R'], G.c[c + '|p'] = R, p
    for it in range(ROUNDS + floor):                           # the last rounds, if contacts are left, look at the floor alone
        if it == ROUNDS and best[1] is not None: R[:], p[:] = best[1], best[2]; best = (1e9, None, None)
        DL = [np.zeros((n, len(s) * 6)) for s in SETS]; tot = 0; worst = 0; summ = 0
        for f in range(m):
            X = G.mesh(c, f); C = contact.contacts(X, p[f]); C = [x for x in C if it < ROUNDS or x[0].startswith('floor')]; summ += sum(np.minimum(x[2], .06).sum() * (3 if x[0].startswith('floor') else 1) for x in C)
            for si, js in enumerate(SETS):
                Js, bs, ws = [], [], []
                for name, lim, d, T, q, dirn in C:
                    k = np.isin(T[:, 0], ID[si]) | np.isin(T[:, 1], ID[si])
                    if not k.any(): continue
                    d_, T_, q_, u = np.minimum(d[k], .03 if it < 3 else .015) + (.001 if name.startswith('floor') or 'its mantle' in name else GAP), T[k], q[k], dirn[k]; J = sum(q_[:, i, None, None] * jac(X[T_[:, i]], p[f], T_[:, i], js, W[np.ix_(T_[:, i], js)]) for i in range(3)); Js.append(np.einsum('na,nak->nk', u, J)); bs.append(d_); ws.append(np.full(len(d_), 4. if name.startswith('floor') else CW if 'antle' in name else 1.)); tot += len(d_); worst = max(worst, d[k].max())
                if not Js: continue
                A, b, w = np.concatenate(Js), np.concatenate(bs), np.concatenate(ws); K = jac(X[SMALL[si]], p[f], SMALL[si], js, W[np.ix_(SMALL[si], js)]).reshape(-1, len(js) * 6); ea, eb = EDGE[si].T; Ke = (jac(X[ea], p[f], ea, js, W[np.ix_(ea, js)]) - jac(X[eb], p[f], eb, js, W[np.ix_(eb, js)])).reshape(-1, len(js) * 6); H = (A * w[:, None]).T @ A + .012 * K.T @ K + (BEND * 3 if si > 1 else BEND) * Ke.T @ Ke + np.diag(np.tile([2e-5] * 3 + [2e-3] * 3, len(js))); DL[si][f] = np.linalg.solve(H, A.T @ (b * w))
        log.append((tot, round(worst * 1000))); sc = summ
        if sc < best[0]: best = (sc, R.copy(), p.copy())
        if tot == 0: break
        for si, js in enumerate(SETS):
            D = DL[si] * (1 if it < 3 else .55)
            if hold is not None: D[hold:] = 0
            if loop: D[-1] = D[0]; D[:-1] = gaussian_filter1d(D[:-1], SM, axis=0, mode='wrap') * 1.6; D[-1] = D[0]
            else: D = gaussian_filter1d(D, SM, axis=0, mode='nearest') * 1.6 if n > 1 else D
            if hold is not None: D[hold:] = 0
            q = Ro.from_rotvec(D.reshape(-1, 6)[:, :3]).as_matrix().reshape(n, len(js), 3, 3); R[:, js] = q @ R[:, js]; p[:, js] += D.reshape(n, len(js), 6)[..., 3:]
    return c, best[1], best[2], log
def death(c='Death', a=28, b=37):
    """The fall, then the lying pose solved by itself; the cloth eases into it between frames a and b and stays."""
    _, R, p, l1 = one(c, 14, 0); js = np.concatenate(SETS); G.c['Rest0|R'], G.c['Rest0|p'], G.c['Rest0|loop'] = R[-1:].copy(), p[-1:].copy(), False; _, Re, pe, l2 = one('Rest0', 40, 12)
    for f in range(a, len(R)): k = np.clip((f - a) / (b - a), 0, 1); k = k * k * (3 - 2 * k); d = Ro.from_matrix(Re[0, js] @ R[f, js].transpose(0, 2, 1)).as_rotvec() * k; R[f, js] = Ro.from_rotvec(d).as_matrix() @ R[f, js]; p[f, js] += (pe[0, js] - p[f, js]) * k
    G.c[c + '|R'], G.c[c + '|p'] = R, p; _, R, p, l3 = one(c, 8, 12, b); return c, R, p, l1 + ['lying'] + l2[-3:] + ['joined'] + l3
def job(c): return death() if c == 'Death' else one(c)
if __name__ == '__main__':
    np.set_printoptions(linewidth=200); q = np.load(P / 'work/clips.npz'); out = {k: q[k] for k in q.files}; cl = [c for c in G.names if c not in ('Dead', 'Rest')]
    with multiprocessing.get_context('fork').Pool(5) as pool:
        for c, R, p, log in pool.imap(job, sorted(cl, key=lambda c: -G.n(c))): out[c + '|R'], out[c + '|p'] = R, p; print(c, 'contacts, worst mm per round:', log, flush=True)
    R0, p0 = out['Standing|R'][0], out['Standing|p'][0]; js = np.concatenate(SETS)          # one-shots begin (and, but for the death, end) in the stand's own cloth
    for c in ('Attack', 'Cast', 'Fidget', 'Hit', 'Death'):
        R, p = out[c + '|R'], out[c + '|p']; n = len(R)
        for e, f0 in ((0, np.arange(n)), (n - 1, np.arange(n)[::-1])):
            if e and c == 'Death': continue
            k = np.clip(1 - f0 / 6, 0, 1); k = k * k * (3 - 2 * k); d = Ro.from_matrix(R0[js] @ R[e, js].transpose(0, 2, 1)).as_rotvec(); dp = p0[js] - p[e, js]
            for f in np.flatnonzero(k > 0): R[f, js] = Ro.from_rotvec(d * k[f]).as_matrix() @ R[f, js]; p[f, js] += dp * k[f]
    out['Dead|R'], out['Dead|p'] = out['Death|R'][[-1, -1]], out['Death|p'][[-1, -1]]; np.savez(P / 'work/clips.npz', **out)
