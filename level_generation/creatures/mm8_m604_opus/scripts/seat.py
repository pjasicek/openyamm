"""K1 to K3, the mantle at rest: a sheet of points and springs, cut narrower and shorter, falls in the standing pose onto shoulders, nape, chains and upper arms; its lip is drawn to the body all round. seat.py -> work/tmp/seat.npz (X: standing mantle points, V: bind points) and a board work/tmp/seat.png.
Settings by environment: KU, KV (width of the cut round the neck, length collar to hem), GAP (mm between lining and body in the middle), N (steps)."""
import os, sys, math
import numpy as np
import rt
from rt import P, ss
from geo import Tree, tri, un, smooth, edges
from rast import view, sheet
E_ = lambda k, d: float(os.environ.get(k, d)); KU, KV, KS, GAP, N = E_('KU', .92), E_('KV', .90), E_('KS', .84), E_('GAP', 12) / 1e3, int(E_('N', 420))
r = rt.Rig('work/panel1_state/rig.npz'); r.V = np.load(P / 'work/shape_body.npz')['v']; c = np.load(P / 'work/panel1_state/clips.npz'); R0, p0 = c['Standing|R'][:1], c['Standing|p'][:1]; S = r.skin(R0, p0)[0]; F = r.g['f']; B = np.array([str(x).split('.')[0] for x in r.g['parts']])[r.g['part']]; fc = lambda *b: F[np.isin(B[F[:, 0]], b)]
MV = np.flatnonzero(B == 'Mantle'); lut = np.full(len(B), -1); lut[MV] = np.arange(len(MV)); MF = lut[fc('Mantle')]; X0 = S[MV]; uv = np.load(P / 'work/mantle_holes.npz')['uv']; nn_ = int(np.load(P / 'work/mantle_holes.npz')['nn']); h = len(uv); io = np.r_[np.arange(nn_), 2 * nn_ + np.arange(h - nn_)]; ii = np.r_[nn_ + np.arange(nn_), nn_ + h + np.arange(h - nn_)]; U, Vv, LIN = np.zeros(2 * h), np.zeros(2 * h), np.zeros(2 * h, bool)      # outer layer io, lining ii, point for point
for q in (io, ii): U[q] = (uv[:, 0] + 180) % 360 - 180; Vv[q] = uv[:, 1]
LIN[ii] = True; print('layers apart mm', np.percentile(np.linalg.norm(r.V[MV][io] - r.V[MV][ii], axis=1) * 1e3, [0, 50, 100]).round(1))
wel = np.unique(np.round(r.V[MV] / 2e-6).astype(int), axis=0, return_inverse=True)[1].ravel(); nw = wel.max() + 1; cn = np.bincount(wel, minlength=nw); avg = lambda A: np.stack([np.bincount(wel, A[:, a], nw) for a in range(A.shape[1])], 1) / cn[:, None]
x0 = avg(X0); vv = avg(Vv[:, None])[:, 0]; uu = np.zeros(nw); uu[wel] = U; T_ = wel[MF]; T_ = T_[(T_[:, 0] != T_[:, 1]) & (T_[:, 1] != T_[:, 2]) & (T_[:, 0] != T_[:, 2])]; E = np.unique(np.sort(np.vstack([T_[:, [0, 1]], T_[:, [1, 2]], T_[:, [2, 0]]]), 1), axis=0)
from collections import defaultdict
op = defaultdict(list); [op[tuple(sorted((t[a], t[(a + 1) % 3])))].append(t[(a + 2) % 3]) for t in T_ for a in range(3)]; Bn = np.array([q for q in op.values() if len(q) == 2 and q[0] != q[1]])
from scipy.spatial import cKDTree
pr = cKDTree(x0).query_pairs(.013, output_type='ndarray'); tie = np.c_[wel[io], wel[ii]]; tie = tie[(tie[:, 0] != tie[:, 1]) & (np.linalg.norm(x0[tie[:, 0]] - x0[tie[:, 1]], axis=1) < .02)]; pr = np.unique(np.sort(np.vstack([pr, tie]), 1), axis=0); print('ties', len(tie), 'of', h); EE = np.vstack([E, Bn, pr]); kd = np.r_[np.ones(len(E)), np.full(len(Bn), E_('KB', .25)), np.full(len(pr), 3.)]
# cut: every edge shortened by its direction in (u, v): along u by KU (less at the lip, which gets its own length), along v by KV; shorter still at the sides (KS), where the hem hid the arm bands
du = np.abs((uu[EE[:, 0]] - uu[EE[:, 1]] + 180) % 360 - 180) / 360 * 1.9; dv = np.abs(vv[EE[:, 0]] - vv[EE[:, 1]]) * .33; a = np.arctan2(dv, du); um = np.abs(np.where(np.abs(uu[EE[:, 0]] - uu[EE[:, 1]]) > 180, 180, (uu[EE[:, 0]] + uu[EE[:, 1]]) / 2)); side = np.exp(-((um - 88) / 38) ** 2); kv = E_('KF', .76) + (E_('KB_', .9) - E_('KF', .76)) * ss(95, 140, um); kv = kv + (KS - kv) * side; KUu = KU + (E_('KUB', KU) - KU) * ss(95, 140, um) * ss(0, .3, vv[EE].mean(1)); k = np.sqrt((KUu * np.cos(a)) ** 2 + (kv * np.sin(a)) ** 2); k[-len(pr):] = 1.; l0 = np.linalg.norm(x0[EE[:, 0]] - x0[EE[:, 1]], axis=1) * k
BODY = fc('Skin', 'Chain', 'Armlet', 'Head'); T = Tree(S, BODY); jp = p0[0]; nb = jp[r.ix['B_Neck']]; print('neck', nb.round(3), 'shoulder', jp[r.ix['B_L_UpperArm']].round(3), 'head', jp[r.ix['B_Head']].round(3), 'elbow', jp[r.ix['B_L_Forearm']].round(3))
used = np.isin(np.arange(nw), T_); 
def look_head(yaw, pit):      # the head turned as the game turns it (half at the neck, half at the head)
    q = rt.rz([math.radians(yaw) / 2])[0] @ rt.rx([math.radians(pit) / 2])[0]; R, p = R0[0].copy(), p0[0].copy(); nk, hd = r.ix['B_Neck'], r.ix['B_Head']; kin = lambda b: [j for j in range(len(r.NM)) if any(k == b for k in chain(j))]
    for j in kin(nk): R[j] = q @ R[j]; p[j] = p[nk] + q @ (p[j] - p[nk])
    c_ = p[hd].copy()
    for j in kin(hd): R[j] = q @ R[j]; p[j] = c_ + q @ (p[j] - c_)
    return r.skin(R[None], p[None])[0]
