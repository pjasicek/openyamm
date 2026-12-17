"""Scythe retexture upload: the Meshy Smart Topology scythe (meshy/scythe_smart_v1), welded, turned 180 deg about the
vertical so the blade sweeps to the camera's right in the front view as in prop_scythe/01_face.png (the Meshy return
has it mirrored), UVs by claude_shared/uv_atlas.py (1K set), saved as a blend and exported as the retexture upload.
Never re-run after the upload went to Meshy. Args: <meshy glb> <out blend> <upload glb> <report json>"""
import bpy, sys, os, json, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'claude_shared'))
import uv_atlas
IN, OUT, UP, REP = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=IN)
ms = [o for o in bpy.data.objects if o.type == 'MESH']
for o in bpy.data.objects: o.select_set(o in ms)
bpy.context.view_layer.objects.active = ms[0]
if len(ms) > 1: bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
Mw = ob.matrix_world.copy(); ob.parent = None; ob.matrix_world = Mw
for o in list(bpy.data.objects):
    if o is not ob: bpy.data.objects.remove(o, do_unlink=True)
ob.name = 'Scythe'; ob.data.name = 'Scythe'
ob.rotation_euler = (0, 0, math.pi)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
ob.data.materials.clear()
for uv in list(ob.data.uv_layers): ob.data.uv_layers.remove(uv)
rep = {'faces': len(ob.data.polygons)}
rep['uv'] = uv_atlas.unwrap(ob, size=1024, margin_px=2)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
os.makedirs(os.path.dirname(UP), exist_ok=True)
for o in bpy.data.objects: o.select_set(o is ob)
bpy.ops.export_scene.gltf(filepath=UP, use_selection=True, export_format='GLB', export_yup=True, export_skins=False,
                          export_animations=False, export_materials='NONE', export_attributes=False)
json.dump(rep, open(REP, 'w'), indent=1, default=str)
print('SCYTHEUV', rep['faces'], json.dumps({k: rep['uv'].get(k) for k in ('atlas_fill', 'fill', 'charts', 'stretch_p90') if isinstance(rep['uv'], dict)}, default=str))
