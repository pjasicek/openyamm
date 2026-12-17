"""Water spirit, step 3 (one tier): UVs of the body with its parts (claude_shared/uv_atlas.py: PartUV charts, seam pass,
sparrow packing; the head x1.5), then the static Meshy upload (no materials, no skin) and the skinned GLB for the
splice. Usage: run_creature_blender.sh ... ws_uv.py -- <parts blend> <out blend> <upload glb> <skinned glb> <report>"""
import json
import os
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                                'claude_shared'))
import uv_atlas  # noqa: E402

args = sys.argv[sys.argv.index('--') + 1:]
BLEND, OUT, UPLOAD, SKINNED, REPORT = args[:5]
bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
body = bpy.data.objects['Body']
for x in bpy.data.objects:
    x.select_set(x == body)
bpy.context.view_layer.objects.active = body
me = body.data
bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
bm.to_mesh(me)
bm.free()
r = uv_atlas.unwrap(body, head_groups=('Head',), head_factor=1.5)
rep = {k: v for k, v in r.items() if k != 'seam_log'}
print('UV', json.dumps(rep, default=float)[:600])
json.dump(rep, open(REPORT, 'w'), indent=1, default=float)
bpy.ops.wm.save_as_mainfile(filepath=OUT)

dup = body.copy()
dup.data = body.data.copy()
dup.modifiers.clear()
dup.parent = None
dup.matrix_world = body.matrix_world
dup.data.materials.clear()
bpy.context.scene.collection.objects.link(dup)
for x in bpy.data.objects:
    x.select_set(x == dup)
bpy.context.view_layer.objects.active = dup
os.makedirs(os.path.dirname(UPLOAD), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=UPLOAD, use_selection=True, export_format='GLB', export_yup=True,
                          export_skins=False, export_animations=False, export_materials='NONE',
                          export_attributes=False)
bpy.data.objects.remove(dup, do_unlink=True)
for x in bpy.data.objects:
    x.select_set(x in (body, arm))
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(filepath=SKINNED, use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=False, export_skins=True, export_all_influences=False,
                          export_attributes=False, export_morph=False, export_materials='NONE',
                          export_reset_pose_bones=True)
print('SAVED', OUT, UPLOAD, SKINNED)
