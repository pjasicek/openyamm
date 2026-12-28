"""panel3.py: repairs after panel 2, on the finished work/before_panel3/fixed (rig, clips, geo_*) -> work/fixed; then mouth.py. Nothing but the named frames and points changes.
X1 Attack f3-11: both hands touch the half buried stone at f6 and carry it up; the hands move at most 20 mm (game) a frame on the stone, finger tips at most 5 mm in the ground; f12 on stays"""
import sys, os, shutil
import rt; _Rig = rt.Rig; rt.Rig = lambda f: _Rig('work/before_panel3/fixed/rig.npz')
from anim import *; from anim import _j
from geo import Mesh, tri
from scipy.optimize import minimize
SRC, FX = P / 'work/before_panel3/fixed', P / 'work/fixed'; K = 1.41347; C = dict(np.load(SRC / 'clips.npz')); FZ = np.load(P / 'work/frozen/clips.npz'); NJ = len(NM); out = lambda *a: print(*a, flush=True)
def turn(x, y): return Ro.align_vectors(y[None], x[None])[0].as_matrix()
def swing(A, B, E, T):
    """elbow for a wrist at T, on the side it is now"""
    a, b = np.linalg.norm(B - A), np.linalg.norm(E - B); d = T - A; l = min(np.linalg.norm(d), (a + b) * .9985); u = unit(d); d0 = unit(E - A); po = B - A - d0 * ((B - A) @ d0); po = turn(d0, u) @ po; po = unit(po - u * (po @ u)); c = (a * a + l * l - b * b) / (2 * a * l); B1 = A + a * (u * c + po * math.sqrt(max(1 - c * c, 0))); E1 = A + u * l
    n0, n1 = np.cross(d0, B - A), np.cross(u, B1 - A); fr = lambda x, n: np.stack([unit(x), unit(n), np.cross(unit(x), unit(n))], 1); return fr(B1 - A, n1) @ fr(B - A, n0).T, fr(E1 - B1, n1) @ fr(E - B, n0).T, B1, E1
def delts(R):
    """the shoulder helpers of weights2.py"""
    for s in 'LR':
        a, b = ix[f'B_{s}_Clavicle'], ix[f'B_{s}_UpperArm']; da, db = R[:, a] @ BR[a].T, R[:, b] @ BR[b].T; v = Ro.from_matrix(da.transpose(0, 2, 1) @ db).as_rotvec()
        for k in (1, 2): R[:, ix[f'B_{s}_Delt{k}']] = da @ Ro.from_rotvec(v * k / 3).as_matrix() @ BR[b]
    return R
