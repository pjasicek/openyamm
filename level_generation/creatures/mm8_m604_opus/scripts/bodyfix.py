"""Motion of the body after panel 1 (K7, K9, K10, K12): work/clips_seat.npz -> work/clips.npz. Cloth joints keep their place on their carrier until cloth2.py gives them their motion."""
from anim import *
import os
js, jt = ix['Sword'], ix['Socket_SwordTip']
d = dict(np.load(P / 'work/clips_seat.npz')); loc = r.loc; CL_ = [i for i, n in enumerate(NM) if n.startswith(('B_Mantle', 'B_Collar', 'B_Nape', 'B_Loin'))]
def refk(R, p, js):      # places of these joints and all below them from the turns, cloth excepted
    for i in range(len(NM)):
        if i in js and r.par[i] >= 0 and i not in CL_: p[:, i] = p[:, r.par[i]] + np.einsum('fab,b->fa', R[:, r.par[i]], loc[i])
def turn_all(R, p, b, A):      # joint b and everything below turned by A (one rotation a frame) about the joint
    A = np.broadcast_to(A, (len(R), 3, 3)); k = kin(b); c = p[:, ix[b]].copy(); R[:, k] = A[:, None] @ R[:, k]; p[:, k] = c[:, None] + np.einsum('fab,fkb->fka', A, p[:, k] - c[:, None])
# K7: the foot lands one frame later; the frames before it come down in one curve
R, p = d['Sprint|R'], d['Sprint|p']; n = len(R)
for s, f5 in (('R', 5), ('L', 14)):
    f_ = ix[f'B_{s}_Foot']; T = p[:, f_].copy(); T[f5 - 2] += [0, -.02, .015]; T[f5 - 1] += [0, -.060, .050]; T[f5] += [0, -.085, .030]; tilt = np.zeros(n); tilt[f5 - 1], tilt[f5], tilt[f5 + 1] = 6, 9, 0; k = [f5 - 2, f5 - 1, f5]; Q, q = R.copy(), p.copy()
    pol = p[:, ix[f'B_{s}_Calf']] - p[:, ix[f'B_{s}_Thigh']]; dv = unit(p[:, f_] - p[:, ix[f'B_{s}_Thigh']]); pol = pol - dv * (pol * dv).sum(1)[:, None]; S = p[:, ix[f'B_{s}_Thigh']]; a, b = LEN(f'B_{s}_Calf'), LEN(f'B_{s}_Foot')
    for f in k:
        D = T[f] - S[f]; l = np.linalg.norm(D); print('Sprint', s, f, 'leg', round(l / (a + b), 3)); D /= l; c = (a * a + l * l - b * b) / (2 * a * l); po = unit(pol[f] - D * (pol[f] @ D)); K = S[f] + a * (D * c + po * math.sqrt(max(1 - c * c, 0)))
        def aim(j, old, new): A = Ro.align_vectors([unit(new)], [unit(old)])[0]; ax = np.cross(unit(old), unit(new)); sn = np.linalg.norm(ax); return np.eye(3) if sn < 1e-9 else Ro.from_rotvec(ax / sn * math.atan2(sn, unit(old) @ unit(new))).as_matrix()
        th, ca = ix[f'B_{s}_Thigh'], ix[f'B_{s}_Calf']; R[f, th] = aim(th, p[f, ca] - p[f, th], K - S[f]) @ R[f, th]; R[f, ca] = aim(ca, p[f, f_] - p[f, ca], T[f] - K) @ R[f, ca]; ft = [f_, ix[f'B_{s}_Toe0']]; lat = unit(np.cross([0, 0, 1.], [0, -1., 0])); R[f, ft] = Ro.from_rotvec(lat * -math.radians(tilt[f])).as_matrix() @ R[f, ft]
        kg = ix[f'B_{s}_KneeGuard']; R[f, kg] = mix((R[f, th] @ BR[th].T)[None], (R[f, ca] @ BR[ca].T)[None], .5)[0] @ BR[kg]
    refk(R, p, set(kin(f'B_{s}_Thigh')) - {ix[f'B_{s}_Thigh']})
