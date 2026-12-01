"""Clay close-up of one action frame of the Body round a point. Args: -- <blend> <action> <frame> <out png> <x> <y> <z> <size> [view]"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a[0]))
rig = bpy.data.objects['Rig']; act = bpy.data.actions[a[1]]
rig.animation_data_create(); rig.animation_data.action = act
if len(act.slots): rig.animation_data.action_slot = act.slots[0]
bpy.context.scene.frame_set(int(a[2]))
for o in bpy.data.objects:
    if o.type == 'MESH': o.show_wire = True
scene = bpy.context.scene; common.workbench_clay(scene)
view = a[8] if len(a) > 8 else 'front'
outs = common.render_views(a[3][:-4], float(a[6]), float(a[7]), views=(view,), resolution=(600, 600), target=(float(a[4]), float(a[5])))
print('CLOSE', outs)