def chain(j):
    while j >= 0: yield j; j = r.par[j]
HF_ = fc('Head'); LOOK = [Tree(look_head(y, t), HF_) for y in (25, -25) for t in (4, -10)] + [Tree(look_head(0, -10), HF_)]
def off_heads(q, gap):      # points out of the head at its look limits
    for T_l in LOOK: dd, i, near, _, nn = T_l.near(q, .05); w = q - near; so = np.where((w * nn).sum(1) < 0, -1., 1.); d_ = so * dd; on = (i >= 0) & (d_ < gap); q = q + np.where(on, gap - d_, 0)[:, None] * np.where((dd > 4e-4)[:, None], so[:, None] * w / np.maximum(dd, 1e-9)[:, None], nn)
    return q
lip = (vv < .03) & used; lw = np.zeros(nw); np.maximum.at(lw, wel, LIN.astype(float))
# the lip lies on the body: its old place drawn in towards the neck and laid on skin or chain; the rows below follow its length
q = x0[lip].copy(); q[:, 0] *= E_('LX', .8); back = q[:, 1] > nb[1] - .02; q[back, 1] = nb[1] + (q[back, 1] - nb[1]) * E_('LB', .9); lo = (lw == 0)[lip]; o_ = np.flatnonzero(lo)[np.argsort(uu[lip][lo])]; q = q[o_]; q0 = q.copy(); D_ = np.zeros_like(q)
from scipy.ndimage import gaussian_filter1d as gf
for it in range(40):      # the ring goes as it is, with one smooth shift, onto skin, chains and neck; it bridges the hollows between them
    q = q0 + D_; _, _, near, _, nn = T.near(q, .4); d0 = T.signed(q, .4); D_ += .4 * gf((near - q) * ((np.abs(d0) - .010 * np.sign(d0)) / np.maximum(np.abs(d0), 1e-6))[:, None], 1.6, axis=0, mode='wrap')
