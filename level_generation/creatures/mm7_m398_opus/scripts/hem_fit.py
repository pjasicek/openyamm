"""hem_fit.py (panel 2, point 6): the lower end of his left trouser leg and the long torn flap, fitted on all clips at once so that no thread of it runs through thigh bone, kneecap, shin bones or boot. Every hem vertex may move a little in the
bind pose (work/hem.npz: dv) and shares itself anew over thigh, shin, kneecap joint and flap joint (w); the last row of the flap is shorter and stands outwards. Needs rig.npz built by `reshape.py nohem` and clips.npz; reshape.py then takes hem.npz."""
import sys, time; T0_ = time.time()
import motion; from motion import *
import reshape, skel
from scipy import ndimage
from scipy.optimize import minimize
from scipy.spatial import Delaunay, cKDTree
U = skel.U; c = np.load(P / 'work/clips.npz'); pn = np.array(PARTS)[part]; X0 = V / U; ss_ = reshape.ss; NJ4 = ['B_L_Thigh', 'B_L_Calf', 'B_L_Knee', 'B_L_Flap']; J4 = [ix[n] for n in NJ4]
O_ = pn == 'Breeches'; L_ = pn == 'Lining.breeches'; low = (X0[:, 0] > 1.) & (X0[:, 2] < 62); bv = np.flatnonzero(O_ & low); t_ = cKDTree(X0[bv]); pairs = t_.query_pairs(.12, output_type='ndarray'); lab = np.arange(len(bv))
for a, b in pairs: lab[lab == lab[b]] = lab[a]
u_, lab = np.unique(lab, return_inverse=True); n = len(u_); XR = np.array([X0[bv[lab == i]].mean(0) for i in range(n)])      # welded hem vertices
fo = FC[np.isin(pn[FC[:, 0]], ['Breeches'])]; near_ = np.isin(fo, bv).any(1) & (X0[fo][:, :, 0].mean(1) > 0); fo = fo[near_]; allv = np.unique(fo); fix = allv[~np.isin(allv, bv)]; mp = {v: lab[i] for i, v in enumerate(bv)}; mp |= {v: n + i for i, v in enumerate(fix)}; T = np.array([[mp[x] for x in t] for t in fo]); T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
XF = X0[fix]; W0 = np.array([W[bv[lab == i]].mean(0)[J4] for i in range(n)]); oth = 1 - W0.sum(1); print('hem vertices', n, 'fixed', len(fix), 'triangles', len(T), 'other joints at most', oth.max().round(3)); W0 = W0 / W0.sum(1, keepdims=True)
# --- solids: slices of bone and boot, filled, as distance fields in their own frames (px)
H = .33; LO = np.array([-4, -16, 0.]); SH = np.array([90, 100, 285]); lo = LO; G_ = [LO[i] + H * np.arange(SH[i]) for i in range(3)]; PXY = np.stack(np.meshgrid(G_[0], G_[1], indexing='ij'), -1).reshape(-1, 2)
def solid_(groups):
    m = np.zeros(SH, bool)
    for ps, z0, z1 in groups:
        f = FC[np.isin(pn[FC[:, 0]], ps)]; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); a, b = X0[e[:, 0]], X0[e[:, 1]]
        for k, z in enumerate(G_[2]):
            if z < z0 or z > z1: continue
            s = (a[:, 2] - z) * (b[:, 2] - z) < 0
            if s.sum() < 3: continue
            t = (z - a[s, 2]) / (b[s, 2] - a[s, 2]); q = (a[s] + (b[s] - a[s]) * t[:, None])[:, :2]
            try: m[:, :, k] |= (Delaunay(q).find_simplex(PXY) >= 0).reshape(SH[:2])
            except Exception: pass
    d = (ndimage.distance_transform_edt(~m) - ndimage.distance_transform_edt(m)) * H; d = ndimage.gaussian_filter(d, .7); return d.ravel(), np.stack(np.gradient(d, H), -1).reshape(-1, 3)
