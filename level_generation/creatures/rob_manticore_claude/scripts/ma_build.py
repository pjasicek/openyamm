"""Manticore step 1 (Blender; from the Blooddrinker's bd_build.py): the base LOD0 body (rest pose) gets new UVs
(uv_atlas: head x1.5; the Head group carries the mane); the wing pair (Smart Topology of tier A's prop,
meshy/wings_st_v1: a raised V as in Maestro's standing frames) is reduced to WING_TRIS, scaled to SPAN metres, its root
plate sunk WING_GAP into the top of the back at glTF z = ROOT_Z (just behind the mane), each half swept back by SWEEP
degrees about its root, given three bones per side along the leading edge (Wing_<L|R>_1 under PARENT, then _2, _3) with
weights by span position (the root plate on PARENT), and its own UVs. Saves the blend, the static uploads (body,
wings) and the skinned body + wings GLB for the splice.
Blender coordinates: +X the figure's left, -Y front, +Z up (glTF z = -Blender y).
Usage: run_creature_blender.sh ... ma_build.py <base glb> <wing glb> <out blend> <body upload> <wing upload>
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
SPAN = float(opt.get('span', 2.3))
ROOT_Z = float(opt.get('root_z', 0.15))       # glTF z (forward) of the root plate's centre
WING_GAP = float(opt.get('gap', 0.02))        # how deep the plate sinks into the back
SWEEP = float(opt.get('sweep', 15.0))
WING_TRIS = int(opt.get('wing_tris', 3000))
PARENT = opt.get('parent', 'Spine3')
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
body = next(o for o in meshes if o.data.name == 'M278')
for o in meshes:
    if o != body:
        bpy.data.objects.remove(o, do_unlink=True)
body.name = 'Body'
body.data.name = 'Body'
assert np.allclose(np.array(body.matrix_world), np.eye(4), atol=1e-6)
co = np.array([tuple(v.co) for v in body.data.vertices])
# top of the back at glTF z = ROOT_Z (Blender y = -ROOT_Z)
band = co[(np.abs(co[:, 1] + ROOT_Z) < 0.03) & (np.abs(co[:, 0]) < 0.06)]
back_top = float(band[:, 2].max())
report['back_top'] = back_top
print('BACK top', back_top, 'samples', len(band))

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
# the root plate: |x| < 4 % of the span; its lowest point sinks WING_GAP into the back at (0, -ROOT_Z)
plate = np.abs(W[:, 0]) < 0.04 * SPAN
pc = W[plate].mean(0)
W = W - np.array([pc[0], pc[1], W[plate, 2].min()]) + np.array([0.0, -ROOT_Z, back_top - WING_GAP])
hs = 0.5 * SPAN
# sweep each half back about its root (vertical axis at x = +-0.04 span); +Blender y is back
for side in (1, -1):
    m = side * W[:, 0] > 0.02 * SPAN
    x0 = side * 0.04 * SPAN
    a = math.radians(SWEEP) * side
    dx, dy = W[m, 0] - x0, W[m, 1] + ROOT_Z
    W[m, 0] = x0 + dx * math.cos(a) - dy * math.sin(a)
    W[m, 1] = -ROOT_Z + dx * math.sin(a) + dy * math.cos(a)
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
    parent = eb[PARENT]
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
wing.vertex_groups.new(name=PARENT)
edges = [0.0, 0.36, 0.68]
BL = 0.05
for v in wing.data.vertices:
    p = np.array(v.co)
    side = 1 if p[0] > 0 else -1
    tag = 'L' if side > 0 else 'R'
    f = abs(p[0]) / (hs * math.cos(math.radians(SWEEP)))
    if f < 0.04:
        wing.vertex_groups[PARENT].add([v.index], 1.0, 'REPLACE')
        continue
    w = np.zeros(4)  # parent, bone1, bone2, bone3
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
    names = [PARENT, f'Wing_{tag}_1', f'Wing_{tag}_2', f'Wing_{tag}_3']
    for nme, wi in zip(names, w):
        if wi > 1e-4:
            wing.vertex_groups[nme].add([v.index], float(wi), 'REPLACE')
mod = wing.modifiers.new('Armature', 'ARMATURE')
mod.object = arm
wing.parent = arm

# ---- UVs: body and wings each their own atlas
for o, kw in ((body, dict(head_groups=('Head',), head_factor=1.5)), (wing, {})):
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
