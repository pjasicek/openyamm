"""Reduce the cleaned bear to its LOD0 budget: the main body is decimated (collapse) to BODY_TRIS, the ears to 60 %,
eyes and nose kept. The pieces stay in the one object 'Bear'. Saves a .blend and a GLB, prints the triangle counts.

    reduce_bear.py <clean.blend> <out.blend> <out.glb> [body tris]
"""
import bpy
import sys

argv = sys.argv[sys.argv.index('--') + 1:]
src, out_blend, out_glb = argv[:3]
BODY_TRIS = int(argv[3]) if len(argv) > 3 else 8200

bpy.ops.wm.open_mainfile(filepath=src)
bear = bpy.data.objects['Bear']
bpy.context.view_layer.objects.active = bear
for o in bpy.data.objects:
    o.select_set(o == bear)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.separate(type='LOOSE')
bpy.ops.object.mode_set(mode='OBJECT')
parts = sorted([o for o in bpy.data.objects if o.type == 'MESH'], key=lambda o: -len(o.data.vertices))


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


report = []
for i, o in enumerate(parts):
    before = tris(o)
    if i == 0:
        ratio = BODY_TRIS / before
    else:
        size = max(o.dimensions)
        # the two ears are the flat pieces of about 7-8 cm; eyes (3 cm) and nose (6 cm, thick) are kept
        ratio = 0.6 if (0.06 < size < 0.09 and min(o.dimensions) < 0.05 and len(o.data.vertices) > 200) else 1.0
    if ratio < 1.0:
        m = o.modifiers.new('dec', 'DECIMATE')
        m.decimate_type = 'COLLAPSE'
        m.ratio = ratio
        m.use_collapse_triangulate = True
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier='dec')
    report.append((o.name, before, tris(o), tuple(round(d, 3) for d in o.dimensions)))
for o in bpy.data.objects:
    o.select_set(o.type == 'MESH')
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
bear = bpy.context.view_layer.objects.active
bear.name = bear.data.name = 'Bear'
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.quads_convert_to_tris()
bpy.ops.object.mode_set(mode='OBJECT')
for p in bear.data.polygons:
    p.use_smooth = True
for r in report:
    print('PART', r)
print('REDUCED tris', tris(bear), 'verts', len(bear.data.vertices))
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
bpy.ops.export_scene.gltf(filepath=out_glb, export_format='GLB', export_yup=True, export_materials='NONE')
print('SAVED', out_blend)
