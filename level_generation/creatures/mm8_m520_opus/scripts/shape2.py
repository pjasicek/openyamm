"""shape2.py: repairs after panel 1 in the rest pose. work/frozen (never changed) -> work/fixed/{rig,rig_cover,geo_*}.npz; clips and weights: weights2.py, clips2.py; then mouth.py reads work/fixed. Points move in place, faces and UVs stay.
V8 forearm: slimmer below the elbow, fuller through the lower wrap into the palm, last turn of leather lower, 1 px more above the elbow   V9 waist between ribs and upper rope, ears and locks closer to the head   V2 the two cords on his right upper arm lie closed on the skin, weights of the skin below"""
import shutil
from geo import *
FZ, FX = P / 'work/frozen', P / 'work/fixed'; FX.mkdir(exist_ok=True); g = dict(np.load(FZ / 'rig.npz')); c = np.load(FZ / 'clips.npz'); nm = [str(x) for x in g['names']]; pn = [str(x) for x in g['parts']]; V0 = g['v'].astype(float); V = V0.copy(); W = g['w'].copy(); F = g['f'].astype(int); PART = g['part']; IP = {n: i for i, n in enumerate(pn)}; is_ = lambda *n: np.isin(PART, [IP[x] for x in n])
def skin(n, k, v=None): v = V if v is None else v; R, p = c[n + '|R'][k], c[n + '|p'][k]; return np.einsum('vj,jab,vb->va', W, R @ g['R'].transpose(0, 2, 1), v) + W @ (p - np.einsum('jab,jbc,jc->ja', R, g['R'].transpose(0, 2, 1), g['pos']))
X0 = skin('Standing', 0); H0 = X0[:, 2].max(); PX = H0 / 203; row = (H0 - X0[:, 2]) / PX; armw = W[:, [i for i, x in enumerate(nm) if any(q in x for q in ('UpperArm', 'Forearm', 'Hand', 'Finger'))]].sum(1); headw = W[:, [i for i, x in enumerate(nm) if x == 'B_Head' or 'Lock' in x or 'Hair' in x]].sum(1)
bump = lambda x, K: np.interp(x, [k for k, _ in K], [v for _, v in K])
def soft(x, K): from scipy.interpolate import PchipInterpolator as I; K = np.array(K, float); return I(K[:, 0], K[:, 1])(np.clip(x, K[0, 0], K[-1, 0]))
# ---- V9 waist: his flanks go in, the depth from the side stays
k = is_('Skin') & (armw < .02) & (headw < .02); d = soft(row, [(61, 0), (66, .55), (71, 1.7), (76, 2.45), (81, 2.2), (86, 1.1), (91, 0), (92, 0)]) * PX; x = np.abs(V[:, 0]); V[k, 0] -= (np.sign(V[:, 0]) * d * ss(.03, .16, x))[k]
# ---- V9 head: ears and side locks go in, the face keeps its width
k = headw > .5; a = ss(1.495, 1.545, V[:, 2]) * (1 - ss(1.655, 1.70, V[:, 2])); x = np.abs(V[:, 0]); V[k, 0] -= (np.sign(V[:, 0]) * a * .0125 * ss(.088, .140, x))[k]
# ---- V8 forearms
SC = [(-.14, 0), (-.10, .045), (-.055, .065), (-.015, .02), (.02, -.02), (.07, -.115), (.12, -.065), (.16, .0), (.205, .07), (.24, .155), (.275, .23), (.305, .215), (.335, .10), (.365, .025), (.39, 0)]
for s in 'LR':
    e, h = g['pos'][nm.index(f'B_{s}_Forearm')], g['pos'][nm.index(f'B_{s}_Hand')]; u = un(h - e); j = [i for i, q in enumerate(nm) if any(f'B_{s}_{q_}' in q for q_ in ('UpperArm', 'Forearm', 'Hand', 'Finger'))]; k = W[:, j].sum(1) > .5; t = (V - e) @ u; sk = np.flatnonzero(k & is_('Skin')); T = np.linspace(-.16, .40, 57); C = np.array([(lambda q: (lambda w: (V[q] * w[:, None]).sum(0) / w.sum())(np.exp(-.5 * ((t[q] - y) / .016) ** 2)))(sk[np.abs(t[sk] - y) < .05]) for y in T])
    from scipy.ndimage import gaussian_filter1d
    C = gaussian_filter1d(C, 1.5, axis=0); t2 = t.copy(); lea = k & is_('Wrap', 'WrapCord'); t2[lea] = t[lea] + .022 * ss(.185, .285, t[lea]); f = soft(t2, SC); cen = lambda y: np.stack([np.interp(y, T, C[:, q]) for q in range(3)], 1); r = V - cen(t); r -= np.outer(r @ u, u) * 0; thumb = W[:, [i for i, q in enumerate(nm) if f'B_{s}_Finger' in q]].sum(1); f = f * (1 - ss(.02, .35, thumb)); V[k] = (V + (t2 - t)[:, None] * u + (r - np.outer(r @ u, u)) * f[:, None])[k]
    low = lea & (t2 > .27); ih, ifo = nm.index(f'B_{s}_Hand'), nm.index(f'B_{s}_ForearmTwist'); print(s, 'leather, lowest t', round(float(t[lea].max()), 3), '->', round(float(t2[lea].max()), 3), 'hand weight of the skin there', round(float(W[k & is_('Skin') & (np.abs(t - .30) < .012), ih].mean()), 2), 'of the leather', round(float(W[low, ih].mean()), 2))
    # the leather lies outside the skin
    body = Tree(V, F[(PART[F] == IP['Skin']).all(1) & k[F].all(1)]); q = np.flatnonzero(k & is_('Wrap')); old_ = V[q].copy()
    for _ in range(4): dd, _, pt, _, nn = body.near(V[q], .05); sd = ((V[q] - pt) * nn).sum(1); V[q] += nn * np.clip(.0022 - np.where(sd < 0, -dd, dd), 0, .006)[:, None] * (t2[q] < .31)[:, None]
    from scipy.spatial import cKDTree; cq = np.flatnonzero(k & is_('WrapCord')); dd, ii = cKDTree(old_).query(V[cq], k=3); ww = 1 / (dd + .002); V[cq] += ((V[q] - old_)[ii] * ww[..., None]).sum(1) / ww.sum(1)[:, None]; d = body.signed(V[q], .05); print('   leather over the skin mm: before', (lambda b: np.percentile(b.signed(V0[q], .05), [0, 5, 50]).round(4) * 1e3)(Tree(V0, body.f)), 'now', np.percentile(d, [0, 5, 50]).round(4) * 1e3)