SOL = {'thigh': (solid_([(['Bone.femur.L'], 44, 90)]), {'B_L_Thigh': 1.}, .9 if 'again' in sys.argv else .55), 'shin': (solid_([(['Bone.tibia.L', 'Bone.fibula.L'], 10, 48)]), {'B_L_Calf': 1.}, 1.0), 'cap': (solid_([(['Bone.patella.L'], 40, 60)]), {'B_L_Knee': 1 - reshape.CAP_CALF, 'B_L_Calf': reshape.CAP_CALF}, .55), 'boot': (solid_([(['Boot.L'], 0, 32), (['Rim.boot.L'], 28, 36)]), {'B_L_Calf': 1.}, 2.0)}
def field(s, x):
    d, g = s; i = ((x - lo) / H + .5).astype(int); far = ((i < 0) | (i >= SH)).any(1); i = np.where(far[:, None], 0, i); j = i[:, 0] * SH[1] * SH[2] + i[:, 1] * SH[2] + i[:, 2]; gr = g[j]; val = d[j] + ((x - lo - i * H) * gr).sum(1); return np.where(far, 9., val), gr * ~far[:, None]
FR = [(k, f) for k, st in (('Walking', 1), ('Running', 1), ('Sprint', 1), ('Attack', 2), ('Death', 1 if 'again' in sys.argv else 2), ('Hit', 8), ('Standing', 36), ('Fidget', 20)) for f in range(0, len(c[k + '|R']) - (k in ('Walking', 'Running', 'Sprint')), st)]; R = np.stack([c[k + '|R'][f] for k, f in FR]); p = np.stack([c[k + '|p'][f] for k, f in FR]); m = len(FR); wf = np.array([1.3 if k in ('Walking', 'Running', 'Sprint') else .7 if k in ('Attack', 'Death') else 1. for k, _ in FR]); wf = np.array([w * (7. if k == 'Walking' and 5 <= f <= 8 else 9. if k == 'Death' and 17 <= f <= 20 else 4. if k == 'Walking' and 3 <= f <= 10 or k == 'Attack' and 9 <= f <= 14 or k == 'Sprint' and 10 <= f else 1.) for w, (k, f) in zip(wf, FR)])
AF = lambda j: (R[:, j] @ BR[j].T, (p[:, j] - np.einsum('nab,b->na', R[:, j] @ BR[j].T, Bp[j])) / U); A4 = [AF(j) for j in J4]; XFW = sum(W[fix][None, :, j, None] * (np.einsum('nab,vb->nva', AF(j)[0], XF) + AF(j)[1][:, None]) for j in np.flatnonzero(W[fix].max(0) > 0))
INV = {}
for k, (s, ws, mar) in SOL.items(): Am = sum(w * AF(ix[n_])[0] for n_, w in ws.items()); tm = sum(w * AF(ix[n_])[1] for n_, w in ws.items()); INV[k] = (np.linalg.inv(Am), tm)
Bc = np.array([(i, j, 4 - i - j) for i in range(5) for j in range(5 - i)]) / 4.; NB = len(Bc)
flap = ss_(62, 50, XR[:, 2]) * ss_(14.6, 15.6, XR[:, 0]); D0 = np.zeros((n, 3)); flap = flap * ('again' not in sys.argv); D0[:, 2] = flap * np.maximum(54 - XR[:, 2], 0) * .36; D0[:, 0] = flap * 1.1 * ss_(54, 45, XR[:, 2]); E = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0); XA = np.r_[XR + D0, XF]; L0 = np.linalg.norm(XA[E[:, 0]] - XA[E[:, 1]], axis=1); ok = (L0 > .3) & (E[:, 0] < n); E, L0 = E[ok], L0[ok]
KP, KS, KD, KW, KA = 30., 1.2, .10, 2.0, .25
def loss(z, full=False):
    d = z[:3 * n].reshape(n, 3); q = z[3 * n:].reshape(n, 4); e = np.exp(q - q.max(1, keepdims=True)); w = e / e.sum(1, keepdims=True); x0 = XR + d; Y4 = [np.einsum('nab,vb->nva', a, x0) + t[:, None] for a, t in A4]; X = sum(w[None, :, j, None] * Y4[j] for j in range(4)); XX = np.concatenate([X, XFW], 1); g = np.zeros_like(XX); l = {}
    S = np.einsum('kc,mtca->mtka', Bc, XX[:, T]); gs = np.zeros_like(S); worst = {}
    for k, (s, ws, mar) in SOL.items():
        ai, tm = INV[k]; y = np.einsum('mab,mtkb->mtka', ai, S - tm[:, None, None]); f, gr = field(s, y.reshape(-1, 3)); f = f.reshape(S.shape[:3]); h = np.maximum(mar - f, 0); h2 = np.where(h < 3, h * h, 6 * h - 9); l[k] = KP * (h2 * wf[:, None, None]).sum() / m / NB; gy = (-np.where(h < 3, 2 * h, 6.) * wf[:, None, None])[..., None] * gr.reshape(S.shape) * KP / m / NB; gs += np.einsum('mba,mtkb->mtka', ai, gy); worst[k] = f
    gt = np.einsum('kc,mtka->mtca', Bc, gs); gg = g.transpose(1, 0, 2)
    for i in range(3): np.add.at(gg, T[:, i], gt[:, :, i].transpose(1, 0, 2))
    dv = XX[:, E[:, 1]] - XX[:, E[:, 0]]; r = np.linalg.norm(dv, axis=2); s = r / L0; q_ = s - 1; k_ = np.where(q_ > 0, 1., .25); l['stretch'] = KS * (k_ * q_ * q_ * L0).sum() / m; gd = (2 * KS * k_ * q_ / np.maximum(r, 1e-6) / m)[..., None] * dv; np.add.at(gg, E[:, 1], gd.transpose(1, 0, 2)); np.add.at(gg, E[:, 0], -gd.transpose(1, 0, 2)); gX = g[:, :n]
    dd = d - D0; l['moved'] = KD * (dd * dd).sum(); gdv = 2 * KD * dd + sum(np.einsum('mva,mab->vb', gX * w[None, :, j, None], A4[j][0]) for j in range(4)); in_ = (E < n).all(1); a, b = E[in_].T
    lap = d[a] - d[b]; l['even'] = KA * (lap * lap).sum(); np.add.at(gdv, a, 2 * KA * lap); np.add.at(gdv, b, -2 * KA * lap); dw = w[a] - w[b]; kw = 1 / np.maximum(L0[in_], 1.); l['weights'] = KW * (kw[:, None] * dw * dw).sum() + .3 * ((w - W0) ** 2).sum(); gw = .6 * (w - W0); np.add.at(gw, a, 2 * KW * kw[:, None] * dw); np.add.at(gw, b, -2 * KW * kw[:, None] * dw); gw += np.stack([(gX * Y4[j]).sum((0, 2)) for j in range(4)], 1); gz = w * (gw - (gw * w).sum(1, keepdims=True))
    if full: return d, w, worst, s, l
    return sum(l.values()), np.r_[gdv.ravel(), gz.ravel()]
