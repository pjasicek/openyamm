import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=sys.argv[sys.argv.index('--') + 1])
a = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); sc = bpy.context.scene
act = a.animation_data.action; f0, f1 = act.frame_range; fps = sc.render.fps
P = lambda n: (a.matrix_world @ a.pose.bones['mixamorig:' + n].head)
for f in range(int(f0), int(f1) + 1, int(sys.argv[-1]) if sys.argv[-1].isdigit() else 3):
    sc.frame_set(f)
    h, lh, rh, lf, rf = P('Hips'), P('LeftHand'), P('RightHand'), P('LeftToeBase'), P('RightToeBase')
    print('PROBE t=%.2f hips %s Lhand %s Rhand %s feet z %.2f %.2f' % ((f - f0) / fps, h.to_tuple(2), lh.to_tuple(2), rh.to_tuple(2), lf.z, rf.z))