# ---- X1
R, p = C['Attack|R'].astype(float), C['Attack|p'].astype(float); Rold, pold = R.copy(), p.copy(); NF = FZ['Attack|R'].shape[1]; q0 = delts(R.copy()); assert np.abs(q0 - R).max() < 1e-6
Bv, Bf = Mesh.load(P / 'work/boulder.npz').p['Boulder'][:2]; RT = Tree(Bv, tri(Bf))
def sdist(Y): d = RT.near(Y, 9.)[0]; ins = np.zeros(len(Y), bool); m = d < .2; ins[m] = RT.inside(Y[m]); return np.where(ins, -d, d)
FR = range(3, 12); R[3:12, :NF] = FZ['Attack|R'][3:12]      # the frames of panel 1: the extra bend of the back goes, the stone lies higher now
BD = np.interp(np.arange(len(R)), [3, 5, 6, 7, 8, 9, 10, 11, 12], [0, 5, 10, 13, 13, 9.5, 5, 1.5, 0]) * float(os.environ.get('BD', 0)); hang = [j for j in CHAIN if not NM[j].startswith('B_Loin')]; h0 = R[:, hang].copy()
for b in ('B_Spine', 'B_Spine1'): kk = kin(b); R[3:12, kk] = np.einsum('nab,njbc->njac', rx(np.radians(BD[3:12] / 2)), R[3:12, kk])
R[:, hang] = h0
RZ = {k: float(z) / 1000 / K for k, z in zip(range(6, 12), os.environ.get('RZ', '150,171,198,240,318,462').split(','))}; rock = pold[:, JBO].copy()
for k, z in RZ.items(): rock[k, 2] = z
rock[6:12, 1] = np.array([float(x) for x in os.environ.get('RY', '-1165,-1165,-1163,-1160,-1155,-1148').split(',')]) / 1000 / K; rock[6:12, 0] += np.array([float(x) for x in os.environ.get('RX', '30,30,25,18,10,3').split(',')]) / 1000 / K      # as far in front of him as at f10: clear of the lead boot and of the face
p = r.fk(R, p[:, 0]); p[:, JBO] = rock; SLIP = .0136; FLOOR = -.0032; LIM = float(os.environ.get('WR', 42))
LEGF = F[np.isin(BASE[F[:, 0]], ('Skin', 'Boot', 'BootCuff', 'Strap', 'Sole')) & (_j('B_L_Thigh', 'B_L_Calf', 'B_L_Foot', 'B_L_Toe', 'B_R_Thigh', 'B_R_Calf', 'B_R_Foot', 'B_R_Toe')[F].min(1) > .5)]; LT = {k: Tree(r.skin(R[k:k + 1], p[k:k + 1])[0], LEGF) for k in FR}
def into(k, X, lim=.06): d, i, q, _, n = LT[k].near(X, lim); sg = ((X - q) * n).sum(1); return np.where((i < 0) | (sg > 0) | (-sg < .6 * d), 0, d).max(), np.where((i >= 0) & (sg > 0), d, lim).min()      # deepest in the legs, nearest over them
fin = {s: [j for j in kin(f'B_{s}_Hand') if j != ix[f'B_{s}_Hand']] for s in 'LR'}
for s, sg in (('L', 1), ('R', -1)):
    h, fo, up = (ix[f'B_{s}_{x}'] for x in ('Hand', 'Forearm', 'UpperArm')); own = HV[s]; X12 = r.skin(Rold[12:13], pold[12:13], own)[0]; YH = (X12 - pold[12, h]) @ Rold[12, h]; lf = {j: Rold[12, r.par[j]].T @ Rold[12, j] for j in fin[s]}      # the hand as it holds the stone from f12 on
    mid_ = Rold[12, h].T @ (pold[12, ix[f'B_{s}_Finger31']] - pold[12, h]); hr, hp = Rold[12, JBO].T @ Rold[12, h], Rold[12, JBO].T @ (pold[12, h] - pold[12, JBO]); Yp = YH @ hr.T + hp; dp = sdist(Yp); cen = Yp[np.argsort(dp)[:14]].mean(0); H, T = {}, {}; rel12 = ((YH @ hr.T + hp) @ Rold[12, JBO].T)[:, 2].min(); rel6 = max(FLOOR + .0008 - RZ[6], rel12)
    for k in range(11, 5, -1):
        RB = R[k, JBO]; want = rel12 + (rel6 - rel12) * min((12 - k) / float(os.environ.get('LEAD', 4.5)), 1); A_, B_, E_ = p[k, up], p[k, fo], p[k, h]; near0 = dp < .006
        def pose(x): q = Ro.from_rotvec(x[:3]).as_matrix(); return q @ hr, q @ (hp - cen) + cen + x[3:] / 10
        def cost(x, full=False):
            hr1, hp1 = pose(x); Y = YH @ hr1.T + hp1; d = sdist(Y); z = (Y @ RB.T)[:, 2].min() + rock[k, 2]; t = near0 | (d < .006); sl = np.linalg.norm(Y - Yp, axis=1)[t].max(); T_ = RB @ hp1 + rock[k]; H_ = RB @ hr1; _, _, B1, E1 = swing(A_, B_, E_, T_); w = math.degrees(math.acos(np.clip(unit(E1 - B1) @ unit(H_ @ mid_), -1, 1))); ds = np.sort(d); c = 6e3 * max(FLOOR - z, 0) + 3e3 * max(sl - SLIP, 0) + 1500 * abs(ds[0] + .003) + 150 * np.maximum(ds[:14], 0).mean() + 60 * np.maximum(np.sort(d[YH @ unit(mid_) < np.linalg.norm(mid_)])[:20], 0).mean() + .25 * max(w - LIM, 0) + 1e3 * np.linalg.norm(T_ - E1) + 2 * np.linalg.norm(x[:3]) + 2e3 * max(want - (z - rock[k, 2]), 0)
            dl, nl = into(k, Y @ RB.T + rock[k]) if s == 'L' else (0, 1); c += 4e3 * dl + 1500 * max(.004 - nl, 0) * (dl == 0); return (c, z, sl, d, w, H_, T_, Y, hr1, hp1) if full else c
        best = None
        for x0 in ([0, 0, 0, 0, 0, 0], *( [*(Ro.from_matrix(RB).inv().apply([a, 0, 0])), *(10 * (RB.T @ [0, 0, z_]))] for a in (-.12, .12) for z_ in (.006, .012))):
            o = minimize(cost, x0, method='Nelder-Mead', options=dict(maxiter=700, xatol=1e-4, fatol=1e-3, initial_simplex=np.vstack([x0, np.array(x0) + np.diag([.05, .05, .05, .06, .06, .06])]))); best = o if best is None or o.fun < best.fun else best
        c_, z, sl, d, w, H[k], T[k], Yp, hr, hp = cost(best.x, True); dp = d; cen = Yp[np.argsort(d)[:14]].mean(0)
        out('X1', s, k, 'cost', round(c_, 1), 'game mm: tips over the floor', round(z * K * 1e3, 1), 'slip', round(sl * K * 1e3, 1), 'gap', round(d.min() * K * 1e3, 1), 'points under 8 mm', int((d * K < .008).sum()), 'wrist deg', round(w), 'hand turned', round(math.degrees(np.linalg.norm(best.x[:3])), 1), 'wrist z', round(T[k][2] * K * 1e3))
    for k, w in ((3, .08), (4, .28), (5, .62)): T[k] = p[k, h] + (T[6] - p[6, h]) * w; x = Ro.from_matrix(R[k, h]); H[k] = (x * Ro.from_rotvec((x.inv() * Ro.from_matrix(H[6])).as_rotvec() * w)).as_matrix()
    if s == 'L': o_ = [float(x) for x in os.environ.get('LX', '0,0').split(',')]; T[4] += [o_[0], 0, 0]; T[5] += [o_[1], 0, 0]
    fa = np.flatnonzero(np.isin(BASE, ('Skin', 'Wrap', 'WrapCord')) & (AW[s] > .45) & (HB[s] <= .5)); swv = {k: 0. for k in FR}
    def place(k, phi, Q=None):
        A_, B_, _, E1 = swing(p[k, up], p[k, fo], p[k, h], T[k]); q = Ro.from_rotvec(unit(T[k] - p[k, up]) * phi).as_matrix(); return q @ A_, q @ B_
    if s == 'L':      # the elbow goes outwards as little as the boot asks for
        def test(k, phi): A_, B_ = place(k, phi); Q = R[k].copy(); a = [j for j in kin(f'B_{s}_UpperArm') if j not in kin(f'B_{s}_Forearm')]; b = [j for j in kin(f'B_{s}_Forearm') if j not in kin(f'B_{s}_Hand')]; Q[a] = A_ @ Q[a]; Q[b] = B_ @ Q[b]; hh = kin(f'B_{s}_Hand'); Q[hh] = H[k] @ R[k, h].T @ Q[hh]; return into(k, r.skin(Q[None], r.fk(Q[None], p[k:k + 1, 0]), np.r_[fa, own])[0])
        for k in range(4, 10):
            o = [(abs(a), a) for a in range(-50, 51, 5) if test(k, math.radians(a))[0] == 0 and test(k, math.radians(a))[1] > .002]; swv[k] = float(min(o)[1]) if o else float(min((test(k, math.radians(a))[0], abs(a), a) for a in range(-50, 51, 5))[2])
        v = np.array([swv[k] for k in FR]); print('   elbow asked for deg f3-11', v.tolist()); v = np.sign(v[np.abs(v).argmax()]) * np.array([max(abs(v[j]) - 12 * abs(j - i_) for j in range(len(v))) for i_ in range(len(v))]).clip(0); v[-1] = 0; v[0] = min(v[0], 6) if v[0] > 0 else max(v[0], -6); swv = dict(zip(FR, np.radians(v))); print('   given', v.tolist(), 'left arm in the legs / over them mm f3-9', [tuple(np.round(np.array(test(k, swv[k])) * K * 1e3).tolist()) for k in range(3, 10)])
    for k in FR:
        A_, B_ = place(k, swv[k]); a = [j for j in kin(f'B_{s}_UpperArm') if j not in kin(f'B_{s}_Forearm')]; b = [j for j in kin(f'B_{s}_Forearm') if j not in kin(f'B_{s}_Hand')]; loc_ = {j: R[k, r.par[j]].T @ R[k, j] for j in fin[s]}; R[k, a] = A_ @ R[k, a]; R[k, b] = B_ @ R[k, b]; R[k, h] = H[k]; w = float(np.interp(k, [3, 5, 6], [0, .6, 1]))
        for j in fin[s]: l0, l1 = Ro.from_matrix(loc_[j]), Ro.from_matrix(lf[j]); R[k, j] = R[k, r.par[j]] @ (l0 * Ro.from_rotvec((l0.inv() * l1).as_rotvec() * w)).as_matrix()
