"""Bench of the blow, frame by frame, on the stick skeleton: travel of hand, point and free hand (mm), turn of blade and free upper arm (degrees), edge against motion, and how much of the blade the victim sees (eye 1.66 game metres high, 1.26 m in front,
82 by 68 degrees; share of the picture in 1/1000 for the three sizes A, B, C). blow.py [work file with the settings] -> table(c) for other scripts"""
import json, sys, numpy as np, attack as K, cutlass, retarget as T
from proxy import IX
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation as Ro
BL = np.vstack([v for v, *_ in cutlass.parts]); BL = BL[BL[:, 1] > .10]
def seen(R, p, scale):
    x = BL @ R.T + p; d = x - [0, -1.257, 1.66 / scale]; z = d[:, 1]; n = z > .05
    if n.sum() < 4: return 0.
    a = np.c_[d[n, 0] / z[n] / .863, d[n, 2] / z[n] / .680]; g = np.random.default_rng(1).random((12000, 2)) * 2 - 1; h = ConvexHull(a); return np.all(g @ h.equations[:, :2].T + h.equations[:, 2] <= 0, 1).mean() * 1000
def table(c, show=True):
    q = K.attack(c); R, p, tip = q['R'], q['p'], q['tip']; S = IX['Sword']; n = len(R); tr = lambda x: np.r_[0, np.linalg.norm(np.diff(x, axis=0), axis=1)] * 1000; tn = lambda i: np.r_[0, np.degrees(Ro.from_matrix(np.swapaxes(R[:-1, i], 1, 2) @ R[1:, i]).magnitude())]
    v = np.gradient(tip, axis=0); b, e = R[:, S, :, 1], -R[:, S, :, 2]; x = v - b * (v * b).sum(1, keepdims=True); off = np.degrees(np.arccos(np.clip((e * x).sum(1) / (np.linalg.norm(x, axis=1) + 1e-9), -1, 1))); s = np.array([[seen(R[i, S], p[i, S], k) for k in (1.236, 1.4126, 1.589)] for i in range(n)])
    o = dict(hand=tr(p[:, IX['RightHand']]), tip=tr(tip), blade=tn(S), edge=off, free=tr(p[:, IX['LeftHand']]), freearm=tn(IX['LeftArm']), view=s, point=tip * [1, -1, 1])
    if show:
        print('  f  hand  tip blade edge | free arm | seen A, B, C | point side fwd up')
        for i in range(4, 34): print(f"{i:3d} {o['hand'][i]:5.0f} {o['tip'][i]:4.0f} {o['blade'][i]:5.1f} {o['edge'][i]:4.0f} | {o['free'][i]:4.0f} {o['freearm'][i]:3.0f} | {' '.join(f'{x:4.0f}' for x in o['view'][i])} | {' '.join(f'{x:5.2f}' for x in o['point'][i])}")
    return o
if __name__ == '__main__': table(json.loads(open(sys.argv[1]).read()) if len(sys.argv) > 1 else K.C)