# ---- V2 cords on the right upper arm
sh, el = g['pos'][nm.index('B_R_UpperArm')], g['pos'][nm.index('B_R_Forearm')]; u = un(el - sh); q = np.flatnonzero(is_('ArmCord')); jr = [i for i, x in enumerate(nm) if any(f'B_R_{y}' in x for y in ('UpperArm', 'Forearm', 'Clavicle'))]; sf = (PART[F] == IP['Skin']).all(1); arm_ = W[:, [i for i, x in enumerate(nm) if 'B_R_UpperArm' in x or 'B_R_Forearm' in x]].sum(1); body = Tree(V, F[sf & (arm_[F].mean(1) > .30)])      # his arm alone: the trunk beside it would catch the inner side
_, w = np.unique(V0[q].round(5), axis=0, return_inverse=True); w = w.ravel(); m = w.max() + 1; U = np.array([V0[q[w == i][0]] for i in range(m)]); idx = np.full(len(V), -1); idx[q] = w; fq = idx[F[(PART[F] == IP['ArmCord']).all(1)]]; from scipy.spatial import cKDTree; e = np.unique(np.sort(np.r_[fq[:, [0, 1]], fq[:, [1, 2]], fq[:, [2, 0]]], 1), axis=0)
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (m, m)), directed=False)[1]; print('cords', m, 'points in', lab.max() + 1, 'rings', np.bincount(lab)); U2 = U.copy(); WU = np.zeros((m, W.shape[1])); al = lambda p: p - np.outer((p - sh) @ u, u) - sh; b1 = un(np.cross(u, [0, 1., 0])); b2 = np.cross(u, b1)
for i in range(lab.max() + 1):
    r_ = np.flatnonzero(lab == i); a = np.arctan2(al(U[r_]) @ b2, al(U[r_]) @ b1); o = r_[np.argsort(a)]; best = None      # sections of four with angles close together
    for off in range(4):
        G = np.roll(o, -off).reshape(-1, 4); sp = np.linalg.norm(U[G] - U[G].mean(1)[:, None], axis=2).max()
        if best is None or sp < best[0]: best = (sp, G)
    G = best[1]; Ce = U[G].mean(1); rad = np.median(np.linalg.norm(U[G] - Ce[:, None], axis=2)); ax = sh + np.outer((Ce - sh) @ u, u); C_ = np.array([np.interp(0, [0], [0])]); mid = ax + (al(Ce)).mean(0); D_ = un(Ce - mid); hit, tr, _ = body.ray(mid, D_, .16); d0 = np.linalg.norm(Ce - mid, axis=1); rs = hit.copy(); print('  no arm skin outwards at', int((~np.isfinite(rs)).sum()), 'sections; radii mm', (rs * 1e3).round().tolist(), 'along the arm', ((Ce - sh) @ u * 1e3).round().astype(int).tolist()); ok = np.isfinite(rs); rs = np.where(ok, rs, np.interp(np.arange(len(G)), np.flatnonzero(ok), rs[ok])); want = rs + rad * .60; s2 = want.copy()
    for _ in range(2): s2 = (np.roll(s2, 1) + 2 * s2 + np.roll(s2, -1)) / 4
    s2 = np.maximum(s2, want - .0008); print(' ring', i, len(G), 'sections, radius mm', round(rad * 1e3, 1), 'centre over the skin before', np.percentile((d0 - rs) * 1e3, [0, 50, 100]).round(1), 'after', np.percentile((s2 - rs) * 1e3, [0, 50, 100]).round(1)); C2 = mid + D_ * s2[:, None]; dd, ti, pt, bc, _ = body.near(C2, .2)
    for j, x in enumerate(G): U2[x] = U[x] - Ce[j] + C2[j]; WU[x] = (W[body.f[ti[j]]] * bc[j][:, None]).sum(0)
