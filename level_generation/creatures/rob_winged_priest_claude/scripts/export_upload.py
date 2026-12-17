"""Neutral static upload GLB of the Body in rest pose for a Meshy retexture on the locked UV layout (no skin, no
materials, no clips), like uv_v1.py's. Args: <blend> <upload glb>"""
import bpy, sys, os
argv = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
if rig.animation_data:
    rig.animation_data.action = None
    for t in rig.animation_data.nla_tracks:
        t.mute = True
for b in rig.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
body = bpy.data.objects['Body']
dup = body.copy(); dup.data = body.data.copy(); dup.modifiers.clear(); dup.parent = None
dup.matrix_world = body.matrix_world
dup.data.materials.clear()
bpy.context.scene.collection.objects.link(dup)
for o in bpy.data.objects:
    o.select_set(o == dup)
bpy.context.view_layer.objects.active = dup
os.makedirs(os.path.dirname(argv[1]), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=argv[1], use_selection=True, export_format='GLB', export_yup=True,
                          export_skins=False, export_animations=False, export_materials='NONE',
                          export_attributes=False)
print('UPLOAD', argv[1], len(dup.data.polygons))
