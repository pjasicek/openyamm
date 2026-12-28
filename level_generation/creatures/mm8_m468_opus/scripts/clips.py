"""Step 6: the clips -> work/clips.npz (30 fps, world matrices of every joint). clips.py [names]: only these, the others are read back. Donors by key from work/donor_clips.json (not in git).
Everything starts from Standing, which is fitted to the sprite's standing frame joint by joint."""
import sys, os
from anim import *
only = [x for x in sys.argv[1:] if x != 'Standing'] or (['Standing'] if len(sys.argv) > 1 else []); CL = {}; OUT = P / 'work/clips.npz'; W_ = lambda n_: not only or n_ in only
T0 = ('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2'); NECK = ('B_Neck', 'B_Neck1'); FN = [f'Finger{x}{y}' for x in range(1, 6) for y in (1, 2, 3) if not (x == 1 and y == 3)]; ONE = lambda n: np.ones(n); LEG = ('Thigh', 'Calf', 'Foot', 'Toe')
HANG = [i for i, x in enumerate(NM) if x.startswith(('B_Vest', 'B_Flap')) or '_Web' in x]; JAW = ix['B_Jaw']
def follow(R):
    """vest, webbing and jaw as modelled on what carries them"""
    for j in HANG + [JAW]: R[:, j] = R[:, r.par[j]] @ BR[r.par[j]].T @ BR[j]
    return R
import hang
def put(name, R, root, t, jaw=None, keep=None):
    """jaw: degrees opened further (+) or closed (-) per frame; hang.py lets vest and webbing swing"""
    R = follow(R.copy()); LOOP = name in ('Standing', 'Walk2', 'Jog', 'Sprint')
    if jaw is not None: R[:, JAW] = R[:, ix['B_Head']] @ BR[ix['B_Head']].T @ rx(np.radians(jaw)) @ BR[JAW]
    R = hang.swing(name, R, root, np.asarray(t, float), LOOP)
    if not LOOP and name != 'Death':                          # vest and webbing have come to rest when Standing takes over
        t_ = np.asarray(t, float); w_ = ss(t_[-1] - .30, t_[-1], t_)
        for i in hang.LEN_:
            a = R[:, r.par[i]] @ CL['Standing|R'][0, r.par[i]].T @ CL['Standing|R'][0, i]; R[:, i] = mix(R[:, i], CL['Standing|R'][0, i], w_) if len(w_) else a
    if not LOOP:                                              # the smoothing of the keys left the first and last frame up to 4 cm beside the stand: what is missing is added there and runs out over a tenth of a second
        t_ = np.asarray(t, float); S_ = CL['Standing|R'][0]
        for f_, w_ in [(0, 1 - ss(0, .12, t_))] + ([(-1, ss(t_[-1] - .14, t_[-1], t_))] if name != 'Death' else []):
            for j in range(len(NM)): R[:, j] = Ro.from_rotvec(np.outer(w_, Ro.from_matrix(S_[j] @ R[f_, j].T).as_rotvec())).as_matrix() @ R[:, j]
    if not LOOP and name != 'Death' and not os.environ.get('FAST'):      # the way back into the stand led a front piece through a loop again (panel round 2, point 11); first and last frame stay the stand
        Q_ = R.copy()
        for i in [i for i in hang.VJ if NM[i][2] == 'F']: u, _, v = np.linalg.svd(gaussian_filter1d(R[:, 0].transpose(0, 2, 1) @ R[:, i], 1.6, axis=0, mode='nearest')); Q_[:, i] = R[:, 0] @ (u @ v)
        Q_ = hang.push_out(Q_, root, False, 'Flap', 1.8)[0]; e_ = np.minimum(np.arange(len(R)), np.arange(len(R))[::-1]) >= 1; R[e_] = Q_[e_]
    p = r.fk(R, root); CL[name + '|R'], CL[name + '|p'], CL[name + '|s'] = R, p, np.asarray(t, float); return p
