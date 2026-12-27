"""The blow at the victim, straight ahead at eye height: per frame the angle of the blade off straight ahead (sideways / up), the tip's place and speed. cut.py [clip] [first,last seconds]; method of opus_wave/attack_review/trace.py on our own clips."""
import sys
from motion import *
k = sys.argv[1] if len(sys.argv) > 1 else 'Attack'; c = np.load(P / 'work/clips.npz'); R, p = c[k + '|R'], c[k + '|p']; j = ix['Sword']; b = R[:, j][:, :, 1]; tip = p[:, j] + b * 1.2; mid = p[:, j] + b * .8; n = len(R); T = np.arange(n) / 30; v = np.gradient(tip, T, axis=0); t0, t1 = map(float, sys.argv[2].split(',')) if len(sys.argv) > 2 else (.3, .95)
x = p[:, ix['B_Spine1'], 1]; e = R[:, j][:, :, 0]; w = v - (v * b).sum(1)[:, None] * b; lead = np.degrees(np.arccos(np.clip(np.abs((e * unit(w + 1e-9)).sum(1)), 0, 1)))
for f in range(n):
    if t0 <= T[f] <= t1: print(f'{f:3d} {T[f]:.2f} s  blade {np.degrees(np.arctan2(b[f, 0], -b[f, 1])):+4.0f} side {np.degrees(np.arcsin(b[f, 2])):+4.0f} up | tip side {tip[f, 0]:+.2f} ahead {-tip[f, 1]:+.2f} ({x[f] - tip[f, 1]:.2f} before the chest) up {tip[f, 2]:.2f} | speed {np.linalg.norm(v[f]):5.1f}, ahead {-v[f, 1]:+5.1f}, down {-v[f, 2]:+5.1f} m/s | edge off the cut {lead[f]:.0f} deg')
