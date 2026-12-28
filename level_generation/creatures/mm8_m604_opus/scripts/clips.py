"""Step 7: the body of the clips -> work/clips_body.npz (30 fps); cloth.py hangs mantle and loin cloth. clips.py [names]: only these (the others are read back). Donors by key, work/donor_clips.json.
The sword stays in the right hand (but for the fall): the arm is solved from the sword's path, place of the grip and direction of the point."""
import sys, os
from anim import *
import grip as GR, gearlib as SW
only = [x for x in sys.argv[1:] if x != 'Standing'] or (['Standing'] if len(sys.argv) > 1 else []); CL = {}; OUT = P / 'work/clips_body.npz'; T0 = ('B_Pelvis', 'B_Spine', 'B_Spine1'); W_ = lambda n_: not only or n_ in only
FN = [f'Finger{x}{y}' for x in range(1, 6) for y in (1, 2, 3) if (x, y) != (1, 3)]; ih = ix['B_R_Hand']; js, jt = ix['Sword'], ix['Socket_SwordTip']; TIP = SW.TIP; CLOTHJ = [i for i, x in enumerate(NM) if x.startswith(('B_Mantle', 'B_Loin', 'B_Hair', 'B_NapeCloth'))]
SWV = np.vstack([q[0] for q in SW.LO.p.values()])
def put(name, R, root, t, sword=None):
    """sword in the fist (or on its own path: rotations, places), knee guards at half the bend, cloth as it was modelled until cloth.py hangs it"""
    R = R.copy(); R[:, js] = R[:, ih] @ GR.GM if sword is None else sword[0]; R[:, jt] = R[:, js]
    for s in 'LR': i, a, b = ix[f'B_{s}_KneeGuard'], ix[f'B_{s}_Thigh'], ix[f'B_{s}_Calf']; R[:, i] = mix(R[:, a] @ BR[a].T, R[:, b] @ BR[b].T, .5) @ BR[i]
    for j in CLOTHJ: R[:, j] = R[:, r.par[j]] @ BR[r.par[j]].T @ BR[j]
    p = r.fk(R, root)
    if sword is not None: p[:, js] = sword[1]; p[:, jt] = sword[1] + R[:, js] @ TIP
    CL[name + '|R'], CL[name + '|p'], CL[name + '|s'] = R, p, np.asarray(t, float); return p
