"""Rider rig v1, stage 'pose' (one Blender run, after 'rig'):
1. Scimitar: the Meshy sword re-framed (origin at the grip centre, +Y along the grip toward the tip, +X toward the
   convex cutting edge), scaled to SWORD_LEN, welded, decimated to about 1,200 triangles, material 'scimitar', parented
   to the Sword bone at its rest frame (the attachment convention of mm7_m246: the prop mesh is in the Sword joint's
   space).
2. The seated carry pose solved offline by scripts/rider_solve.py on the real skin (trunk lean, right arm carry with
   the scimitar, fist round the handle, left hand gripping the saddle horn bar): its per-bone rotation deltas are
   applied as pose rotations. Without work/rider_solve_v1.json the rider stays in its rest pose (first run: the
   exported GLB feeds the solver). The rider's bones are keyed constant in all eight wolf actions.
3. Saves work/rider_rig_v1.blend, export/check/rider_v1_check.glb (body and skeleton, eight actions) and
   work/rider_pose_v1.npz / work/rider_pose_v1.json for the offline gates and the prop GLB.
Args: none."""
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rider_lib as RL  # noqa: E402
import wr_common as W  # noqa: E402

work = lambda *a: W.p('work', *a)  # noqa: E731
S1 = json.load(open(work('rider_rig_stage1.json')))
PROF = json.load(open(work('scimitar_profile.json')))
SW = S1['sword_socket']
SWORD_LEN = SW['sword_len']
SWORD_TRIS = 1200
REP = {}

bpy.ops.wm.open_mainfile(filepath=work('rider_rig_stage1.blend'))
sc = bpy.context.scene
rig = bpy.data.objects['MM9_Rig']
body = bpy.data.objects['Body']
me = body.data
bones = rig.data.bones
if rig.animation_data:
    rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
CO = np.array([v.co[:] for v in me.vertices])


def iattr(name):
    a = np.zeros(len(me.vertices), int)
    me.attributes[name].data.foreach_get('value', a)
    return a


piece, group, gh = iattr('piece'), iattr('group'), iattr('graft_hand')
rider = group == 3
HEAD = {b.name: np.array(b.head_local[:]) for b in bones}
TAIL = {b.name: np.array(b.tail_local[:]) for b in bones}
RR = {b.name: np.array(b.matrix_local.to_3x3()) for b in bones}
PAR = {b.name: (b.parent.name if b.parent else None) for b in bones}
RB = [b.name for b in bones if b.name.startswith('B_') or b.name == 'Sword']
gi = {g.index: g.name for g in body.vertex_groups}
dom = np.array([''] * len(me.vertices), dtype=object)
domw = np.zeros(len(me.vertices))
for v in me.vertices:
    best = max(((gi[g.group], g.weight) for g in v.groups if gi[g.group] != 'RIDER'), key=lambda t: t[1],
               default=('', 0))
    dom[v.index], domw[v.index] = best
dom = dom.astype(str)

# ------------------------------------------------------------------ 1. scimitar
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=W.p(PROF['glb']))
new = [o for o in set(bpy.data.objects) - before]
meshes = [o for o in new if o.type == 'MESH']
for o in bpy.data.objects:
    o.select_set(o in meshes)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1:
    bpy.ops.object.join()
sw = bpy.context.view_layer.objects.active
for o in new:
    if o != sw and o.name in bpy.data.objects:
        bpy.data.objects.remove(o, do_unlink=True)
sw.parent = None
sw.data.transform(sw.matrix_world)
sw.matrix_world = Matrix.Identity(4)
g2b = lambda v: np.array([v[0], -v[2], v[1]])  # noqa: E731   glTF -> Blender (the importer's conversion)
Yb = RL.unit(g2b(PROF['grip_axis']))
cb = g2b(PROF['grip_centre'])
Xb = RL.unit(np.array([-1.0, 0, 0]) - Yb * (-Yb[0]))     # convex edge: Meshy -X
Zb = np.cross(Xb, Yb)
M = np.eye(4)
M[:3, :3] = np.vstack([Xb, Yb, Zb]) * SWORD_LEN
M[:3, 3] = -(np.vstack([Xb, Yb, Zb]) @ cb) * SWORD_LEN
sw.data.transform(Matrix(M.tolist()))
bm = bmesh.new()
bm.from_mesh(sw.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5 * SWORD_LEN)
bm.to_mesh(sw.data)
bm.free()
while sw.data.uv_layers:
    sw.data.uv_layers.remove(sw.data.uv_layers[0])
tris0 = sum(len(p.vertices) - 2 for p in sw.data.polygons)
for o in bpy.data.objects:
    o.select_set(o == sw)