V[q] = U2[w]; W[q] = WU[w]
for i in q:
    o = np.argsort(-W[i])[4:]; W[i, o] = 0; W[i] /= W[i].sum()
# ---- V5 the patches of the hide lie over the sheet; sheet faces wholly under a patch go (mouth.py reads drop.npy)
IH = IP['Hide']; hf = np.flatnonzero((PART[F] == IH).all(1)); e = np.r_[F[hf][:, [0, 1]], F[hf][:, [1, 2]]]; lb = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(V),) * 2), directed=False)[1]; fl = lb[F[hf][:, 0]]; u_, n_ = np.unique(fl, return_counts=True); o_ = u_[np.argsort(-n_)]; main = hf[fl == o_[0]]; tr_ = Tree(V, F[main]); drop = []; HP = []
for b in o_[1:4]:
    pf = hf[fl == b]; q = np.unique(F[pf]); HP.append(q); dd, ti, pt, bc, nn = tr_.near(V[q], .1); sd = ((V[q] - pt) * nn).sum(1); sd = np.sign(sd) * dd; low = V[q, 2] < .955; V[q] += nn * (np.clip(.0045 - sd, 0, .02) * low)[:, None]; t_ = Tree(V, F[pf]); ed = {}
    for t in F[pf]:
        for i in range(3): k = tuple(sorted((int(t[i]), int(t[(i + 1) % 3])))); ed[k] = ed.get(k, 0) + 1
    rim = np.array([(V[x] * (1 - s) + V[y] * s) for (x, y), k in ed.items() if k == 1 for s in np.linspace(0, 1, 9)]); cen = V[F[main]]; pts = np.concatenate([cen.reshape(-1, 3), cen.mean(1)]); d1, _, p1, _, n1 = t_.near(pts, .05); inside = (d1 < .03) & (cKDTree(rim).query(p1)[0] > .012) & (((pts - p1) * n1).sum(1) < .004); m_ = len(main); drop += main[inside[:3 * m_].reshape(-1, 3).all(1) & inside[3 * m_:]].tolist()
    under = np.unique(F[main]); d2, _, p2, _, n2 = t_.near(V[under], .02); s2_ = ((V[under] - p2) * n2).sum(1); k = (d2 < .012) & (s2_ > -.004) & (V[under, 2] < .955) & (cKDTree(rim).query(p2)[0] > .004); V[under[k]] -= n2[k] * (.004 + s2_[k])[:, None]