X = r.skin(R, p); st = 4.4051 / 18
for s in 'RL': v = SOLES[s]; print('Sprint', s, 'lowest mm', (X[:, v, 2].min(1) * 1e3).round().astype(int).tolist(), '\n   toe over the ground m', (p[:, ix[f'B_{s}_Toe0'], 1] - st * np.arange(n)).round(2).tolist())
# the Attack of attack2.py takes the place of the older one (its K10 is no longer needed)
A2 = P / 'work/attack2.npz'
if A2.exists():
    q_ = np.load(A2)
    for k in 'Rps': d['Attack|' + k] = q_['Attack|' + k].copy()
    print('Attack from attack2.py,', len(d['Attack|R']), 'frames')
else:
    # K10: the arm a little ahead before the cut and a little behind after it, the pose of the hit (29.4) as it was
    R, p = d['Attack|R'], d['Attack|p']; n = len(R); f = np.arange(n); ch = ix['B_Spine1']; k = [j for j in kin('B_R_Clavicle')]; A_ = float(os.environ.get('AMP', .17)); u = (f - 29.4) / 2.3; src = np.clip(f - A_ * u * np.exp(.5 - u * u / 2) * (np.abs(f - 29.4) < 7.5), 0, n - 1); rel = R[:, [ch]].transpose(0, 1, 3, 2) @ R[:, k]
    from scipy.spatial.transform import Slerp
    deg = lambda A: np.degrees(np.linalg.norm(Ro.from_matrix(A[1:] @ A[:-1].transpose(0, 2, 1)).as_rotvec(), axis=1)).round(1); tip0 = p[:, jt].copy(); old = deg(R[:, js])
    for i, j in enumerate(k): R[:, j] = R[:, ch] @ Slerp(f, Ro.from_matrix(rel[:, i]))(src).as_matrix()
    refk(R, p, set(k)); print('Attack sword deg a frame', old[22:36].tolist(), '\n     now', deg(R[:, js])[22:36].tolist(), 'most', deg(R[:, js]).max(), 'tip moved mm', (np.linalg.norm(p[:, jt] - tip0, axis=1) * 1e3).round()[22:37].astype(int).tolist(), 'tip m/s', (np.linalg.norm(np.diff(p[:, jt], axis=0), axis=1) * 30).max().round(1))
# K9: heels and the back of the head come to rest on the floor
R, p = d['Death|R'], d['Death|p']; n = len(R); hv = np.isin(BASE, ('Head',)); lo = lambda X, m: X[:, m, 2].min(1)
def settle(b, m, want, ax, share=()):      # each frame turned until its lowest point stands at want (mm)
    fs = sorted(want); G_ = np.radians(np.arange(-26, 26.1, 2.)); Z = []
    for q in G_: R2, p2 = R.copy(), p.copy(); turn_all(R2, p2, b, Ro.from_rotvec(ax * q).as_matrix()); [turn_all(R2, p2, b2, Ro.from_rotvec(ax * q * k2).as_matrix()) for b2, k2 in share]; Z.append(lo(r.skin(R2[fs], p2[fs]), m) * 1e3)
    Z = np.array(Z); a = np.zeros(n)
    for i, f_ in enumerate(fs):
        c = Z[:, i] - want[f_]; z = [G_[j] + (G_[j + 1] - G_[j]) * c[j] / (c[j] - c[j + 1]) for j in range(len(G_) - 1) if c[j] * c[j + 1] <= 0]; a[f_] = min(z, key=abs) if z else G_[np.abs(c).argmin()]
    a[fs[-1]:] = a[fs[-1]]; a = gaussian_filter1d(a, .7, mode='nearest'); a[:fs[0] - 1] = 0; turn_all(R, p, b, Ro.from_rotvec(ax * a[:, None]).as_matrix()); [turn_all(R, p, b2, Ro.from_rotvec(ax * a[:, None] * k2).as_matrix()) for b2, k2 in share]; print('Death', b, 'turned deg', np.degrees(a[fs[0] - 1:]).round(1).tolist())
