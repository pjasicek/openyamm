"""Blooddrinker step 1 (Blender): the base LOD0 body (rest pose, welded) gets new UVs (uv_atlas: head x2.0, hands
x1.3); the wing pair (Smart Topology, meshy/wings_st_v1) is reduced to WING_TRIS, scaled to SPAN metres, mounted on the
upper back (the plate WING_GAP behind the back surface at height ROOT_Z, each half swept back by SWEEP degrees about
its root), given three bones per side on the base rig along the leading edge (Wing_<L|R>_1 under B_Spine2, then _2,
_3) with weights by span position (the root plate on B_Spine2), and its own UVs. Saves the blend, the static uploads
(body, wings) and the skinned body + wings GLB for the splice.
Blender coordinates: +X the figure's left, -Y front, +Z up.
Usage: run_creature_blender.sh ... bd_build.py <base glb> <wing glb> <out blend> <body upload> <wing upload>
       <skinned glb> <report json> [key=value]"""
import bpy
import bmesh
import sys
import os
import json
import math
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                                'claude_shared'))
import uv_atlas

args = sys.argv[sys.argv.index('--') + 1:]
BASE, WING, OUT, BODY_UP, WING_UP, SKINNED, REPORT = args[:7]
opt = dict(a.split('=', 1) for a in args[7:])
SPAN = float(opt.get('span', 1.35))
ROOT_Z = float(opt.get('root_z', 1.36))
WING_GAP = float(opt.get('gap', 0.025))
SWEEP = float(opt.get('sweep', 12.0))
WING_TRIS = int(opt.get('wing_tris', 3000))
report = {}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=BASE)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
if arm.animation_data:
    arm.animation_data.action = None
for b in arm.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
body = next(o for o in meshes if o.data.name == 'M468')
for o in meshes:
    if o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.name = 'Body'
body.data.name = 'Body'
assert np.allclose(np.array(body.matrix_world), np.eye(4), atol=1e-6)
co = np.array([tuple(v.co) for v in body.data.vertices])
# back surface behind the spine at ROOT_Z (+Y is back)
band = co[(np.abs(co[:, 2] - ROOT_Z) < 0.02) & (np.abs(co[:, 0]) < 0.05)]
back_y = float(band[:, 1].max())
report['back_y'] = back_y
print('BACK y', back_y, 'samples', len(band))

# ---- wings
bpy.ops.import_scene.gltf(filepath=WING)
wing = next(o for o in bpy.data.objects if o.type == 'MESH' and o != body)
wing.name = 'Wings'
wing.data.name = 'Wings'
bpy.context.view_layer.objects.active = wing
for o in bpy.data.objects:
    o.select_set(o == wing)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
wing.parent = None
n0 = len(wing.data.polygons)
dec = wing.modifiers.new('dec', 'DECIMATE')
dec.ratio = min(1.0, WING_TRIS / n0)
bpy.ops.object.modifier_apply(modifier='dec')
W = np.array([tuple(v.co) for v in wing.data.vertices])
s = SPAN / (W[:, 0].max() - W[:, 0].min())
W = (W - np.array([0.5 * (W[:, 0].max() + W[:, 0].min()), 0, 0])) * s
# the root plate: |x| < 4 % of the span; its centre goes to the back point
plate = np.abs(W[:, 0]) < 0.04 * SPAN
pc = W[plate].mean(0)
W = W - pc + np.array([0.0, back_y + WING_GAP + (W[plate, 1].max() - pc[1]), ROOT_Z])
hs = 0.5 * SPAN
# sweep each half back about its root (vertical axis at x = +-0.04 span)
for side in (1, -1):
    m = side * W[:, 0] > 0.02 * SPAN
    x0 = side * 0.04 * SPAN
    a = math.radians(SWEEP) * side
    dx, dy = W[m, 0] - x0, W[m, 1] - (back_y + WING_GAP)
    W[m, 0] = x0 + dx * math.cos(a) - dy * math.sin(a)
    W[m, 1] = (back_y + WING_GAP) + dx * math.sin(a) + dy * math.cos(a)
for v, p in zip(wing.data.vertices, W):
    v.co = Vector(p)
wing.data.update()
print('WINGS tris', n0, '->', len(wing.data.polygons), 'scale', s, 'span', W[:, 0].max() - W[:, 0].min(),
      'z', W[:, 2].min(), W[:, 2].max(), 'y', W[:, 1].min(), W[:, 1].max())
report['wing_tris'] = len(wing.data.polygons)