bpy.context.view_layer.objects.active = sw
dm = sw.modifiers.new('Dec', 'DECIMATE')
dm.ratio = min(1.0, SWORD_TRIS / tris0)
dm.use_collapse_triangulate = True
bpy.ops.object.modifier_apply(modifier=dm.name)
sw.name = 'Scimitar'
sw.data.name = 'Scimitar'
sw.data.materials.clear()
mat = bpy.data.materials.get('scimitar') or bpy.data.materials.new('scimitar')
mat.diffuse_color = (0.78, 0.78, 0.8, 1.0)
sw.data.materials.append(mat)
SV = np.array([v.co[:] for v in sw.data.vertices])
ST = np.array([list(p.vertices) for p in sw.data.polygons if len(p.vertices) == 3])
REP['scimitar'] = {'tris_meshy': tris0, 'tris': int(len(ST)), 'length': round(float(np.ptp(SV[:, 1])), 4),
                   'y_range': [round(float(SV[:, 1].min()), 4), round(float(SV[:, 1].max()), 4)],
                   'grip_local_y': [round((y - PROF['grip_centre'][1]) * SWORD_LEN, 4) for y in PROF['grip_y']],
                   'grip_len': round((PROF['grip_y'][1] - PROF['grip_y'][0]) * SWORD_LEN, 4),
                   'grip_radius': round(PROF['grip_radius_median'] * SWORD_LEN, 4),
                   'palm_span': SW['palm_span'], 'scale_from_meshy': SWORD_LEN}
REP['scimitar']['grip_over_palm'] = round(REP['scimitar']['grip_len'] / SW['palm_span'], 3)
sw.parent = rig
sw.parent_type = 'BONE'
sw.parent_bone = 'Sword'
bpy.context.view_layer.update()
sw.matrix_world = rig.matrix_world @ bones['Sword'].matrix_local
bpy.context.view_layer.update()
REP['scimitar']['parent'] = 'MM9_Rig/Sword'

# ------------------------------------------------------------------ 2. the solved rider pose (rider_solve.py)
# Per rider bone a rotation delta d about its head, relative to its parent's, in the rest world frame (Blender
# axes): the pose-bone rotation is Q = R^T d R (R the bone's rest frame). Without the solve file (first run) the
# rider stays in its rest pose, so the exported GLB can feed the solver.
SOLVE = work('rider_solve_v1.json')
Q = {}
if os.path.exists(SOLVE):
    SOL = json.load(open(SOLVE))
    for nm, d in SOL['deltas'].items():
        Q[nm] = RR[nm].T @ np.array(d) @ RR[nm]
    REP['solve'] = SOL['report']
else:
    REP['solve'] = None
for nm in RB:
    Q.setdefault(nm, np.eye(3))
for nm, Qm in Q.items():
    pb = rig.pose.bones[nm]
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = Quaternion(RL.mat_quat(Qm).tolist())
    pb.location = (0, 0, 0)
bpy.context.view_layer.update()
if REP['solve']:
    car = REP['solve']['carry_R']
    swm = np.array(rig.pose.bones['Sword'].matrix)
    fist = swm[:3, 3] + swm[:3, 1] * SW['y_off']
    REP['apply_check'] = {
        'blade_dir_err_deg': round(math.degrees(math.acos(min(1.0, float(swm[:3, 1] @ np.array(car['blade_dir']))))), 3),
        'fist_err': round(float(np.linalg.norm(fist - np.array(car['fist']))), 5)}
POSE = {nm: rig.pose.bones[nm].rotation_quaternion.copy() for nm in RB}

# ------------------------------------------------------------------ 5. keys in every action
acts = [a for a in bpy.data.actions]
rig.animation_data_create()
for act in acts:
    rig.animation_data.action = act
    if hasattr(rig.animation_data, 'action_slot') and rig.animation_data.action_slot is None and len(act.slots):
        rig.animation_data.action_slot = act.slots[0]
    f0, f1 = [int(round(x)) for x in act.frame_range]
    for nm in RB:
        pb = rig.pose.bones[nm]
        pb.rotation_quaternion = POSE[nm]
        for f in sorted({f0, f1}):
            pb.keyframe_insert('rotation_quaternion', frame=f, group=nm)
REP['actions'] = {a.name: [round(x, 2) for x in a.frame_range] for a in acts}
rig.animation_data.action = bpy.data.actions['Standing']
sc.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=work('rider_rig_v1.blend'))
GLB = W.p('export', 'check', 'rider_v1_check.glb')
os.makedirs(os.path.dirname(GLB), exist_ok=True)
for o in bpy.data.objects:
    o.select_set(o in (body, rig))
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=GLB, use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
                          export_frame_step=1, export_skins=True, export_all_influences=False,
                          export_attributes=False, export_morph=False, export_materials='NONE',
                          export_reset_pose_bones=True, export_anim_slide_to_zero=True)
tris = np.array([list(p.vertices) for p in me.polygons if len(p.vertices) == 3])
quads = [list(p.vertices) for p in me.polygons if len(p.vertices) > 3]
for qd in quads:
    for i in range(1, len(qd) - 1):
        tris = np.vstack([tris, [qd[0], qd[i], qd[i + 1]]])
np.savez(work('rider_pose_v1.npz'), co=CO, tris=tris, piece=piece, group=group, graft_hand=gh, dom=dom,
         sword_v=SV, sword_t=ST, sword_rest=np.array(bones['Sword'].matrix_local), sword_y_off=SW['y_off'])
json.dump(REP, open(work('rider_pose_v1.json'), 'w'), indent=1, default=str)
print('SCIMITAR', json.dumps(REP['scimitar']))
print('APPLY', json.dumps(REP.get('apply_check')))
print('EXPORTED', GLB)
