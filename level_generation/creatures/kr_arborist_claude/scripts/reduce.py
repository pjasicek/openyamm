"""C-07 Arborist: the triangle budget of the Smart Topology return, per rigid piece (modelling guidelines: a rigid
humanoid machine, about 8,000 triangles; the head shell and hands keep more). Each loose piece is decimated on its
own (collapse), so no piece merges into another and the rig's one-piece-one-bone rule holds; pieces under 40
triangles (moss tufts, bolts) are kept as they are.

    kr_shared/bl.sh kr_arborist_claude reduce.py <in.glb> <out.glb> [target]
"""
import sys

import bpy

args = sys.argv[sys.argv.index('--') + 1:]
source, out = args[0], args[1]
target = int(args[2]) if len(args) > 2 else 8000
KEEP_BELOW = 40
PROTECT = 1.6        # the head shell (largest piece above y 0.26 near the middle) and hand pieces keep this much more

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=source)
mesh = next(o for o in bpy.data.objects if o.type == 'MESH')
bpy.context.view_layer.objects.active = mesh
mesh.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.remove_doubles(threshold=1e-6)
bpy.ops.mesh.separate(type='LOOSE')
bpy.ops.object.mode_set(mode='OBJECT')
parts = [o for o in bpy.data.objects if o.type == 'MESH']


def triangles(obj):
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


def protected(obj):
    xs = [v.co.x for v in obj.data.vertices]
    ys = [v.co.y for v in obj.data.vertices]
    zs = [v.co.z for v in obj.data.vertices]
    cx, cy, cz = sum(xs) / len(xs), sum(ys) / len(ys), sum(zs) / len(zs)
    # Blender's glTF import is z up: the model's height is z here, its sideways x.
    head = cz > 0.26 and abs(cx) < 0.07
    hand = abs(cx) > 0.25 and cz < 0.05
    return head or hand


total = sum(triangles(o) for o in parts)
reducible = [o for o in parts if triangles(o) >= KEEP_BELOW]
fixed = total - sum(triangles(o) for o in reducible)
weight = {o.name: (PROTECT if protected(o) else 1.0) * triangles(o) for o in reducible}
budget = max(target - fixed, 1)
scale = budget / sum(weight.values())
for obj in reducible:
    ratio = min(1.0, max(0.25, scale * weight[obj.name] / triangles(obj)))
    if ratio >= 0.999:
        continue
    modifier = obj.modifiers.new('reduce', 'DECIMATE')
    modifier.decimate_type = 'COLLAPSE'
    modifier.ratio = ratio
    modifier.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier='reduce')
after = sum(triangles(o) for o in parts)
for obj in bpy.data.objects:
    obj.select_set(obj.type == 'MESH')
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.quads_convert_to_tris()
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_materials='NONE',
                          export_normals=True, export_texcoords=False, export_animations=False, export_skins=False)
print(f'REDUCE {total} -> {after} triangles ({len(parts)} pieces, {len(reducible)} decimated), wrote {out}')