BL = np.array([[6, 8], [10, 16], [14, 20], [18, 24], [22, 28.]]); OPEN = np.array([[-8, 0], [-8, 2], [-7, 3], [-6, 5], [-7, 7.]])
def dirs(y, x): y = unit(np.asarray(y, float)); x = np.broadcast_to(np.asarray(x, float), y.shape); x = unit(x - y * (x * y).sum(-1, keepdims=True)); return np.stack([x, y, np.cross(x, y)], -1)
def tile3(x, g): n = len(x); return g(np.concatenate([x[:-1], x[:-1], x]))[n - 1:2 * n - 1]
RC, RW = 20., 60.          # rest: palm to the body; the forearm turns 80 degrees palm up, 40 palm down before it costs
def arm_for(R, root, kp, ky, edge, we, loop=False, NR=30, NS=36, side=20., wide=0., wz=None, inn=.05, grade=1., pole=None, wpole=0.):
    """right arm for the sword: the turn of the hand about the grip and the place of the elbow are chosen together, frame by frame, by a shortest path: small wrist angles, the edge where it should look, the elbow outside the body"""
    n = len(R); p = r.fk(R, root); S = p[:, ix['B_R_UpperArm']]; La, Lb = LEN('B_R_Forearm'), LEN('B_R_Hand'); C1 = R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T; f_ = ix['B_R_Forearm']; g0 = BR[f_].T @ BR[ih][:, 2]; g0[0] = 0; g0 /= np.linalg.norm(g0); C, HOs, PLs = np.zeros((n, NR, NS)), np.zeros((n, NR, 3, 3)), np.zeros((n, NR, NS, 3)); X0 = dirs(ky, edge)
    for i in range(NR):
        a = 2 * math.pi * i / NR; HO = X0 @ ry([a])[0] @ GR.GM.T; HT = kp - np.einsum('nab,b->na', HO, GR.Gp); d = HT - S; l = np.linalg.norm(d, axis=1); d = d / l[:, None]; far = np.maximum(l - (La + Lb) * .985, 0); l2 = np.minimum(l, (La + Lb) * .985); c = np.clip((La * La + l2 * l2 - Lb * Lb) / (2 * La * l2), -1, 1); u = unit(np.cross(d, [0, 0, 1.])); v = np.cross(d, u); HOs[:, i] = HO; eh, m = -HO[:, :, 0], HO[:, :, 2]
        for k in range(NS):
            q = 2 * math.pi * k / NS; pl = u * math.cos(q) + v * math.sin(q); U = d * c[:, None] + pl * np.sqrt(1 - c * c)[:, None]; e = unit(d * l2[:, None] - U * La); h = unit(np.cross(d, pl)); y = unit(h - e * (h * e).sum(1)[:, None]); Rf = np.stack([-e, y, np.cross(-e, y)], -1); mf = unit(m - e * (m * e).sum(1)[:, None]); yf = np.cross(mf, e); G = Rf @ g0
            bk = np.degrees(np.arctan2(-(eh * mf).sum(1), (eh * e).sum(1))); sd = np.degrees(np.arcsin(np.clip((eh * yf).sum(1), -1, 1))); ro = np.degrees(np.arctan2((np.cross(G, mf) * e).sum(1), (G * mf).sum(1))); X_ = np.einsum('nba,nb->na', C1, U * La); PLs[:, i, k] = pl
            C[:, i, k] = (bk / 32) ** 4 + 1.6 * (sd / side) ** 4 + .25 * (bk / 32) ** 2 + .35 * (sd / side) ** 2 + 2.0 * (np.maximum(np.abs(ro - RC) - RW, 0) / 28) ** 2 + np.maximum(X_[:, 0] + inn, 0) * 40 + np.maximum(-X_[:, 1] - .30, 0) * 10 + we * 2.2 * (1 - math.cos(a)) + (0 if wz is None else np.maximum(U[:, 2] * La - wz, 0) * 60) + far * 200 + wide * np.maximum(-X_[:, 0] - .07, 0) + (wpole * (1 - (pl * pole).sum(1)) if pole is not None else 0)
    A = np.abs((np.arange(NR)[:, None] - np.arange(NR)[None] + NR // 2) % NR - NR // 2) * 360 / NR; B = np.abs((np.arange(NS)[:, None] - np.arange(NS)[None] + NS // 2) % NS - NS // 2) * 360 / NS; J = C[0].copy(); bt = []
    if loop: s0 = np.unravel_index(C.mean(0).argmin(), C[0].shape); J = J + 1e3; J[s0] = C[0][s0]
    TA, TB = grade * (A / 30) ** 2, grade * (B / 26) ** 2
    for f in range(1, n): G1 = J[:, None, :] + TA[:, :, None]; k1 = G1.argmin(0); J1 = np.take_along_axis(G1, k1[None], 0)[0]; G2 = J1[:, :, None] + TB[None]; k2 = G2.argmin(1); J2 = np.take_along_axis(G2, k2[:, None], 1)[:, 0]; bt.append((k1, k2)); J = J2 + C[f]
    e_ = s0 if loop else np.unravel_index(J.argmin(), J.shape); path = [tuple(int(x) for x in e_)]
    for k1, k2 in bt[::-1]: i, k = path[-1]; k0 = int(k2[i, k]); path.append((int(k1[i, k0]), k0))
    path = np.array(path[::-1]); I = np.arange(n); return HOs[I, path[:, 0]], PLs[I, path[:, 0], path[:, 1]]
def blade(R, root, kp, ky, edge, we=.3, loop=False, sm=1., psm=1.6, keep=None, rounds=10, gap=(.008, .005), quiet=False, **k):
    """the right arm and the closed fist from the sword's path; hand and forearm keep off the body, the path gives way. keep (n): share of the standing pose at the ends"""
    n = len(R); kp, ky, edge = (np.broadcast_to(np.asarray(x, float), (n, 3)).copy() for x in (kp, ky, edge)); we = np.broadcast_to(we, n); G = (lambda x, s: tile3(x, lambda q: gaussian_filter1d(q, s, axis=0))) if loop else (lambda x, s: gaussian_filter1d(x, s, axis=0, mode='nearest')); GR_ = (lambda x, s: tile3(x, lambda q: smoothR(q, s))) if loop else smoothR; dh = df = np.zeros(n)
    for it in range(rounds):
        HO, pl = arm_for(R, root, kp, ky, edge, we, loop, **k); HO = GR_(HO, sm); pl = unit(G(pl, psm)); HT = kp - np.einsum('nab,b->na', HO, GR.Gp); Q = arm(R.copy(), root, 'R', HT, pl); Q[:, ih] = HO; GR.fist(fingers(Q, 'R', 0), np.ones(n))
        if keep is not None:
            for j_ in kin('B_R_UpperArm'): Q[:, j_] = mix(Q[:, j_], R0s[j_], keep)
        Q = twists(Q)
        if it == rounds - 1: break
        dh, nh = depth(Q, root, 'R', HV['R'], CORE, gap[0]); df, nf = depth(Q, root, 'R', FORE['R'], CORE, gap[1]); w = 1 if keep is None else (keep < .5)
        if max((dh * w).max(), (df * w).max()) < .001: break
        kp = kp + G((nh * dh[:, None] + nf * df[:, None]) * np.reshape(w * np.ones(n), (n, 1)), 1.5) * 1.5
    if not quiet: b = bend_of(Q, 'R'); print('   sword arm: short of clear mm hand', round(1e3 * float(dh.max()), 1), 'forearm', round(1e3 * float(df.max()), 1), 'after', it + 1, 'rounds; wrist back', b[0].min().round(), b[0].max().round(), 'side', b[1].min().round(), b[1].max().round(), 'roll', b[2].min().round(), b[2].max().round())
    return Q
# ---- Standing, as on the sprite: right leg in front, knees bent, trunk and head carried forward, sword low across in front, left hand hanging forward
n = 91; T_ = 3.; t = np.linspace(0, T_, n); br = np.sin(2 * math.pi * t / T_); sway = np.sin(2 * math.pi * t / T_ - .9); R = np.repeat(BR[None], n, 0); LE = dict(B_Pelvis=8, B_Spine=16, B_Spine1=21, B_Neck=11, B_Head=2); TU = dict(B_Pelvis=6, B_Spine=4, B_Spine1=2, B_Neck=1, B_Head=0)
for x, a in LE.items():
    for y in [x] + ([f'B_{s}_Clavicle' for s in 'LR'] if x == 'B_Spine1' else []): k = {'B_Spine': .3, 'B_Spine1': 1., 'B_Neck': .7, 'B_Head': -.3}.get(x, 0); R[:, ix[y]] = rz([math.radians(TU[x])])[0] @ rx(np.radians(a - .9 * k * br)) @ R[:, ix[y]]
for s, k in (('L', 1), ('R', -1)): R[:, ix[f'B_{s}_Clavicle']] = rz([math.radians(-k * 9)])[0] @ ry(k * (.05 - .020 * br)) @ R[:, ix[f'B_{s}_Clavicle']]
root = Bp[0] + np.stack([-.004 + .004 * sway, .040 + .003 * sway, -.128 - .0014 * (1 + br)], 1)
for s, k, dx, dy, yaw in (('L', 1, .175, .175, 14), ('R', -1, -.185, -.150, -10)):
    a = math.radians(yaw); f = np.array([math.sin(a), -math.cos(a), 0]); b_ = Bp[ix[f'B_{s}_Foot']]; FOOT[s] = [np.array([dx, dy, b_[2]]), {'Foot': np.c_[(0, 0, 1), np.cross(f, (0, 0, 1)), f], 'Toe0': np.c_[-f, np.cross(f, (0, 0, 1)), (0, 0, 1)]}, math.tan(math.radians(abs(yaw) - 3))]
R = plant(R, root); X = r.skin(R[:1], r.fk(R, root)[:1])[0]
for s in 'LR': FOOT[s][0][2] -= X[SOLES[s]][:, 2].min() - .0008
R = plant(R, root); p = r.fk(R, root); q = p[0]
KS = dict(p=np.array([-.455, -.520, .985]), y=np.array([.649, -.593, .477]), x=np.array([.2, -.5, -.8])); LS = np.array([.455, -.330, .945]); PLs_ = [.45, .85, -.1]; DS = {'L': [.75, -.62, .10]}; BK = {'L': 4}; CU = {'L': BL}
off = np.outer(br, [0, -.002, .005]) + np.outer(sway, [.003, .002, 0]); R = arm(R, root, 'L', LS + off, PLs_)
def restL(R): R = hand(R, 'L', DS['L'], BK['L'], 0); return twists(fingers(R, 'L', CU['L']))
ky = unit(KS['y'] + np.outer(br, [0, 0, .012]) + np.outer(sway, [.010, 0, 0])); R = blade(restL(R), root, KS['p'] + off, ky, KS['x'], .3, loop=True); R = guard(R, root, restL, np.zeros(n), loop=True, sides='L'); put('Standing', R, root, t); R = CL['Standing|R']; R0s, r0s = R[0].copy(), root[0].copy(); R = None; Q0 = r.fk(R0s[None], r0s[None])[0]
exec((P / 'scripts/clipkit.py').read_text())
report('Standing', CL['Standing|R'], np.array(CL['Standing|p'])[:, 0], t); K0 = (CL['Standing|R'][0, js], CL['Standing|p'][0, js]); print('   sword tip', (K0[1] + K0[0] @ TIP).round(3), 'joints', {k: Q0[ix[k]].round(3).tolist() for k in ('B_R_UpperArm', 'B_L_UpperArm', 'B_R_Calf', 'B_L_Calf', 'B_R_Foot', 'B_L_Foot', 'B_R_Hand', 'B_L_Hand')}, 'crown', round(float(r.skin(CL['Standing|R'][:1], CL['Standing|p'][:1])[0][:, 2].max()), 3))
for c_ in ('gaits', 'attack', 'small', 'death'):
    if (P / f'scripts/clip_{c_}.py').exists(): exec((P / f'scripts/clip_{c_}.py').read_text())
if 'OUT' in os.environ: np.savez(P / f"work/{os.environ['OUT']}.npz", **CL)
else: old = np.load(OUT) if OUT.exists() else None; CL = {**({k: old[k] for k in old.files if k not in CL} if old else {}), **CL}; np.savez(OUT, **CL)
print('CLIPS', sorted({k.split('|')[0] for k in CL}))
