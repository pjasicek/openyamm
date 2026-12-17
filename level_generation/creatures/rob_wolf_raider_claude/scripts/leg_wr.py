"""Give the rider a left lower leg: the trousers piece (legs and feet) is made symmetric about the rider's midline from
its right half, with weights mirrored (B_R_* <-> B_L_*); the right anklet is copied mirrored as a new piece, rigid on
B_L_Calf; B_L_Calf, B_L_Foot and B_L_Toe0 are re-placed as the mirror of the right ones (rest frames re-cloned from
the humanoid source as rider_rig.py does; scene['rig_offsets'] updated). One Blender run:
  B.sh leg_wr.py [<in blend> <out blend> <check glb>]   (default work/rider_rig_v2.blend -> work/rider_rig_v3.blend)
Writes work/leg_v3.json."""
import json
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rider_lib as RL  # noqa: E402
import wr_common as W  # noqa: E402

A = W.args()
IN = A[0] if len(A) > 0 else W.p('work', 'rider_rig_v2.blend')
OUT = A[1] if len(A) > 1 else W.p('work', 'rider_rig_v3.blend')
GLB = A[2] if len(A) > 2 else W.p('export', 'check', 'rider_v3_check.glb')
MID = json.load(open(W.p('work', 'rider_joints_v1.json')))['midline_x']
SRC = json.load(open(W.p('work', 'source_rest.json')))
TROUSERS, ANKLET_R = 0, 31
REP = {'in': IN, 'out': OUT, 'midline_x': MID}

bpy.ops.wm.open_mainfile(filepath=IN)
rig = bpy.data.objects['MM9_Rig']
body = bpy.data.objects['Body']
me = body.data
vg = {g.name: g.index for g in body.vertex_groups}
for n in list(vg):
    if n.startswith('B_R_') and 'B_L_' + n[4:] not in vg:
        body.vertex_groups.new(name='B_L_' + n[4:])
vg = {g.name: g.index for g in body.vertex_groups}
swap = {}
for n, i in vg.items():
    if n.startswith('B_R_'):
        swap[i] = vg.get('B_L_' + n[4:], i)
    elif n.startswith('B_L_'):
        swap[i] = vg.get('B_R_' + n[4:], i)

bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
li_piece = bm.verts.layers.int['piece']
li_group = bm.verts.layers.int['group']
dl = bm.verts.layers.deform.active
REP['before'] = {'verts': len(bm.verts), 'faces': len(bm.faces)}
other_before = sum(1 for v in bm.verts if not (v[li_group] == 3 and v[li_piece] == TROUSERS))

# --- 1. trousers symmetric from the right half (x < MID) ---------------------------------------------------------
tv = [v for v in bm.verts if v[li_group] == 3 and v[li_piece] == TROUSERS]
right_before = np.array([tuple(v.co) for v in tv if v.co.x < MID - 1e-4])
REP['trousers_before'] = {'verts': len(tv), 'right': int(len(right_before)),
                          'left': int(sum(1 for v in tv if v.co.x > MID + 1e-4))}
for v in tv:
    v.co.x -= MID
tset = set(tv)
tf = list({f for v in tv for f in v.link_faces})
te = list({e for v in tv for e in v.link_edges})
assert all(all(x in tset for x in f.verts) for f in tf), 'trousers share faces with another piece'
res = bmesh.ops.symmetrize(bm, input=tv + te + tf, direction='-X', dist=1e-5)
bm.verts.ensure_lookup_table()
tv2 = [v for v in bm.verts if v[li_group] == 3 and v[li_piece] == TROUSERS]
for v in tv2:
    v.co.x += MID
right_after = np.array([tuple(v.co) for v in tv2 if v.co.x < MID - 1e-4])
# the right half must have stayed (else the direction was the wrong way round)
from mathutils.kdtree import KDTree  # noqa: E402
kd = KDTree(len(right_after))
for i, p in enumerate(right_after):
    kd.insert(Vector(p), i)
kd.balance()
miss = max(kd.find(Vector(p))[2] for p in right_before[::7])
REP['right_half_kept_max_dist'] = float(miss)
assert miss < 0.03, f'symmetrize kept the wrong half ({miss})'
left_new = [v for v in tv2 if v.co.x > MID + 1e-5]
for v in left_new:
    d = v[dl]
    items = list(d.items())
    d.clear()
    for gi, w in items:
        d[swap.get(gi, gi)] = w
REP['trousers_after'] = {'verts': len(tv2), 'right': int(len(right_after)), 'left': len(left_new)}
assert sum(1 for v in bm.verts if not (v[li_group] == 3 and v[li_piece] == TROUSERS)) == other_before