Rt = twists(R.copy()); tw = [ix[f'B_{s}_{x}Twist'] for s in 'LR' for x in ('Forearm', 'UpperArm')]; R[3:12, tw] = Rt[3:12][:, tw]; D_ = delts(R.copy()); dj = [ix[f'B_{s}_Delt{k}'] for s in 'LR' for k in (1, 2)]; R[3:12, dj] = D_[3:12][:, dj]; R[:3], R[12:] = Rold[:3], Rold[12:]; p = r.fk(R, pold[:, 0]); p[:, JBO] = rock; p[12:], p[:3, :JBO], p[:3, JBO + 1:] = pold[12:], pold[:3, :JBO], pold[:3, JBO + 1:]
out('X1 rock mm (game) f6-13', (rock[6:14, 2] * K * 1e3).round(), 'steps', (np.diff(rock[6:14, 2]) * K * 1e3).round()); [out('   wrist', s, 'back/side f4-12', [x.round().astype(int).tolist()[4:13] for x in bend_of(R, s)[:2]]) for s in 'LR']; C['Attack|R'], C['Attack|p'] = R, p
# ---- free: his right little finger lies on the stone instead of in it (Attack f16-27)
R, p = C['Attack|R'].astype(float), C['Attack|p'].astype(float); j1, j2, j3 = (ix[f'B_R_Finger5{q}'] for q in (1, 2, 3)); own = np.flatnonzero(SKIN & (r.W[:, [j1, j2, j3]].sum(1) > .5)); ax_ = {}
for j in (j2, j3): v = Ro.from_matrix((BR[r.par[j]].T @ BR[j]).T @ (R[12, r.par[j]].T @ R[12, j])).as_rotvec(); ax_[j] = v / np.linalg.norm(v)
def little(k, x):
    Q = R[k].copy()
    for j, v in ((j1, x[:3]), (j2, x[3:6]), (j3, x[6:9])): Q[j] = Q[r.par[j]] @ (R[k, r.par[j]].T @ R[k, j]) @ Ro.from_rotvec(v).as_matrix()
    return Q
