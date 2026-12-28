"""After panel 1, P11: weights at elbow and knee. For bends taken from the clips the skin over the joint is solved as a stiff sheet that gives evenly (as rigid as possible, ends held); three-bone weights (upper, half-way joint, lower) are then fitted to those shapes.
Reads and writes work/rig.npz (after panel2_shape.py), copy into work/frozen/."""
import json, shutil, sys
from motion import *
from scipy.sparse import coo_matrix, diags, identity
from scipy.sparse.linalg import splu
C = np.load(P / 'work/before_panel2/clips.npz'); sk = g['skin']; PL = dict(Arm=.040, Leg=.055); SN = [str(x) for x in g['parts']]; Wn = W.copy(); rep = {}
def frames(s, a, e, k=9):
    out = []
    for n in ('Walk2', 'Running', 'Sprint', 'Attack', 'Hit', 'Fidget'): R = C[n + '|R']; out.append(np.einsum('nji,njk->nik', fr(R, ix[f'B_{s}_{a}']), fr(R, ix[f'B_{s}_{e}'])))
    r = np.concatenate(out); d = np.degrees(Ro.from_matrix(r).magnitude()); o = []
    for q in np.linspace(12, min(d.max(), 92), k): o.append(r[np.abs(d - q).argmin()])
    return np.array(o)
def arap(X0, T, hold, target, start, it=120):
    n = len(X0); E = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); opp = np.r_[T[:, 2], T[:, 0], T[:, 1]]; a, b = X0[E[:, 0]] - X0[opp], X0[E[:, 1]] - X0[opp]; cot = np.clip((a * b).sum(1) / np.maximum(np.linalg.norm(np.cross(a, b), axis=1), 1e-9), .15, 3) * .5
    I, J, w = np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]], np.r_[cot, cot]; A = coo_matrix((w, (I, J)), shape=(n, n)).tocsr(); deg = np.asarray(A.sum(1)).ravel(); L = (diags(deg) - A).tocsr(); H = diags(hold); S = splu((L + H + identity(n) * 1e-9).tocsc()); A = A.tocoo(); I, J, w = A.row, A.col, A.data; X = start.copy()
    for _ in range(it):
        M = np.zeros((n, 3, 3)); np.add.at(M, I, w[:, None, None] * np.einsum('ni,nj->nij', X0[I] - X0[J], X[I] - X[J])); U, _, Vt = np.linalg.svd(M); D = np.linalg.det(np.einsum('nij,njk->nik', Vt.transpose(0, 2, 1), U.transpose(0, 2, 1))); Vt[:, 2] *= D[:, None]; Rn = np.einsum('nji,nkj->nik', Vt, U)
        rhs = np.zeros((n, 3)); np.add.at(rhs, I, (w / 2)[:, None] * np.einsum('nij,nj->ni', Rn[I] + Rn[J], X0[I] - X0[J])); X = S.solve(rhs + hold[:, None] * target)
    return X
