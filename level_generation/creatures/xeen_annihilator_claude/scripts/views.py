"""Clay or part-coloured views of a work blend. Args: -- <blend in work/> <prefix> [parts]
Writes review/<prefix>_{front,quarter,side,top,gun,leg}.png and review/<prefix>_sheet.png."""
import bpy, os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', a[0]))
prefix = a[1]; parts = len(a) > 2 and a[2] == 'parts'
m = bpy.data.objects[C.MESH]
color = None
if parts:
    random.seed(7)
    m.data.materials.clear()
    pal = {0: (0.8, 0.15, 0.12), 1: (0.5, 0.5, 0.55), 2: (0.85, 0.35, 0.3), 10: (0.2, 0.2, 0.22), 11: (0.35, 0.35, 0.4),
           12: (0.9, 0.1, 0.1), 13: (0.15, 0.15, 0.15), 14: (0.4, 1.0, 0.1), 20: (0.9, 0.1, 0.1), 21: (0.75, 0.75, 0.78),
           22: (0.6, 0.6, 0.65), 23: (0.1, 0.2, 0.9), 24: (0.9, 0.9, 0.95)}
    idx = {}
    for k, c in pal.items():
        mat = bpy.data.materials.new(f'p{k}'); mat.diffuse_color = (*c, 1); m.data.materials.append(mat)
        idx[k] = len(m.data.materials) - 1
    attr = m.data.attributes['part']
    for p in m.data.polygons:
        p.material_index = idx.get(attr.data[p.index].value, 0)
    color = 'MATERIAL'
V = {'front': ((0, -5, 0.7), (0, 0, 0.7), 2.1), 'quarter': ((-3.0, -3.6, 2.2), (0, 0, 0.6), 2.3),
     'side': ((-5, 0, 0.7), (0, 0, 0.7), 2.1), 'top': ((0, 0, 5), (0, 0, 0.5), 2.1),
     'gun': ((-2.5, -2.5, 1.4), (-0.52, -0.55, 0.79), 0.7), 'leg': ((-1.2, -3.5, 0.9), (-0.45, -0.4, 0.35), 1.1)}
out = []
for name, (loc, tgt, s) in V.items():
    path = os.path.join(HERE, 'review', f'{prefix}_{name}.png'); out.append(path)
    C.render(loc, tgt, s, path, res=(700, 700), floor=True, color=color)
print('VIEWS', prefix)