# ---- Standing, from the sprite's frame STa: joints read off the front and side pictures (px, 8.735 mm each); x = his left, y = back, metres
PX = .008735; at = lambda fx, sx, row: np.array([(fx - 59.5) * PX, (30 - sx) * PX, (187 - row) * PX]); NAT = dict(C7=at(59.5, 38, 29), Head=at(59, 55, 19.8), RSh=at(34, 39, 35), REl=at(25, 41, 64), RWr=at(29, 68, 86), LSh=at(85, 39, 35), LEl=at(98, 50, 62), LWr=at(97, 60, 87), Hip=at(59.5, 24, 97), RKn=at(42, 64, 136), RAn=at(42, 46, 176), LKn=at(77, 50, 145), LAn=at(79, 10, 174))
from scipy.optimize import least_squares
def pose(a):
    """one frame from bends: pelvis, three of the back, two of the neck (absolute degrees forward)"""
    R = BR.copy()[None]; ab = dict(zip(T0 + NECK, a[:6]))
    for j in kin('B_Pelvis'):
        n_ = NM[j]; k = n_ if n_ in ab else ('B_Spine2' if 'Clavicle' in n_ else None)
        if k: R[:, j] = rx(math.radians(ab[k])) @ BR[j]
    R[:, ix['B_Head']] = rx(math.radians(a[6])) @ BR[ix['B_Head']]; return R
def miss(a):
    R = pose(np.r_[a[:6], HEADP]); root = np.array([[0, a[6], a[7]]]); p = r.fk(R, root)[0]; hp = (p[ix['B_L_Thigh']] + p[ix['B_R_Thigh']]) / 2; e = [(p[ix['B_Neck']] - NAT['C7'])[1:] * 60, (p[ix['B_Head']] - NAT['Head'])[1:] * 60, (hp - NAT['Hip'])[1:] * 60, np.diff(a[:4]) * .012, [a[0] * .01], [(a[5] - a[4]) * .01]]; return np.concatenate(e)
HEADP = 3.; so = least_squares(miss, [5, 12, 25, 40, 70, 70, .05, .80]); a0 = np.r_[so.x[:6], HEADP]; print('Standing: pelvis, spine, spine1, spine2, neck, neck1, head bent forward', a0.round(1), 'root', so.x[6:].round(3), 'left over', np.abs(so.fun[:6] / 60 * 1e3).round(1), 'mm')
n = 91; T_ = 3.; t = np.linspace(0, T_, n); br = np.sin(2 * math.pi * t / T_); sway = np.sin(2 * math.pi * t / T_ - .9); R = np.repeat(pose(a0), n, 0); root = np.repeat([[0, so.x[6], so.x[7]]], n, 0) + np.stack([.004 * sway, .003 * sway, -.0016 * (1 + br)], 1)
for x, k in (('B_Spine1', .010), ('B_Spine2', .016), ('B_Neck', .010), ('B_Neck1', .004)): R[:, ix[x]] = rx(-k * br) @ R[:, ix[x]]
SHR = json.loads((P / 'scripts/pose.json').read_text())
for s, k in (('L', 1), ('R', -1)): f_, u_ = SHR['clav'][s]; q = R[:, ix['B_Spine2']] @ BR[ix['B_Spine2']].T; ax = q @ np.array([0, 0, 1.]); ay = q @ np.array([0, -1., 0]); M = Ro.from_rotvec(ax * (-k * math.radians(f_))).as_matrix() @ Ro.from_rotvec(ay * (k * (math.radians(u_) + .012 * br)[:, None] if np.ndim(br) else 0)).as_matrix(); R[:, ix[f'B_{s}_Clavicle']] = M @ R[:, ix[f'B_{s}_Clavicle']]
for s, k in (('L', 1), ('R', -1)):
    q = SHR['foot'][s]; a = math.radians(q['yaw']); f = np.array([math.sin(a), -math.cos(a), 0]); pt = math.radians(q['heel']); sd = np.cross(f, [0, 0, 1.]); M = Ro.from_rotvec(sd * -pt).as_matrix(); FOOT[s] = [np.array([*q['at'], .10]), {'Foot': M @ np.c_[(0, 0, 1), np.cross(f, (0, 0, 1)), f], 'Toe0': np.c_[-f, np.cross(f, (0, 0, 1)), (0, 0, 1)]}, math.tan(math.radians(q['knee']))]
