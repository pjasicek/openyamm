"""Front and rear strip after panel 1 (K4, K5, K6, K8): real cloth on the finished body motion (work/clips.npz). Knee guards and feet push with their hull, so no spike or heel can pass between two threads and the cloth starts to move before
they arrive; the air of the run holds the front strip broad against the thighs. strip2.py <clip> <F|B> -> work/tmp/sim_<clip>_Loin<F|B>.npz. Settings: SUB, IT, KB, SQ, DA, WI (share of the running speed), WD"""
import os, sys
from anim import *
from collections import defaultdict
from scipy.spatial import cKDTree, ConvexHull
E_ = lambda k, d: float(os.environ.get(k, d)); name, q_ = sys.argv[1], sys.argv[2]; part = 'Loin' + q_; SUB, IT = int(E_('SUB', 16)), int(E_('IT', 12)); d = dict(np.load(P / 'work/clips.npz')); MV = np.flatnonzero(BASE == part); lut = np.full(len(r.V), -1); lut[MV] = np.arange(len(MV)); T_ = lut[F[BASE[F[:, 0]] == part]]
XR = r.skin(d['Standing|R'][:1], d['Standing|p'][:1])[0]; X0 = XR[MV]; wel = np.unique(np.round(r.V[MV] / 2e-6).astype(int), axis=0, return_inverse=True)[1].ravel(); h = wel.max() + 1; cn = np.bincount(wel, minlength=h); avg = lambda A: np.stack([np.bincount(wel, A[:, c], h) for c in range(A.shape[1])], 1) / cn[:, None]; x0 = avg(X0); vb = avg(r.V[MV]); T_ = wel[T_]; T_ = T_[(T_[:, 0] != T_[:, 1]) & (T_[:, 1] != T_[:, 2]) & (T_[:, 0] != T_[:, 2])]; used = np.isin(np.arange(h), T_)
eT = np.unique(np.sort(np.vstack([T_[:, [0, 1]], T_[:, [1, 2]], T_[:, [2, 0]]]), 1), axis=0); op = defaultdict(list); [op[tuple(sorted((t[a], t[(a + 1) % 3])))].append(t[(a + 2) % 3]) for t in T_ for a in range(3)]; Bn = np.array([q for q in op.values() if len(q) == 2 and q[0] != q[1]]); pr = cKDTree(x0).query_pairs(.013, output_type='ndarray')
# across its width the strip is stiffer than along it: threads from edge to edge
wide = cKDTree(vb * [0, 1, 1]).query_pairs(.012, output_type='ndarray'); wide = wide[np.abs(vb[wide[:, 0], 0] - vb[wide[:, 1], 0]) > .05]
EE = np.vstack([eT, Bn, pr, wide]) if len(wide) else np.vstack([eT, Bn, pr]); kd = np.r_[np.ones(len(eT)), np.full(len(Bn), E_('KB', .12)), np.ones(len(pr)), np.full(len(EE) - len(eT) - len(Bn) - len(pr), E_('KW', .5))]; sq = np.r_[np.full(len(eT) + len(Bn) + len(pr), E_('SQ', .4)), np.ones(len(EE) - len(eT) - len(Bn) - len(pr))]; l0 = np.linalg.norm(x0[EE[:, 0]] - x0[EE[:, 1]], axis=1)
R, p = d[name + '|R'], d[name + '|p']; n = len(R); loop = name in ('Standing', 'Walk2', 'Jog', 'Sprint'); S = r.skin(R, p); pv = 0; R0, p0 = d['Standing|R'][0], d['Standing|p'][0]; C = np.einsum('fab,vb->fva', R[:, pv] @ R0[pv].T, x0 - p0[pv]) + p[:, None, pv]
fc = lambda *b: F[np.isin(BASE[F[:, 0]], b)]; low = fc('Skin'); low = low[(r.V[low][:, :, 2].max(1) < 1.25) & (r.W[low][:, :, [i for i, x in enumerate(NM) if 'Hand' in x or 'Finger' in x or 'Forearm' in x]].sum(2).max(1) < .2)]
Fb = [low, fc('Belt')]; V_ = [S]; off = len(r.V)      # hulls in place of knee guards and of heel with ankle ring
for s in 'LR':
    sg = 1 if s == 'L' else -1; groups = [np.flatnonzero((BASE == 'Knee') & (np.sign(r.V[:, 0]) == sg))] + ([np.flatnonzero(((BASE == 'Skin') & (r.W[:, ix[f'B_{s}_Foot']] > .5)) | ((BASE == 'AnkleRing') & (np.sign(r.V[:, 0]) == sg)))] if q_ == 'B' else [])
    for g in groups: H_ = ConvexHull(r.V[g]); m = r.V[g].mean(0); f_ = H_.simplices.copy(); nr = np.cross(r.V[g][f_[:, 1]] - r.V[g][f_[:, 0]], r.V[g][f_[:, 2]] - r.V[g][f_[:, 0]]); fl = (nr * H_.equations[:, :3]).sum(1) < 0; f_[fl] = f_[fl][:, ::-1]; Fb.append(f_ + off); V_.append(S[:, g]); off += len(g)
