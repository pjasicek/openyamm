"""Variant UVs (TEXTURE_QUALITY_PASS.md section 0) on the whole variant (body, wings, robe, hair curtain):
triangulates, adds the vertex group FaceHead (the base head's own vertices, B_Head > 0.5, not the hair curtain) for
the head density, then uv_atlas.unwrap() with the defaults (PartUV, seam pass, sparrow), head x2.0, hands x1.3; saves
the blend, the report and the neutral static upload GLB.
Args: <in blend> <out blend> <upload glb> <report json> [key=value unwrap options]"""
import bpy
import bmesh
import sys
import os
import json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                                'claude_shared'))
import uv_atlas

argv = sys.argv[sys.argv.index('--') + 1:]
IN, OUT, UPLOAD, REPORT = argv[:4]
options = {}
for k, v in (a.split('=', 1) for a in argv[4:]):
    try:
        options[k] = int(v)
    except ValueError:
        try:
            options[k] = float(v)
        except ValueError:
            options[k] = v
head_factor = float(options.pop('head_factor', 2.0))
bpy.ops.wm.open_mainfile(filepath=IN)
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
mesh = bpy.data.objects['Body']
if rig.animation_data:
    rig.animation_data.action = None
for b in rig.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
me = mesh.data
bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], quad_method='BEAUTY')
bm.to_mesh(me)
bm.free()
part = [0] * len(me.polygons)
me.attributes['part'].data.foreach_get('value', part)
body_verts = set()
for p in me.polygons:
    if part[p.index] == 0:
        body_verts.update(p.vertices)
gi = mesh.vertex_groups['B_Head'].index
fh = mesh.vertex_groups.new(name='FaceHead')
for v in me.vertices:
    if v.index in body_verts:
        w = next((g.weight for g in v.groups if g.group == gi), 0.0)
        if w > 0.5:
            fh.add([v.index], 1.0, 'REPLACE')
for o in bpy.data.objects:
    o.select_set(o == mesh)
bpy.context.view_layer.objects.active = mesh
report = uv_atlas.unwrap(mesh, head_groups=('FaceHead',), head_factor=head_factor,
                         group_factors={'B_L_Hand': 1.3, 'B_R_Hand': 1.3}, **options)
print('UV_ATLAS', json.dumps({k: v for k, v in report.items() if k not in ('seam_log',)}, default=float)[:3000])
json.dump(report, open(REPORT, 'w'), indent=1, default=float)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
os.makedirs(os.path.dirname(UPLOAD), exist_ok=True)
dup = mesh.copy()
dup.data = mesh.data.copy()
dup.modifiers.clear()
dup.parent = None
dup.matrix_world = mesh.matrix_world
dup.data.materials.clear()
bpy.context.scene.collection.objects.link(dup)
for o in bpy.data.objects:
    o.select_set(o == dup)
bpy.context.view_layer.objects.active = dup
bpy.ops.export_scene.gltf(filepath=UPLOAD, use_selection=True, export_format='GLB', export_yup=True,
                          export_skins=False, export_animations=False, export_materials='NONE',
                          export_attributes=False)
print('UV done; upload', UPLOAD, len(mesh.data.polygons))
