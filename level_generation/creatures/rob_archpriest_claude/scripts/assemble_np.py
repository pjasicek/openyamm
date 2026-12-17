"""Hybrid assembly (numpy): the Smart Topology body, hair, eyes, halo and pendant (ap_smart_v1b) with the multiview
wings (ap_multiview_v1, much closer to the masters' dense feathered wings), registered by a similarity ICP of the
multiview body onto the Smart Topology body parts (multiview ranks: 0 body, 1 wing at -x, 2 wing at +x). Converts to the Blender frame (faces -Y, z up), scales to the MM9
EBORA donor's head height on MM9's floor, measures the head's turn against the torso (reviewers: ~15 deg past the
torso in 00) and turns the head back over the neck before anything is mirrored.
Labels: 1 body, 2 hair, 3 eyes, 4 halo, 5 pendant, 6 wing.
Args: <smart npz> <multiview npz> <ebora glb> <out npz> <report json>"""
import sys, json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

ST, MV, EB, OUT, REP = sys.argv[1:6]
rep = {}
S = np.load(ST); sco, stri, scomp = S['co'].astype(float), S['tri'], S['comp']
M = np.load(MV); mco, mtri, mcomp = M['co'].astype(float), M['tri'], M['comp']

# ---- smart topology labels (ranks from components.py; checked on review/meshy/smart_v1b_labels.png)
lab = np.full(scomp.max() + 1, 6)
lab[0] = 1; lab[3] = 2; lab[[13, 14]] = 3
lab[[7, 40, 42, 43, 44, 45, 48, 49, 50, 51, 54, 59]] = 4
lab[[15, 46, 47, 55, 56, 57, 58]] = 5
vl = lab[scomp]
keep_t = vl[stri[:, 0]] != 6                     # Smart Topology wings dropped (the multiview wings replace them)
stri = stri[keep_t]
# ---- register the multiview body (rank 1) onto the Smart Topology figure (no wings)
tgt = sco[np.unique(stri)]
src_all = mco[mcomp == 0]
rng = np.random.default_rng(1)
src = src_all[rng.choice(len(src_all), min(6000, len(src_all)), replace=False)]
s0 = np.ptp(tgt[:, 1]) / np.ptp(src[:, 1])
t0 = (tgt.min(0) + tgt.max(0)) / 2 - s0 * (src.min(0) + src.max(0)) / 2
R = np.eye(3); s = s0; t = t0
tree = cKDTree(tgt)
for it in range(60):
    X = s * src @ R.T + t
    d, i = tree.query(X)
    keep = d < np.percentile(d, 85)
    A, B = src[keep], tgt[i[keep]]
    ma, mb = A.mean(0), B.mean(0); Ac, Bc = A - ma, B - mb
    U, Sg, Vt = np.linalg.svd(Bc.T @ Ac)
    D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))])
    R = U @ D @ Vt; s = np.trace(np.diag(Sg) @ D) / (Ac ** 2).sum(); t = mb - s * R @ ma
d, _ = tree.query(s * src_all @ R.T + t)
rep['icp'] = dict(scale=float(s), rot_deg=float(np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1)))),
                  median_mm_rel=float(np.median(d)), p90=float(np.percentile(d, 90)))
print('ICP', rep['icp'])
wing_v = np.isin(mcomp, [1, 2])
wco = s * mco @ R.T + t
# ---- merge into one vertex table
wt = mtri[wing_v[mtri[:, 0]]]
used = np.unique(wt); remap = -np.ones(len(mco), int); remap[used] = np.arange(len(used)) + len(sco)
co = np.vstack([sco, wco[used]]); tri = np.vstack([stri, remap[wt]])
vlab = np.r_[vl, np.full(len(used), 6)]
wside = np.r_[np.zeros(len(sco), int), np.where(mcomp[used] == 1, -1, 1)]
used2 = np.unique(tri); r2 = -np.ones(len(co), int); r2[used2] = np.arange(len(used2))
co, tri, vlab, wside = co[used2], r2[tri], vlab[used2], wside[used2]
# ---- Blender frame (glTF (x, y, z) -> (x, -z, y)): faces -Y, z up
co = np.c_[co[:, 0], -co[:, 2], co[:, 1]]
# ---- scale: the body's head top (skin, |x| small) onto EBORA's head top (horns excluded); soles on MM9's floor
m = Model(Glb(EB)); W0 = m.world({}); P = m.skinned_positions(W0)
mm = np.vstack([p for p, _ in P]); mm = np.c_[mm[:, 0], -mm[:, 2], mm[:, 1]]
sole = mm[:, 2].min()
names = [n.get('name') for n in m.glb.json['nodes']]
J = {n: W0[i][:3, 3] for i, n in enumerate(names) if n}
J = {k: np.array([v[0], -v[2], v[1]]) for k, v in J.items()}
head_mm = mm[(np.abs(mm[:, 0]) < 0.025) & (mm[:, 2] > J['Bip01 Head'][2])]
top_mm = head_mm[:, 2].max()
body = co[vlab == 1]
top = body[np.abs(body[:, 0] - np.median(body[:, 0])) < 0.02][:, 2].max(); bottom = co[:, 2][vlab == 1].min()
k = (top_mm - sole) / (top - bottom)
co = (co - [0, 0, bottom]) * k + [0, 0, sole]
rep['scale_to_mm9'] = float(k); rep['mm9_sole'] = float(sole); rep['mm9_head_top'] = float(top_mm)
# centre on the torso's symmetry: x mid of the torso section at chest height
z_chest = J['Bip01 Spine2'][2]
band = co[(vlab == 1) & (np.abs(co[:, 2] - z_chest) < 0.03) & (np.abs(co[:, 0]) < 0.25)]
cx = (band[:, 0].min() + band[:, 0].max()) / 2
co[:, 0] -= cx
rep['torso_centre_shift'] = float(cx)


