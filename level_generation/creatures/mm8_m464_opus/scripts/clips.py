"""Step 1i: the clips -> work/clips.npz (30 fps) and the numbers. clips.py [names]: only these (the others are read back)."""
import sys, os
from anim import *
only = sys.argv[1:]; CL = {}; INFO = {}; OUT = P / 'work/clips.npz'; T0 = ('B_Pelvis', 'B_Spine', 'B_Spine1')
def put(name, R, root, t): p = r.fk(R, root); CL[name + '|R'], CL[name + '|p'] = R, p; return p
# ---- Standing: weight on the left leg, left hand on the hip, right arm loose (as the sprite stands); KIRA's stand mirrored, trunk and arms set for this body
n = 91; t = np.linspace(0, 3, n); br = np.sin(2 * math.pi * t / 3); sway = np.sin(2 * math.pi * t / 3 - .7); R0, rt0, _ = don('KIRA').get('stand', mirror=True); R = np.repeat(R0[:1], n, 0)
for x, k in (('B_Pelvis', .8), ('B_Spine', .65), ('B_Spine1', .65), ('B_Neck', .7), ('B_Head', .8), ('B_L_Clavicle', .7), ('B_R_Clavicle', .7)): R[:, ix[x]] = mix(R[:, ix[x]], BR[ix[x]], k)
R[:, ix['B_Pelvis']] = ry(-.075) @ R[:, ix['B_Pelvis']]; R[:, ix['B_Spine']] = rx(.005 * br) @ ry(.012) @ R[:, ix['B_Spine']]; R[:, ix['B_Spine1']] = rx(.016 * br - .01) @ ry(.055) @ R[:, ix['B_Spine1']]; R[:, ix['B_Neck']] = rx(.006 * br) @ R[:, ix['B_Neck']]; R[:, ix['B_Head']] = rz(.05) @ ry(-.03) @ rx(-.004 * br) @ R[:, ix['B_Head']]
for s, k in (('L', 1), ('R', -1)): R[:, ix[f'B_{s}_Clavicle']] = ry(k * (.02 - .028 * br)) @ R[:, ix[f'B_{s}_Clavicle']]
root = Bp[0] + np.stack([.026 + .004 * sway, .004 + 0 * t, -.0035 - .0012 * (1 + br)], 1)
for s, k, pos, yaw, kn in (('L', 1, (.082, .030), 12, .25), ('R', -1, (-.135, -.055), -24, .42)):
    a = math.radians(yaw); f = np.array([math.sin(a), -math.cos(a), 0]); FOOT[s] = [np.array([*pos, Bp[ix[f'B_{s}_Foot']][2]]), {'Foot': np.c_[(0, 0, 1), np.cross(f, (0, 0, 1)), f], 'Toe0': np.c_[-f, np.cross(f, (0, 0, 1)), (0, 0, 1)]}, kn]
R = plant(R, root); X = r.skin(R[:1], r.fk(R, root)[:1])[0]
for s in 'LR': FOOT[s][0][2] -= X[SOLE & (PT != 'x') & np.char.endswith(PT, s)][:, 2].min() - .0008
R = plant(R, root)
# the hand on the hip: laid on the side of the waistband, found on the mesh; it rides on the pelvis
j = ix['B_Pelvis']; HIPE = unit(np.array([.02, -.80, -.60])); HIPM = np.array([-1., .10, -.05]); CF = P / 'work/hip.json'
def hip_arm(R, root, off, curl, e=HIPE, m=HIPM, th=0.):
    Q = R[:, j] @ R0s[j].T; H = np.einsum('nab,b->na', Q, off - r0s) + root; R = arm(R, root, 'L', H, [.72, .70, .1]); R = set_hand(R, 'L', Q @ unit(e), Q @ m); R = fingers(R, 'L', np.asarray(curl)); a_, b_ = ix['B_L_Finger11'], ix['B_L_Finger12']; k_ = R[:, a_].transpose(0, 2, 1) @ R[:, b_]; R[:, a_] = R[:, a_] @ rz(math.radians(th)); R[:, b_] = R[:, a_] @ k_; return R