def rep(t, z):
    d, w, f, s, l = loss(z, True); print(t, round(time.time() - T0_), 's', {k: round(float(v), 1) for k, v in l.items()}, 'moved most px %.1f, stretch p99 %.2f max %.2f' % (np.linalg.norm(d, axis=1).max(), np.percentile(s, 99), s.max()))
    for k in SOL: q = f[k].min((1, 2)); b = np.argsort(q)[:6]; print('   ', k, 'least distance px', [(FR[i][0], FR[i][1], round(float(q[i]), 1)) for i in b], 'frames inside', int((q < 0).sum()))
if __name__ == '__main__':
    z = np.r_[D0.ravel(), np.log(np.maximum(W0, .01)).ravel()]; rep('start', z)
    for it in range(1): r = minimize(loss, z, jac=True, method='L-BFGS-B', options=dict(maxiter=140, maxfun=190)); z = r.x; rep(f'round {it}', z)
    f_ = loss(z, True)[2]
    for i, (k, f) in enumerate(FR):
        if k in ('Death', 'Walking') and f in (18, 21, 6): print(k, f, 'inside', [(kk, (T[t].tolist(), XR[[x for x in T[t] if x < n]].mean(0).round(0).tolist(), round(float(f_[kk][i, t].min()), 1))) for kk in SOL for t in np.argsort(f_[kk][i].min(1))[:3] if f_[kk][i, t].min() < 0])
    d, w = loss(z, True)[:2]; w = np.where(w < .02, 0, w); w /= w.sum(1, keepdims=True); al = np.flatnonzero((O_ | L_) & low); idx, dv, ww = [], [], []
    old = np.load(P / 'work/hem.npz') if 'again' in sys.argv else None; al = old['idx'] if old is not None else al      # again: a second fit on the rig that already has the first one
    q, near = cKDTree(XR).query(X0[al], 3); k = 1 / np.maximum(q, 1e-4) ** 2; k /= k.sum(1, keepdims=True); np.savez(P / 'work/hem.npz', idx=al, dv=(d[near] * k[..., None]).sum(1) + (old['dv'] if old is not None else 0), w=(w[near] * k[..., None]).sum(1), names=np.array(NJ4)); print('saved', len(al))
