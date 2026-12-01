"""Clay views (Demon head) of work/<blend> coloured by the face attribute 'part' (temporary materials, nothing saved).
Usage: part_views.py <blend> <prefix>  -> review/<prefix>_{front,quarter,side,gem,under}.png"""
import bpy, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', a[0]))
mesh = bpy.data.objects['Head']; me = mesh.data
COL = {0: (0.35, 0.33, 0.33), 1: (0.45, 0.35, 0.38), 2: (0.6, 0.42, 0.25), 3: (0.8, 0.1, 0.1),
       4: (0.9, 0.3, 0.3), 5: (1.0, 0.95, 0.2), 6: (0.5, 0.45, 0.45), 7: (0.3, 0.25, 0.35), 8: (0.95, 0.9, 0.75),
       9: (0.85, 0.8, 0.6), 10: (0.4, 0.05, 0.08)}
parts = np.zeros(len(me.polygons), np.int32); me.attributes['part'].data.foreach_get('value', parts)
me.materials.clear()
for k in range(11):
    m = bpy.data.materials.new(f'p{k}'); m.diffuse_color = (*COL[k], 1); me.materials.append(m)
me.polygons.foreach_set('material_index', parts)
C.COLOR_OVERRIDE = 'MATERIAL'
V = {'front': ((0, -3, 0.38), (0, 0, 0.38), 1.1), 'quarter': ((-1.8, -2.2, 1.0), (0, 0, 0.38), 1.1),
     'side': ((3, 0, 0.38), (0, 0, 0.38), 1.1), 'mouth': ((0.15, -1.5, 0.55), (0, -0.2, 0.3), 0.45),
     'under': ((0.4, -1.4, -0.6), (0, -0.2, 0.25), 0.8)}
for name, (loc, tgt, s) in V.items():
    C.render(loc, tgt, s, os.path.join(HERE, 'review', f'{a[1]}_{name}.png'), res=(600, 600), floor=False)
print('VIEWS', a[1])
