"""Rigged Body export (no clips, no lift; reskel.py sets the bind skeleton and the floor). Args: <blend> <out glb>
[object name]"""
import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
body = bpy.data.objects['Body']; rig = body.parent
if rig.animation_data: rig.animation_data.action = None
for x in list(bpy.data.actions): bpy.data.actions.remove(x)
for pb in rig.pose.bones: pb.matrix_basis.identity()
rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0); rig.scale = (1, 1, 1)
body.name = a[2] if len(a) > 2 else 'Imp'
bpy.context.view_layer.update()
for o in bpy.data.objects: o.select_set(o in (body, rig))
bpy.ops.export_scene.gltf(filepath=a[1], export_format='GLB', use_selection=True, export_animations=False,
                          export_skins=True, export_all_influences=False, export_yup=True, export_attributes=False)
print('EXPORTED', a[1], len(body.data.vertices))
