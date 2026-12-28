"""The mantle after panel 1 (K1, K2), step 1: the outer layer as real cloth on the finished body motion (work/clips.npz), the lining follows it at its thickness. The lip is carried by the chest and the collar bones; on the side of his free (left) arm the
cloth is held to the chest and gets only a small part of the pull, on the side of the sword arm it may lift and slide. cloth2.py <clip> -> work/tmp/sim_<clip>.npz (X: frames x mantle points x 3). Settings: HL, HR hold left and right, SUB, IT, MU, KB, SQ, DA"""
import os, sys
from anim import *
from rt import ss
from geo import edges
from collections import defaultdict
from scipy.spatial import cKDTree
E_ = lambda k, d: float(os.environ.get(k, d)); name = sys.argv[1]; SUB, IT = int(E_('SUB', 12)), int(E_('IT', 8)); d = dict(np.load(P / 'work/clips.npz')); MV = np.flatnonzero(BASE == 'Mantle'); hz = np.load(P / 'work/mantle_holes.npz'); uv = hz['uv']; nn_, h = int(hz['nn']), len(uv); io = np.r_[np.arange(nn_), 2 * nn_ + np.arange(h - nn_)]; ii = np.r_[nn_ + np.arange(nn_), nn_ + h + np.arange(h - nn_)]
XR = r.skin(d['Standing|R'][:1], d['Standing|p'][:1])[0]; lut = np.full(len(r.V), -1); lut[MV[io]] = np.arange(h); MF = lut[F[BASE[F[:, 0]] == 'Mantle']]; TO = MF[(MF >= 0).all(1)]; x0 = XR[MV[io]]; u, v_ = (uv[:, 0] + 180) % 360 - 180, uv[:, 1]; used = np.isin(np.arange(h), TO)
eT = np.unique(np.sort(np.vstack([TO[:, [0, 1]], TO[:, [1, 2]], TO[:, [2, 0]]]), 1), axis=0); op = defaultdict(list); [op[tuple(sorted((t[a], t[(a + 1) % 3])))].append(t[(a + 2) % 3]) for t in TO for a in range(3)]; Bn = np.array([q for q in op.values() if len(q) == 2]); EE = np.vstack([eT, Bn]); kd = np.r_[np.ones(len(eT)), np.full(len(Bn), E_('KB', .25))]; l0 = np.linalg.norm(x0[EE[:, 0]] - x0[EE[:, 1]], axis=1); lip = (v_ < .03) & used
fc = lambda *b: F[np.isin(BASE[F[:, 0]], b)]; BF = fc('Skin', 'Armlet', 'Chain', 'Head'); BF = BF[(r.V[BF][:, :, 2].min(1) > 1.0) & ~(np.maximum(HB['L'], HB['R'])[BF].max(1) > .5)]
# who carries a point: the skin under it
CJ = [ix[x] for x in ('B_Spine1', 'B_L_Clavicle', 'B_R_Clavicle', 'B_L_UpperArm', 'B_R_UpperArm')]; sk = np.flatnonzero((BASE == 'Skin') & (r.V[:, 2] > 1.25)); Wb = r.W[sk]; q = np.stack([Wb[:, [ix[x] for x in ('B_Spine1', 'B_Spine', 'B_Neck', 'B_Head')]].sum(1), Wb[:, CJ[1]], Wb[:, CJ[2]], Wb[:, [ix['B_L_UpperArm'], ix['B_L_UpperArmTwist'], ix['B_L_Forearm']]].sum(1), Wb[:, [ix['B_R_UpperArm'], ix['B_R_UpperArmTwist'], ix['B_R_Forearm']]].sum(1)], 1); dd, i4 = cKDTree(XR[sk]).query(x0, 6); w4 = 1 / (dd + .01) ** 2; Wc = (q[i4] * w4[..., None]).sum(1) / w4.sum(1)[:, None]; Wc /= np.maximum(Wc.sum(1, keepdims=True), 1e-6); Wc[~np.isfinite(Wc).all(1) | (Wc.sum(1) < .5)] = [1, 0, 0, 0, 0]
nb = np.bincount(eT.ravel(), minlength=h)[:, None]
for _ in range(12): L = np.stack([np.bincount(eT[:, 0], Wc[eT[:, 1], c], h) + np.bincount(eT[:, 1], Wc[eT[:, 0], c], h) for c in range(5)], 1) / np.maximum(nb, 1); Wc = np.where(nb > 0, .5 * Wc + .5 * L, Wc)
near_ = 1 - ss(.03, .5, v_); Wc[:, 3] *= E_('AL', .55) * (1 - near_); Wc[:, 4] *= E_('AR', .6) * (1 - near_); Wc[:, 0] += 1 - Wc.sum(1); left = ss(-30, 25, np.where(np.abs(u) > 120, x0[:, 0] * 200, u)); hold = E_('HR', .006) * (1 - left) + E_('HL', .035) * left; hold = hold + .05 * (1 - ss(.02, .3, v_))
R, p = d[name + '|R'], d[name + '|p']; n = len(R); loop = name in ('Standing', 'Walk2', 'Jog', 'Sprint'); S = r.skin(R, p); X0b = r.V[MV[io]]
def carried(R, p):
    A = R[:, CJ] @ BR[CJ].transpose(0, 2, 1); R0, p0 = d['Standing|R'][0], d['Standing|p'][0]; A0 = R0[CJ] @ BR[CJ].transpose(0, 2, 1); M = A @ A0.transpose(0, 2, 1); return np.einsum('vj,fjva->fva', Wc, np.einsum('fjab,vjb->fjva', M, x0[:, None] - p0[CJ][None]) + p[:, CJ][:, :, None])
