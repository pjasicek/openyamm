"""Step 6: the body of the clips -> work/clips_body.npz (30 fps); sim.py hangs hide, locks, hair and discs. clips.py [names]: only these (the others are read back). Donors by key, work/donor_clips.json."""
import sys, os
from anim import *
from anim import _j
only = [x for x in sys.argv[1:] if x != 'Standing'] or (['Standing'] if len(sys.argv) > 1 else []); CL = {}; OUT = P / 'work/clips_body.npz'; T0 = ('B_Pelvis', 'B_Spine', 'B_Spine1'); W_ = lambda n_: not only or n_ in only
def put(name, R, root, t, RB=None, pb=None, vis=None):
    """chains stiff on their parents until sim.py hangs them; the rock where the clip has it"""
    R = R.copy(); n = len(R)
    for j in CHAIN: R[:, j] = R[:, r.par[j]] @ BR[r.par[j]].T @ BR[j]
    R[:, JBO] = np.eye(3) if RB is None else RB; p = r.fk(R, root); p[:, JBO] = np.array([0, -.62, .02]) if pb is None else pb; CL[name + '|R'], CL[name + '|p'], CL[name + '|s'], CL[name + '|vis'] = R, p, np.asarray(t, float), np.zeros(n) if vis is None else np.asarray(vis, float); return p
LOOSE = np.array([[-8, 10], [0, 12], [6, 18], [11, 22], [16, 25.]]); FLAT = np.array([[-14, -6], [-14, -16], [-12, -16], [-12, -16], [-14, -16.]]); FIST = np.array([[28, 40], [62, 78], [66, 80], [70, 82], [74, 84.]])      # his loose hand; laid flat on the rock; clenched
def mild(R, names, f):
    for x in names: R[:, ix[x]] = f(x) @ R[:, ix[x]]
    return R
# ---- Standing: as on the sprite: legs apart, left foot in front, knees bent, back a little round, head forward, arms hanging well away from the body
n = 91; T_ = 3.; t = np.linspace(0, T_, n); br = np.sin(2 * math.pi * t / T_); sway = np.sin(2 * math.pi * t / T_ - .9); R = np.repeat(BR[None], n, 0)
for x, a in {'B_Pelvis': 5, 'B_Spine': 4, 'B_Spine1': 3, 'B_L_Clavicle': 3, 'B_R_Clavicle': 3, 'B_Neck': 1.5, 'B_Head': 0}.items(): R[:, ix[x]] = rz([math.radians(a)])[0] @ R[:, ix[x]]
R[:, ix['B_Pelvis']] = rx(.03) @ R[:, ix['B_Pelvis']]; R[:, ix['B_Spine']] = rx(.035 + .006 * br) @ R[:, ix['B_Spine']]; R[:, ix['B_Spine1']] = rx(.075 + .016 * br) @ R[:, ix['B_Spine1']]; R[:, ix['B_Neck']] = rx(.10 + .008 * br) @ R[:, ix['B_Neck']]; R[:, ix['B_Head']] = rx(.02 - .004 * br) @ R[:, ix['B_Head']]
for s, k in (('L', 1), ('R', -1)): R[:, ix[f'B_{s}_Clavicle']] = ry(k * (.03 - .030 * br)) @ rx(.075) @ R[:, ix[f'B_{s}_Clavicle']]
root = Bp[0] + np.stack([.004 * sway, .020 + .004 * sway, -.078 - .003 * (1 + br)], 1)
for s, k, dx, dy, yaw in (('L', 1, .226, -.150, 15), ('R', -1, -.168, .130, -16)):
    a = math.radians(yaw); f = np.array([math.sin(a), -math.cos(a), 0]); b_ = Bp[ix[f'B_{s}_Foot']]; f0 = Bp[ix[f'B_{s}_Toe0']] - b_; a0 = math.atan2(f0[0], -f0[1]); M = rz([a - a0])[0]; FOOT[s] = [np.array([dx, b_[1] + dy, b_[2]]), {x: M @ BR[ix[f'B_{s}_{x}']] for x in ('Foot', 'Toe0')}, math.tan(math.radians(abs(yaw) + 4))]
R = plant(R, root); X = r.skin(R[:1], r.fk(R, root)[:1])[0]
for s in 'LR': FOOT[s][0][2] -= X[SOLES[s]][:, 2].min() - .0006
R = plant(R, root); HOFF = {'L': np.array([.268, -.055, -.440]), 'R': np.array([-.272, .010, -.448])}; PO = {'L': [.12, .99, 0], 'R': [-.20, .97, 0]}; DS = {'L': [.70, -.55, .45], 'R': [-.70, -.62, .45]}; BK = {'L': 6, 'R': 6}
def rest(Q, which='LR', cur=LOOSE):
    for s in which: Q = fingers(hand(Q, s, DS[s], BK[s], 0), s, cur)
    return twists(Q)
for s in 'LR': k = 1 if s == 'L' else -1; R = arm(R, root, s, r.fk(R, root)[:, ix[f'B_{s}_UpperArm']] + HOFF[s] + np.outer(br, [.004 * k, 0, .003]), PO[s])
R = rest(R); R = guard(R, root, rest, np.zeros(n), loop=True); put('Standing', R, root, t); R = CL['Standing|R']; R0s, r0s = R[0].copy(), root[0].copy(); H0 = r.fk(R0s[None], r0s[None])[0]; X0s = r.skin(R0s[None], r.fk(R0s[None], r0s[None]))[0]; b = {s: [round(float(x[0])) for x in bend_of(R, s)] for s in 'LR'}
print('Standing: crown', round(float(X0s[:, 2].max()), 3), 'wrist', b, 'hands', [H0[ix[f'B_{s}_Hand']].round(3).tolist() for s in 'LR'], 'feet', [FOOT[s][0].round(3).tolist() for s in 'LR'], 'lowest mm', round(1e3 * float(X0s[SOLID][:, 2].min()), 1)); R = None
if (P / 'scripts/clipkit.py').exists(): exec((P / 'scripts/clipkit.py').read_text())
for c_ in ('attack', 'gaits', 'small', 'death'):
    if (P / f'scripts/clip_{c_}.py').exists(): exec((P / f'scripts/clip_{c_}.py').read_text())
o_ = P / f"work/{os.environ['OUT']}.npz" if os.environ.get('OUT') else OUT
if o_ != OUT: np.savez(o_, **{k: v for k, v in CL.items() if not k.startswith('Standing')})
else:
    import fcntl; lk = open(P / 'work/tmp/clips.lock', 'w'); fcntl.flock(lk, fcntl.LOCK_EX); old = np.load(OUT) if OUT.exists() else None; CL = {**({k: old[k] for k in old.files if k not in CL} if old else {}), **CL}; np.savez(P / 'work/tmp/clips_new.npz', **CL); os.replace(P / 'work/tmp/clips_new.npz', OUT)
print('CLIPS', sorted({k.split('|')[0] for k in CL}))
