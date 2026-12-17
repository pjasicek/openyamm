"""Manticore wings: a second UV layout for the wings only (the v1 PartUV layout packed 41 %: eleven large concave
charts). Opens the stage-1 blend, unwraps 'Wings' again with the given uv_atlas options, keeps the layout only when it
packs better, saves a new blend and writes the wing upload and the skinned GLB (body untouched).
Usage: run_creature_blender.sh ... wings_uv.py <in blend> <out blend> <wing upload glb> <skinned glb> [key=value]"""
import bpy
import sys
import os
import json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                                'claude_shared'))
import uv_atlas

args = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT, WING_UP, SKINNED = args[:4]
kw = {}
for a in args[4:]:
    k, v = a.split('=', 1)
    try:
        kw[k] = json.loads(v)
    except ValueError:
        kw[k] = v
bpy.ops.wm.open_mainfile(filepath=SRC)
wing = bpy.data.objects['Wings']
body = bpy.data.objects['Body']
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
for x in bpy.data.objects:
    x.select_set(x == wing)
bpy.context.view_layer.objects.active = wing
r = uv_atlas.unwrap(wing, **kw)
print('UV Wings', json.dumps({k: v for k, v in r.items() if k != 'seam_log'}, default=float)[:600])
bpy.ops.wm.save_as_mainfile(filepath=OUT)

dup = wing.copy()
dup.data = wing.data.copy()
dup.modifiers.clear()
dup.parent = None
dup.matrix_world = wing.matrix_world
dup.data.materials.clear()
bpy.context.scene.collection.objects.link(dup)
for x in bpy.data.objects:
    x.select_set(x == dup)
bpy.context.view_layer.objects.active = dup
bpy.ops.export_scene.gltf(filepath=WING_UP, use_selection=True, export_format='GLB', export_yup=True,
                          export_skins=False, export_animations=False, export_materials='NONE',
                          export_attributes=False)
bpy.data.objects.remove(dup, do_unlink=True)
for x in bpy.data.objects:
    x.select_set(x in (body, wing, arm))
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(filepath=SKINNED, use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=False, export_skins=True, export_all_influences=False,
                          export_attributes=False, export_morph=False, export_materials='NONE',
                          export_reset_pose_bones=True)
print('SAVED', OUT, WING_UP, SKINNED)