for it in range(6): q = gf(q0 + D_, .4, axis=0, mode='wrap'); _, _, _, _, nn = T.near(q, .2); d0 = T.signed(q, .2); D_ = off_heads(q + np.where(d0 < .010, .010 - d0, 0)[:, None] * nn, .008) - q0
q = q0 + D_; LT = np.zeros((lip.sum(), 3)); LT[o_] = q; li_ = np.flatnonzero(~lo); k_ = np.abs((uu[lip][li_][:, None] - uu[lip][o_][None] + 180) % 360 - 180).argmin(1); _, _, _, _, nn = T.near(q, .2); LT[li_] = q[k_] - .006 * nn[k_]; print('ring over the body mm', (T.signed(q, .2) * 1e3).round().astype(int)); print('lip from', x0[lip].min(0).round(3), x0[lip].max(0).round(3), 'to', LT.min(0).round(3), LT.max(0).round(3)); xl = x0.copy(); xl[lip] = LT; el = lip[EE].all(1); lt = np.linalg.norm(xl[EE[:, 0]] - xl[EE[:, 1]], axis=1); vm = vv[EE].mean(1); rl = np.sqrt(E_('LX', .74) ** 2 * np.cos(a) ** 2 + np.sin(a) ** 2); l0 = np.where(el, lt, l0 * (rl + (1 - rl) * ss(.05, .55, vm))); l0[-len(pr):] = np.linalg.norm(x0[pr[:, 0]] - x0[pr[:, 1]], axis=1)
# samples for contact
sb, si = [np.eye(3)[np.zeros(nw, int)]], [np.repeat(np.arange(nw)[:, None], 3, 1)]
for t in T_:
    L = max(np.linalg.norm(x0[t[a]] - x0[t[(a + 1) % 3]]) for a in range(3)); n = int(np.clip(np.ceil(L / .02), 1, 5)); q = np.array([(a, b, n - a - b) for a in range(n + 1) for b in range(n + 1 - a)], float) / n; q = q[q.max(1) < 1]; sb.append(q); si.append(np.repeat(t[None], len(q), 0))
sb, si = np.vstack(sb), np.vstack(si); lw = np.zeros(nw); np.maximum.at(lw, wel, LIN.astype(float)); base = np.where(lw > 0, 0, .0065); vs = (sb * vv[si]).sum(1); want = (sb * base[si]).sum(1) + .004 + GAP * ss(.02, .22, vs) * (1 - .4 * ss(.6, 1., vs)) + E_('FL', 30) / 1e3 * ss(.35, .9, vs) * np.exp(-((np.abs((sb * uu[si]).sum(1)) - 88) / 34) ** 2)
CB = dict(Mantle=(.35, .55, .25), Armlet=(.75, .6, .3), Chain=(.75, .6, .3), Head=(.6, .62, .6)); col = np.array([CB.get(b, (.55, .53, .48)) for b in B])
def shot(x, n):
    S2 = S.copy(); S2[MV] = x[wel]; cells = [view(S2, F, col[F[:, 0]], az, el, (0, -.05, 1.45), sz, 480) for az, el, sz in ((0, 0, 1.15), (-90, 0, .8), (180, 0, 1.15), (-103, -14, .8), (154, -21, .9), (25, 15, .7), (90, 0, .8), (180, 40, 1.))]; sheet(cells, 4, P / f'work/tmp/seat{os.environ.get("TAG", "")}_{n}.png')
