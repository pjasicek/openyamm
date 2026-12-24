"""Step 1i: the body of the clips -> work/clips_body.npz (30 fps) and the numbers; cloth.py adds cape and hair. clips.py [names]: only these (the others are read back). Donors by key, work/donor_clips.json."""
import sys, os
from anim import *
only = sys.argv[1:]; CL = {}; OUT = P / 'work/clips_body.npz'; T0 = ('B_Pelvis', 'B_Spine', 'B_Spine1'); W_ = lambda n_: not only or n_ in only
FN = [f'Finger{x}{y}' for x in range(1, 6) for y in (1, 2)]
def put(name, R, root, t): p = r.fk(R, root); CL[name + '|R'], CL[name + '|p'] = R, p; return p
RCURL = np.array([[2, 8], [6, 14], [10, 18], [14, 20], [18, 22.]]); CLAW = np.array([[4, 26], [0, 40], [4, 44], [6, 46], [6, 44.]]); OPEN = np.array([[-10, 2], [-14, 6], [-10, 6], [-10, 8], [-14, 10.]])
# ---- Standing: weight on the right leg, the left foot in front, both arms hanging low and a little away from the body, hands open like claws beside the thighs (as the sprite stands)
n = 91; t = np.linspace(0, 3, n); br = np.sin(2 * math.pi * t / 3); sway = np.sin(2 * math.pi * t / 3 - .7); d_, c_ = don('stand'); R0, rt0, _ = d_.get(c_); R = np.repeat(R0[:1], n, 0)
for x, k in (('B_Pelvis', .7), ('B_Spine', .6), ('B_Spine1', .6), ('B_Neck', .7), ('B_Head', .8), ('B_L_Clavicle', .6), ('B_R_Clavicle', .6)): R[:, ix[x]] = mix(R[:, ix[x]], BR[ix[x]], k)
R[:, ix['B_Pelvis']] = ry(.065) @ R[:, ix['B_Pelvis']]; R[:, ix['B_Spine']] = rx(.005 * br) @ ry(-.012) @ R[:, ix['B_Spine']]; R[:, ix['B_Spine1']] = rx(.015 * br - .02) @ ry(-.046) @ R[:, ix['B_Spine1']]; R[:, ix['B_Neck']] = rx(.006 * br) @ R[:, ix['B_Neck']]; R[:, ix['B_Head']] = rz(-.03) @ ry(.02) @ rx(-.004 * br - .03) @ R[:, ix['B_Head']]
for s, k in (('L', 1), ('R', -1)): R[:, ix[f'B_{s}_Clavicle']] = ry(k * (.01 - .024 * br)) @ R[:, ix[f'B_{s}_Clavicle']]
root = Bp[0] + np.stack([-.024 + .004 * sway, .004 + 0 * t, -.0060 - .0012 * (1 + br)], 1)
for s, k, pos, yaw, kn in (('L', 1, (.112, -.085), 14, .30), ('R', -1, (-.092, .040), -26, .25)):
    a = math.radians(yaw); f = np.array([math.sin(a), -math.cos(a), 0]); FOOT[s] = [np.array([*pos, Bp[ix[f'B_{s}_Foot']][2]]), {'Foot': np.c_[(0, 0, 1), np.cross(f, (0, 0, 1)), f], 'Toe0': np.c_[-f, np.cross(f, (0, 0, 1)), (0, 0, 1)]}, kn]
R = plant(R, root); X = r.skin(R[:1], r.fk(R, root)[:1])[0]
for s in 'LR': FOOT[s][0][2] -= X[SOLE & np.char.endswith(PT, s)][:, 2].min() - .0008
R = plant(R, root); p = r.fk(R, root); off = np.outer(br, [0, 0, .003]) + np.outer(sway, [.003, .002, 0])
TS = {'R': p[:1, ix['B_R_UpperArm']] + [-.112, -.060, -.450] + off, 'L': p[:1, ix['B_L_UpperArm']] + [.135, -.165, -.408] + off * 1.3}; POL = {'R': [-.45, .90, 0], 'L': [.50, .86, 0]}
DS = {'R': [-.80, -.58, .12], 'L': [.78, -.55, .30]}; BK = {'R': 12, 'L': 16}; CU = {'R': RCURL * .3 + CLAW * .7, 'L': RCURL * .3 + CLAW * .7}
def rest(R):
    for s in 'LR': R = hand(R, s, DS[s], BK[s], 0); R = fingers(R, s, CU[s])
    return twists(R)
for s in 'LR': R = arm(R, root, s, TS[s], POL[s])
R = rest(R); R = guard(R, root, rest, np.zeros(n), loop=True); put('Standing', R, root, t); R0s, r0s = R[0].copy(), root[0].copy()
exec((P / 'scripts/clips_set.py').read_text())
if 'CLIP_OUT' in os.environ: np.savez(P / f"work/{os.environ['CLIP_OUT']}.npz", **{k: v for k, v in CL.items() if not k.startswith('Standing')})
else: old = np.load(OUT) if OUT.exists() else None; CL = {**({k: old[k] for k in old.files if k not in CL} if old else {}), **CL}; np.savez(OUT, **CL)
print('CLIPS', sorted({k.split('|')[0] for k in CL}))
