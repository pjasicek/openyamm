"""cloth_weights.py: weights of the breeches over B_Spine1, B_Spine, B_Pelvis and the two thighs, found on all clips at once: the waist band stays inside the plate, every edge keeps its length as well as it can, and neighbours differ
little. Starts from reshape.first() and leaves the hem's own shares (knee, shin, flap) as they are. Needs work/rig.npz (reshape.py first) and work/clips.npz; writes work/cloth_w.npz, which reshape.py then takes."""
import motion; from motion import *
import barrel, skel, reshape, rim_gate as rg
from scipy.optimize import minimize
from scipy.spatial import cKDTree
U = skel.U; c = rg.c; CN = reshape.CN; J5 = [ix[n] for n in CN[:5]]; b0 = np.load(P / 'work/before_panel1/rig.npz')['v']; pn = np.array(PARTS)[part]; bv = np.flatnonzero(pn == 'Breeches'); lv = np.flatnonzero(pn == 'Lining.breeches'); al = np.sort(np.r_[bv, lv]); X0 = V[bv] / U; n = len(bv)
w0 = reshape.first(X0, b0[bv] / U); rest = 1 - w0[:, :5].sum(1); A0 = w0[:, :5] / np.maximum(w0[:, :5].sum(1), 1e-6)[:, None]; keep = X0[:, 2] < 62      # the lower legs stay with the thighs
fr_ = [(k, f) for k, st in (('Attack', 2), ('Sprint', 1), ('Running', 2), ('Walking', 2), ('Death', 3), ('Hit', 6), ('Standing', 40), ('Fidget', 40)) for f in range(0, len(c[k + '|R']), st)]; R = np.stack([c[k + '|R'][f] for k, f in fr_]); p = np.stack([c[k + '|p'][f] for k, f in fr_]); m = len(R)
S1 = ix['B_Spine1']; T = lambda j: (R[:, S1] @ BR[S1].T).transpose(0, 2, 1) @ (R[:, j] @ BR[j].T); O = lambda j: np.einsum('nji,nj->ni', R[:, S1] @ BR[S1].T, p[:, j] - p[:, S1]) + Bp[S1]
Q5 = np.stack([(np.einsum('nab,vb->nva', T(j), V[bv] - Bp[j]) + O(j)[:, None]) / U for j in J5], -1)      # (frames, vertices, xyz, joint): every vertex carried by each joint alone, in the plate's frame
al8 = [ix[n_] for n_ in CN[5:]]; H = sum(w0[None, :, 5 + i, None] * (np.einsum('nab,vb->nva', T(j), V[bv] - Bp[j]) + O(j)[:, None]) / U for i, j in enumerate(al8))
E = rg.E; L0 = np.linalg.norm(X0[E[:, 0]] - X0[E[:, 1]], axis=1); ok = L0 > .25; E, L0 = E[ok], L0[ok]; ROW = X0[:, 2] > 82
same = cKDTree(X0).query_pairs(.45, output_type='ndarray'); print('frames', m, 'vertices', n, 'edges', len(E), 'seam twins', len(same))
PEN, SMO, PRI = 14., 26., .35; LOW = np.full((n, 5), PRI); LOW += (6 * reshape.ss(80, 70, X0[:, 2]))[:, None]; x_, z_ = X0[:, 0], X0[:, 2]; LOW[:, :2] += (45 * reshape.ss(89, 78, z_))[:, None]; LOW[:, 3:] += (30 * reshape.ss(88, 96, z_))[:, None]; LOW[:, 3] += 40 * reshape.ss(1.5, 5, -x_); LOW[:, 4] += 40 * reshape.ss(1.5, 5, x_); LOW[:, 2] += 40 * reshape.ss(95, 100, z_)      # the trunk's shares end above the seat, the thighs' under the rim, each thigh on its own side
def loss(z, full=False):
    z = z.reshape(n, 5); e = np.exp(z - z.max(1, keepdims=True)); w = e / e.sum(1, keepdims=True); x = np.einsum('mvaj,vj->mva', Q5, w * (1 - rest)[:, None]) + H; g = np.zeros_like(x)
    d = x[:, E[:, 1]] - x[:, E[:, 0]]; r = np.linalg.norm(d, axis=2); s = r / L0; q = s - 1; k = np.where(q > 0, 1., .35); wt = np.where(q > .6, 1 + 4 * (q - .6), 1.); l1 = (k * q * q * wt).sum() / m; gs = (2 * k * q * wt + np.where(q > .6, 4 * k * q * q, 0)) / L0 / np.maximum(r, 1e-6) / m; gd = d * gs[..., None]; gt = g.transpose(1, 0, 2); np.add.at(gt, E[:, 1], gd.transpose(1, 0, 2)); np.add.at(gt, E[:, 0], -gd.transpose(1, 0, 2))
    a = np.arctan2(x[..., 0], -x[..., 1]); rr = np.hypot(x[..., 0], x[..., 1]); h, ring = rg.hr(a), rg.rr(a); zz = x[..., 2]; hh = np.clip(zz - skel.WAIST, -4, 45); B = 1.6
    bod = barrel.body(x[..., 0], -x[..., 1], hh); lim = np.where(zz > h + 2.2, rr - (bod + B), ring - 2.5 + np.maximum(h - 1.6 - zz, 0) * 1.1); o = np.maximum(rr - lim, 0) * ROW * (zz < h + 32); l2 = PEN * (o * o).sum() / m; go = 2 * PEN * o / m; g[..., :2] += go[..., None] * x[..., :2] / np.maximum(rr, 1e-6)[..., None]; g[..., 2] += go * np.where(zz < h - 1.6, 1.1, 0)      # under the rim the room opens like a cone, inside it follows the barrel
    dw = w[E[:, 0]] - w[E[:, 1]]; kw = 1 / np.maximum(L0, 1.); l3 = SMO * (kw[:, None] * dw * dw).sum(); gw = np.zeros_like(w); np.add.at(gw, E[:, 0], 2 * SMO * kw[:, None] * dw); np.add.at(gw, E[:, 1], -2 * SMO * kw[:, None] * dw); pw = w - A0; l4 = (LOW * pw * pw).sum(); gw += 2 * LOW * pw
    if len(same): t = w[same[:, 0]] - w[same[:, 1]]; l4 += 200 * (t * t).sum(); np.add.at(gw, same[:, 0], 400 * t); np.add.at(gw, same[:, 1], -400 * t)
    gw += np.einsum('mva,mvaj->vj', g, Q5) * (1 - rest)[:, None]; gz = w * (gw - (gw * w).sum(1, keepdims=True)); gz[keep] = 0
    if full: return w, s, o, (l1, l2, l3, l4)
    return l1 + l2 + l3 + l4, gz.ravel()
