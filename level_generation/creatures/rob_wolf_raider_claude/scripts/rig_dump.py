"""Dump the master for the offline rider-clip solver (one Blender run, nothing saved to the blend):
rest frames (matrix_local), parents, the mesh (rest positions, triangles, dense weights, group/piece/graft_hand), the
rider's carry pose (basis rotations at Standing frame 0) and, per action and frame, every bone's pose matrix
(armature space). Also a skinning self-check (numpy vs Blender's evaluated mesh).
Args: <blend> <out npz>"""
import json
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wr_common as W  # noqa: E402

BLEND, OUT = W.args()[:2]
bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
rig = bpy.data.objects['MM9_Rig']
body = bpy.data.objects['Body']
me = body.data
names = [b.name for b in rig.data.bones]
bi = {n: i for i, n in enumerate(names)}
parent = np.array([bi[b.parent.name] if b.parent else -1 for b in rig.data.bones])
rest = np.array([np.array(b.matrix_local) for b in rig.data.bones])
n = len(me.vertices)
co = np.empty(n * 3)
me.vertices.foreach_get('co', co)
co = co.reshape(-1, 3)
tris = []
for p in me.polygons:
    v = list(p.vertices)
    for k in range(1, len(v) - 1):
        tris.append((v[0], v[k], v[k + 1]))
Wd = np.zeros((n, len(names)), np.float32)
gname = {g.index: g.name for g in body.vertex_groups}
for v in me.vertices:
    for g in v.groups:
        nm = gname[g.group]
        if nm in bi:
            Wd[v.index, bi[nm]] = g.weight


def iattr(name):
    a = np.zeros(n, np.int32)
    me.attributes[name].data.foreach_get('value', a)
    return a


def assign(act):
    rig.animation_data.action = act
    if hasattr(rig.animation_data, 'action_slot') and rig.animation_data.action_slot is None and len(act.slots):
        rig.animation_data.action_slot = act.slots[0]


assign(bpy.data.actions['Standing'])
sc.frame_set(0)
carry = np.array([np.array(pb.matrix_basis) for pb in rig.pose.bones])
out = {'names': np.array(names), 'parent': parent, 'rest': rest, 'co': co, 'tris': np.array(tris), 'W': Wd,
       'group': iattr('group'), 'piece': iattr('piece'), 'graft_hand': iattr('graft_hand'), 'carry': carry,
       'fps': sc.render.fps / sc.render.fps_base, 'rig_offsets': sc['rig_offsets']}
acts = sorted(a.name for a in bpy.data.actions)
out['actions'] = np.array(acts)
for a in acts:
    act = bpy.data.actions[a]
    assign(act)
    f0, f1 = (int(round(x)) for x in act.frame_range)
    mats = []
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        mats.append([np.array(pb.matrix) for pb in rig.pose.bones])
    out['pose_' + a] = np.array(mats)
    out['frames_' + a] = np.array([f0, f1])
# skinning self-check on Walking frame 7
assign(bpy.data.actions['Walking'])
sc.frame_set(7)
M = np.array([np.array(pb.matrix) for pb in rig.pose.bones])
S = M @ np.linalg.inv(rest)
P = np.einsum('vj,jab,vb->va', Wd, S, np.c_[co, np.ones(n)])[:, :3]
dg = bpy.context.evaluated_depsgraph_get()
ev = body.evaluated_get(dg)
m2 = ev.to_mesh()
e = np.empty(len(m2.vertices) * 3, np.float32)
m2.vertices.foreach_get('co', e)
ev.to_mesh_clear()
chk = float(np.abs(P - e.reshape(-1, 3)).max())
out['skin_check'] = chk
np.savez_compressed(OUT, **out)
print('DUMP', json.dumps({'bones': len(names), 'verts': n, 'tris': len(tris), 'actions': acts, 'skin_check': chk}))