# --- 2. left anklet: the right one mirrored, rigid on B_L_Calf ----------------------------------------------------
new_piece = max(v[li_piece] for v in bm.verts) + 1
av = [v for v in bm.verts if v[li_group] == 3 and v[li_piece] == ANKLET_R]
af = list({f for v in av for f in v.link_faces})
ae = list({e for v in av for e in v.link_edges})
dup = bmesh.ops.duplicate(bm, geom=av + ae + af)
nv = [g for g in dup['geom'] if isinstance(g, bmesh.types.BMVert)]
nf = [g for g in dup['geom'] if isinstance(g, bmesh.types.BMFace)]
for v in nv:
    v.co.x = 2 * MID - v.co.x
    v[li_piece] = new_piece
    d = v[dl]
    d.clear()
    d[vg['B_L_Calf']] = 1.0
bmesh.ops.reverse_faces(bm, faces=nf)
REP['anklet_left'] = {'piece': int(new_piece), 'verts': len(nv), 'faces': len(nf)}
bm.to_mesh(me)
bm.free()
me.update()
REP['after'] = {'verts': len(me.vertices), 'faces': len(me.polygons),
                'tris': int(sum(len(p.vertices) - 2 for p in me.polygons))}

# --- 3. left lower-leg bones: mirror of the right ----------------------------------------------------------------
B = rig.data.bones
M = np.diag([-1.0, 1.0, 1.0])


def mir(p):
    q = np.array(p, float)
    q[0] = 2 * MID - q[0]
    return q


head = {n: mir(B['B_R_' + n[4:]].head_local) for n in ('B_L_Calf', 'B_L_Foot', 'B_L_Toe0')}
REP['moved_heads'] = {n: round(float(np.linalg.norm(head[n] - np.array(B[n].head_local))), 4) for n in head}
offs = json.loads(bpy.context.scene['rig_offsets'])
rot, tail = {}, {}
for n in ('B_L_Calf', 'B_L_Foot'):
    c = SRC[n]['child']
    q = RL.swing(np.array(SRC[n]['seg']), head[c] - head[n])
    offs[n]['q'] = np.round(q, 6).tolist()
    rot[n] = q @ np.array(SRC[n]['rot'])
    tail[n] = float(np.linalg.norm(head[c] - head[n]))
q = np.array(offs['B_L_Foot']['q'])
offs['B_L_Toe0']['q'] = np.round(q, 6).tolist()
rot['B_L_Toe0'] = q @ np.array(SRC['B_L_Toe0']['rot'])
tail['B_L_Toe0'] = float(np.linalg.norm(head['B_L_Toe0'] - head['B_L_Foot'])) * 0.45
bpy.context.view_layer.objects.active = rig
for o in bpy.data.objects:
    o.select_set(o == rig)
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones
for n in ('B_L_Calf', 'B_L_Foot', 'B_L_Toe0'):
    R = rot[n]
    eb[n].head = Vector(head[n].tolist())
    eb[n].tail = Vector((head[n] + R[:, 1] * max(tail[n], 0.02)).tolist())
    eb[n].align_roll(Vector(R[:, 2].tolist()))
bpy.ops.object.mode_set(mode='OBJECT')
bpy.context.scene['rig_offsets'] = json.dumps(offs)
# mirror check of the rest frames: left = M R_right M (columns x flipped per the humanoid source convention)
err = {}
for n in ('B_L_Calf', 'B_L_Foot', 'B_L_Toe0'):
    RLm = np.array(rig.data.bones[n].matrix_local.to_3x3())
    RRm = np.array(rig.data.bones['B_R_' + n[4:]].matrix_local.to_3x3())
    err[n] = round(RL.angle_deg(RLm @ rot[n].T), 4)
    REP.setdefault('mirror_axes_dot', {})[n] = np.round(np.sum((M @ RRm) * RLm, axis=0), 3).tolist()
REP['frame_error_deg'] = err
print('LEG', json.dumps({k: REP[k] for k in ('trousers_before', 'trousers_after', 'right_half_kept_max_dist',
                                             'anklet_left', 'after', 'moved_heads', 'frame_error_deg',
                                             'mirror_axes_dot')}))
rig.animation_data.action = bpy.data.actions['Standing']
bpy.context.scene.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
for o in bpy.data.objects:
    o.select_set(o in (body, rig))
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=GLB, use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True,
                          export_frame_step=1, export_skins=True, export_all_influences=False,
                          export_attributes=False, export_morph=False, export_materials='NONE',
                          export_reset_pose_bones=True, export_anim_slide_to_zero=True)
json.dump(REP, open(W.p('work', 'leg_v3.json'), 'w'), indent=1, default=float)
print('SAVED', OUT, GLB)