for s in 'LR':
    for b, (a, m, e, tip, rim) in dict(Arm=('UpperArm', 'Elbow', 'Forearm', 'Hand', .115), Leg=('Thigh', 'Knee', 'Calf', 'Foot', .125)).items():
        q = np.flatnonzero(sk == SN.index(f'{b}.{s}')); inv = np.full(len(V), -1); inv[q] = np.arange(len(q)); T = inv[FC[(inv[FC] >= 0).all(1)]]; X0 = V[q]; o = Bp[ix[f'B_{s}_{e}']]; ax = unit(Bp[ix[f'B_{s}_{tip}']] - o); u0 = unit(o - Bp[ix[f'B_{s}_{a}']]); u = (X0 - o) @ unit(ax + u0)
        # welded copy, so that doubled points stay together
        key, first, weld = np.unique(np.round(X0, 5), axis=0, return_index=True, return_inverse=True); weld = weld.reshape(-1); X = X0[first]; Tw = weld[T]; Tw = Tw[(Tw[:, 0] != Tw[:, 1]) & (Tw[:, 1] != Tw[:, 2]) & (Tw[:, 2] != Tw[:, 0])]; uw = u[first]; used = np.zeros(len(X), bool); used[Tw] = True
        lo, hi = uw < -rim, uw > rim; hold = (lo | hi | ~used).astype(float); Rs = frames(s, a, e); tg = []; bv = unit(np.mean([unit(unit(u0) - r_ @ ax) for r_ in Rs[-3:]], 0)); pq = (X - o) - np.outer((X - o) @ unit(ax + u0), unit(ax + u0)); cs = pq @ bv / np.maximum(np.linalg.norm(pq, axis=1), 1e-6); plate = ss(.1, .75, cs) * ss(PL[b], .012, np.abs(uw)) * (hold == 0); free = hold == 0; hw = hold * 1e4 + plate * 4
        blend = ss(-rim, rim, uw); blend_h = lambda ta, rr2: np.where(free[:, None], (X - o) @ rr2.T + o, ta)
        for r in Rs:
            rot = Ro.from_matrix(r).as_rotvec(); full = (X - o) @ r.T + o; tar = np.where((uw > 0)[:, None], full, X); st = X.copy()
            for st_ in (.34, .67, 1.): rr = rv(rot * st_); ta = blend_h(np.where((uw > 0)[:, None], (X - o) @ rr.T + o, X), rv(rot * st_ / 2)); st = arap(X, Tw, hw, ta, (1 - blend)[:, None] * st + blend[:, None] * ((X - o) @ rr.T + o) if st_ < .4 else st, 60)
            tg.append(st)
        tg = np.array(tg); half = np.array([rv(Ro.from_matrix(r).as_rotvec() / 2) for r in Rs]); K = len(Rs); w1 = np.exp(-(uw / .04) ** 2) * .5; w2 = blend * (1 - w1); sh = np.zeros((K, 3)); E = np.unique(np.sort(np.vstack([Tw[:, :2], Tw[:, 1:], Tw[:, [2, 0]]]), 1), axis=0); ne = len(E); G = coo_matrix((np.r_[np.ones(ne), -np.ones(ne)], (np.r_[np.arange(ne), np.arange(ne)], np.r_[E[:, 0], E[:, 1]])), shape=(ne, len(X))).tocsr(); L = (G.T @ G).tocsr(); lam = 6e-5 * K
        xf = np.array([(X - o) @ r.T + o for r in Rs]); 
        for it in range(40):
            xh = np.array([(X - o) @ h.T + o + z for h, z in zip(half, sh)]); d1, d2 = xh - X[None], xf - X[None]; y = tg - X[None]
            a11, a22, a12 = (d1 * d1).sum((0, 2)), (d2 * d2).sum((0, 2)), (d1 * d2).sum((0, 2)); b1, b2 = (d1 * y).sum((0, 2)), (d2 * y).sum((0, 2)); fx = (~free) * 1e3
            from scipy.sparse import bmat
            A = bmat([[diags(a11 + fx) + lam * L, diags(a12)], [diags(a12), diags(a22 + fx) + lam * L]]).tocsc(); z = splu(A).solve(np.r_[b1, b2 + fx * (uw > 0)]); w1, w2 = np.split(z, 2)
            w1, w2 = np.clip(w1, 0, 1), np.clip(w2, 0, 1); tot = np.maximum(w1 + w2, 1); w1, w2 = w1 / tot, w2 / tot
            res = tg - ((1 - w1 - w2)[None, :, None] * X[None] + w1[None, :, None] * (xh - sh[:, None]) + w2[None, :, None] * xf); pass
        err = np.linalg.norm(res, axis=2)[:, free] * 1000; w1[~free] = 0; w2[~free] = (uw > 0)[~free]
        print(b, s, 'points', free.sum(), 'miss mm mean %.1f max %.1f' % (err.mean(), err.max()))
        Wn[q] = 0; Wn[q, ix[f'B_{s}_{a}']] = (1 - w1 - w2)[weld]; Wn[q, ix[f'B_{s}_{m}']] = w1[weld]; Wn[q, ix[f'B_{s}_{e}']] = w2[weld]
# P9: ankle and toe joints bend over a wider zone (one row of edges took the whole bend before)
for s in 'LR':
    F, O, C = (ix[f'B_{s}_{x}'] for x in ('Foot', 'Toe0', 'Calf')); q = np.where(np.isin(g['part'], [i for i, n in enumerate(SN) if n == 'Foot.' + s]))[0]; d = (Bp[O] - Bp[F]) * [1, 1, 0]; d /= np.linalg.norm(d); a_ = (V[q] - Bp[O]) @ d
    toe = ss(-.050, .040, a_ + .25 * (V[q, 2] - .03)); foot = ss(.182, .112, V[q, 2] - .15 * np.maximum((V[q] - Bp[F]) @ d, 0)) if True else 0; foot = np.where(V[q, 2] < .10, 1., foot); Wn[q] = 0; Wn[q, O] = toe * foot; Wn[q, F] = (1 - toe) * foot; Wn[q, C] = 1 - foot
