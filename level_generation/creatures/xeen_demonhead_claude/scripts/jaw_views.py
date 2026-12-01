"""Clay views of work/rig_v1.blend at jaw angles (degrees from the modelled opening): front, quarter, side and a mouth
close-up per angle -> review/jaw_<deg>_<view>.png. Usage: jaw_views.py <deg> ..."""
import bpy, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'rig_v1.blend'))
rig = bpy.data.objects['Demon_Rig']
pb = rig.pose.bones['Jaw']; pb.rotation_mode = 'XYZ'
V = {'front': ((0, -3, 0.36), (0, 0, 0.36), 1.1), 'quarter': ((-1.8, -2.2, 0.9), (0, 0, 0.36), 1.1),
     'side': ((3, 0, 0.36), (0, 0, 0.36), 1.1), 'mouth': ((0.35, -1.5, 0.45), (0, -0.2, 0.28), 0.5)}
for d in a:
    # the bone's local X is the world X (roll aligned), so a local X rotation is the hinge rotation
    pb.rotation_euler = (math.radians(float(d)), 0, 0)
    bpy.context.view_layer.update()
    for name, (loc, tgt, s) in V.items():
        C.render(loc, tgt, s, os.path.join(HERE, 'review', f'jaw_{d}_{name}.png'), res=(500, 450), floor=False)
print('JAW VIEWS', a)
