"""Brood UVs: uv_atlas.unwrap defaults (PartUV charts, seam pass, sparrow) on the weighted bind-pose body, head and
mandibles 1.6x denser. Saves work/uv.blend + work/uv_report.json, export/body_upload.glb (static, no material) and
work/upload_mat.glb (a dummy 2048 material for texture_quality.py). Refuses to overwrite a paid upload.
Usage: blender -b --factory-startup --python uv.py"""
import os, sys, json, bpy
from mathutils import Matrix
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(P, '..', 'claude_shared'))
import uv_atlas
upload = os.path.join(P, 'export', 'body_upload.glb')
if os.path.exists(upload):
    raise SystemExit('upload exists: a paint may belong to it')
bpy.ops.wm.open_mainfile(filepath=os.path.join(P, 'work', 'rig.blend'))
body = bpy.data.objects['Body']; rig = bpy.data.objects['Rig']
for b in rig.pose.bones: b.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()
body.data.uv_layers.new(name='UVMap')
report = uv_atlas.unwrap(body, head_groups=('Head', 'Mandible_L', 'Mandible_R'), head_factor=1.6)
json.dump({k: v for k, v in report.items() if isinstance(v, (int, float, str, list, dict))},
          open(os.path.join(P, 'work', 'uv_report.json'), 'w'), indent=1, default=str)
print('UV_REPORT', {k: report.get(k) for k in ('charts_used', 'packer_used', 'fallbacks', 'utilization')})
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(P, 'work', 'uv.blend'))
static = body.copy(); static.data = body.data.copy(); static.modifiers.clear(); static.parent = None
static.matrix_world = body.matrix_world.copy()
bpy.context.collection.objects.link(static)
for o in bpy.context.scene.objects: o.select_set(o == static)
bpy.context.view_layer.objects.active = static
bpy.ops.export_scene.gltf(filepath=upload, use_selection=True, export_format='GLB', export_materials='NONE',
                          export_animations=False, export_skins=False, export_attributes=False)
mat = bpy.data.materials.new('measure'); mat.use_nodes = True
img = bpy.data.images.new('measure', 2048, 2048); img.filepath_raw = os.path.join(P, 'work', 'measure.png')
img.file_format = 'PNG'; img.save()
tex = mat.node_tree.nodes.new('ShaderNodeTexImage'); tex.image = img
mat.node_tree.links.new(tex.outputs[0], mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
static.data.materials.append(mat)
bpy.ops.export_scene.gltf(filepath=os.path.join(P, 'work', 'upload_mat.glb'), use_selection=True, export_format='GLB',
                          export_animations=False, export_skins=False, export_attributes=False)
print('UV_DONE tris', len(body.data.polygons))
