"""clips2.py: repairs after panel 1 in the clips. work/frozen/clips.npz + work/fixed/rig.npz -> work/fixed/clips0.npz (weights2.py goes on from there).
V3 the loaded toe stays on its place until it lifts   V4 the hide falls one way in Death f13-18   V6 the hands close on the buried rock at f7 and both rise together"""
import sys, os
import rt; _Rig = rt.Rig; rt.Rig = lambda f: _Rig('work/fixed/rig.npz')
from anim import *
from geo import Mesh, tri
import toes
C = dict(np.load(P / 'work/frozen/clips.npz')); K = toes.K; g = r.g; NJ = len(NM); GAIT = [n for n in ('Walking', 'Jog', 'Running', 'Sprint') if n + '|R' in C]
for n in sorted({k.split('|')[0] for k in C if k.endswith('|R')}): e = np.linalg.norm(r.fk(C[n + '|R'].astype(float), C[n + '|p'][:, 0].astype(float)) - C[n + '|p'], axis=2); e[:, JBO] = 0; assert e.max() < 2e-4, (n, e.max(), NM[e.max(0).argmax()])
def swing(R, p, up, lo, end, T):
    """two bones brought to T by the smallest turns; the elbow or knee stays on its side; what hangs on them goes along rigidly"""
    A, B, E = p[ix[up]], p[ix[lo]], p[ix[end]]; a, b = np.linalg.norm(B - A), np.linalg.norm(E - B); d = T - A; l = min(np.linalg.norm(d), (a + b) * .9985); u = unit(d); d0 = unit(E - A); po = B - A - d0 * ((B - A) @ d0); q0, _ = Ro.align_vectors(u[None], d0[None]); po = q0.apply(po); po = unit(po - u * (po @ u)); c = (a * a + l * l - b * b) / (2 * a * l); B1 = A + a * (u * c + po * math.sqrt(max(1 - c * c, 0))); E1 = A + u * l
    def turn(x, y): return Ro.align_vectors(y[None], x[None])[0].as_matrix()
    n0, n1 = np.cross(d0, B - A), np.cross(u, B1 - A); fr = lambda x, n: np.stack([unit(x), unit(n), np.cross(unit(x), unit(n))], 1); return fr(B1 - A, n1) @ fr(B - A, n0).T, fr(E1 - B1, n1) @ fr(E - B, n0).T, E1
class Row:
    """one frame that answers to its own number"""
    def __init__(s, k, a): s.k, s.a = k, a
    def __getitem__(s, i): return s.a[i[1:]] if isinstance(i, tuple) else s.a
    def __setitem__(s, i, v): s.a[i[1:]] = v