Wn[Wn < .004] = 0; Wn /= Wn.sum(1)[:, None]; r = dict(np.load(P / 'work/rig.npz')); r['w'] = Wn
# P1: the front edge of the collar beside the arm gets a joint of its own on each side
cm = np.isin(g['part'], [i for i, n in enumerate(SN) if n in ('Collar', 'Studs')]); w = r['w']; nm = [str(x) for x in r['names']]
for s, o in (('L', 1), ('R', -1)):
    if f'B_{s}_Front' in nm: continue
    c2, fl, co = nm.index('B_Spine2'), nm.index(f'B_{s}_Flap'), nm.index(f'B_{s}_Corner'); k = ss(.085, .150, V[:, 0] * o) * ss(-.015, -.055, V[:, 1]) * ss(1.17, 1.235, V[:, 2]) * cm * (1 - w[:, co]); f = np.zeros(len(w)); free = w[:, c2] + w[:, fl]
    for j in (c2, fl): d = w[:, j] * k; w[:, j] -= d; f += d
    nm.append(f'B_{s}_Front'); w = np.c_[w, f]; r['parent'] = np.r_[r['parent'], c2]; r['pos'] = np.vstack([r['pos'], [.165 * o, -.115, 1.33]]); r['R'] = np.concatenate([r['R'], r['R'][c2][None]]); print('front edge points', s, int((f > .5).sum()))
# after panel 2, Q1: both layers of the head cloth have the same weights at the same place, flap and back panel pass into one another over a wide arc; the collar bends over several rows; every stud rides on one place of the leather
pt = lambda *k: np.isin(g['part'], [i for i, n in enumerate(SN) if n in k]); J_ = lambda n: nm.index(n)
def even(q, sig, src=None):
    from scipy.spatial import cKDTree
    src = q if src is None else src; u, i = np.unique(np.round(V[src], 4), axis=0, return_index=True); at = src[i]; T_ = cKDTree(u); o = np.zeros((len(q), w.shape[1]))
    for a, nb in enumerate(T_.query_ball_point(V[q], 2.6 * sig)): k = np.exp(-((V[at[nb]] - V[q[a]]) ** 2).sum(1) / (2 * sig * sig)); o[a] = k @ w[at[nb]] / k.sum()
    return o
q = np.flatnonzero(pt('HeadCloth')); az = np.degrees(np.arctan2(V[q, 1] - .02, np.abs(V[q, 0]))); d = 1 - w[q, J_('B_Head')]; bk = ss(-14, 64, az); w[q] = 0; w[q, J_('B_Head')] = 1 - d; w[q, J_('B_Cloth_B')] = d * bk
for s, o in (('L', 1), ('R', -1)): w[q, J_(f'B_Cloth_{s}')] = d * (1 - bk) * (V[q, 0] * o > 0)
w[q] = even(q, .012); from nb import Tree
from scipy.sparse.csgraph import connected_components as cc_
key = np.unique(np.round(V * 2e4).astype(int), axis=0, return_inverse=True)[1].reshape(-1); isl = lambda k: (lambda T: cc_(coo_matrix((np.ones(2 * len(T)), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), (key.max() + 1,) * 2))[1][key])(key[FC[pt(k)[FC].all(1)]])
lab = isl('HeadCloth'); back = lab[q[np.argmax(V[q, 1])]]; ff = FC[pt('HeadCloth')[FC].all(1)]; ff = ff[lab[ff[:, 0]] != back]; un = q[lab[q] == back]; tr = Tree(V, ff); c, i, d = tr.near(V[un], 1.)      # what lies under the flap goes with it like glued on
t = V[ff[i]]; e0, e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0], c - t[:, 0]; d00, d01, d11, d20, d21 = [(x * y).sum(1) for x, y in ((e0, e0), (e0, e1), (e1, e1), (e2, e0), (e2, e1))]; dn = np.maximum(d00 * d11 - d01 ** 2, 1e-18); b1 = np.clip((d11 * d20 - d01 * d21) / dn, 0, 1); b2 = np.clip((d00 * d21 - d01 * d20) / dn, 0, 1); bc = np.c_[1 - b1 - b2, b1, b2]; k = ss(.034, .016, d)[:, None]; w[un] = k * np.einsum('nk,nkj->nj', bc, w[ff[i]]) + (1 - k) * w[un]; print('under the flaps', int((k > .5).sum()))
q = np.flatnonzero(pt('Collar')); w[q] = even(q, .020); st = np.flatnonzero(pt('Studs')); lab = isl('Studs'); f = FC[pt('Collar')[FC].all(1)]; tr = Tree(V, f)
for l in np.unique(lab[st]): a = st[lab[st] == l]; c, i, d = tr.near(V[a].mean(0)[None], 1.); t = V[f[i[0]]]; b = np.linalg.lstsq(np.vstack([t.T, np.ones(3)]), np.r_[c[0], 1], rcond=None)[0]; w[a] = b @ w[f[i[0]]]
low4 = np.argsort(w, 1)[:, :-4]; np.put_along_axis(w, low4, 0, 1); w /= w.sum(1)[:, None]; r['w'] = w; r['names'] = np.array(nm); print('joints', len(nm), 'most influences', int((w > 0).sum(1).max()))
if 'dry' not in sys.argv:
    for d in (P / 'work', P / 'work/frozen'): np.savez(d / 'rig.new.npz', **r); os.replace(d / 'rig.new.npz', d / 'rig.npz')
