"""The attack questions in numbers: Codex round 6 against the Claude round."""
from reik import *
np.set_printoptions(precision=1, suppress=True, linewidth=200)
A = dict(np.load(P / 'work/bind_c6/stance.npz')); B = dict(np.load(P / 'work/cr/clips.npz')); J = lambda c, n: c['Attack|p'][:, ix[n]]; mm = 1000
for nm, c in (('old', A), ('new', B)):
    pe, hR, hL, el = J(c, 'B_Pelvis'), J(c, 'B_R_Hand'), J(c, 'B_L_Hand'), J(c, 'B_R_Forearm'); d = lambda x: np.linalg.norm(np.diff(x, axis=0), axis=1) * mm
    print(nm, 'pelvis range x y z mm', (np.ptp(pe, 0) * mm)); print('   hold 27..33: path mm pelvis %.1f string hand %.1f bow hand %.1f' % (d(pe[27:34]).sum(), d(hR[27:34]).sum(), d(hL[27:34]).sum())); print('   string hand after release, distance mm at +1..+8 frames', np.linalg.norm(hR[34:42] - hR[33], axis=1) * mm, 'back/down at +4', (hR[37] - hR[33]) * mm)
    ax = c['Attack|R'][:, ix['Bow']]; t = ax[:, :, 2]; ang = np.degrees(np.arctan2(-t[:, 1] * np.sign(t[:, 2]), np.abs(t[:, 2]))); print('   bow tilt fore/aft, frames 32..46 deg', ang[32:47:2])
    for s in 'LR':
        th, k, a = J(c, f'B_{s}_Thigh'), J(c, f'B_{s}_Calf'), J(c, f'B_{s}_Foot'); b = np.degrees(np.arccos(np.clip((unit(k - th) * unit(a - k)).sum(1), -1, 1))); print(f'   knee {s} bend deg min/max {b.min():.0f}/{b.max():.0f}; foot path mm {d(a).sum():.0f}, lifted frames', np.flatnonzero(a[:, 2] > a[0, 2] + .01).tolist())
    ch = c['Attack|R'][:, ix['B_Spine1']] @ (AX[ix['B_Spine1']] if nm == 'new' else OLD_R[ix['B_Spine1']]).T; yw = np.degrees(np.arctan2(ch[:, 0, 1], ch[:, 1, 1])); pr = c['Attack|R'][:, 0] @ (AX[0] if nm == 'new' else OLD_R[0]).T; yp = np.degrees(np.arctan2(pr[:, 0, 1], pr[:, 1, 1])); print('   chest yaw 20,28,33,36,40', yw[[20, 28, 33, 36, 40]], 'hips yaw', yp[[20, 28, 33, 36, 40]])
    v = lambda x: d(x); print('   peak speed frame after 26: hips', 26 + int(v(pe)[26:44].argmax()), 'string hand', 26 + int(v(hR)[26:44].argmax()))
