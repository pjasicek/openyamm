"""Puts her together: work/rig.npz (keys as rig.py wrote them) with the joints of joints.py."""
import sys
from low import *
import kit as KT
from kit import dome, tube, ribbon, guard, kept, oneW, quiver
PC_ = [];  add = lambda m, mat, part: PC_.append((m, mat, part))
K = Skin(0); K1 = Skin(1); X, A, T, wt, ub, earm = skin_low(K, [1060, 215, 735, 364, 280]); V, B, E, rad = eyecap(K, X, A, T); sk = G.mirror(G.Mesh(V, B, np.vstack([T, E])).compact(), swap); ne = len(E); isE = np.r_[np.zeros(len(T), int), np.ones(ne, int)]; isE = np.r_[isE, isE]
z_ = sk.X[:, 2]; lo = z_ < .09; sk.X[lo, 2] = np.maximum(z_[lo] - .0080 * ss(.085, .012, z_[lo]), .0003)      # soles onto the floor of the clips
# the hidden edge of the skin at the waistband: it reached from 13 mm above the edge of the trousers to 36 mm below in one row of triangles and came through the finer cloth when she bends in the shot: now it ends 8 mm below
S1_ = G.Surface(G.Mesh(K1.X, np.c_[K1.N, K1.W], tris(K1.F))); up_ = dress.fields_legs(K, sk.X)[0]; w_ = np.flatnonzero((up_ > .012) & (sk.X[:, 2] > .78) & (np.abs(sk.X[:, 0]) < .20) & (sk.A[:, 3:][:, [i for i, n in enumerate(RIG.NM) if any(q in n for q in ('Arm', 'Hand', 'Finger', 'Radius', 'Elbow'))]].sum(1) < .2)); kw = ~np.isin(sk.F, w_).all(1); isE = isE[kw]; q_ = sk.X[w_].copy()
for _ in range(6): q_[:, 2] += dress.fields_legs(K, q_)[0] - .008; q_, a_, _d = S1_.at(q_)
sk.X[w_] = q_ - unit(a_[:, :3]) * .003; sk.A[w_] = a_; wv_ = w_; sk = G.Mesh(sk.X, sk.A, sk.F[kw]); print('waistband skin: moved', len(w_), 'faces out', int((~kw).sum()), 'edge depth mm', (1000 * dress.fields_legs(K, q_)[0]).round(0).min(), (1000 * dress.fields_legs(K, q_)[0]).round(0).max())
i_ = cKDTree(K.X).query(sk.X)[1]; hv_ = hidden_vest(K, K.X)[i_] * (K.of("neck", "head")[i_] < .5); hl_ = np.minimum(*dress.fields_legs(K, K.X))[i_] * (K.of("upperarm", "lowerarm", "wrist", "finger", "metacarpal")[i_] < .3) * (sk.X[:, 2] > .30); hl_[np.isin(np.arange(len(sk.X)), wv_)] = .012; hl_ = np.maximum(hl_, .012 * ((np.abs(sk.X[:, 0]) > .100) & (np.abs(sk.X[:, 2] - 1.022) < .016) & (hl_ > -.004))); sk.X -= unit(sk.A[:, :3]) * (.0065 * ss(.007, .020, hv_) + .0095 * ss(.002, .011, hl_) + .0052 * ss(-.004, .003, hv_) * ss(.007 + .013, .007, hv_) * (sk.X[:, 1] < -.07) * ss(1.24, 1.27, sk.X[:, 2]) * ss(1.36, 1.33, sk.X[:, 2]))[:, None]      # skin under cloth lies a little lower: no poking through in a bend
# skin under the guards of the forearms goes (a guard on both arms: the user's wish, the sprite shows only the left one)
a, b = RIG.pos[RIG.ix['B_L_Forearm']], RIG.pos[RIG.ix['B_L_Hand']]; ub = np.zeros(len(sk.X), bool)
for s_, S_ in ((1, 'L'), (-1, 'R')): Y_ = sk.X * [s_, 1, 1]; t = (Y_ - a) @ (b - a) / ((b - a) @ (b - a)); fa = sk.A[:, 3:][:, [RIG.ix[f'B_{S_}_{n}'] for n in ('Forearm', 'ForearmTwist', 'Radius', 'Elbow', 'Hand')]].sum(1) > .9; ub |= fa & (t > .19) & (t < .81) & (Y_[:, 0] > .2)
ut_ = np.zeros(len(sk.X))
for s_ in (1, -1): Y_ = sk.X * [s_, 1, 1]; t = (Y_ - a) @ (b - a) / ((b - a) @ (b - a)); ut_ += (Y_[:, 0] > .2) * ss(.20, .30, t) * ss(.80, .70, t)
sk.X -= unit(sk.A[:, :3]) * (.0020 * ub * ut_)[:, None]; kf = ~ub[sk.F].all(1); sk = G.Mesh(sk.X, sk.A, sk.F[kf]); isE = isE[kf]
c = sk.X[sk.F].mean(1); W0 = sk.A[:, 3:]
from swell import part_of, swell
tag = np.array([part_of(x, w) for x, w in zip(sk.X, W0)]); add(sk, np.where(isE > 0, 'Eye', 'Skin'), tag)
H = HR.Hair(K); hv, hf, no = H.grid(); ks_ = HR.seen(hv, hf, sk.X, sk.F); print('hair nobody can see', int((~ks_).sum()), 'of', len(ks_)); hf = hf[ks_]; hn = G.tri_normals(hv, hf); hw = np.tile(oneW(B_Head=1), (len(hv), 1)); add(G.Mesh(hv, np.c_[hn, hw], hf), 'Hair', 'Head')
rng = np.random.default_rng(7); PROF = [(-1.0, 0.), (-.55, .80), (.15, 1.0), (1.0, .05)]
cl = dress.shells(K1); half = lambda m: m
# --- vest
m = cl['vest']; m.X[np.abs(m.X[:, 0]) < 2e-4, 0] = 0; w = 1 + 3 * ss(.02, -.08, m.X[:, 1]) * ss(1.17, 1.25, m.X[:, 2]) + 2 * ss(1.42, 1.46, m.X[:, 2]); lp = G.loops(m.F)
v = G.thin(m.X, m.F, [], w, 606); v = G.Mesh(m.X, m.A, v).compact(); L = sorted(G.loops(v.F), key=len)[::-1]; vh = v
SK = (sk.X, sk.F)
for l in L: vh = G.lid(vh, l, SK, .020 if len(l) == max(map(len, L)) else .016, over=.0065)
add(vh, 'Vest', 'Chest'); print('vest', len(v.F), 'with hem', len(vh.F), [len(l) for l in L])
nape = lambda q: ss(-.050, .015, q[:, 1]) * ss(1.39, 1.43, q[:, 2])
for i, l in enumerate(L):
    k = 0 if len(l) == max(map(len, L)) else 1; r = G.roll(v.X[l], v.A[l], (lambda q: .0138 + .0122 * nape(q)) if k == 0 else .0125, (lambda q: .0108 + .0052 * nape(q)) if k == 0 else .0092, PROF, .0202 if k == 0 else .0224, True, rng, .27, .0022, side=.22 if k == 0 else .05, wobh=.21)
    if k:                                                  # armhole: the edge on the side of the skin lies on the skin and goes with it, all round, so no slit opens at the armpit
        from scipy.ndimage import gaussian_filter1d
        g_ = np.arange(len(r.X)) % len(PROF); zl = v.X[l][:, 2]; low_ = ss(zl.min() + .62 * np.ptp(zl), zl.min() + .20 * np.ptp(zl), r.X[:, 2]); q_, a_, d_ = S1_.at(r.X); n_ = unit(a_[:, :3]); r.X = r.X - n_ * (low_ * (.42 * np.maximum(d_ - .001, 0) + .0012 * (g_ == 0)))[:, None]      # lower and flatter under the arm
        yl = v.X[l][:, 1]; back_ = low_ * ss(np.median(yl) - .012, np.median(yl) + .014, r.X[:, 1]); g3_ = r.X.reshape(-1, len(PROF), 3); m_ = np.repeat(g3_[:, :1], len(PROF), 1).reshape(-1, 3); r.X = r.X + (m_ - r.X) * (.40 * back_)[:, None]      # seen from the front through the gap beside the arm, the rear half of the loop is only a thin line
        ax_ = [i_ for i_, x_ in enumerate(RIG.NM) if any(y_ in x_ for y_ in ('Arm', 'Elbow', 'Forearm', 'Hand', 'Finger', 'Radius'))]; w_s = a_[:, 3:].copy(); sh_ = w_s[:, ax_].sum(1); cap_ = np.minimum(sh_, .30) / np.maximum(sh_, 1e-6); lost_ = sh_ * (1 - cap_); w_s[:, ax_] *= cap_[:, None]; w_s[:, RIG.ix['B_Spine1']] += lost_; w_s = gaussian_filter1d(w_s.reshape(-1, len(PROF), w_s.shape[1]), 1.6, axis=0, mode='wrap').reshape(len(r.X), -1); u_ = (low_ * np.array([.9, .6, .3, 0.])[g_])[:, None]; r.A[:, 3:] = r.A[:, 3:] * (1 - u_) + w_s * u_; print('   armhole edge to the skin, mm', (1000 * d_[(g_ == 0) & (low_ > .5)]).round().astype(int).tolist(), 'arm share at most', round(float(r.A[:, 3:][:, ax_].sum(1).max()), 2))
    add(r, 'Edge', 'Chest'); RL_ = r if k == 0 else RL_; print('roll', len(r.F))