BF = np.vstack(Fb); SB = np.concatenate(V_, 1)
sb, si = [np.eye(3)[np.zeros(h, int)]], [np.repeat(np.arange(h)[:, None], 3, 1)]
for t in T_:
    L = max(np.linalg.norm(x0[t[a]] - x0[t[(a + 1) % 3]]) for a in range(3)); m = int(np.clip(np.ceil(L / .018), 1, 6)); q = np.array([(a, b, m - a - b) for a in range(m + 1) for b in range(m + 1 - a)], float) / m; q = q[q.max(1) < 1]; sb.append(q); si.append(np.repeat(t[None], len(q), 0))
sb, si = np.vstack(sb), np.vstack(si); inv = np.where((vb[:, 2] > E_('PIN', 1.14)) | ~used, 0., 1.); order = list(range(n)) if not loop else [*range(n - 1)] * (2 if name != 'Standing' else 0) + [*range(n)]; T0 = Tree(SB[0] if name == 'Standing' else np.concatenate([r.skin(R0[None], p0[None])[0]] + [r.skin(R0[None], p0[None])[0][:0]] + [r.skin(R0[None], p0[None])[0][g] for g in []]), BF[BF.max(1) < len(r.V)]); D0 = T0.signed(np.einsum('sk,skc->sc', sb, x0[si]), .1); want = np.clip(D0, .001, E_('WANT', .013)); H = 1 / 30 / SUB; cnt = lambda i, w: np.bincount(i.ravel(), w.ravel(), h); Nn = np.bincount(EE.ravel(), np.tile(kd[:, None], 2).ravel(), h); wi, wj = inv[EE[:, 0]], inv[EE[:, 1]]; ws = np.maximum(wi + wj, 1e-6); MU, DA, WD = E_('MU', .25), E_('DA', 2.), E_('WD', 3.); sp_ = dict(Walk2=1.3, Jog=3.2, Sprint=4.4051 / .6).get(name, 0) * E_('WI', .45)
def vn(x): m = np.cross(x[T_[:, 1]] - x[T_[:, 0]], x[T_[:, 2]] - x[T_[:, 0]]); return unit(np.stack([np.bincount(T_.ravel(), np.repeat(m[:, c], 3), h) for c in range(3)], 1) + 1e-12)
GU = None
if os.environ.get('GUIDE'): GU = np.stack([avg(q) for q in np.load(P / f"work/tmp/sim_{name}_{part}{os.environ['GUIDE']}.npz")['X']]); HG = E_('HG', .12)      # strip3.py gives the motion, here only contact in space
if GU is not None: C = GU
x = C[order[0]].copy(); v = np.zeros_like(x); out, deep = [], []
def step(x, v, fa, fb, a0, a1, damp=1.):
    Y0, Y = SB[fa] * (1 - a0) + SB[fb] * a0, SB[fa] * (1 - a1) + SB[fb] * a1; c0, c1 = C[fa] * (1 - a0) + C[fb] * a0, C[fa] * (1 - a1) + C[fb] * a1; xp = x.copy(); N_ = vn(x); air = np.array([0, sp_, 0]) - v; v = v + H * ([0, 0, -9.81 * E_('GR', 1)] + WD * (air * N_).sum(1)[:, None] * N_); v *= math.exp(-DA * damp * H); x = x + v * H if GU is None else x + (c1 - c0) + HG * (c1 - x); x[inv == 0] = c1[inv == 0]; Tr = Tree(Y, BF); dm = 0
    for it in range(IT):
        dl = x[EE[:, 1]] - x[EE[:, 0]]; L = np.linalg.norm(dl, axis=1); g = ((L - l0) * kd * np.where(L > l0, 1., sq) / np.maximum(L, 1e-6) / ws)[:, None] * dl; x += np.stack([np.bincount(EE[:, 0], g[:, q] * wi, h) - np.bincount(EE[:, 1], g[:, q] * wj, h) for q in range(3)], 1) * (2.4 / np.maximum(Nn, 1))[:, None]
        if it % 2 == 1:
            q = np.einsum('sk,skc->sc', sb, x[si]); dd, i, near, bw, nn = Tr.near(q, .09); w = q - near; pr = (w * nn).sum(1); so = np.where(pr < 0, -1., 1.); vv = so * dd; on = (i >= 0) & (vv < want) & ((pr > 0) | (-pr > .4 * dd))
            if on.any():
                dr = np.where((dd > 4e-4)[:, None], so[:, None] * w / np.maximum(dd, 1e-9)[:, None], nn)[on]; ne = (want - vv)[on]; tt = BF[i[on]]; mv = np.einsum('sk,skc->sc', bw[on], Y[tt] - Y0[tt]); qp = np.einsum('sk,skc->sc', sb[on], xp[si[on]]); sl = mv - (q[on] - qp); sl -= (sl * dr).sum(1)[:, None] * dr; go = dr * np.minimum(ne, .02)[:, None] + MU * sl * np.minimum(1, ne * 400)[:, None]; I_ = si[on]; den = np.maximum((sb[on] ** 2 * inv[I_]).sum(1), .1); ww = sb[on] * np.minimum(1, ne * 1000 + .05)[:, None]; G = np.stack([cnt(I_, ww * (go[:, q2] / den)[:, None] * sb[on].clip(.15)) for q2 in range(3)], 1); x += G / np.maximum(cnt(I_, ww), 1e-9)[:, None] * inv[:, None]; dm = ne.max()
            fl = (x[:, 2] < .008) & (inv > 0); x[fl, 2] = .008; x[fl, :2] = xp[fl, :2] + (x[fl, :2] - xp[fl, :2]) * .4
    v = (x - xp) / H; sp = np.linalg.norm(v, axis=1); return x, v * np.minimum(1, 7 / np.maximum(sp, 1e-6))[:, None], dm