C = carried(R, p); order = list(range(n)) if not loop else [*range(n - 1)] * (2 if name != 'Standing' else 1) + [*range(n)]
# samples on the triangles
sb, si = [np.eye(3)[np.zeros(h, int)]], [np.repeat(np.arange(h)[:, None], 3, 1)]
for t in TO:
    L = max(np.linalg.norm(x0[t[a]] - x0[t[(a + 1) % 3]]) for a in range(3)); m = int(np.clip(np.ceil(L / .016), 1, 6)); q = np.array([(a, b, m - a - b) for a in range(m + 1) for b in range(m + 1 - a)], float) / m; q = q[q.max(1) < 1]; sb.append(q); si.append(np.repeat(t[None], len(q), 0))
sb, si = np.vstack(sb), np.vstack(si); T0 = Tree(XR, BF); D0 = T0.signed(np.einsum('sk,skc->sc', sb, x0[si]), .1); want = np.clip(D0, .001, .0105); inv = np.where(lip, 0., 1.); inv[~used] = 0; cnt = lambda i, w: np.bincount(i.ravel(), w.ravel(), h); H = 1 / 30 / SUB; Nn = np.bincount(EE.ravel(), np.tile(kd[:, None], 2).ravel(), h); wi, wj = inv[EE[:, 0]], inv[EE[:, 1]]; ws = np.maximum(wi + wj, 1e-6); MU, SQ, DA = E_('MU', .3), E_('SQ', .35), E_('DA', 6)
x = C[order[0]].copy(); v = np.zeros_like(x); out, deep = [], []
def step(x, v, fa, fb, a0, a1):
    Y0, Y = S[fa] * (1 - a0) + S[fb] * a0, S[fa] * (1 - a1) + S[fb] * a1; c0, c1 = C[fa] * (1 - a0) + C[fb] * a0, C[fa] * (1 - a1) + C[fb] * a1; xp = x.copy(); v[:, 2] -= 9.81 * H; v *= math.exp(-DA * H); x = x + v * H + 0; x += (c1 - c0) * np.minimum(1, hold * 12)[:, None] * inv[:, None]; x[inv == 0] = c1[inv == 0]; Tr = Tree(Y, BF); dm = 0
    for it in range(IT):
        dl = x[EE[:, 1]] - x[EE[:, 0]]; L = np.linalg.norm(dl, axis=1); g = ((L - l0) * kd * np.where(L > l0, 1., SQ) / np.maximum(L, 1e-6) / ws)[:, None] * dl; x += np.stack([np.bincount(EE[:, 0], g[:, q] * wi, h) - np.bincount(EE[:, 1], g[:, q] * wj, h) for q in range(3)], 1) * (2. / np.maximum(Nn, 1))[:, None] * 1.2
        x += (c1 - x) * (hold * inv / IT * 8)[:, None]
        if it % 2 == 1 or it == IT - 1:
            q = np.einsum('sk,skc->sc', sb, x[si]); dd, i, near, bw, nn = Tr.near(q, .07); w = q - near; pr = (w * nn).sum(1); so = np.where(pr < 0, -1., 1.); vv = so * dd; on = (i >= 0) & (vv < want) & ((pr > 0) | (-pr > .5 * dd))
            if on.any():
                dr = np.where((dd > 4e-4)[:, None], so[:, None] * w / np.maximum(dd, 1e-9)[:, None], nn)[on]; ne = (want - vv)[on]; tt = BF[i[on]]; mv = np.einsum('sk,skc->sc', bw[on], Y[tt] - Y0[tt]); qp = np.einsum('sk,skc->sc', sb[on], xp[si[on]]); sl = mv - (q[on] - qp); sl -= (sl * dr).sum(1)[:, None] * dr; go = dr * ne[:, None] + MU * sl * np.minimum(1, ne * 400)[:, None]; I_ = si[on]; den = np.maximum((sb[on] ** 2 * inv[I_]).sum(1), .1); ww = sb[on] * np.minimum(1, ne * 1000 + .05)[:, None]; G = np.stack([cnt(I_, ww * (go[:, q_] / den)[:, None] * sb[on].clip(.15)) for q_ in range(3)], 1); x += G / np.maximum(cnt(I_, ww), 1e-9)[:, None] * inv[:, None]; dm = ne.max()
            if name == 'Death': x[:, 2] = np.where(inv > 0, np.maximum(x[:, 2], .010), x[:, 2])
    v = (x - xp) / H; sp = np.linalg.norm(v, axis=1); return x, v * np.minimum(1, 6 / np.maximum(sp, 1e-6))[:, None], dm
