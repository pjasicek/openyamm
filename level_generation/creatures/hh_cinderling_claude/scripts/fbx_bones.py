import bpy, sys, os
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=sys.argv[sys.argv.index('--') + 1])
a = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
print('FBX', a.matrix_world.to_euler(), a.scale[:], [b.name for b in a.data.bones][:70])
act = a.animation_data.action if a.animation_data else None
print('FBX action', act.name if act else None, act.frame_range[:] if act else None, bpy.context.scene.render.fps)
for n in ('mixamorig:Hips', 'mixamorig:LeftArm', 'mixamorig:LeftForeArm', 'mixamorig:LeftHand', 'mixamorig:LeftUpLeg', 'mixamorig:LeftLeg', 'mixamorig:LeftFoot', 'mixamorig:Head'):
    if n in a.data.bones: print('FBX rest', n, (a.matrix_world @ a.data.bones[n].head_local).to_tuple(3))