hd_ = unit((p[-1, ix['B_Head']] - p[-1, ix['B_Neck']]) * [1, 1, 0]); axh = np.cross(hd_, [0, 0, 1.])
settle('B_Neck', hv, {34: 28, 35: 38, 36: 34, 37: 22, 38: 11, 39: 5, 40: 2.5, 41: 2, 42: 2, 43: 2, 44: 2}, axh, (('B_Head', .4),))
for s in 'LR': dn = unit((p[-1, ix[f'B_{s}_Foot']] - p[-1, ix[f'B_{s}_Thigh']]) * [1, 1, 0]); settle(f'B_{s}_Thigh', SOLES[s], {35: 66, 36: 22, 37: 7, 38: 3, 39: 1.5, 40: 1, 41: 1, 42: 1, 43: 1, 44: 1}, np.cross(dn, [0, 0, 1.]))
X = r.skin(R, p); print('arm bands before', [(lo(X, (BASE == 'Armlet') & (np.sign(r.V[:, 0]) == q)) * 1e3).round()[30:].tolist() for q in (1, -1)], 'hands', [(lo(X, (BASE == 'Skin') & (HB[s] > .5)) * 1e3).round()[30:].tolist() for s in 'LR'])
for s, q in (('L', 1), ('R', -1)):      # the wider bands lie on the floor, the hands stay down
    mh = (BASE == 'Skin') & (HB[s] > .5); mb = (BASE == 'Armlet') & (np.sign(r.V[:, 0]) == q); h0, b0 = lo(X, mh) * 1e3, lo(X, mb) * 1e3; dn = unit((p[-1, ix[f'B_{s}_Hand']] - p[-1, ix[f'B_{s}_UpperArm']]) * [1, 1, 0]); ax = np.cross(dn, [0, 0, 1.]); fr = np.flatnonzero(b0 < 1); fr = range(int(fr.min()), n); settle(f'B_{s}_UpperArm', mb, {f_: max(b0[f_], 1.) for f_ in fr}, ax); settle(f'B_{s}_Forearm', mh, {f_: h0[f_] + (3 - h0[f_]) * float(ss(34, 41, f_)) for f_ in fr}, ax)
X = r.skin(R, p); solid = np.isin(BASE, ('Skin', 'Head', 'Belt', 'AnkleRing', 'Armlet')); print('hands', [(lo(X, (BASE == 'Skin') & (HB[s] > .5)) * 1e3).round()[30:].tolist() for s in 'LR']); print('Death lowest mm: head', (lo(X, hv) * 1e3).round()[32:].tolist(), 'soles', [(lo(X, SOLES[s]) * 1e3).round()[32:].tolist() for s in 'LR'], 'all solid', (lo(X, solid) * 1e3).round()[32:].tolist(), 'who', [BASE[solid][x] for x in X[36:, solid, 2].argmin(1)][::2])
d['Dead|R'], d['Dead|p'] = np.repeat(R[-1:], 2, 0), np.repeat(p[-1:], 2, 0)
# K12: the roll of the hand shared in thirds
for c in [x[:-2] for x in d if x.endswith('|R')]:
    R, p = d[c + '|R'], d[c + '|p']
    for s in 'LR':
        a = np.unwrap(np.radians(bend_of(R, s)[2])); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); f_ = ix[f'B_{s}_Forearm']
        for nm, k_ in ((f'B_{s}_ForearmTwist', 1 / 3), (f'B_{s}_ForearmTwist2', 2 / 3)): R[:, ix[nm]] = R[:, f_] @ rx(-k_ * a); p[:, ix[nm]] = p[:, f_] + np.einsum('fab,b->fa', R[:, f_], loc[ix[nm]])
np.savez(P / 'work/clips.npz', **d)
