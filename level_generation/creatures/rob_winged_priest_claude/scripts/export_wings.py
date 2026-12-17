"""Export the crescent fan (object Crescents of wings_build.py's blend) in model space (rest pose, glTF y-up) with its
material; wings_attachment.py moves it into Socket_Back's joint space. Args: <blend> <out glb>"""
import bpy, sys
argv = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
if rig.animation_data:
    rig.animation_data.action = None
for b in rig.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
obj = bpy.data.objects['Crescents']
mw = obj.matrix_world.copy()
obj.parent = None
obj.matrix_world = mw
bpy.context.view_layer.update()
for o in bpy.data.objects:
    o.select_set(o == obj)
bpy.context.view_layer.objects.active = obj
bpy.ops.export_scene.gltf(filepath=argv[1], use_selection=True, export_format='GLB', export_yup=True,
                          export_apply=True, export_animations=False, export_skins=False, export_attributes=False,
                          export_morph=False, export_image_format='AUTO')
print('EXPORTED', argv[1])