def deep(k, Q): X = r.skin(Q[None], r.fk(Q[None], p[k:k + 1, 0]), own)[0]; return -sdist((X - p[k, JBO]) @ R[k, JBO]).min() * K * 1e3
A = np.zeros((len(R), 9)); b_ = [round(deep(k, R[k])) for k in range(15, 29)]
for k in range(15, 29):
    if deep(k, R[k]) > 5:      # the smallest turn of its joints that brings it to the surface
        A[k] = min((minimize(lambda x: 4 * max(deep(k, little(k, x)) - 4, 0) + 6 * np.linalg.norm(x[:3]) * 3 + 6 * np.linalg.norm(x[3:]) , x0, method='Nelder-Mead', options=dict(maxiter=1500, initial_simplex=np.vstack([x0, x0 + .25 * np.eye(9)]))) for x0 in (np.zeros(9), np.r_[np.zeros(3), .3 * ax_[j2], .3 * ax_[j3]], np.r_[np.zeros(3), -.3 * ax_[j2], -.3 * ax_[j3]])), key=lambda o: o.fun).x
A0 = A.copy(); on = np.flatnonzero(np.abs(A0).sum(1))
for k in range(15, 29):
    if k not in on:
        w_ = [(np.exp(-abs(k - o) * .9), o) for o in on if abs(k - o) <= 2]
        if w_: a_, o_ = max(w_); A[k] = A0[o_] * {1: .5, 2: .2}[abs(k - o_)]
