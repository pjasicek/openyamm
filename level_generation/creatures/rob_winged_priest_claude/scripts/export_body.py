"""Export the bald body (LOD0 on the locked uv_v1 layout) and the rig in rest pose as a skinned GLB without clips or
materials, for splice_body.py (which puts it into a copy of the base GLB, keeping the base's clips byte for byte).
Args: <blend> <out glb>"""
import bpy, sys
argv = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
body = bpy.data.objects['Body']
if rig.animation_data:
    rig.animation_data.action = None
    for t in list(rig.animation_data.nla_tracks):
        t.mute = True
for b in rig.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
for o in bpy.data.objects:
    o.select_set(o in (body, rig))
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=argv[1], use_selection=True, export_format='GLB', export_yup=True,
                          export_animations=False, export_skins=True, export_all_influences=False,
                          export_attributes=False, export_morph=False, export_materials='NONE',
                          export_reset_pose_bones=True)
print('EXPORTED', argv[1], len(body.data.polygons))