x = x0.copy(); dl_ = np.zeros_like(x); dl_[lip] = LT - x0[lip]; from scipy.spatial import cKDTree as K_; dd_, ii_ = K_(x0[lip]).query(x0, 4); wd_ = 1 / np.maximum(dd_, .01) ** 2; mv_ = (dl_[lip][ii_] * wd_[..., None]).sum(1) / wd_.sum(1)[:, None]; x = x0 + mv_ * (1 - ss(0, .8, vv))[:, None]; bw_ = ss(95, 140, np.abs(uu)) * used      # behind the neck the cloth starts lying on the back, not standing off it
du_ = np.abs((uu[:, None] - uu[lip][o_][None] + 180) % 360 - 180); w_ = np.exp(-(du_ / 7) ** 2); w_ /= w_.sum(1, keepdims=True); rt_, r0_ = w_ @ LT[o_], w_ @ x0[lip][o_]; L_ = np.linalg.norm(x0 - r0_, axis=1) * E_('KB_', .9); out_ = (x0 - r0_) * [1, 0, 0]; dn = un(np.c_[.55 * (x0 - r0_)[:, 0] / np.maximum(np.linalg.norm(x0 - r0_, axis=1), 1e-6), np.full(nw, .42), np.full(nw, -1.)]); xb = rt_ + dn * L_[:, None]
for _ in range(4): _, _, _, _, nn = T.near(xb, .3); d0 = T.signed(xb, .3); xb = xb + np.where(d0 < .02, .02 - d0, 0)[:, None] * nn
x = x + (xb - x) * bw_[:, None]; v = np.zeros_like(x); cen = np.array([0, nb[1], 0]); H = 1 / 240; cnt = lambda i, w: np.bincount(i.ravel(), w.ravel(), nw)
HOLDL = False
def relax(x, its):
    for it in range(its):
        dl = x[EE[:, 1]] - x[EE[:, 0]]; L = np.linalg.norm(dl, axis=1); cc = (L - l0) * kd * np.where(L > l0, 1., SQv); g = (cc / np.maximum(L, 1e-6) / 2)[:, None] * dl; D = np.stack([np.bincount(EE[:, 0], g[:, q], nw) - np.bincount(EE[:, 1], g[:, q], nw) for q in range(3)], 1); Nn = np.bincount(EE.ravel(), np.tile(kd[:, None], 2).ravel(), nw); x = x + D * (1.5 / np.maximum(Nn, 1))[:, None]
        if it % 3 == 0:
            q = np.einsum('sk,skc->sc', sb, x[si]); dd, i, near, bw, nn = T.near(q, .09); w = q - near; p_ = (w * nn).sum(1); so = np.where(p_ < 0, -1., 1.); d_ = so * dd; on = (i >= 0) & (d_ < want)
            if on.any(): dr = np.where((dd > 4e-4)[:, None], so[:, None] * w / np.maximum(dd, 1e-9)[:, None], nn)[on]; go = dr * (want - d_)[on][:, None]; I = si[on]; W = sb[on]; den = np.maximum((W ** 2).sum(1), .1); C = np.stack([cnt(I, W * W.clip(.15) * (go[:, q_] / den)[:, None]) for q_ in range(3)], 1); x = x + C / np.maximum(cnt(I, W), 1e-9)[:, None]
        if HOLDL: x[lip] = LT
    q = np.einsum('sk,skc->sc', sb, x[si]); g_ = off_heads(q, .004) - q; on = np.abs(g_).max(1) > 1e-6
    if on.any(): I = si[on]; W_ = sb[on]; den = np.maximum((W_ ** 2).sum(1), .1); C = np.stack([cnt(I, W_ * W_.clip(.15) * (g_[on, q_] / den)[:, None]) for q_ in range(3)], 1); x = x + C / np.maximum(cnt(I, W_), 1e-9)[:, None] * ~lip[:, None]
    return x