A1 = np.linalg.norm(A, axis=1); Rn = R.copy()
for k in np.flatnonzero(A1): Rn[k] = little(k, A[k])
R = Rn
p2 = r.fk(R, p[:, 0]); p2[:, JBO] = p[:, JBO]; p2[A1 == 0] = p[A1 == 0]; out('free: little finger in the stone mm f15-28', b_, '->', [round(deep(k, R[k])) for k in range(15, 29)], 'opened deg', np.degrees(A1[15:29]).round().tolist()); C['Attack|R'], C['Attack|p'] = R, p2
# ---- free: the rear tip of the hide sinks to the floor while he settles (Death f20-35) and lies there in Dead
R, p = C['Death|R'].astype(float), C['Death|p'].astype(float); j = ix['B_LoinBM2']; own = np.flatnonzero(np.isin(BASE, ('Hide', 'HideIn')) & (r.W[:, j] > .3)); hz = lambda Q, q: r.skin(Q[None], r.fk(Q[None], q[None]), own)[0][:, 2] * K * 1e3; b0 = [round(hz(R[k], p[k, 0]).max()) for k in range(18, 55, 4)]
def tip(k, v): Q = R[k].copy(); Q[j] = Ro.from_rotvec(v).as_matrix() @ Q[j]; return Q
far = np.flatnonzero(np.isin(BASE, ('Hide', 'HideIn')) & (r.W[:, j] > .55)); hf = lambda Q, q: r.skin(Q[None], r.fk(Q[None], q[None]), far)[0][:, 2] * K * 1e3
def settle(k, x0): f = lambda v: np.maximum(hf(tip(k, v), p[k, 0]) - 30, 0).mean() + 3 * max(min(hz(R[k], p[k, 0]).min(), 3) - hz(tip(k, v), p[k, 0]).min(), 0) + 4 * np.linalg.norm(v); return min((minimize(f, x_, method='Nelder-Mead', options=dict(maxiter=600, initial_simplex=np.vstack([x_, x_ + .3 * np.eye(3)]))) for x_ in x0), key=lambda o: o.fun).x
end = settle(54, [np.array(q, float) for q in ((0, 0, 0), (.8, 0, 0), (-.8, 0, 0), (0, .8, 0), (0, -.8, 0))]); Q = R.copy(); W_ = np.zeros(len(R))
for k in range(20, len(R)):
    w = float(ss(19, 35, k)); fl = min(hz(R[k], p[k, 0]).min(), 1) - 1
    while w > 0 and hz(tip(k, end * w), p[k, 0]).min() < fl: w -= .02
    W_[k] = max(w, 0)