R0s, r0s = R[0].copy(), root[0].copy()
def hip_solve():
    """slides the hand in from the side until the palm lies on the waistband, then closes each finger until it touches"""
    q = R[:1].copy(); rt_ = root[:1]; best = np.array([.21, -.005, 1.075]); base = np.array([[0, 0], [-14, -10], [-16, -10], [-18, -10], [-20, -10.]]); X = r.skin(q, r.fk(q, rt_))[0]; T = Tree(X, TORSO)
    def dist(off, curl, e, m, sel, th=0.): a = hip_arm(q.copy(), rt_, off, curl, e, m, th); Y = r.skin(twists(a), r.fk(a, rt_), sel)[0]; return T.signed(Y)
    fw = np.array([r.W[HV['L']][:, ix[f'B_L_Finger{k}1']] + r.W[HV['L']][:, ix[f'B_L_Finger{k}2']] for k in range(1, 6)]).T; palm = HV['L'][fw.sum(1) < .3]; cand = []; tips = HV['L'][fw[:, 1:].sum(1) > .6]
    for yaw in (-34, -22, -10, 0, 12):                                   # turn of the palm to follow the side of the waist
        for tip in (-12, 0, 12):
            Q = Ro.from_euler('zy', [yaw, tip], degrees=True).as_matrix(); e, m = Q @ HIPE, Q @ HIPM; off = best.copy()
            for _ in range(12): off[0] -= dist(off, base, e, m, palm).min() - .0008
            d = dist(off, base, e, m, palm); wb = bend_of(hip_arm(q.copy(), rt_, off, base, e, m), 'L'); cand.append((.002 * max(0, float(wb[0][0]) - 34) + .001 * max(0, abs(float(wb[1][0])) - 16) + np.sort(d)[:30].mean() + .35 * np.clip(dist(off, base, e, m, tips), 0, 1).mean() + (.03 if dist(off, base, e, m, tips).min() < -.012 else 0), yaw, tip, off, e, m))
    PIN = (-10, -12); print('candidates', sorted((round(float(x[0]), 4), x[1], x[2]) for x in cand)[:6]); c = next(x for x in cand if x[1:3] == PIN);      # the pose the lead accepted at STOP A
    off, e, m = c[3:]; curl = base.copy()
    for k in range(5):
        sel = HV['L'][fw[:, k] > .4]; g = [(a, b) for a in range(-36, 61, 4) for b in range(-20, 61, 8)]; v = []
        for a, b in g: cc = curl.copy(); cc[k] = a, b; d = dist(off, cc, e, m, sel); v.append((1e3 if d.min() < .0004 else 0) + 1000 * np.sort(d)[: len(d) // 2].mean() + .02 * abs(b - 12) + (3 if abs(a) > 35 else 0) + (50 if k == 0 and (a > 24 or b > 30) else 0) + (9 if b < 0 else 0) + (0 if k < 2 else .10 * abs(a - curl[k - 1][0]) + .06 * abs(b - curl[k - 1][1])) + (20 if k and (a > 40 or b > 42) else 0) + (.12 * abs(a - 8) if k == 1 else 0))
        curl[k] = g[int(np.argmin(v))]
    sel = HV['L'][fw[:, 0] > .3]; v = []
    for th in range(-60, 61, 10):
        for a in range(-50, 31, 10):
            for b in (0, 15, 30): cc = curl.copy(); cc[0] = a, b; d = dist(off, cc, e, m, sel, th); v.append((1000 * max(0, .0006 - d.min()) * 30 + 1000 * np.sort(d)[: len(d) // 3].mean() + .16 * abs(th) + .03 * abs(a) + .4 * max(0, -a - 10), th, a, b, round(1000 * float(d.min()), 1)))
    print(sorted(v)[:4]); v = min(v); th = float(v[1]); curl[0] = v[2:4]; print('thumb', v)
    off[0] += .0016; print('hip hand', c[:3], off.round(3), curl.tolist()); CF.write_text(json.dumps(dict(off=off.tolist(), e=e.tolist(), m=m.tolist(), curl=curl.tolist(), th=th)))
if not CF.exists() or 'hip' in only: hip_solve()
HP = json.loads(CF.read_text()); HP = {k: np.array(v) for k, v in HP.items()}; hipL = lambda R, root: hip_arm(R, root, HP['off'], HP['curl'], HP['e'], HP['m'], float(HP['th']))
RD = np.array([-.80, -.55, .10]); RCURL = np.array([[4, 6], [4, 6], [8, 8], [12, 10], [15, 12.]])
def clear_right(R, root):
    """the hanging hand: out from the thigh until it is free by 6 mm"""
    o = np.zeros(3)
    for _ in range(14):
        Q = R[:1].copy(); Q = twists(restR(arm(Q, root[:1], 'R', T_R[:1] + o, [-.45, .9, 0]))); dd, nn = depth(Q, root[:1], 'R', HV['R'], CORE, .008)
        if dd[0] < .0004: break
        o += np.array([-1, -.15, 0]) * dd[0] * .8
    print('right hand moved out mm', (o * 1000).round(1)); return o
def restR(R): R = hand(R, 'R', RD, 4, 3); return fingers(R, 'R', RCURL)
p = r.fk(R, root); Sh = p[:, ix['B_R_UpperArm']]; T_R = Sh + np.array([-.105, -.055, -.462]) + np.outer(br, [0, 0, .002]) + np.outer(sway, [.003, .002, 0]); T_R = T_R + clear_right(R, root); R = arm(R, root, 'R', T_R, [-.45, .9, 0]); R = restR(R); R = hipL(R, root); R = twists(R); put('Standing', R, root, t); R0s, r0s = R[0].copy(), root[0].copy()
print('Standing hip hand (back, side, roll):', [np.round(x[0], 1) for x in bend_of(R, 'L')], 'R', [np.round(x[0], 1) for x in bend_of(R, 'R')])
exec((P / 'scripts/clips_set.py').read_text())
if 'CLIP_OUT' in os.environ: np.savez(P / f"work/{os.environ['CLIP_OUT']}.npz", **{k: v for k, v in CL.items() if not k.startswith('Standing')})
else: old = np.load(OUT) if OUT.exists() else None; CL = {**({k: old[k] for k in old.files if k not in CL} if old else {}), **CL}; np.savez(OUT, **CL)
print('CLIPS', sorted({k.split('|')[0] for k in CL}))