print('hide: sheet faces under the patches gone', len(set(drop))); np.save(FX / 'drop.npy', np.array(sorted(set(drop)))); np.savez(FX / 'patches.npz', **{f'p{i}': q for i, q in enumerate(HP)}, main=main)
# ---- V8 the last turn at his right wrist lies against the rock (Attack f12-28): skin, leather and cord go in together there, no layer through another
for c_, d_, w_ in (((-.441, -.109, .940), (-.0125, .0025, .0045), .021), ((-.431, -.073, .938), (0, .0075, .0005), .019)):
    k = W[:, [nm.index(x) for x in ('B_R_Forearm', 'B_R_ForearmTwist', 'B_R_Hand')]].sum(1) > .5; V[k] += np.exp(-((V[k] - c_) ** 2).sum(1) / (2 * w_ ** 2))[:, None] * np.array(d_)
# ---- normals follow the surface
def vn(v): _, kw = np.unique(np.c_[V0.round(5), PART], axis=0, return_inverse=True); kw = kw.ravel(); n = np.cross(v[F[:, 1]] - v[F[:, 0]], v[F[:, 2]] - v[F[:, 0]]); o = np.zeros((kw.max() + 1, 3)); [np.add.at(o, kw[F[:, i]], n) for i in range(3)]; return un(o)[kw]
A, B = vn(V0), vn(V); ax = np.cross(A, B); ca = np.clip((A * B).sum(1), -.9, 1); K_ = np.zeros((len(V), 3, 3)); K_[:, 0, 1], K_[:, 0, 2], K_[:, 1, 0], K_[:, 1, 2], K_[:, 2, 0], K_[:, 2, 1] = -ax[:, 2], ax[:, 1], ax[:, 2], -ax[:, 0], -ax[:, 1], ax[:, 0]; Q = np.eye(3) + K_ + K_ @ K_ / (1 + ca)[:, None, None]
for s in ('Body', 'Head', 'Trim', 'Rock'):
    z = dict(np.load(FZ / f'geo_{s}.npz'))
    if s != 'Rock': z['n'] = un(np.einsum('fkab,fkb->fka', Q[z['f']], z['n'].reshape(-1, 3, 3))); z['v'] = V
    np.savez(FX / f'geo_{s}.npz', **z)
g['v'], g['w'] = V, W; np.savez(FX / 'rig.npz', **g); shutil.copy2(FZ / 'rig_cover.npz', FX / 'rig_cover.npz'); shutil.copy2(FZ / 'clips.npz', FX / 'clips.npz'); mv = np.linalg.norm(V - V0, axis=1); print('points moved', int((mv > 1e-5).sum()), 'most mm', round(float(mv.max() * 1e3), 1), {n: round(float(mv[PART == i].max() * 1e3), 1) for i, n in enumerate(pn) if mv[PART == i].max() > 1e-5})