bk_ = ss(105, 135, um); nb0 = len(E); kd[nb0:nb0 + len(Bn)] *= (1 - (1 - E_('BB', .05)) * bk_)[nb0:nb0 + len(Bn)]; SQv = E_('SQ', .35) + (E_('SB', .25) - E_('SQ', .35)) * bk_      # behind the neck the cloth is soft and folds over the shoulders
for s in range(N):
    HOLDL = s > 12
    xp = x.copy(); f = ss(0, N * .35, s); v[:, 2] -= 9.81 * H * f; v *= np.exp(-6 * H); x = x + v * H
    # the lip goes to the body: 5 mm over skin or chain, the lining side in
    x[lip] += (LT - x[lip]) * ss(-1, 12, s)
    if s > 30:      # the cloth clings a little to nape and shoulders
        dd, i, near, _, nn = T.near(x, .3); cl = f * (E_('CB', .05) * ss(112, 146, np.abs(uu)) + E_('CS', .012) * (1 - ss(.35, .7, vv))); ho = near + (x - near) * np.minimum(1, (.012 + .0065 * (lw == 0)) / np.maximum(dd, 1e-6))[:, None]; x = x + (ho - x) * (cl * (i >= 0) * (dd > .012))[:, None]
    x = x + (xb - x) * (E_('CX', .2) * f * ss(118, 160, np.abs(uu)) * used)[:, None]
    x = relax(x, 7); v = (x - xp) / H; sp = np.linalg.norm(v, axis=1); v *= np.minimum(1, 2 / np.maximum(sp, 1e-6))[:, None]
    if s % 1000 == 999: shot(x, f'{s}'); print(s, 'moves mm', round(float(np.linalg.norm(x - xp, axis=1).max() * 1e3), 2), 'width/200', round(np.ptp(x[:, 0]) / S[:, 2].max() * 200, 1), 'depth', round(np.ptp(x[:, 1]) / S[:, 2].max() * 200, 1), flush=True)
FA_ = int(E_('FA', 0))
if FA_:
    nb_ = np.bincount(E.ravel(), minlength=nw)[:, None]
    lap = lambda x: np.stack([np.bincount(E[:, 0], x[E[:, 1], q], nw) + np.bincount(E[:, 1], x[E[:, 0], q], nw) for q in range(3)], 1) / np.maximum(nb_, 1) - x
    for q in range(FA_): x = x + .5 * lap(x) * ~lip[:, None]; x = relax(x, 6)
X = x[wel]; d_ = T.signed(X, .3)
for u0 in range(-180, 180, 30): print(u0, ' | '.join('%3.0f' % (np.median(d_[k]) * 1e3) if len(k) else ' - ' for k in [np.flatnonzero((np.abs((U - u0 + 180) % 360 - 180) < 14) & LIN & (Vv >= a) & (Vv < b)) for a, b in ((-.05, .03), (.03, .15), (.15, .35), (.35, .6), (.6, .85), (.85, 1.2))]))
W = r.W[MV]; A = R0[0] @ r.BR.transpose(0, 2, 1); tt = p0[0] - np.einsum('jab,jb->ja', A, r.Bp); M = np.einsum('vj,jab->vab', W, A); t = W @ tt; Vb = np.linalg.solve(M, (X - t)[..., None])[..., 0]; print('bend of the blend', np.linalg.det(M).min().round(2)); np.savez(P / f'work/tmp/seat{os.environ.get("TAG", "")}.npz', X=X, V=Vb)
print('width/200', round(np.ptp(x[used, 0]) / S[:, 2].max() * 200, 1), 'depth', round(np.ptp(x[used, 1]) / S[:, 2].max() * 200, 1), 'front hem z', x[used & (np.abs(uu) < 25), 2].min().round(3), 'moves', np.linalg.norm(x - xp, axis=1)[used].max() * 1e3); shot(x, 'end')