for k in range(int(E_('PRE', 10)) * SUB): x, v, _ = step(x, v, order[0], order[0], 0, 0)
out = [x.copy()]
for fa, fb in zip(order[:-1], order[1:]):
    if fb < fa: fa, fb = n - 2, n - 1
    for k in range(SUB): x, v, dm = step(x, v, fa, fb, k / SUB, (k + 1) / SUB)
    out.append(x.copy()); deep.append(round(dm * 1e3))
out = np.array(out[-n:])
A_ = lambda f: R[f, CJ[0]] @ R[0, CJ[0]].T
if loop: k = max(3, n // 4); e = out[-1] - out[0]; e_ = (out[-1] - C[-1]) - (out[0] - C[0]); w = np.arange(n) / (n - 1) - 1; out = out - e_[None] * (w + 1)[:, None, None]      # closed: the small rest of the difference spread over the loop
raw = out.copy(); dev = out - C      # deviation from the carried rest shape, smoothed in time without its jerks
sg = E_('SG', .9); dev = gaussian_filter1d(np.concatenate([dev[:-1]] * 3), sg, axis=0)[n - 1:2 * n - 2] if loop else gaussian_filter1d(dev, sg, axis=0, mode='nearest'); dev = np.concatenate([dev, dev[:1]]) if loop else dev; out = C + dev
if name in ('Attack', 'Hit', 'Fidget'): st = ss(0, 5, np.arange(n)) * ss(0, 11, n - 1 - np.arange(n)); out = C + dev * st[:, None, None]
if name == 'Death': out = C + dev * ss(0, 5, np.arange(n))[:, None, None]
def lining(X):      # at its thickness under the outer layer, turned with it
    def vn(X): m = np.cross(X[TO[:, 1]] - X[TO[:, 0]], X[TO[:, 2]] - X[TO[:, 0]]); return unit(np.stack([np.bincount(TO.ravel(), np.repeat(m[:, c], 3), h) for c in range(3)], 1) + 1e-12)
    N0 = vn(x0); o = XR[MV[ii]] - x0; k = (o * N0).sum(1); return X + vn(X) * np.where(np.abs(k) > .003, k, -.006)[:, None]
Xo = np.zeros((n, len(MV), 3)); Xo[:, io] = out; Xo[:, ii] = np.stack([lining(X) for X in out]) if 1 else 0
if name != 'Death': Xo[0] = XR[MV] if name != 'Standing' and not loop else Xo[0]
sp = ix['B_Spine1']; rel = np.einsum('fba,fvb->fva', R[:, sp], Xo[:, io] - p[:, None, sp]); st = np.linalg.norm(np.diff(rel, axis=0), axis=2)[:, used] * 1e3; L = np.linalg.norm(out[:, eT[:, 0]] - out[:, eT[:, 1]], axis=2) / l0[:len(eT)]
print(name, 'short of clear mm', max(deep[-n:] or [0]), 'step to the chest mm: most', st.max().round(), 'free side', st[:, (left[used] > .8)].max().round(), 'by frame', st.max(1).round().astype(int).tolist(), 'edges p1 p99 max', np.percentile(L, [1, 99, 100]).round(2))
np.savez(P / f'work/tmp/sim_{name}.npz', X=Xo, C=C, raw=raw)
