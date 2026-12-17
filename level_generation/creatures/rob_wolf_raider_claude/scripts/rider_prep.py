"""Rider rig v1, preparation in one Blender run (one heavy slot); the MPFB hands are mpfb_hands_wr.py:
  1. dump   work/wolf_rig_v1.blend -> work/rider_dump_v1.npz: Body rest vertices (world), triangles, polygons, edges,
            int attributes piece/group, normals, bone weights (dense), MM9_Rig bones (head, tail, matrix_local).
  2. views  review/rider_v1/prep_*.png: the rider alone (wolf hidden, horn shown) from six sides and close-ups of
            both hands (Workbench, coloured by piece).
Args: none (paths are the project's)."""
import json
import math
import os
import runpy
import sys

import addon_utils
import bmesh
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wr_common as W  # noqa: E402

work = lambda *a: W.p('work', *a)  # noqa: E731
REV = W.p('review', 'rider_v1')
os.makedirs(REV, exist_ok=True)
# ------------------------------------------------------------------ 1. dump
bpy.ops.wm.open_mainfile(filepath=work('wolf_rig_v1.blend'))
arm = bpy.data.objects['MM9_Rig']
body = bpy.data.objects['Body']
me = body.data
n = len(me.vertices)
co = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices])
nrm = np.array([tuple((body.matrix_world.to_3x3() @ v.normal).normalized()) for v in me.vertices])


def iattr(name):
    a = np.zeros(n, np.int32)
    me.attributes[name].data.foreach_get('value', a)
    return a


me.calc_loop_triangles()
tris = np.array([tuple(t.vertices) for t in me.loop_triangles], np.int32)
tri_poly = np.array([t.polygon_index for t in me.loop_triangles], np.int32)
poly_len = np.array([len(p.vertices) for p in me.polygons], np.int32)
poly_idx = np.array([i for p in me.polygons for i in p.vertices], np.int32)
edges = np.array([tuple(e.vertices) for e in me.edges], np.int32)
bones = [b.name for b in arm.data.bones]
bidx = {b: i for i, b in enumerate(bones)}
vgn = {g.index: g.name for g in body.vertex_groups}
Wt = np.zeros((n, len(bones)), np.float32)
rider_grp = np.zeros(n, np.float32)
for v in me.vertices:
    for g in v.groups:
        nm = vgn[g.group]
        if nm in bidx:
            Wt[v.index, bidx[nm]] = g.weight
        elif nm == 'RIDER':
            rider_grp[v.index] = g.weight
np.savez_compressed(work('rider_dump_v1.npz'), co=co, nrm=nrm, tris=tris, tri_poly=tri_poly, poly_len=poly_len,
                    poly_idx=poly_idx, edges=edges, piece=iattr('piece'), group=iattr('group'), weights=Wt,
                    rider_grp=rider_grp, bones=np.array(bones),
                    bone_head=np.array([tuple(arm.matrix_world @ b.head_local) for b in arm.data.bones]),
                    bone_tail=np.array([tuple(arm.matrix_world @ b.tail_local) for b in arm.data.bones]),
                    bone_mat=np.array([np.array(arm.matrix_world @ b.matrix_local) for b in arm.data.bones]),
                    bone_parent=np.array([b.parent.name if b.parent else '' for b in arm.data.bones]),
                    arm_world=np.array(arm.matrix_world), body_world=np.array(body.matrix_world))
print('DUMP verts', n, 'tris', len(tris), 'bones', len(bones), 'arm_world_identity',
      bool(np.allclose(np.array(arm.matrix_world), np.eye(4))), 'body_world_identity',
      bool(np.allclose(np.array(body.matrix_world), np.eye(4))))

# ------------------------------------------------------------------ 2. views
group = iattr('group')
piece = iattr('piece')
rider = group == 3
horn = (group == 2) & (piece == 2)
rng = np.random.default_rng(3)
pal = {k: rng.uniform(0.3, 1.0, 3) for k in range(64)}
pal[4] = np.array([0.55, 0.8, 0.55])
pal[0] = np.array([0.8, 0.6, 0.35])
cols = np.array([pal[p] if rider[i] else ((0.95, 0.3, 0.25) if horn[i] else (0.5, 0.5, 0.6))
                 for i, p in enumerate(piece)])
W.set_vertex_colours(body, 'piece_colour', cols)
body.modifiers['Armature'].show_render = False
# wolf faces hidden by a mask on a copy of the mesh: keep only rider + horn faces
bm = bmesh.new()
bm.from_mesh(me)
keep = rider | horn
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep[v.index]], context='VERTS')
rm = bpy.data.meshes.new('rider_view')
bm.to_mesh(rm)
bm.free()
if 'piece_colour' in rm.color_attributes:
    rm.color_attributes.active_color = rm.color_attributes['piece_colour']
    rm.color_attributes.render_color_index = list(rm.color_attributes).index(rm.color_attributes['piece_colour'])
rv = bpy.data.objects.new('rider_view', rm)
bpy.context.scene.collection.objects.link(rv)
rv.matrix_world = body.matrix_world
body.hide_render = True
W.setup_workbench(res=(900, 1000))
P = co[keep]
views = {'front': (0, -1, 0.05), 'back': (0, 1, 0.05), 'right': (-1, 0, 0.05), 'left': (1, 0, 0.05),
         'top': (0.001, -0.02, 1), 'tq_front_right': (-0.7, -0.7, 0.25)}
for name, d in views.items():
    cam = W.ortho_camera(P, d, (0, 0, 1) if name != 'top' else (0, -1, 0), margin=1.05, res=(900, 1000))
    W.render_to(os.path.join(REV, f'prep_rider_{name}.png'), cam)
# hands: right = lowest rider piece-4 vertices on the right side (-X); left = piece-4 vertices nearest the horn
p4 = np.nonzero(rider & (piece == 4))[0]
rlow = p4[co[p4, 0] < 0]
r_tip = co[rlow[np.argmin(co[rlow, 2])]]
hc = co[horn].mean(0)
dl = np.linalg.norm(co[p4] - hc, axis=1)
l_near = co[p4[np.argmin(dl)]]
info = {'right_hand_lowest': r_tip.round(4).tolist(), 'left_hand_nearest_horn': l_near.round(4).tolist(),
        'horn_centre': hc.round(4).tolist(), 'horn_min': co[horn].min(0).round(4).tolist(),
        'horn_max': co[horn].max(0).round(4).tolist(), 'rider_min': co[rider].min(0).round(4).tolist(),
        'rider_max': co[rider].max(0).round(4).tolist()}
print('HANDS', json.dumps(info))
for side, c in (('R', r_tip + np.array([0, 0, 0.12])), ('L', l_near)):
    sel = np.linalg.norm(P - c, axis=1) < 0.32
    for name, d in {'front': (0, -1, 0.1), 'out': ((-1 if side == 'R' else 1), 0, 0.1),
                    'in': ((1 if side == 'R' else -1), 0, 0.1), 'top': (0.001, -0.05, 1),
                    'back': (0, 1, 0.1)}.items():
        cam = W.ortho_camera(P[sel], d, (0, 0, 1) if name != 'top' else (0, -1, 0), margin=1.1, res=(700, 700))
        W.render_to(os.path.join(REV, f'prep_hand{side}_{name}.png'), cam)
print('VIEWS done')