SV = G.Surface(G.Mesh(m.X, m.A, m.F))
for z in (1.196, 1.146):
    x = .0625; e = np.array([[s * x, -.16, z] for s in (1, -1)]); ys = fast.cast(e - [0, .3, 0], np.tile([0, 1., 0], (2, 1)), m.X, m.F, far=False); e[:, 1] = e[:, 1] - .3 + ys; u = np.linspace(-1, 1, 7); y0 = e[:, 1].mean(); ln = np.c_[u * x, y0 - .0085 - .0035 * (1 - u ** 2) - .001 * np.abs(np.abs(u) - .6) , z + .003 * u - .0045 * (1 - u ** 2)]
    cr = ln.copy(); hit = fast.cast(np.c_[cr[:, 0], cr[:, 1] - .3, cr[:, 2]], np.tile([0, 1., 0], (7, 1)), m.X, m.F, far=False); fy = np.where(np.isfinite(hit), cr[:, 1] - .3 + hit - .0075, 9); cr[:, 1] = np.minimum(cr[:, 1], fy)
    for dx_ in (-.012, -.006, 0, .006, .012): t_ = fast.cast(np.c_[cr[:, 0] + dx_, ln[:, 1] - .3, cr[:, 2]], np.tile([0, 1., 0], (7, 1)), RL_.X, RL_.F, far=False); on_ = (np.abs(u) < .9) & np.isfinite(t_) & (t_ < .33); cr[on_, 1] = np.minimum(cr[on_, 1], (ln[:, 1] - .3 + t_ - .0022)[on_])                 # the thong lies on the fur
    for i_ in range(1, 6): cr[i_, 1] = min(cr[i_, 1], *[np.interp(cr[i_, 0], sorted((cr[a_, 0], cr[b_, 0])), cr[[a_, b_], 1][np.argsort(cr[[a_, b_], 0])]) for a_ in range(i_) for b_ in range(i_ + 1, 7)])        # and is taut between the two rolls
    _, AA, _ = SV.at(cr); AA[:, :3] = [0, -1, 0]; mid = np.abs(u) < .55; AA[mid, 3:] = .5 * (AA[mid, 3:] + AA[mid][:, 3:][:, swap]); add(tube(cr, AA, .0036, 3), 'Cord', 'Chest')
    for q in e: add(dome(SV, q, None, .0098, .0090, 9, lift=.002), 'Pin', 'Chest')
