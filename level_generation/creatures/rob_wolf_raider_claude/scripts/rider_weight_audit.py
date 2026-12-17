"""Audit the rider's garment weight rules on the exported check GLB (what the engine skins with).
Checks: rigid head pieces, anklets rigid on a calf, pauldron arm share <= 0.5, hair/disc/beads/belt without arm
weight, trousers-legs piece on pelvis and leg bones only, wolf vertices with no rider bone, at most four influences.
Writes the result into work/rider_rig_v1.json under 'weight_audit' and prints it.
Usage: python3 rider_weight_audit.py"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

N = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(N.parents[0] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

g = Glb(str(N / 'export' / 'check' / 'rider_v1_check.glb'))
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
JN = np.array([names[j] for j in m.joints])
SK = [p for p in m.primitives if p['skinned']]
X0 = np.vstack([p['positions'] for p in SK])
JI = np.vstack([p['joints'] for p in SK])
WT = np.vstack([p['weights'] for p in SK])
D = np.load(N / 'work' / 'rider_pose_v1.npz', allow_pickle=True)
co = D['co']
dist, idx = cKDTree(np.c_[co[:, 0], co[:, 2], -co[:, 1]]).query(X0)
piece, group = D['piece'][idx], D['group'][idx]
RIDER = group == 3
BN = JN[JI]                                            # (v, 4) bone names


def share(mask, pred):
    w = np.where(pred(BN[mask]), WT[mask], 0).sum(1)
    return w


def is_arm(side=None):
    sides = 'LR' if side is None else side
    arms = [f'B_{s}_{b}' for s in sides for b in ('UpperArm', 'Forearm', 'Hand')]
    return lambda b: np.isin(b, arms) | np.char.startswith(b.astype(str), 'B_L_Finger') & ('L' in sides) | \
        np.char.startswith(b.astype(str), 'B_R_Finger') & ('R' in sides)


HAIR = [7, 13, 20, 23, 26, 32, 34, 36, 39, 49, 53, 54]
HEAD_RIGID = [15, 33, 8, 12, 6, 18, 38, 51]
NOARM = [21, 10, 16, 45, 47, 50, 37]
R = {}
m_ = RIDER & np.isin(piece, HEAD_RIGID)
R['head_rigid'] = {'verts': int(m_.sum()), 'min_head_weight': round(float(share(m_, lambda b: b == 'B_Head').min()), 4)}
m_ = RIDER & (piece == 31)
R['anklets_rigid_calf'] = {'verts': int(m_.sum()), 'min_calf_weight': round(float(share(
    m_, lambda b: np.isin(b, ['B_L_Calf', 'B_R_Calf'])).min()), 4)}
m_ = RIDER & np.isin(piece, [3, 11])
R['pauldron_arm_share'] = {'verts': int(m_.sum()), 'max': round(float(share(m_, is_arm()).max()), 4)}
for nm, pcs in (('hair', HAIR), ('disc_beads_belt', NOARM)):
    m_ = RIDER & np.isin(piece, pcs)
    R[f'{nm}_arm_weight'] = {'verts': int(m_.sum()), 'max': round(float(share(m_, is_arm()).max()), 4)}
LEGB = ['B_Rider', 'B_Pelvis'] + [f'B_{s}_{b}' for s in 'LR' for b in ('Thigh', 'Calf', 'Foot', 'Toe0')]
m_ = RIDER & (piece == 0)
R['trousers_legs_on_pelvis_legs'] = {'verts': int(m_.sum()),
                                     'min_share': round(float(share(m_, lambda b: np.isin(b, LEGB)).min()), 4)}
m_ = ~RIDER
R['wolf_rider_bone_weight'] = {'verts': int(m_.sum()), 'max': round(float(share(
    m_, lambda b: np.char.startswith(b.astype(str), 'B_') | (b == 'Sword')).max()), 6)}
m_ = RIDER
R['rider_on_wolf_bones'] = {'max': round(float(share(
    m_, lambda b: ~(np.char.startswith(b.astype(str), 'B_') | (b == 'Sword'))).max()), 6)}
R['max_influences'] = int((WT > 1e-6).sum(1).max())
R['rider_verts'] = int(RIDER.sum())
R['label_match_max'] = float(dist.max())
m_ = RIDER & (piece == 0)
sh = share(m_, lambda b: np.isin(b, LEGB))
low = np.where(m_)[0][sh < 0.9]
from collections import Counter
c = Counter()
for v in low:
    for b, w in zip(BN[v], WT[v]):
        if w > 0.05 and b not in LEGB:
            c[str(b)] += 1
R["trousers_off_rule"] = {"verts_below_0.9": int(len(low)), "other_bones": dict(c.most_common(6)),
                         "z_range_gltf_y": [round(float(X0[low][:, 1].min()), 3), round(float(X0[low][:, 1].max()), 3)] if len(low) else None}
inv = np.linalg.inv(m.inverse_binds)
jy = {str(JN[k]): round(float(inv[k][1, 3]), 3) for k in range(len(JN)) if str(JN[k]) in ("B_Rider", "B_Pelvis", "B_Spine", "B_Spine1")}
sw = np.where(BN == "B_Spine", WT, 0).sum(1)
bins = np.arange(1.7, 2.5, 0.1)
R["trousers_spine_by_height"] = {"joint_heights": jy, "bins": [[round(float(b), 2), int(((X0[:, 1] >= b) & (X0[:, 1] < b + 0.1) & m_).sum()), round(float(sw[(X0[:, 1] >= b) & (X0[:, 1] < b + 0.1) & m_].max(initial=0)), 3)] for b in bins]}
print(json.dumps(R, indent=1))
J = N / 'work' / 'rider_rig_v1.json'
d = json.loads(J.read_text())
d['weight_audit'] = R
J.write_text(json.dumps(d, indent=1))
