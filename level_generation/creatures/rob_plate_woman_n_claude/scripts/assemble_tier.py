"""Tier parts from tier B's and C's own Smart Topology meshes (pw_smart_b_v1, pw_smart_c_v1), placed on tier A's
assembled body (work/asm_v1.npz, Blender frame): L1 drew B and C as edits of A's masters (same body and pose), so the
tier mesh is brought into A's frame by a similarity fit of its body shell onto A's body shell (trimmed ICP: scale,
rotation, translation), then only the configured part components are kept, with their global labels.
Config (json): {"ranks": {"<rank>": <label>}, "body": [ranks used for the fit], "fit_z": [z0, z1] (A frame, metres)}
Args: <tier npz (components.py)> <A asm npz> <config json> <out npz> <report json>"""
import json
import sys

import numpy as np
from scipy.spatial import cKDTree

SRC, ASM, CFG, OUT, REP = sys.argv[1:6]
cfg = json.load(open(CFG))
S = np.load(SRC); co, tri, comp = S['co'].astype(float), S['tri'], S['comp']
A = np.load(ASM); aco, alab = A['co'], A['lab']
co = np.c_[co[:, 0], -co[:, 2], co[:, 1]]                       # glTF -> Blender frame (faces -Y, z up)
body = np.isin(comp, cfg['body'])
z0, z1 = cfg['fit_z']
tgt = aco[(alab == 1) & (aco[:, 2] > z0) & (aco[:, 2] < z1)]
# initial similarity: Meshy normalises every model to unit height, so A's assembly scale is the first guess; soles on
# A's soles
k = json.load(open(ASM.replace('.npz', '.json')))['scale_to_mm9']
b = co[body]
co = (co - [0, 0, b[:, 2].min()]) * k + [0, 0, aco[alab == 1][:, 2].min()]
b = co[body]
sel = (b[:, 2] > z0) & (b[:, 2] < z1)
co[:, :2] += tgt[:, :2].mean(0) - b[sel][:, :2].mean(0)
tree = cKDTree(tgt)
M = np.eye(4)


def umeyama(X, Y):
    mx, my = X.mean(0), Y.mean(0); Xc, Yc = X - mx, Y - my
    U, D, Vt = np.linalg.svd(Yc.T @ Xc / len(X))
    Sg = np.eye(3); Sg[2, 2] = np.sign(np.linalg.det(U @ Vt))
    R = U @ Sg @ Vt; s = np.trace(np.diag(D) @ Sg) / Xc.var(0).sum()
    return s, R, my - s * R @ mx


rep = {'init_scale': float(k)}
for it in range(40):
    b = co[body]; b = b[(b[:, 2] > z0) & (b[:, 2] < z1)]
    d, i = tree.query(b)
    keep = d < np.percentile(d, 80)
    s, R, t = umeyama(b[keep], tgt[i[keep]])
    co = s * co @ R.T + t
    rep['icp'] = [float(np.median(d)), float(np.percentile(d, 90))]
rep['final_median_cm'] = round(rep['icp'][0] * 100, 2)
lab = np.zeros(comp.max() + 1, int)
for r, l in cfg['ranks'].items():
    lab[int(r)] = l
vlab = lab[comp]
tri = tri[vlab[tri[:, 0]] > 0]
used = np.unique(tri); rm = -np.ones(len(co), int); rm[used] = np.arange(len(used))
co, tri, vlab, vcomp = co[used], rm[tri], vlab[used], comp[used]
np.savez(OUT, co=co, tri=tri, lab=vlab, comp=vcomp)
rep['counts'] = {int(l): int((vlab[tri[:, 0]] == l).sum()) for l in np.unique(vlab)}
json.dump(rep, open(REP, 'w'), indent=1)
print('TIER', json.dumps(rep))
