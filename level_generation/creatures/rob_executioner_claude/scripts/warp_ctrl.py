#!/usr/bin/env python3
"""Executioner body onto the devil's skeleton without losing his build (gltf venv; replaces warp_ad.py here).
clean_ex.py registered him on the hands and feet (similarity); his legs stand ~11 cm behind the devil's and his
torso is ~3 % larger. warp_ad.py would pull the skin onto the devil's (the coordinator: keep the heavier body), so the
warp moves only centrelines: skin slice centres (part 1) every 4 cm in z for the torso and head (|x| < 0.2), each
leg (|x| < 0.36, below the crotch) and each arm (|x| > 0.27 below the shoulder) on both bodies; the displacement of
each control point (devil centre - his centre, x-symmetrised) spreads to every vertex (all pieces) by a Gaussian of
sigma 6 cm, normalised, among the controls of the vertex's own limb class. Thickness about each centre is kept.
Args: <ex npz> <devil npz> <out npz> [report json]"""
import sys, json
import numpy as np
a, b = np.load(sys.argv[1]), np.load(sys.argv[2]); OUT = sys.argv[3]; REP = sys.argv[4] if len(sys.argv) > 4 else None
A = a['P'].copy(); SA = A[a['vp'] == 1]; SB = b['P'][b['vp'] == 1]
SIG = 0.06; STEP = 0.04; BAND = 0.025
CROTCH = -0.30; SHOULDER = 0.30


def cls(P):
    """0 torso/head, 1 left leg (x<0), 2 right leg, 3 left arm, 4 right arm."""
    c = np.zeros(len(P), int)
    ax = np.abs(P[:, 0]); s = P[:, 0] > 0
    arm = (ax > 0.27) & (P[:, 2] < SHOULDER) & (P[:, 2] > -0.6)
    leg = (P[:, 2] < CROTCH) & ~arm
    c[leg & ~s] = 1; c[leg & s] = 2; c[arm & ~s] = 3; c[arm & s] = 4
    return c


ca, cb = cls(SA), cls(SB)
ctrl, disp, kind = [], [], []
for k in range(5):
    lo = -1.30 if k in (1, 2) else (-0.55 if k in (3, 4) else CROTCH)
    hi = CROTCH + 0.06 if k in (1, 2) else (SHOULDER if k in (3, 4) else 0.95)
    for z in np.arange(lo, hi, STEP):
        ma = (ca == k) & (np.abs(SA[:, 2] - z) < BAND); mb = (cb == k) & (np.abs(SB[:, 2] - z) < BAND)
        if ma.sum() < 12 or mb.sum() < 12:
            continue
        pa, pb = SA[ma].mean(0), SB[mb].mean(0)
        ctrl.append(pa); disp.append(pb - pa); kind.append(k)
ctrl, disp, kind = np.array(ctrl), np.array(disp), np.array(kind)
# x-symmetrise: torso controls get x displacement 0; limb pairs share |dx| mirrored, dy, dz averaged
disp[kind == 0, 0] = 0.0
for l, r in ((1, 2), (3, 4)):
    il, ir = np.nonzero(kind == l)[0], np.nonzero(kind == r)[0]
    for i in il:
        j = ir[np.argmin(np.abs(ctrl[ir, 2] - ctrl[i, 2]))]
        if abs(ctrl[j, 2] - ctrl[i, 2]) < 0.02:
            m = 0.5 * (disp[i] + disp[j] * [-1, 1, 1]); disp[i] = m; disp[j] = m * [-1, 1, 1]
cv = cls(A)
X = A.copy()
for k in range(5):
    m = cv == k; ck = ctrl[kind == k]; dk = disp[kind == k]
    if m.sum() == 0 or len(ck) == 0:
        continue
    d2 = ((A[m][:, None, :] - ck[None]) ** 2).sum(2)
    w = np.exp(-d2 / (2 * SIG * SIG)); w += 1e-12 * (d2 == d2.min(1, keepdims=True))
    X[m] = A[m] + (w[:, :, None] * dk[None]).sum(1) / w.sum(1, keepdims=True)
# blend across class borders: a 4 cm smoothing of the displacement over neighbours of other classes
from scipy.spatial import cKDTree
D = X - A; kd = cKDTree(A)
nb = kd.query_ball_point(A, 0.04)
D2 = np.array([D[i].mean(0) for i in nb])
X = A + D2
X[:, 2] += -1.368 - X[:, 2].min() if X[:, 2].min() > -1.368 else 0.0
np.savez(OUT, P=X)
mv = np.linalg.norm(X - A, axis=1)
rep = {'controls': {int(k): int((kind == k).sum()) for k in range(5)},
       'disp_cm_by_class': {int(k): np.round(np.abs(disp[kind == k]).max(0) * 100, 1).tolist() for k in range(5) if (kind == k).any()},
       'moved_mm': {'median': round(float(np.median(mv)) * 1000, 1), 'max': round(float(mv.max()) * 1000, 1)}}
if REP:
    json.dump(rep, open(REP, 'w'), indent=1)
print('WARPCTRL', json.dumps(rep))
