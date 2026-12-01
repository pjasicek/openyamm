"""Clay/part-colour views of a blend's Bat (rest or a clip frame). Usage: views.py <blend> <prefix> [action frame]
-> review/<prefix>_<view>.png and a joined sheet review/<prefix>_sheet.png"""
import bpy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, a[0]))
rig = bpy.data.objects['Bat_Rig']
if len(a) > 3:
    act = bpy.data.actions[a[2]]; rig.animation_data.action = act
    if len(getattr(act, 'slots', [])):
        rig.animation_data.action_slot = act.slots[0]
    bpy.context.scene.frame_set(int(a[3]))
mesh = bpy.data.objects['Bat']
# part colours
cols = {1: (0.95, 0.88, 0.1), 2: (0.6, 0.06, 0.05), 3: (0.9, 0.9, 0.95), 4: (0.85, 0.35, 0.35), 5: (0.8, 0.1, 0.08),
        6: (0.08, 0.08, 0.09), 7: (0.7, 0.12, 0.1)}
part = [0] * len(mesh.data.polygons)
mesh.data.attributes['part'].data.foreach_get('value', part)
mesh.data.materials.clear()
for k in range(8):
    m = bpy.data.materials.new(f'p{k}'); m.diffuse_color = (*cols.get(k, (0.5, 0.5, 0.5)), 1); mesh.data.materials.append(m)
for p, v in zip(mesh.data.polygons, part):
    p.material_index = v
C.COLOR_OVERRIDE = 'MATERIAL'
V = {'front': ((0, -3.0, 0.3), (0, 0, 0.3)), 'quarter': ((-1.9, -2.2, 1.0), (0, 0, 0.3)),
     'side': ((-3.0, 0, 0.3), (0, 0, 0.3)), 'top': ((0, 0, 3.0), (0, 0, 0)), 'back': ((0, 3.0, 0.4), (0, 0, 0.3))}
paths = []
for name, (loc, tgt) in V.items():
    p = os.path.join(HERE, 'review', f'_{a[1]}_{name}.png')
    C.render(loc, tgt, 2.1, p, res=(600, 420), floor=name != 'top')
    paths.append(p)
print('VIEWS', a[1])
