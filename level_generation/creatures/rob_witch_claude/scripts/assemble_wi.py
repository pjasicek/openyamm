"""Assembly (numpy) of the witch's Smart Topology model (wi_smart_v1), after rob_archpriest_claude/scripts/assemble_np.py
without the multiview wings: labels per component, the Blender frame (faces -Y, z up), scaled to the MM9 EBORA donor's
head height on MM9's floor, centred on the torso, the head's turn against the torso measured and turned back over the
neck before anything is mirrored.
Labels: 1 body, 2 hair, 3 eyes, 4 pauldrons, 5 accessories (bodice knot, belt clasp, back lacing), 6 skirt panels,
7 front flap; 0 dropped.
Args: <smart npz> <ebora glb> <out npz> <report json>"""
import sys, json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

ST, EB, OUT, REP = sys.argv[1:5]
rep = {}
S = np.load(ST); co, tri, scomp = S['co'].astype(float), S['tri'], S['comp']
# ---- labels by component rank (components.py: rank 0 the largest; checked on review/meshy/smart_v1.png)
LAB = {0: 1, 1: 2, 9: 3, 10: 3, 4: 4, 5: 4, 6: 5, 7: 5, 8: 5, 14: 5, 15: 5, 2: 6, 3: 6, 11: 7, 12: 7}
lab = np.zeros(scomp.max() + 1, int)
for k, v in LAB.items():
    lab[k] = v
vlab = lab[scomp]
tri = tri[vlab[tri[:, 0]] > 0]                   # rank 13 (a 39-triangle speck under the left eye) dropped
used = np.unique(tri); rm = -np.ones(len(co), int); rm[used] = np.arange(len(used))
co, tri, vlab = co[used], rm[tri], vlab[used]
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
np.savez(OUT, co=co, tri=tri, lab=vlab, J=np.array([J[k] for k in sorted(J)]), jnames=np.array(sorted(J)))
rep['counts'] = {int(l): int((vlab[tri[:, 0]] == l).sum()) for l in range(1, 8)}
rep['bounds'] = [co.min(0).round(3).tolist(), co.max(0).round(3).tolist()]
json.dump(rep, open(REP, 'w'), indent=1)
print('ASM', json.dumps(rep))