# --- trousers
m = cl['trousers']; w = 1 + 2 * np.exp(-((m.X[:, 2] - .50) / .06) ** 2) + 1.5 * ss(.30, .26, m.X[:, 2]); v = G.Mesh(m.X, m.A, G.thin(m.X, m.F, [], w, 730)).compact(); L = sorted(G.loops(v.F), key=lambda l: -v.X[l][:, 2].mean()); tr = v
for i, l in enumerate(L): tr = G.lid(tr, l, SK, .018 if i == 0 else .006, over=.0075 if i == 0 else 0, torn=i > 0)
add(tr, 'Trousers', np.array(['Leg.L' if x > 0 else 'Leg.R' for x in tr.X[:, 0]])); print('trousers', len(v.F), len(tr.F), [len(l) for l in L]); r = G.roll(v.X[L[0]], v.A[L[0]], .0125, .0104, PROF, .0235, True, rng, .27, .0022, side=.10, wobh=.21); add(r, 'Edge', 'Chest'); print('waist roll', len(r.F))
ST = G.Surface(G.Mesh(m.X, m.A, m.F))
for s, S in ((1, 'L'), (-1, 'R')):
    n = unit(np.array([.80 * s, -.60, 0])); o = np.array([.150 * s, -.055, .750]); up = np.array([.10 * s * -1, 0, 1.]); pk = G.patch(ST, o, n, up, .112, .205, 4, 4, .0052, .97, puff=.0070, shape=lambda u, v, x, y: (x * (1 - .08 * (v < -.9)), y + .036 * np.abs(u) ** 2.6 * (v < -.9) - .010 * (np.abs(v + .5) < .1))); add(pk, 'Pocket', 'Pocket.' + S); fl = G.patch(ST, o + [-.0085 * s, 0, .086], n, up, .120, .058, 3, 1, .0150, .98, shape=lambda u, v, x, y: (x, y - .010 * (1 - np.abs(u)) * (v < 0))); add(fl, 'Flap', 'Pocket.' + S); SF = G.Surface(fl); bt = fast.cast((o + [-.007 * s, 0, .070] + n * .12)[None], -n[None], fl.X, fl.F, far=False); add(dome(SF, o + [-.007 * s, 0, .070] + n * (.12 - bt[0]), n, .0085, .006, 9), 'Pin', 'Pocket.' + S)
    # crossed thongs down the outside of the calf
    zz = np.linspace(.462, .278, 6); side = lambda z, k: np.array([s * .30, .012 + .0155 * k, z])
    def on(q): t_ = fast.cast(q[None], np.array([[-s, 0, 0.]]), m.X, m.F, far=False); return q + np.array([-s, 0, 0.]) * t_[0]
    for i in range(5):
        for k in (1, -1): p0, p1 = side(zz[i], k), side(zz[i + 1], -k); add(ribbon(ST, [on(p0 + (p1 - p0) * t_) for t_ in (0, 1.)], .0030, .0034 + .0009 * (k > 0)), 'Cord', 'Leg.' + S)
