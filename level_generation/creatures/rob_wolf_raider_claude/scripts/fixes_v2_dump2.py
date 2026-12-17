"""Fixes v2, dump 2 (one Blender run, no saves of blends):
1. work/diag_v2/fit_diag.blend: the MM9 vertex positions and their dominant bone labels exactly as rig_wr.py reads
   them (every mesh but Body, world space), and the Body's part/chain attributes and positions (fit vertex order).
2. work/rider_rig_v1.blend: Body attribute names/domains/types, material slots and per-polygon material index, UV
   layers, modifiers, parent; edit-bone head/tail/roll/matrix of every bone; scene['rig_offsets']; the rider carry
   pose (rotation_quaternion of every B_* bone and Sword in the Standing action at frame 0).
Writes work/diag_v2/mm9_labels.npz and work/diag_v2/rig_v1_extra.json."""
import json
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wr_common as W  # noqa: E402

D = W.p('work', 'diag_v2')
bpy.ops.wm.open_mainfile(filepath=os.path.join(D, 'fit_diag.blend'))
mpos, mlab = [], []
for o in bpy.data.objects:
    if o.type != 'MESH' or o.name == 'Body':
        continue
    for v in o.data.vertices:
        g = max(v.groups, key=lambda g: g.weight)
        mpos.append(tuple(o.matrix_world @ v.co))
        mlab.append(o.vertex_groups[g.group].name)
body = bpy.data.objects['Body']
me = body.data
n = len(me.vertices)


def attr(m, name):
    a = np.zeros(len(m.vertices), np.int32)
    m.attributes[name].data.foreach_get('value', a)
    return a


co = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices])
np.savez(os.path.join(D, 'mm9_labels.npz'), mpos=np.array(mpos), mlab=np.array(mlab), fit_co=co,
         fit_part=attr(me, 'part'), fit_chain=attr(me, 'chain'), fit_group=attr(me, 'group'),
         bones=np.array([b.name for b in bpy.data.objects['MM9_Rig'].data.bones]))
print('MM9LABELS', len(mpos), sorted(set(mlab))[:5], 'fit verts', n)

bpy.ops.wm.open_mainfile(filepath=W.p('work', 'rider_rig_v1.blend'))
sc = bpy.context.scene
rig = bpy.data.objects['MM9_Rig']
body = bpy.data.objects['Body']
me = body.data
out = {'attributes': [(a.name, a.domain, a.data_type) for a in me.attributes],
       'materials': [m.name if m else None for m in me.materials],
       'material_index_counts': np.bincount([p.material_index for p in me.polygons]).tolist(),
       'uv_layers': [u.name for u in me.uv_layers], 'color_attributes': [c.name for c in me.color_attributes],
       'modifiers': [(m.name, m.type) for m in body.modifiers], 'parent': body.parent.name if body.parent else None,
       'body_matrix_world': [list(r) for r in body.matrix_world], 'rig_matrix_world': [list(r) for r in rig.matrix_world],
       'scene_keys': list(sc.keys()), 'body_keys': list(body.keys()), 'rig_keys': list(rig.keys()),
       'fps': [sc.render.fps, sc.render.fps_base], 'objects': [(o.name, o.type) for o in bpy.data.objects],
       'vertex_groups': [g.name for g in body.vertex_groups], 'shade_smooth': sum(p.use_smooth for p in me.polygons),
       'polys': len(me.polygons), 'verts': len(me.vertices)}
out['rig_offsets'] = json.loads(sc['rig_offsets']) if 'rig_offsets' in sc.keys() else None
out['bones'] = {b.name: {'head': list(b.head_local), 'tail': list(b.tail_local), 'parent': b.parent.name if b.parent else None,
                         'matrix_local': [list(r) for r in b.matrix_local], 'use_deform': b.use_deform,
                         'use_connect': b.use_connect} for b in rig.data.bones}
bpy.context.view_layer.objects.active = rig
for o in bpy.data.objects:
    o.select_set(o == rig)
bpy.ops.object.mode_set(mode='EDIT')
for b in rig.data.edit_bones:
    out['bones'][b.name]['roll'] = b.roll
bpy.ops.object.mode_set(mode='OBJECT')
act = bpy.data.actions['Standing']
rig.animation_data.action = act
if hasattr(rig.animation_data, 'action_slot') and rig.animation_data.action_slot is None and len(act.slots):
    rig.animation_data.action_slot = act.slots[0]
sc.frame_set(0)
out['carry_pose'] = {pb.name: list(pb.rotation_quaternion) for pb in rig.pose.bones
                     if pb.name.startswith('B_') or pb.name == 'Sword'}
sw = bpy.data.objects.get('Scimitar')
out['scimitar'] = {'parent': sw.parent.name if sw and sw.parent else None, 'parent_type': sw.parent_type if sw else None,
                   'parent_bone': sw.parent_bone if sw else None,
                   'matrix_world': [list(r) for r in sw.matrix_world] if sw else None,
                   'matrix_parent_inverse': [list(r) for r in sw.matrix_parent_inverse] if sw else None}
json.dump(out, open(os.path.join(D, 'rig_v1_extra.json'), 'w'), indent=1, default=str)
print('EXTRA', json.dumps({k: out[k] for k in ('attributes', 'materials', 'material_index_counts', 'uv_layers',
                                               'modifiers', 'fps', 'objects', 'scene_keys')}))