# leading edge points along the span (top-most vertex near each fraction), per side
F = [0.05, 0.36, 0.68, 1.0]
bones = {}
for side, tag in ((1, 'L'), (-1, 'R')):
    pts = []
    for f in F:
        m = np.abs(side * W[:, 0] - f * hs * math.cos(math.radians(SWEEP))) < 0.03 * hs
        if f == 1.0:
            m = side * W[:, 0] >= (side * W[:, 0]).max() - 0.02
        q = W[m]
        pts.append(q[np.argmax(q[:, 2])] if f < 1.0 else q[np.argmax(side * q[:, 0])])
    bones[tag] = pts
    print('LEADING', tag, [list(np.round(p, 3)) for p in pts])
report['leading_edge'] = {k: [list(map(float, p)) for p in v] for k, v in bones.items()}
bpy.context.view_layer.objects.active = arm
for o in bpy.data.objects:
    o.select_set(o == arm)
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.data.edit_bones
inv = arm.matrix_world.inverted()
for tag, pts in bones.items():
    parent = eb['B_Spine2']
    for k in range(3):
        b = eb.new(f'Wing_{tag}_{k + 1}')
        b.head = inv @ Vector(pts[k])
        b.tail = inv @ Vector(pts[k + 1])
        b.roll = 0.0
        b.parent = parent
        b.use_connect = k > 0
        b.use_deform = True
        parent = b
bpy.ops.object.mode_set(mode='OBJECT')
# weights by span fraction (projected on the swept leading edge)
for tag, side in (('L', 1), ('R', -1)):
    pts = np.array(bones[tag])
    for k in range(3):
        wing.vertex_groups.new(name=f'Wing_{tag}_{k + 1}')
wing.vertex_groups.new(name='B_Spine2')
edges = [0.0, 0.36, 0.68]
BL = 0.05
for v in wing.data.vertices:
    p = np.array(v.co)
    side = 1 if p[0] > 0 else -1
    tag = 'L' if side > 0 else 'R'
    f = abs(p[0]) / (hs * math.cos(math.radians(SWEEP)))
    if f < 0.04:
        wing.vertex_groups['B_Spine2'].add([v.index], 1.0, 'REPLACE')
        continue
    w = np.zeros(4)  # spine2, bone1, bone2, bone3
    if f < 0.04 + BL:
        t = (f - 0.04) / BL
        w[0], w[1] = 1 - t, t
    elif f < 0.36 - BL:
        w[1] = 1
    elif f < 0.36 + BL:
        t = (f - 0.36 + BL) / (2 * BL)
        w[1], w[2] = 1 - t, t
    elif f < 0.68 - BL:
        w[2] = 1
    elif f < 0.68 + BL:
        t = (f - 0.68 + BL) / (2 * BL)
        w[2], w[3] = 1 - t, t
    else:
        w[3] = 1
    names = ['B_Spine2', f'Wing_{tag}_1', f'Wing_{tag}_2', f'Wing_{tag}_3']
    for nme, wi in zip(names, w):
        if wi > 1e-4:
            wing.vertex_groups[nme].add([v.index], float(wi), 'REPLACE')
mod = wing.modifiers.new('Armature', 'ARMATURE')
mod.object = arm
wing.parent = arm

# ---- UVs: body and wings each their own atlas
for o, kw in ((body, dict(head_groups=('B_Head', 'B_Jaw'), head_factor=2.0,
                           group_factors={'B_L_Hand': 1.3, 'B_R_Hand': 1.3})), (wing, {})):
    for x in bpy.data.objects:
        x.select_set(x == o)
    bpy.context.view_layer.objects.active = o
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(me)
    bm.free()
    r = uv_atlas.unwrap(o, **kw)
    report[o.name + '_uv'] = {k: v for k, v in r.items() if k not in ('seam_log',)}
    print('UV', o.name, json.dumps({k: v for k, v in r.items() if k not in ('seam_log',)}, default=float)[:600])
json.dump(report, open(REPORT, 'w'), indent=1, default=float)
bpy.ops.wm.save_as_mainfile(filepath=OUT)


def export_static(o, path):
    dup = o.copy()
    dup.data = o.data.copy()
    dup.modifiers.clear()
    dup.parent = None
    dup.matrix_world = o.matrix_world
    dup.data.materials.clear()
    bpy.context.scene.collection.objects.link(dup)
    for x in bpy.data.objects:
        x.select_set(x == dup)
    bpy.context.view_layer.objects.active = dup
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB', export_yup=True,
                              export_skins=False, export_animations=False, export_materials='NONE',
                              export_attributes=False)
    bpy.data.objects.remove(dup, do_unlink=True)


export_static(body, BODY_UP)
export_static(wing, WING_UP)
for x in bpy.data.objects:
    x.select_set(x in (body, wing, arm))
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(filepath=SKINNED, use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=False, export_skins=True, export_all_influences=False,
                          export_attributes=False, export_morph=False, export_materials='NONE',
                          export_reset_pose_bones=True)
print('SAVED', OUT, BODY_UP, WING_UP, SKINNED)
