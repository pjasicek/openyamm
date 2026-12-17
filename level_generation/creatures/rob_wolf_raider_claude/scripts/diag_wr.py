"""Diagnostics on the wolf anim blend (read-only): where the rider is inside the wolf body, and which spine bone suits
each tack piece and the rider seat when rigid.

Args: <anim blend> <out json>
1. Rider vertices inside the wolf body (nearest wolf-body face, its normal side) at bind and per clip at the worst
   frame: by rider piece, depth, position and the wolf bone dominating the nearest body vertex.
2. Candidates: each tack piece and the rider's seat (trouser vertices within 1.5 % of the wolf length of the body)
   rigid on Bone33 / Bone35 / Bone32 / Bone26, over every frame of every clip: the deepest new penetration of the body
   into the piece (relative to bind) and the largest gap opening of the vertices that touch the body at bind.
"""
import json
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clips_mm9 as C  # noqa: E402
import wr_common as W  # noqa: E402

SRC, OUTJ = W.args()[:2]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
rig = bpy.data.objects['MM9_Rig']
body = bpy.data.objects['Body']
me = body.data
n = len(me.vertices)


def attr(name):
    a = np.zeros(n, np.int32)
    me.attributes[name].data.foreach_get('value', a)
    return a


group, piece = attr('group'), attr('piece')
rest = np.array([tuple(v.co) for v in me.vertices])
bones = [b.name for b in rig.data.bones]
bidx = {b: i for i, b in enumerate(bones)}
vgn = [g.name for g in body.vertex_groups]
Wb = np.zeros((n, len(bones)))
for v in me.vertices:
    for g in v.groups:
        if vgn[g.group] in bidx:
            Wb[v.index, bidx[vgn[g.group]]] = g.weight
dom = np.array(bones)[Wb.argmax(1)]
faces = [list(p.vertices) for p in me.polygons if all(group[i] == 0 for i in p.vertices)]
G = json.load(open(W.p('work', 'groups_v1.json')))
kind = {d['piece']: d['kind'] for d in G['pieces']}
SPINE = ['Bone33', 'Bone35', 'Bone32', 'Bone26']
CLIPS = ['Standing', 'Walking', 'Running', 'Fidget', 'AttackMelee', 'Hit', 'Death', 'Dead']


def assign(act):
    rig.animation_data.action = act
    if hasattr(rig.animation_data, 'action_slot') and rig.animation_data.action_slot is None and len(act.slots):
        rig.animation_data.action_slot = act.slots[0]


def mats():
    return {pb.name: np.array(pb.matrix) @ np.array(pb.bone.matrix_local.inverted()) for pb in rig.pose.bones}


def skin(S, rows):
    Ph = np.hstack([rest[rows], np.ones((len(rows), 1))])
    out = np.zeros((len(rows), 3))
    for name, M in S.items():
        w = Wb[rows, bidx[name]]
        if w.any():
            out += w[:, None] * (Ph @ M.T)[:, :3]
    return out


def rigid(M, rows):
    Ph = np.hstack([rest[rows], np.ones((len(rows), 1))])
    return (Ph @ M.T)[:, :3]


def signed(bvh, pts):
    out = np.empty(len(pts))
    near = np.empty(len(pts), int)
    for k, p in enumerate(pts):
        loc, nrm, idx, d = bvh.find_nearest(Vector(p))
        out[k] = d if (Vector(p) - loc).dot(nrm) >= 0 else -d
        near[k] = idx
    return out, near


body_ids = np.nonzero(group == 0)[0]
kb = KDTree(len(body_ids))
for j, i in enumerate(body_ids):
    kb.insert(Vector(rest[i]), j)
kb.balance()
bind_bvh = BVHTree.FromPolygons([tuple(p) for p in rest], faces)
rider = np.nonzero(group == 3)[0]
sd_r0, _ = signed(bind_bvh, rest[rider])
wolf_len = float(np.ptp(rest[group <= 1][:, 1]))
rep = {'wolf_len': wolf_len}


def describe(ids, sd):
    out = {}
    for k in sorted(set(piece[ids].tolist())):
        m = piece[ids] == k
        sel = ids[m]
        deepest = sel[np.argmin(sd[m])]
        near_bone = dom[body_ids[kb.find(Vector(rest[deepest]))[1]]]
        out[f'{k} {kind[k]}'] = {'verts': int(m.sum()), 'deepest': round(float(sd[m].min()), 4),
                                 'at_rest_pos': np.round(rest[deepest], 3).tolist(), 'near_wolf_bone': near_bone}
    return out


inside0 = sd_r0 < -0.001
rep['rider_inside_at_bind'] = describe(rider[inside0], sd_r0[inside0])
print('BINDINSIDE', json.dumps(rep['rider_inside_at_bind']))
# candidates
tack_pieces = sorted(set(piece[group == 2].tolist()))
sets = {f'tack {k} {kind[k]}': np.nonzero((group == 2) & (piece == k))[0] for k in tack_pieces}
tr = np.nonzero((group == 3) & (piece == 0))[0]
sd_tr0, _ = signed(bind_bvh, rest[tr])
sets['rider seat (trouser contact)'] = tr[np.abs(sd_tr0) < 0.015 * wolf_len]
sd0 = {name: signed(bind_bvh, rest[ids])[0] for name, ids in sets.items()}
cand = {name: {b: {'pen': 0.0, 'gap': 0.0, 'pen_at': '', 'gap_at': ''} for b in SPINE} for name in sets}
per_clip_inside = {}
for clip in CLIPS:
    act = bpy.data.actions[clip]
    assign(act)
    f0, f1 = [int(round(x)) for x in act.frame_range]
    worst = (0.0, None, None)
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        S = mats()
        P = skin(S, np.arange(n))
        bvh = BVHTree.FromPolygons([tuple(p) for p in P], faces)
        sd_r, _ = signed(bvh, P[rider])
        newpen = np.maximum(0, -sd_r) - np.maximum(0, -sd_r0)
        if newpen.max() > worst[0]:
            worst = (float(newpen.max()), f, sd_r.copy())
        for name, ids in sets.items():
            contact = np.abs(sd0[name]) < 0.015 * wolf_len
            for b in SPINE:
                Q = rigid(S[b], ids)
                sd, _ = signed(bvh, Q)
                pen = float((np.maximum(0, -sd) - np.maximum(0, -sd0[name])).max())
                gap = float((sd - sd0[name])[contact].max()) if contact.any() else 0.0
                c = cand[name][b]
                if pen > c['pen']:
                    c['pen'], c['pen_at'] = round(pen, 4), f'{clip} {f}'
                if gap > c['gap']:
                    c['gap'], c['gap_at'] = round(gap, 4), f'{clip} {f}'
    if worst[1] is not None:
        sd_r = worst[2]
        newpen = np.maximum(0, -sd_r) - np.maximum(0, -sd_r0)
        sel = newpen > 0.01
        per_clip_inside[clip] = {'frame': worst[1], 'max_new_pen': round(worst[0], 4),
                                 'pieces': describe(rider[sel], -newpen[sel])}
        print('CLIPINSIDE', clip, json.dumps(per_clip_inside[clip]))
rep['rider_new_penetration_worst_frame'] = per_clip_inside
rep['rigid_candidates'] = cand
for name, c in cand.items():
    print('CAND', name, json.dumps(c))
json.dump(rep, open(OUTJ, 'w'), indent=1)
print('DIAGDONE')