# ---- V3
for n in GAIT:
    R, p = C[n + '|R'].astype(float), C[n + '|p'].astype(float); N = len(R) - 1; st = toes.STR.get(n) or float(C[n + '|v'][0]) * C[n + '|s'].ravel()[-1] * K
    for s in 'LR':
        C[n + '|R'], C[n + '|p'] = R, p; X, q = toes.soles(g, C, n, s); b0 = toes.slip(X, st)[0]; f = X[0][:, 1].argmin(); y = np.concatenate([X[:-1, f, 1]] * 3) * K - np.arange(3 * N) * st / N; zl = np.concatenate([X[:-1, :, 2].min(1)] * 3) * K; z = np.concatenate([X[:-1, f, 2]] * 3) * K
        k = N; 
        while not (zl[k] < .004 and zl[k + 1] < .004 and zl[k - 1] >= .004): k += 1      # touch down
        e = k
        while zl[e + 1] < .004: e += 1
        anc = np.median(y[k + 1:k + 1 + max(2, (e - k) // 2)]); cap = anc + .012; sm = .012; tgt = -sm * np.logaddexp(-y / sm, -cap / sm); d = np.where((np.arange(3 * N) > k + (e - k) // 3) & (np.arange(3 * N) < e + 9), tgt - y, 0); d[np.abs(d) < 1e-4] = 0; D = np.zeros(N)
        for x in np.flatnonzero(d): D[x % N] += d[x]
        for m in range(N):
            if D[m] == 0: continue
            Ma, Mb, E1 = swing(R[m], p[m], f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', p[m, ix[f'B_{s}_Foot']] + [0, D[m] / K, 0]); th = [j for j in kin(f'B_{s}_Thigh') if j not in kin(f'B_{s}_Calf')]; ca = [j for j in kin(f'B_{s}_Calf') if j not in kin(f'B_{s}_Foot')]; R[m][th] = Ma @ R[m][th]; R[m][ca] = Mb @ R[m][ca]
        R[-1] = R[0]; p = r.fk(R, p[:, 0]); C[n + '|R'], C[n + '|p'] = R, np.where(np.arange(NJ)[None, :, None] == JBO, C[n + '|p'], p); p = C[n + '|p']; X1, _ = toes.soles(g, C, n, s); print('V3', n, s, 'contact', k % N, e % N, 'slides mm', b0, '->', toes.slip(X1, st)[0], '| foot moved forward mm (game)', (-1e3 * D).round().astype(int).tolist(), '| lowest sole mm', round(float(X1[..., 2].min()) * K * 1e3, 1))
# ---- V4
R, p = C['Death|R'].astype(float), C['Death|p'].astype(float); loin = [j for j in range(NJ) if NM[j].startswith('B_LoinB')]; inv = lambda M: M.transpose(0, 2, 1); PV = R[:, 0]; tip = lambda R, p: (np.einsum('nba,njb->nja', PV, p[:, [ix[f'B_LoinB{x}2'] for x in 'LMR']] + np.einsum('njab,b->nja', R[:, [ix[f'B_LoinB{x}2'] for x in 'LMR']], [0., 0, 0]) - p[:, :1]))
low_ = lambda R, p: np.stack([(lambda X: np.einsum('nba,nvb->nva', PV, X - p[:, None, 0])[..., 2].mean(1))(r.skin(R, p, np.flatnonzero(r.W[:, ix[f'B_LoinB{x}2']] > .6))) for x in 'LMR'], 1) * 1e3; b4 = low_(R, p)
for x in 'LMR':
    for j_ in (1, 2):
        j = ix[f'B_LoinB{x}{j_}']; L_ = inv(PV) @ R[:, j]; a, b = Ro.from_matrix(L_[13]), Ro.from_matrix(L_[18]); rv = (a.inv() * b).as_rotvec()
        for k in range(14, 18): w = {14: .10, 15: .27, 16: .50, 17: .76}[k]; R[k, j] = PV[k] @ (a * Ro.from_rotvec(rv * w)).as_matrix()
p1 = r.fk(R, p[:, 0]); p1[:, JBO] = p[:, JBO]; C['Death|R'], C['Death|p'] = R, p1; a4 = low_(R, p1); print('V4 hem below the hips mm (L M R) f12-19 before\n', b4[12:20].round(), '\n after\n', a4[12:20].round())
X = r.skin(R, p1, np.flatnonzero(r.W[:, loin].sum(1) > .5)); print('   hide lowest over the floor mm f12-20', (X[12:21, :, 2].min(1) * 1e3).round())
# ---- V6
R, p = C['Attack|R'].astype(float), C['Attack|p'].astype(float); R0, p0 = R.copy(), p.copy(); Bv, Bf = Mesh.load(P / 'work/boulder.npz').p['Boulder'][:2]; RT = Tree(Bv, tri(Bf))
def sdist(Y): d = RT.near(Y, 9.)[0]; ins = np.zeros(len(Y), bool); m = d < .2; ins[m] = RT.inside(Y[m]); return np.where(ins, -d, d)
BD = np.interp(np.arange(len(R)), [3, 5, 6, 7, 8, 9, 10, 11, 12], [0, 5, 10, 13, 13, 9.5, 5, 1.5, 0]) * float(os.environ.get('BD', .4)); m_ = np.einsum
for b in ('B_Spine', 'B_Spine1'): kk = kin(b); R[:, kk] = m_('nab,njbc->njac', rx(np.radians(BD / 2)), R[:, kk])
hang = [j for j in CHAIN if not NM[j].startswith('B_Loin')]; R[:, hang] = R0[:, hang]      # hair, locks and discs hang as before
p = r.fk(R, p[:, 0]); RZ = {5: -.176, 6: -.080, 7: -.025, 8: .025, 9: .090, 10: .180, 11: .312}; OFF = {7: .125, 8: .085, 9: .040, 10: .008, 11: 0.}; TILT = {7: 16., 8: 12., 9: 7., 10: 3., 11: 0.}; rock = p0[:, JBO].copy()
for k, z in RZ.items(): rock[k, 2] = z
rock[:5, 2] = -.176; y_ = rock[:, 1].copy(); rock[8:12, 1] = [-.762, -.779, -.805, -.812]; p[:, JBO] = rock; vis = C['Attack|vis'].copy(); vis[6] = 1; C['Attack|vis'] = vis
fin = {s: [j for j in kin(f'B_{s}_Hand') if j != ix[f'B_{s}_Hand']] for s in 'LR'}; tgt = {}
for s, q in (('L', 1), ('R', -1)):
    h = ix[f'B_{s}_Hand']; relR = R0[12, JBO].T @ R0[12, h]; relp = R0[12, JBO].T @ (p0[12, h] - p0[12, JBO]); lf = {j: R0[12, r.par[j]].T @ R0[12, j] for j in fin[s]}; T, H = p[:, h].copy(), R[:, h].copy(); own = HV[s]; mid_ = R0[12, h].T @ (p0[12, ix[f'B_{s}_Finger31']] - p0[12, h]) * .8
    def put_(k, T_, H_, R, p, M=None):
        if M is not None: R = Row(k, M); p = Row(k, p[k])
        fo, up = ix[f'B_{s}_Forearm'], ix[f'B_{s}_UpperArm']; A_, B_, _ = swing(R[k], p[k], f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand', T_); a = [j for j in kin(f'B_{s}_UpperArm') if j not in kin(f'B_{s}_Forearm')]; b = [j for j in kin(f'B_{s}_Forearm') if j not in kin(f'B_{s}_Hand')]; R[k][a] = A_ @ R[k][a]; R[k][b] = B_ @ R[k][b]; loc_ = {j: R[k, r.par[j]].T @ R[k, j] for j in fin[s]}; R[k, h] = H_; w = float(np.interp(k, [3, 5, 6, 7], [0, .45, .8, 1]))
        for j in fin[s]: l0, l1 = Ro.from_matrix(loc_[j]), Ro.from_matrix(lf[j]); R[k, j] = R[k, r.par[j]] @ (l0 * Ro.from_rotvec((l0.inv() * l1).as_rotvec() * w)).as_matrix()
    def put_1(Q, pq, k, T_, H_):
        A, B = {k: Q[0]}, {k: pq[0]}; put_(k, T_, H_, A, B, Q[0])
    last = None
    for k in range(7, 12):
        RB = R0[k, JBO]; H_ = RB @ relR; e = unit(H_ @ mid_); ax = np.cross(e, [0, 0, 1.]); H1 = Ro.from_rotvec(unit(ax) * math.radians(TILT[k])).as_matrix() @ H_; T_ = rock[k] + RB @ relp + H_ @ mid_ - H1 @ mid_ + [0, 0, OFF[k]]
        def lay(T_, H_, its=8):                                # against the stone, two or three millimetres into it
            T_ = T_.copy()
            for it in range(its):
                Q, pq = R[k:k + 1].copy(), p[k:k + 1].copy(); Q = np.repeat(Q, 1, 0); put_1(Q, pq, k, T_, H_); pq = r.fk(Q, pq[:, 0]); Xk = r.skin(Q, pq, own)[0]; d = sdist((Xk - rock[k]) @ RB); sd = d.min()
                up_ = max(-.011 - float(Xk[:, 2].min()), 0)       # no finger deeper in the ground than the floor gate allows
                if up_ < .001 and (k > 9 or abs(sd + .003) < .0012): break
                T_ = T_ + np.array([-q, 0, 0]) * (np.clip(sd + .003, -.03, .03) * .9 if k < 10 else 0) + [0, 0, up_]
            return T_, d, sd, Xk, pq
        if k < 10:                                             # the hand rolls and turns until palm and fingers lie on the slanting shoulder of the stone
            best = None; f_ = unit(H1 @ mid_)
            for ro in range(-20, 21, 10):
                for yw in range(-10, 11, 5):
                    H2 = rz(math.radians(yw))[0] @ Ro.from_rotvec(f_ * math.radians(ro)).as_matrix() @ H1; T2, d, sd, *_ = lay(T_ + H1 @ mid_ - H2 @ mid_, H2, 5); c_ = np.sort(np.maximum(d, 0))[:len(d) // 2].mean() + 1.2e-4 * (abs(ro) + abs(yw)) + (0 if last is None else 2.5e-4 * (abs(ro - last[0]) + abs(yw - last[1]))) + 5 * max(abs(sd + .003) - .004, 0)
                    if best is None or c_ < best[0]: best = (c_, H2, T2, ro, yw)
            _, H1, T_, *last = best; print('   roll, turn', last)
        T_, d, sd, Xk, pq = lay(T_, H1)
        T[k], H[k] = T_, H1; print('V6', s, k, 'hand to the stone mm', round(1e3 * sd, 1), 'hand lowest over the floor', round(1e3 * float(Xk[:, 2].min())), 'arm share of its length', round(float(np.linalg.norm(pq[0, h] - pq[0, ix[f'B_{s}_UpperArm']]) / (LEN(f'B_{s}_Forearm') + LEN(f'B_{s}_Hand'))), 3), 'wanted/got mm off', round(1e3 * float(np.linalg.norm(pq[0, h] - T_)), 1))
    for k, w in ((3, .06), (4, .22), (5, .50), (6, .82)): T[k] = p[k, h] + (T[7] - p[7, h]) * w; x = Ro.from_matrix(R[k, h]); H[k] = (x * Ro.from_rotvec((x.inv() * Ro.from_matrix(H[7])).as_rotvec() * w)).as_matrix()
    if s == 'L': T[4] += [.014, 0, 0]; T[5] += [.026, 0, .004]; T[6] += [.006, 0, 0]      # clear of the boot
    for k in range(3, 12): put_(k, T[k], H[k], R, p)
    p = r.fk(R, p[:, 0]); p[:, JBO] = rock
Rt = twists(R.copy()); tw = [ix[f'B_{s}_{x}Twist'] for s in 'LR' for x in ('Forearm', 'UpperArm')]; R[3:12, tw] = Rt[3:12][:, tw]; R[12:] = R0[12:]; R[:3] = R0[:3]; p = r.fk(R, p0[:, 0]); p[:, JBO] = rock; p[12:] = p0[12:]; C['Attack|R'], C['Attack|p'] = R, p; print('V6 rock z f5-13', (rock[5:14, 2] * 1e3).round(), 'steps mm', (np.diff(rock[5:14, 2]) * 1e3).round())
for s in 'LR': print('   wrist', s, 'z', (p[4:14, ix[f'B_{s}_Hand'], 2] * 1e3).round(), 'twist joint change deg at f12', np.degrees(Ro.from_matrix(Rt[12, ix[f'B_{s}_ForearmTwist']].T @ R0[12, ix[f'B_{s}_ForearmTwist']]).magnitude()).round(1), 'back/side', [x.round().astype(int).tolist()[4:13] for x in bend_of(R, s)[:2]])
# ---- free point: the hands' turn after the release (33 degrees from f30 to f31) spread into f30 and f32; f29 and the wrists' path stay
R = C['Attack|R']; an = lambda s: [round(float(np.degrees(Ro.from_matrix(R[k, ix[f'B_{s}_Hand']].T @ R[k + 1, ix[f'B_{s}_Hand']]).magnitude())), 1) for k in range(28, 34)]
for s in 'LR':
    b4_ = an(s); h = kin(f'B_{s}_Hand'); H = R[:, h[0]].copy(); at = lambda a, b, w: (Ro.from_matrix(H[a]) * Ro.from_rotvec((Ro.from_matrix(H[a]).inv() * Ro.from_matrix(H[b])).as_rotvec() * w)).as_matrix()
    for k, N_ in ((30, at(30, 31, .24)), (31, at(31, 30, .10))): R[k, h] = N_ @ H[k].T @ R[k, h]
    print('hand turn per frame f28-34', s, b4_, '->', an(s))
np.savez(P / 'work/fixed/clips0.npz', **C)