# pouch on her right hip under the roll, teeth on her left
n = unit(np.array([-.90, -.44, 0])); o = np.array([-.142, -.040, .968]); add(G.patch(ST, o, n, np.array([.12, 0, 1.]), .056, .086, 2, 3, .0190, .92, puff=.006), 'Pouch', 'Pocket.R'); add(G.patch(ST, o + [0.002, 0, .024], n, np.array([.12, 0, 1.]), .062, .046, 2, 1, .0275, .95), 'Tab', 'Pocket.R')
WT = oneW(B_Pelvis=.70, B_L_Thigh=.30); n = unit(np.array([.52, -.85, 0])); o = np.array([.092, -.10, .972])
for i, (dx, l) in enumerate(((-.017, .052), (.001, .062), (.018, .047))):
    q = o + np.array([dx, dx * .55, -.016]); t_ = fast.cast((q + n * .1)[None], -n[None], m.X, m.F, far=False)[0]; r_ = q + n * (.1 - t_ + .0070); e = r_ + [.002 * i, -.001, -l]; t2 = fast.cast((e + n * .1)[None], -n[None], m.X, m.F, far=False)[0]; e = e + n * (.1 - t2 + .0060); AA = np.zeros((3, 71)); AA[:, 3:] = WT; AA[:, :3] = n; add(tube(np.array([r_, .45 * r_ + .55 * e + n * .0070, e]), AA, np.array([.0062, .0050, .0010]), 4), 'Tooth', 'Chest')
SA = G.Surface(G.Mesh(K1.X, np.c_[K1.N, K1.W], tris(K1.F))); gd = guard(K1, SA); add(gd, 'Guard', 'Mail.L'); add(G.Mesh(gd.X * [-1, 1, 1], np.c_[gd.A[:, :3] * [-1, 1, 1], gd.A[:, 3:][:, swap]], gd.F[:, ::-1]), 'Guard', 'Mail.R')
for q in kept(parts=('Quiver', 'Arrows', 'Fletching', 'Feather', 'Bow', 'Arrow.live', 'String')):
    if q[1] != 'Pin': PC_.append((quiver(q[0]), q[1], q[2]) if q[1] == 'Pouch' and q[2] == 'Quiver' else q)
