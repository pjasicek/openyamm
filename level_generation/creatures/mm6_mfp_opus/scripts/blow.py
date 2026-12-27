"""blow.py [clips file]: the blow in numbers. Signed angles from straight ahead (+ her left) of forearm, hand and blade, the wrist's whole bend, shoulders' turn, reach."""
import sys
from anim import *
import knife as KN
d = np.load(sys.argv[1] if len(sys.argv) > 1 else P / 'work/clips_body.npz'); R, p, KR, Kp = (d['Attack|' + k] for k in ('R', 'p', 'KR', 'Kp')); L = KN.parts(False)['Blade'][0][:, 0].max(); tip = Kp + KR[:, :, 0] * L; v = np.gradient(tip, axis=0) * 30
az = lambda x: np.degrees(np.arctan2(x[..., 0], -x[..., 1])); el = lambda x: np.degrees(np.arcsin(np.clip(x[..., 2], -1, 1))); u = lambda x: x / np.linalg.norm(x, axis=-1, keepdims=True)
S, E, H, K = (p[:, ix['B_R_' + x]] for x in ('UpperArm', 'Forearm', 'Hand', 'Finger31')); f, h = u(H - E), u(K - H); ls = u(p[:, ix['B_L_UpperArm']] - S); ap = R[:, ix['B_R_Hand']] @ BR[ix['B_R_Hand']].T
b, c, tw = bend_of(R, 'R'); rest = Bp[ix['B_R_Hand']] - Bp[ix['B_R_Forearm']]
for i in range(10, 19):
    b_ = KR[i, :, 0]; off = np.degrees(np.arccos(np.clip(-b_[1], -1, 1))); w = np.degrees(np.arccos(np.clip(np.cos(np.radians(b[i])) * np.cos(np.radians(c[i])), -1, 1)))
    print(f'{i} {i/30:.3f}s blade off {off:3.0f} (side {az(b_):4.0f} up {el(b_):4.0f}) forearm side {az(f[i]):4.0f} up {el(f[i]):4.0f} hand side {az(h[i]):4.0f} up {el(h[i]):4.0f} wrist {w:3.0f} ({b[i]:.0f} {c[i]:.0f} roll {tw[i]:.0f}) shoulders turned {-az(np.array([ls[i,1], -ls[i,0], 0])) :4.0f} tip x {tip[i,0]:5.2f} ahead {-tip[i,1]:4.2f} z {tip[i,2]:4.2f} m/s ahead {-v[i,1]:4.1f} all {np.linalg.norm(v[i]):3.1f}')