R = plant(R, root); X = r.skin(R[:1], r.fk(R, root)[:1])[0]
for s in 'LR': FOOT[s][0][2] -= X[SOLES[s]][:, 2].min() - .0008
R = plant(R, root)
BL = {s: np.array(SHR['curl'][s], float) for s in 'LR'}; OPEN = np.array([[-10, 0], [-14, 0], [-14, 0], [-14, 0], [-14, 0.]]); CLAW = np.array([[4, 8], [-6, 26], [-6, 28], [-6, 28], [-4, 30.]])
DS = {s: np.array(SHR['dors'][s], float) for s in 'LR'}; BK = SHR['back']; CU = BL; HS = {s: np.array(SHR['hand'][s]) for s in 'LR'}; PLs_ = {s: np.array(SHR['pole'][s], float) for s in 'LR'}; SPR_ = {s: {int(k): v for k, v in SHR['spread'][s].items()} for s in 'LR'}
def rest_hand(R, s): return fingers(hand(R, s, DS[s], BK[s], 0), s, CU[s], SPR_[s])
for s, k in (('L', 1), ('R', -1)): R = arm(R, root, s, HS[s] + np.outer(br, [0, -.002, .004]) + np.outer(sway, [.003, .001, 0]), PLs_[s])
def restall(R):
    for s in 'LR': R = rest_hand(R, s)
    return twists(R)
R = guard(restall(R), root, restall, np.zeros(n), loop=True); JW = SHR['jaw']; put('Standing', R, root, t, jaw=JW + 1.2 * br); R0s, r0s = follow(R[:1].copy())[0], root[0].copy(); p = r.fk(R0s[None], r0s[None])[0]; X = r.skin(R0s[None], p[None])[0]
if not only or 'Standing' in only:
    print('   native minus ours, mm:', {k: ((NAT[k] - p[ix[j]]) * 1e3).round().astype(int).tolist() for k, j in dict(C7='B_Neck', Head='B_Head', RSh='B_R_UpperArm', REl='B_R_Forearm', RWr='B_R_Hand', LSh='B_L_UpperArm', LEl='B_L_Forearm', LWr='B_L_Hand', RKn='B_R_Calf', RAn='B_R_Foot', LKn='B_L_Calf', LAn='B_L_Foot').items()}); print('   crown', X[:, 2].max().round(4), 'finger tips', {s: X[HV[s]][:, 2].min().round(3) for s in 'LR'}, 'knees', {s: [float(np.round(x[0], 1)) for x in knee_dir(p[None], s, R0s[None])] for s in 'LR'}, 'wrists', {s: [round(float(x[0])) for x in bend_of(R0s[None], s)] for s in 'LR'}, flush=True)
exec((P / 'scripts/clipkit.py').read_text())
for c_ in ('gaits', 'attack', 'cast', 'small', 'death'):
    if (P / f'scripts/clip_{c_}.py').exists(): exec((P / f'scripts/clip_{c_}.py').read_text())
if 'CLIP_OUT' in os.environ: np.savez(P / f"work/{os.environ['CLIP_OUT']}.npz", **CL)
else: old = np.load(OUT) if OUT.exists() else None; CL = {**({k: old[k] for k in old.files if k not in CL} if old else {}), **CL}; np.savez(OUT, **CL)
print('CLIPS', sorted({k.split('|')[0] for k in CL}))