# the bow is 1.225 m on nine native bitmaps (bowsize.py), Astra's 1.287: shorter along its own axis, grip and string distance unchanged
BOWK = .952; bv = np.vstack([q[0].X for q in PC_ if isinstance(q[2], str) and q[2] == 'Bow']); bc = RIG.pos[RIG.ix['Bow']]; ba = np.linalg.svd(bv - bv.mean(0), full_matrices=False)[2][0]
for q in PC_:
    if isinstance(q[2], str) and q[2] in ('Bow', 'String'): t_ = (q[0].X - bc) @ ba; t2 = np.sign(t_) * np.interp(np.abs(t_), [0, .062, .11, .7], [0, .062, .11 * BOWK, .7 * BOWK]); q[0].X = q[0].X + (t2 - t_)[:, None] * ba
# the arrow in the hand: .64 m, 10 cm past the bow at full draw and long enough to stand in the quiver (native shot, side view: 8 cm past the bow, .64 to .66 m); Astra's was .80
av = np.vstack([q[0].X for q in PC_ if isinstance(q[2], str) and q[2] == 'Arrow.live']); no_ = RIG.pos[RIG.ix['BowNock']]; tl = av[np.argmin(np.linalg.norm(av - RIG.pos[RIG.ix['Arrow']] - np.array([-.23, 0, .31]), axis=1))]; aa = np.linalg.svd(av - av.mean(0), full_matrices=False)[2][0]; aa = aa * np.sign((av - tl)[np.argmax(np.linalg.norm(av - tl, axis=1))] @ aa)
for q in PC_:
    if isinstance(q[2], str) and q[2] == 'Arrow.live': t_ = (q[0].X - tl) @ aa; q[0].X = q[0].X + (np.interp(t_, [0, .13, .70, .802], [0, .13, .54, .642]) - t_)[:, None] * aa
g0 = RIG.g0; q0 = RIG.pos[RIG.ix['B_Quiver']]; axis = unit(q0 - [.129, .134, 1.074]); u = unit(np.cross([0, 1., 0], axis)); b_ = np.cross(axis, u); qm_ = [q[0] for q in PC_ if isinstance(q[2], str) and q[2] == 'Quiver' and q[1] == 'Pouch'][0]; QS = G.Surface(G.Mesh(qm_.X, qm_.A, qm_.F[(qm_.F < 14 * 8).all(1)]))      # the outer side only, or a stud near the mouth lands on the inner wall
for z in np.linspace(-.394, -.046, 8): r = .045 - .013 * z; add(dome(QS, q0 + axis * z + u * (.012 * np.sin(14 * z) + .006) + b_ * (r * .81), b_, .0092, .0062, 9, W=oneW(B_Quiver=1)), 'Pin', 'Quiver')
v, n, w, f, M, PT, k = [], [], [], [], [], [], 0
for m, mat, part in PC_: v.append(m.X); n.append(unit(m.A[:, :3])); w.append(four(m.A[:, 3:])); f.append(m.F + k); M.append(np.broadcast_to(np.array(mat).astype('U16'), len(m.F))); PT.append(np.broadcast_to(np.array(part).astype('U16'), len(m.X))); k += len(m.X)
v, n, w, f, M, PT = np.vstack(v), np.vstack(n), np.vstack(w), np.vstack(f), np.concatenate(M), np.concatenate(PT); u_, i = np.unique(f, return_inverse=True); v, n, w, PT, f = v[u_], n[u_], w[u_], PT[u_], i.reshape(-1, 3); mats, mi = np.unique(M, return_inverse=True); parts, pi = np.unique(PT, return_inverse=True)
v, lf_ = swell(v, PT)      # legs, instep, arms, deltoid: swell.py
print('rings of the upper arm', np.histogram(lf_[np.char.startswith(PT, 'Arm.L')], np.linspace(0, .5, 26))[0].tolist()); print('TRIANGLES', len(f), dict(zip(mats.tolist(), np.bincount(mi).tolist())))
np.savez(P / 'work/rig.npz', v=v, f=f, n=n, w=w, mat=mi, mats=mats, part=pi, parts=parts, names=g0['names'], parent=g0['parent'], pos=RIG.pos, R=RIG.AX, nockz=g0['nockz'], brace=g0['brace'], tie=g0['tie'] * BOWK, eye=K.eye, eyer=rad, lip4=K.C[np.array(ID['LIP'][4])])
