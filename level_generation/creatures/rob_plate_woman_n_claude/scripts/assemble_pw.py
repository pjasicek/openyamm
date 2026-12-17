"""Assembly (numpy) of the plate woman's Smart Topology model (pw_smart_v1, tier A's 00), after
rob_witch_claude/scripts/assemble_wi.py: labels per component, the Blender frame (faces -Y, z up), the whole model
turned by the torso's mirror yaw (00 turns 15-20 deg), scaled to the MM9 EBORA donor's head height on MM9's floor,
centred on the torso, the head's turn against the torso measured and turned back over the neck.
Labels: 1 skin (body with the fused hair, legs, boot feet), 19 the head above the neck cut (tiers A and B; C's helm
replaces it), 3 eyes, 4 pauldrons A, 5 shared accessories (knee guards, shin bands, wrist cuffs), 18 tier A's own
accessories (arm bands, belt, garter straps), 6 tasset skirt, 7 front flap pieces, 8 old hands (replaced by the
graft), 9 helmet A, 10 sword A (not mirrored); 0 dropped. The fused hair is told from the skin later, from tier A's
paint (it is removed only in tier C).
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
# ---- labels by component rank (components.py: rank 0 the largest; checked on review/meshy/smart_v1.png and the
# bounding boxes components.py prints)
LAB = {0: 1, 1: 1, 9: 1, 10: 1, 18: 3, 19: 3, 11: 4, 12: 4, 6: 5, 7: 5, 20: 5, 22: 5, 26: 5, 27: 5,
       13: 18, 14: 18, 15: 18, 16: 18, 17: 18, 28: 18, 29: 18, 30: 18, 31: 18, 32: 18,
       4: 6, 21: 7, 23: 7, 24: 7, 25: 7, 2: 8, 3: 8, 5: 9, 8: 10}
lab = np.zeros(scomp.max() + 1, int)
for k, v in LAB.items():
    lab[k] = v
vlab = lab[scomp]
tri = tri[vlab[tri[:, 0]] > 0]
used = np.unique(tri); rm = -np.ones(len(co), int); rm[used] = np.arange(len(used))
co, tri, vlab, vcomp = co[used], rm[tri], vlab[used], scomp[used]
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
# centre on the torso's symmetry: x mid of the torso section at chest height (the Meshy model sits off x = 0 first:
# rough centre by the eyes)
co[:, 0] -= co[vlab == 3][:, 0].mean()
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


def pair_yaw(ra, rb):
    """yaw (deg) of the line between two components' centroids against the x axis (Blender frame)."""
    d = co[vcomp == rb].mean(0) - co[vcomp == ra].mean(0)
    d *= np.sign(d[0])
    return float(np.degrees(np.arctan2(d[1], d[0])))


def turn_xy(ang_deg, piv, w=None):
    a = np.radians(ang_deg) * (1 if w is None else w)
    c, s_ = np.cos(a), np.sin(a); q = co[:, :2] - piv
    co[:, 0] = piv[0] + c * q[:, 0] - s_ * q[:, 1]; co[:, 1] = piv[1] + s_ * q[:, 0] + c * q[:, 1]


# the whole model turned by the mean yaw of the pauldron and knee-guard pairs (sym_yaw on the torso was not robust:
# the fused hair and the bodice; the eye, pauldron, knee and foot pairs agree within 4 deg)
yaws = {'pauldrons': pair_yaw(11, 12), 'knees': pair_yaw(6, 7), 'feet': pair_yaw(9, 10), 'eyes': pair_yaw(18, 19)}
y0 = (yaws['pauldrons'] + yaws['knees']) / 2
skin = co[vlab == 1]
turn_xy(-y0, np.array([0.0, np.median(skin[:, 1])]))
rep['pair_yaws_deg'] = yaws; rep['model_yaw_deg'] = -y0
# the head turned back over the neck onto the shoulders' line (weight 0 at the neck base -> 1 at the chin line)
yh = pair_yaw(18, 19); ys = pair_yaw(11, 12)
eyes = co[vlab == 3]; piv = np.array([eyes[:, 0].mean(), co[(vlab == 1) & (co[:, 2] > zH)][:, 1].mean()])
zz0, zz1 = zN - 0.01, zH + 0.03
w = np.clip((co[:, 2] - zz0) / (zz1 - zz0), 0, 1); w = w * w * (3 - 2 * w)
apply = np.isin(vlab, [1, 3, 9])
turn_xy(-(yh - ys), piv, w * apply)
rep['head_turn_applied_deg'] = -(yh - ys); rep['head_yaw_after'] = pair_yaw(18, 19) - pair_yaw(11, 12)
# the face mid-plane (between the eyes) onto x = 0 before mirroring, eased over the neck
hx = co[vlab == 3][:, 0].mean()
co[:, 0] -= hx * w * apply
rep['head_x_shift'] = float(hx)
print('YAWS', yaws, 'head turn', rep['head_turn_applied_deg'], 'shift', hx)
# the head above the neck cut (just under the chin) gets its own label: tier C's closed helm and face replace it
NECK_CUT = 0.80
fl_ = vlab[tri[:, 0]]
head_f = (fl_ == 1) & (co[tri].mean(1)[:, 2] > NECK_CUT)
hv_ = np.zeros(len(co), bool); hv_[tri[head_f].ravel()] = True
bv_ = np.zeros(len(co), bool); bv_[tri[(fl_ == 1) & ~head_f].ravel()] = True
vlab[hv_ & ~bv_] = 19                              # the cut ring's vertices stay skin (1)
rep['neck_cut'] = NECK_CUT
np.savez(OUT, co=co, tri=tri, lab=vlab, J=np.array([J[k] for k in sorted(J)]), jnames=np.array(sorted(J)))
rep['counts'] = {int(l): int((vlab[tri[:, 0]] == l).sum()) for l in range(1, 20)}
rep['bounds'] = [co.min(0).round(3).tolist(), co.max(0).round(3).tolist()]
json.dump(rep, open(REP, 'w'), indent=1)
print('ASM', json.dumps(rep))
