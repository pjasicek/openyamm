#!/usr/bin/env python3
"""Executioner: WARP_SIGMAS (default 0.12,0.08,0.06) and WARP_CUT (default 0.06) from the environment; the Executioner
uses wide passes only (keeps his build, fixes the pose). Was: Archdevil body onto the devil's (gltf venv; between clean_ad.py and the fit). The Meshy archdevil stands with its
torso and head ~8-12 cm behind its feet compared with the Meshy devil (depth guessed from one 3/4 view); the masters
were drawn on the devil's outline, so the body is warped onto the devil's clean body, and the armour rides along:
1. similarity ICP (trimmed 70 %) of the main piece (part 1) onto the devil's skin (part 1);
2. three passes of a smooth displacement field: each main-piece vertex's nearest devil skin point (pairs farther than
   `CUT` m or whose normals disagree are dropped: hair, collar, armour edges), the displacements averaged with a
   Gaussian kernel of sigma 12, 8, 6 cm over the kept pairs, and applied to EVERY vertex (all pieces).
Writes the new positions (same vertex order) and a report. Args: <ad npz> <devil npz> <out npz> [report json]"""
import sys, json
import numpy as np
from scipy.spatial import cKDTree
a, b = np.load(sys.argv[1]), np.load(sys.argv[2]); OUT = sys.argv[3]; REP = sys.argv[4] if len(sys.argv) > 4 else None
A = a['P'].copy(); B = b['P'][b['vp'] == 1]
main = a['vp'] == 1
kd = cKDTree(B)
rep = {}
S = A[main]
R = np.eye(3); s = 1.0; t = np.zeros(3)
for it in range(40):
    Y = S @ (s * R).T + t
    d, nn = kd.query(Y); keep = d <= np.quantile(d, 0.7)
    A_, B_ = S[keep], B[nn[keep]]
    ma, mb = A_.mean(0), B_.mean(0); A0, B0 = A_ - ma, B_ - mb
    U, Sg, Vt = np.linalg.svd(B0.T @ A0); D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))])
    R = U @ D @ Vt; s = float((Sg * np.diag(D)).sum() / (A0 ** 2).sum()); t = mb - s * R @ ma
ang = float(np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))))
X = A @ (s * R).T + t
fl = X[:, 2].min()
rep['icp'] = {'scale': round(s, 4), 'rot_deg': round(ang, 2), 't': np.round(t, 4).tolist(), 'floor_after': round(float(fl), 4)}


def stats(X):
    d, _ = kd.query(X[main])
    return {'median_mm': round(float(np.median(d)) * 1000, 1), 'p90_mm': round(float(np.quantile(d, 0.9)) * 1000, 1)}


rep['after_icp'] = stats(X)
import os
CUT = float(os.environ.get('WARP_CUT', '0.06'))
SIGMAS = [float(v) for v in os.environ.get('WARP_SIGMAS', '0.12,0.08,0.06').split(',')]
for sig in SIGMAS:
    Q = X[main]
    d, nn = kd.query(Q)
    ok = d < CUT
    src = Q[ok]; disp = B[nn[ok]] - Q[ok]
    # kernel average of the kept displacements at every vertex (all pieces)
    kq = cKDTree(src)
    newX = X.copy()
    for i0 in range(0, len(X), 2000):
        blk = X[i0:i0 + 2000]
        nb = kq.query_ball_point(blk, 2.5 * sig)
        for j, ids in enumerate(nb):
            if not ids:
                continue
            ids = np.asarray(ids); w = np.exp(-np.sum((src[ids] - blk[j]) ** 2, 1) / (2 * sig * sig))
            newX[i0 + j] = blk[j] + (w[:, None] * disp[ids]).sum(0) / max(w.sum(), 1e-9)
    X = newX
    rep[f'pass_{int(sig * 100)}cm'] = dict(stats(X), kept=int(ok.sum()))
# keep the floor where the devil's is
X[:, 2] += -1.368 - X[:, 2].min() if X[:, 2].min() > -1.368 else 0.0
np.savez(OUT, P=X)
disp_all = np.linalg.norm(X - A, axis=1)
rep['moved_mm'] = {'median': round(float(np.median(disp_all)) * 1000, 1), 'max': round(float(disp_all.max()) * 1000, 1)}
if REP:
    json.dump(rep, open(REP, 'w'), indent=1)
print('WARP', json.dumps(rep))
