"""Where the axe goes, frame by frame: trace.py [clip] [npz] (python3). x = his left, y = towards the victim, z = up. off = angle between the haft and straight ahead, blade = middle of the
cutting edge, its speed, the share towards the victim and down, edge = how far the edge leads (degrees between edge direction and path)."""
import sys, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; clip = sys.argv[1] if len(sys.argv) > 1 else 'Attack'; c = np.load(P / 'work' / (sys.argv[2] if len(sys.argv) > 2 else 'clips.npz')); g = np.load(P / 'work/rig.npz'); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}
R, p = c[clip + '|R'], c[clip + '|p']; a = ix['Axe']; Y = np.array([1, -1, 1]); at = lambda q: (p[:, a] + R[:, a] @ np.array(q)) * Y; bl, tip = at([.165, .308, 0]), at([0, .449, 0]); hf = R[:, a][:, :, 1] * Y; ed = R[:, a][:, :, 0] * Y; J = lambda n: p[:, ix[n]] * Y
print('fr    t   off side up | blade x y z          | speed  fwd  down edge | right hand x y z     | elbow R x y z        | left hand            | head                 | feet y L R, z L R | wrist: tip, side')
for i in range(len(R)):
    v = (bl[i] - bl[i - 1]) * 30 if i else np.zeros(3); s = np.linalg.norm(v); e = np.degrees(np.arccos(np.clip(ed[i] @ v / max(s, 1e-6), -1, 1))); f = lambda v: ' '.join(f'{x:6.2f}' for x in v); hx, fx = R[i, ix['B_R_Hand']], R[i, ix['B_R_Forearm']]; m = fx.T @ hx
    print(f"{i:2d} {i/30:5.2f} {np.degrees(np.arccos(hf[i][1])):4.0f} {np.degrees(np.arctan2(hf[i][0], hf[i][1])):4.0f} {np.degrees(np.arcsin(hf[i][2])):4.0f} | {f(bl[i])} | {s:5.1f} {v[1]:5.1f} {-v[2]:5.1f} {e:4.0f} | {f(J('B_R_Hand')[i])} | {f(J('B_R_Forearm')[i])} | {f(J('B_L_Hand')[i])} | {f(J('B_Head')[i])} | {J('B_L_Foot')[i][1]:5.2f} {J('B_R_Foot')[i][1]:5.2f} {J('B_L_Foot')[i][2]:5.2f} {J('B_R_Foot')[i][2]:5.2f} | {np.degrees(np.arcsin(np.clip(-m[1, 0], -1, 1))):4.0f} {np.degrees(np.arcsin(np.clip(m[2, 0], -1, 1))):4.0f}")