def rep(t, z): w, s, o, l = loss(z, True); print(t, 'stretch p99 %.2f max %.2f, longest edge mm %.0f, over 1.8: %d, squeeze min %.2f | outside px max %.2f, cases %d | parts %s' % (np.percentile(s, 99), s.max(), (s * L0).max() * U * 1000, (s.max(0) > 1.8).sum(), s.min(), o.max(), (o > .05).sum(), np.round(l, 1)))
z0 = np.log(np.maximum(A0, 2e-3)).ravel(); rep('start', z0)
r = minimize(loss, z0, jac=True, method='L-BFGS-B', options=dict(maxiter=500, maxfun=600)); rep('found', r.x); w = loss(r.x, True)[0]
w = np.where(w < .02, 0, w); o3 = np.argsort(-w, 1)[:, 3:]; np.put_along_axis(w, o3, 0, 1); w /= w.sum(1, keepdims=True); W8 = np.c_[w * (1 - rest)[:, None], w0[:, 5:]]; pos_ = {v: i for i, v in enumerate(bv)}
dl, il = cKDTree(V[bv]).query(V[al], 4); q = 1 / np.maximum(dl, 1e-5) ** 2; q /= q.sum(1, keepdims=True); mix = (W8[il] * q[..., None]).sum(1); out = np.array([W8[pos_[v]] if v in pos_ else mix[i] for i, v in enumerate(al)]); t4 = np.argsort(-out, 1)[:, 4:]; np.put_along_axis(out, t4, 0, 1); out /= out.sum(1, keepdims=True)
np.savez(P / 'work/cloth_w.npz', idx=al, w=out, names=np.array(CN)); print('saved', len(al), 'most influences', (out > 0).sum(1).max())
