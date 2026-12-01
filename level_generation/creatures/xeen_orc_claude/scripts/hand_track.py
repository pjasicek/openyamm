"""Print the left/right wrist world position per frame of an action. Args: -- <blend> <action> <side>"""
import bpy, sys
blend, act, side = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=blend)
rig = bpy.data.objects['Rig']; a = bpy.data.actions[act]
rig.animation_data.action = a; rig.animation_data.action_slot = a.slots[0]
for f in range(int(a.frame_range[0]), int(a.frame_range[1]) + 1):
    bpy.context.scene.frame_set(f)
    p = rig.matrix_world @ rig.pose.bones[f'B_{side}_Hand'].head
    print('HAND', f, round(f / 30, 3), [round(x, 3) for x in p])
