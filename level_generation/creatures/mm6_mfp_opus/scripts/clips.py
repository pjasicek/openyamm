"""Step 2: the body of the clips -> work/clips_body.npz (30 fps) and the numbers; cloth.py adds skirt, braid and earrings. clips.py [names]: only these (the others are read back). Donors by key, work/donor_clips.json.
The knife has its own track: name|KR, name|Kp (world), tucked with the trunk or held by the hand."""
import sys, os
from anim import *
import knife as KN, grip as GR
only = [x for x in sys.argv[1:] if x != "Standing"] or (["Standing"] if len(sys.argv) > 1 else []); CL = {}; OUT = P / 'work/clips_body.npz'; T0 = ('B_Pelvis', 'B_Spine', 'B_Spine1'); W_ = lambda n_: not only or n_ in only
FN = [f'Finger{x}{y}' for x in range(1, 6) for y in (1, 2)]; KR0, Kp0 = KN.place(); JS = ix['B_Spine']
def tucked(R, p): S = R[:, JS] @ BR[JS].T; return S @ KR0, p[:, JS] + np.einsum('nab,b->na', S, Kp0 - Bp[JS])
def put(name, R, root, t, K=None): p = r.fk(R, root); CL[name + '|R'], CL[name + '|p'] = R, p; CL[name + '|KR'], CL[name + '|Kp'] = K or tucked(R, p); return p
SOFT = np.array([[2, 6], [8, 12], [11, 16], [14, 18], [17, 20.]]); OPEN = np.array([[-8, 2], [-8, 4], [-6, 5], [-6, 6], [-8, 8.]])
# ---- Standing: upright, weight on the left leg, her right foot a little in front, arms loose and a little away from the hips
n = 61; T_ = 2.; t = np.linspace(0, T_, n); br = np.sin(2 * math.pi * t / T_); sway = np.sin(2 * math.pi * t / T_ - .7); d_, c_ = don('stand'); R0, rt0, _ = d_.get(c_); R = np.repeat(R0[:1], n, 0)
for x, k in (('B_Pelvis', .7), ('B_Spine', .6), ('B_Spine1', .6), ('B_Neck', .6), ('B_Head', .8), ('B_L_Clavicle', .6), ('B_R_Clavicle', .6)): R[:, ix[x]] = mix(R[:, ix[x]], BR[ix[x]], k)
R[:, ix['B_Pelvis']] = ry(-.045) @ R[:, ix['B_Pelvis']]; R[:, ix['B_Spine']] = rx(.005 * br) @ ry(.010) @ R[:, ix['B_Spine']]; R[:, ix['B_Spine1']] = rx(.012 * br - .035) @ ry(.034) @ R[:, ix['B_Spine1']]; R[:, ix['B_Neck']] = rx(-.030 + .005 * br) @ R[:, ix['B_Neck']]; R[:, ix['B_Head']] = rz(-.02) @ rx(-.030 - .004 * br) @ R[:, ix['B_Head']]
for s, k in (('L', 1), ('R', -1)): R[:, ix[f'B_{s}_Clavicle']] = ry(k * (.008 - .018 * br)) @ R[:, ix[f'B_{s}_Clavicle']]
root = Bp[0] + np.stack([.014 + .003 * sway, .004 + 0 * t, +.0036 - .0010 * (1 + br)], 1)
for s, k, pos, yaw, kn_ in (('L', 1, (.076, .004), 13, .12), ('R', -1, (-.066, -.010), -10, .10)):
    a = math.radians(yaw); f = np.array([math.sin(a), -math.cos(a), 0]); FOOT[s] = [np.array([*pos, Bp[ix[f'B_{s}_Foot']][2]]), {'Foot': np.c_[(0, 0, 1), np.cross(f, (0, 0, 1)), f], 'Toe0': np.c_[-f, np.cross(f, (0, 0, 1)), (0, 0, 1)]}, kn_]
R = plant(R, root); X = r.skin(R[:1], r.fk(R, root)[:1])[0]
for s in 'LR': FOOT[s][0][2] -= X[SOLE & np.char.endswith(PT, s)][:, 2].min() - .0008
R = plant(R, root); p = r.fk(R, root); off = np.outer(br, [0, 0, .002]) + np.outer(sway, [.002, .002, 0])
TS = {'R': p[:1, ix['B_R_UpperArm']] + [-.080, -.066, -.409] + off, 'L': p[:1, ix['B_L_UpperArm']] + [.066, -.050, -.418] + off * 1.3}; POL = {'R': [-.22, .95, 0], 'L': [.20, .96, 0]}
DS = {'R': [-.86, -.50, .05], 'L': [.90, -.40, .10]}; BK = {'R': 6, 'L': 8}; CU = {'R': SOFT, 'L': SOFT}
def rest(R):
    for s in 'LR': R = hand(R, s, DS[s], BK[s], 0); R = fingers(R, s, CU[s])
    return twists(R)
for s in 'LR': R = arm(R, root, s, TS[s], POL[s])
R = rest(R); R = guard(R, root, rest, np.zeros(n), loop=True); put('Standing', R, root, t); R0s, r0s = R[0].copy(), root[0].copy()
exec((P / 'scripts/clips_set.py').read_text())
if 'CLIP_OUT' in os.environ: np.savez(P / f"work/{os.environ['CLIP_OUT']}.npz", **{k: v for k, v in CL.items() if not k.startswith('Standing')})
else: old = np.load(OUT) if OUT.exists() else None; CL = {**({k: old[k] for k in old.files if k not in CL} if old else {}), **CL}; np.savez(OUT, **CL)
print('CLIPS', sorted({k.split('|')[0] for k in CL}))