pre = int(E_('PRE', 8 if loop else 0)) * SUB
for k in range(pre): x, v, _ = step(x, v, order[0], order[0], 0, 0, 3)
out = [x.copy()]
for fa, fb in zip(order[:-1], order[1:]):
    if fb < fa: fa, fb = n - 2, n - 1
    for k in range(SUB): x, v, dm = step(x, v, fa, fb, k / SUB, (k + 1) / SUB, 1 if name != 'Death' else 1 + 9 * float(ss(E_('F0', 34), 40, fa)))
    out.append(x.copy()); deep.append(round(dm * 1e3))
out = np.array(out[-n:])
if loop: e_ = (out[-1] - C[-1]) - (out[0] - C[0]); out = out - e_[None] * (np.arange(n) / (n - 1))[:, None, None]; print('open end mm', (np.linalg.norm(e_, axis=1).max() * 1e3).round())
dev = np.einsum('fba,fvb->fva', R[:, pv], out - C); sg = E_('SG', .8); dev = np.concatenate([gaussian_filter1d(np.concatenate([dev[:-1]] * 3), sg, axis=0)[n - 1:2 * n - 2]] * 2)[:n] if loop else gaussian_filter1d(dev, sg, axis=0, mode='nearest'); f = np.arange(n)
if name in ('Attack', 'Hit', 'Fidget'): dev = dev * (ss(0, 4, f) * ss(0, 8, n - 1 - f))[:, None, None]
if name == 'Death': dev = dev * ss(0, 4, f)[:, None, None]; k = 40; dev[k:] = dev[k] + (dev[k:] - dev[k]) * 0
if name == 'Standing': dev[:] = 0
st0 = np.linalg.norm(np.diff(np.einsum('fba,fvb->fva', R[:, pv], C + np.einsum('fab,fvb->fva', R[:, pv], dev) - p[:, None, pv]), axis=0), axis=2)[:, used] * 1e3; Xo = (C + np.einsum('fab,fvb->fva', R[:, pv], dev))[:, wel]; st = np.linalg.norm(np.diff(dev, axis=0), axis=2)[:, used] * 1e3; L = np.linalg.norm(Xo[:, :, None][:, 0:0], axis=-1) if 0 else 0; o_ = Xo; wd = [np.linalg.norm(out[k_][wide[:, 0]] - out[k_][wide[:, 1]], axis=1).mean() / np.linalg.norm(x0[wide[:, 0]] - x0[wide[:, 1]], axis=1).mean() for k_ in range(n)]
print(name, part, 'short of clear mm', deep[-n:], 'step to the hips mm', st0.max(1).round().astype(int).tolist(), 'width share least', round(float(min(wd)), 2))
np.savez(P / f'work/tmp/sim_{name}_{part}{os.environ.get("TAG", "")}.npz', X=Xo)