for k in range(len(R) - 2, 19, -1): W_[k] = min(W_[k], W_[k + 1])
for k in np.flatnonzero(W_): Q[k] = tip(k, end * W_[k])
p2 = r.fk(Q, p[:, 0]); p2[:, JBO] = p[:, JBO]; p2[W_ == 0] = p[W_ == 0]; R = Q; out('free: hem tip highest mm f18-54', b0, '->', [round(hz(R[k], p[k, 0]).max()) for k in range(18, 55, 4)], 'lowest', [round(hz(R[k], p[k, 0]).min()) for k in range(18, 55, 4)], 'turned deg', (W_[18:55:4] * np.degrees(np.linalg.norm(end))).round().tolist()); C['Death|R'], C['Death|p'] = R, p2
D_ = C['Dead|R'].astype(float); q = C['Dead|p'].astype(float); gap = np.abs(C['Dead|R'][0] - Rfirst[-1]).max() if (Rfirst := np.load(SRC / 'clips.npz')['Death|R']) is not None else 0; D_[:, j] = R[-1, j]; p2 = r.fk(D_, q[:, 0]); p2[:, JBO] = q[:, JBO]; C['Dead|R'], C['Dead|p'] = D_, p2; out('   Dead was the end of Death to', round(float(gap), 6), 'and is to', round(float(np.abs(D_[0] - R[-1]).max()), 6))
for f in SRC.iterdir(): shutil.copy2(f, FX / f.name)
np.savez(FX / 'clips.npz', **C)
# ---- X2 the end of each wrist wrap goes with the skin below it, the last cord turn with the leather it lies on
if os.environ.get('X2', '1') == '1':
    from scipy.spatial import cKDTree
    g = dict(np.load(SRC / 'rig.npz')); pn = [str(x) for x in g['parts']]; PA = g['part']; V, W = g['v'].copy(), g['w'].copy(); V0, W0 = V.copy(), W.copy(); T0, T1, PUSH = [float(x) / 1000 / K for x in os.environ.get('CUFF', '-62,-14,0').split(',')]
    for s in 'LR':
        e, h = Bp[ix[f'B_{s}_Forearm']], Bp[ix[f'B_{s}_Hand']]; u = unit(h - e); aw = AW[s]; t = (V0 - h) @ u; f = F[(PA[F] == pn.index('Skin')).all(1) & (aw[F].min(1) > .5) & (np.abs(t[F]).max(1) < .14)]; lea = np.flatnonzero((aw > .5) & (PA == pn.index('Wrap'))); cor = np.flatnonzero((aw > .5) & (PA == pn.index('WrapCord'))); tr = Tree(V0, f)
        _, ti, pt, bc, nn = tr.near(V0[lea], .08); ws = (W0[tr.f[ti]] * bc[..., None]).sum(1); D = np.exp(-(cKDTree(V0[lea]).sparse_distance_matrix(cKDTree(V0[lea]), .02).toarray() / .007) ** 2) * (np.linalg.norm(V0[lea][:, None] - V0[lea][None], axis=2) < .02); ws = D @ ws / D.sum(1)[:, None]
        b = ss(T0, T1, t[lea])[:, None]; W[lea] = W0[lea] * (1 - b) + ws * b; ax = h + np.outer(t[lea], u); V[lea] += unit(V0[lea] - ax) * PUSH * b
        lt = Tree(V0, F[(PA[F] == pn.index('Wrap')).all(1) & (aw[F].min(1) > .5)]); _, ti, pt, bc, _ = lt.near(V0[cor], .08); bc_ = ss(T0, T1, t[cor])[:, None]; k = bc_[:, 0] > 0; wl = (W[lt.f[ti]] * bc[..., None]).sum(1); dl = ((V - V0)[lt.f[ti]] * bc[..., None]).sum(1); W[cor[k]] = (W0[cor] * (1 - np.minimum(4 * bc_, 1)) + wl * np.minimum(4 * bc_, 1))[k]; V[cor[k]] += dl[k]
        W[lea[b[:, 0] == 0]] = W0[lea[b[:, 0] == 0]]; ch = np.r_[lea[b[:, 0] > 0], cor[k]]; o = np.argsort(-W[ch], 1)[:, 4:]; z = W[ch]; np.put_along_axis(z, o, 0, 1); z[z < .004] = 0; W[ch] = z / z.sum(1)[:, None]; out('X2', s, 'points', int((np.abs(W - W0).sum(1) > 1e-6).sum()), 'most moved at rest mm (game)', round(float(np.linalg.norm(V - V0, axis=1).max() * K * 1e3), 1))
    # ---- free: ankles one pixel fuller (half a pixel each side), sole and toe opening stay
    for s in 'LR':
        c0, c1 = Bp[ix[f'B_{s}_Calf']], Bp[ix[f'B_{s}_Foot']]; sel = np.isin(BASE, ('Boot', 'Strap', 'Lace', 'BootIn')) & (V0[:, 0] * (1 if s == 'L' else -1) > 0); z = V0[:, 2] * K * 1e3; w = ss(95, 170, z) * (1 - ss(215, 330, z)) * sel; mid = c1 + (c0 - c1) * np.clip((V0[:, 2] - c1[2]) / (c0[2] - c1[2]), 0, 1)[:, None]; d = V0 - mid; d[:, 2] = 0; V += unit(d + 1e-9) * (w * float(os.environ.get('ANK', 6.5)) / 1000 / K)[:, None]
    same = np.abs(W - W0).sum(1) < 1e-6; W[same] = W0[same]; g['v'], g['w'] = V, W; np.savez(FX / 'rig.npz', **g)
    for q in ('Body', 'Head', 'Trim', 'Rock'):
        z = dict(np.load(SRC / f'geo_{q}.npz')); z['v'] = V; np.savez(FX / f'geo_{q}.npz', **z)
