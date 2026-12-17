"""Key the solved rider clips (rider_clips_solve.py -> work/rider_clips_v2.npz) into the master: every rider bone
(B_* and Sword) gets its basis (location, quaternion, scale) on every frame of every action; the bones' old curves are
removed first. Saves the blend and the check GLB.
Args: <in blend> <out blend> <npz> <check glb>"""
import json
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clips_mm9 as C  # noqa: E402
import wr_common as W  # noqa: E402

SRC, OUT, NPZ, GLB = W.args()[:4]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
rig = bpy.data.objects['MM9_Rig']
body = bpy.data.objects['Body']
D = np.load(NPZ, allow_pickle=True)
names = [str(x) for x in D['rider_names']]


def assign(act):
    rig.animation_data.action = act
    if hasattr(rig.animation_data, 'action_slot') and rig.animation_data.action_slot is None and len(act.slots):
        rig.animation_data.action_slot = act.slots[0]


def drop_curves(act, bones):
    paths = {f'pose.bones["{b}"].{p}' for b in bones for p in ('location', 'rotation_quaternion', 'scale',
                                                                 'rotation_euler')}
    n = 0
    if hasattr(act, 'layers') and len(act.layers):
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for fc in [fc for fc in cb.fcurves if fc.data_path in paths]:
                        cb.fcurves.remove(fc)
                        n += 1
    else:
        for fc in [fc for fc in act.fcurves if fc.data_path in paths]:
            act.fcurves.remove(fc)
            n += 1
    return n


rep = {}
for pb in rig.pose.bones:
    if pb.name in names:
        pb.rotation_mode = 'QUATERNION'
for a in bpy.data.actions:
    key = 'basis_' + a.name
    if key not in D:
        rep[a.name] = 'no solution: left as is'
        continue
    B = D[key]
    f0, f1 = (int(round(x)) for x in a.frame_range)
    assert B.shape[0] == f1 - f0 + 1, (a.name, B.shape, f0, f1)
    dropped = drop_curves(a, names)
    assign(a)
    for k, f in enumerate(range(f0, f1 + 1)):
        for j, nm in enumerate(names):
            pb = rig.pose.bones[nm]
            M = Matrix(B[k, j].tolist())
            loc, q, s = M.decompose()
            pb.location = loc
            pb.rotation_quaternion = q
            pb.scale = s
            pb.keyframe_insert('location', frame=f, group=nm)
            pb.keyframe_insert('rotation_quaternion', frame=f, group=nm)
            pb.keyframe_insert('scale', frame=f, group=nm)
    # quaternion continuity per bone and linear interpolation (the keys are every frame)
    for fc in C.fcurves(a):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    rep[a.name] = {'frames': [f0, f1], 'curves_dropped': dropped}
    # check: Blender's basis after the keys == the solution
    err = 0.0
    for k in (0, (f1 - f0) // 2, f1 - f0):
        sc.frame_set(f0 + k)
        for j, nm in enumerate(names):
            err = max(err, float(np.abs(np.array(rig.pose.bones[nm].matrix_basis) - B[k, j]).max()))
    rep[a.name]['basis_err'] = err
    print('KEYED', a.name, json.dumps(rep[a.name]))

assign(bpy.data.actions['Standing'])
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
sc.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SAVED', OUT)
for o in bpy.data.objects:
    o.select_set(o in (body, rig))
bpy.context.view_layer.objects.active = rig
os.makedirs(os.path.dirname(GLB), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=GLB, use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
                          export_frame_step=1, export_skins=True, export_all_influences=False,
                          export_attributes=False, export_morph=False, export_materials='NONE',
                          export_reset_pose_bones=True, export_anim_slide_to_zero=True)
print('EXPORTED', GLB)
json.dump(rep, open(os.path.join(os.path.dirname(OUT), 'rider_clips_apply_v5.json'), 'w'), indent=1)