def sym_yaw(pts, piv):
    """yaw (deg) of the best mirror plane through a vertical axis at piv (x, y) plus its x offset."""
    tr = cKDTree(pts); best = (1e9, 0, 0)
    for a in np.arange(-35, 35.1, 0.5):
        for dx in np.arange(-0.03, 0.031, 0.003):
            c, s_ = np.cos(np.radians(a)), np.sin(np.radians(a))
            q = pts - [piv[0] + dx, piv[1], 0]
            qx = c * q[:, 0] + s_ * q[:, 1]; qy = -s_ * q[:, 0] + c * q[:, 1]
            mir = np.c_[-qx, qy, q[:, 2]]
            back = np.c_[c * mir[:, 0] - s_ * mir[:, 1], s_ * mir[:, 0] + c * mir[:, 1], mir[:, 2]] + [piv[0] + dx, piv[1], 0]
            e = np.median(tr.query(back)[0])
            if e < best[0]: best = (e, a, dx)
    return best


zN, zH = J['Bip01 Neck'][2], J['Bip01 Head'][2]
skin = co[vlab == 1]
head = skin[skin[:, 2] > zH + 0.02]
piv_h = np.array([np.median(head[:, 0]), np.median(head[:, 1])])
eh = sym_yaw(head, piv_h)
torso = skin[(skin[:, 2] > J['Bip01 Spine1'][2]) & (skin[:, 2] < J['Bip01 Spine3'][2]) & (np.abs(skin[:, 0]) < 0.2)]
et = sym_yaw(torso, [0, np.median(torso[:, 1])])
rep['head_yaw_deg'] = eh[1]; rep['torso_yaw_deg'] = et[1]; rep['head_sym_err'] = eh[0]; rep['torso_sym_err'] = et[0]
print('YAW head', eh, 'torso', et)
# turn the head back: rotate about a vertical axis through the neck, weight 0 at the neck base -> 1 at the chin line
turn = -(eh[1] - et[1])
piv = np.array([piv_h[0], piv_h[1]])
zz0, zz1 = zN - 0.01, zH + 0.03
w = np.clip((co[:, 2] - zz0) / (zz1 - zz0), 0, 1); w = w * w * (3 - 2 * w)
apply = np.isin(vlab, [1, 2, 3])
# hair hangs down the back: only its part above the shoulders turns, eased the same way
ang = np.radians(turn) * w * apply
c, s_ = np.cos(ang), np.sin(ang)
q = co[:, :2] - piv
co[:, 0] = piv[0] + c * q[:, 0] - s_ * q[:, 1]
co[:, 1] = piv[1] + s_ * q[:, 0] + c * q[:, 1]
skin = co[vlab == 1]; head = skin[skin[:, 2] > zH + 0.02]
eh2 = sym_yaw(head, [np.median(head[:, 0]), np.median(head[:, 1])])
rep['head_turn_applied_deg'] = float(turn); rep['head_yaw_after'] = eh2[1]
# the head's own x offset after the turn: the face mid-plane (moved onto x = 0 before mirroring, eased over the neck)
hx = np.median(head[:, 0]) + eh2[2]
co[:, 0] -= hx * w * apply
rep['head_x_shift'] = float(hx)
print('HEAD after', eh2, 'shift', hx)
np.savez(OUT, co=co, tri=tri, lab=vlab, wside=wside, J=np.array([J[k] for k in sorted(J)]), jnames=np.array(sorted(J)))
rep['counts'] = {int(l): int((vlab[tri[:, 0]] == l).sum()) for l in range(1, 7)}
rep['bounds'] = [co.min(0).round(3).tolist(), co.max(0).round(3).tolist()]
json.dump(rep, open(REP, 'w'), indent=1)
print('ASM', json.dumps(rep))
