"""Close views of the face shell and mouth interior alone (parts 0, 10) of work/<blend>: front and two low angles,
to find the shell's own slivers and scraps. Usage: shell_views.py <blend> <prefix>"""
import bpy, os, sys, bmesh
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', a[0]))
mesh = bpy.data.objects['Head']; me = mesh.data
bm = bmesh.new(); bm.from_mesh(me); pl = bm.faces.layers.int.get('part')
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[pl] not in (0, 10)], context='FACES')
bm.to_mesh(me); bm.free()
parts = np.zeros(len(me.polygons), np.int32); me.attributes['part'].data.foreach_get('value', parts)
me.materials.clear()
for k, c in ((0, (0.6, 0.6, 0.6)), (10, (0.7, 0.2, 0.2))):
    m = bpy.data.materials.new(f'p{k}'); m.diffuse_color = (*c, 1); me.materials.append(m)
me.polygons.foreach_set('material_index', (parts == 10).astype(np.int32))
C.COLOR_OVERRIDE = 'MATERIAL'
V = {'front': ((0, -2, 0.30), (0, 0, 0.30), 0.5), 'low': ((0.0, -1.6, -0.3), (0, -0.2, 0.25), 0.5),
     'left': ((-1.2, -1.4, 0.3), (0, -0.2, 0.3), 0.5), 'right': ((1.2, -1.4, 0.3), (0, -0.2, 0.3), 0.5)}
for name, (loc, tgt, s) in V.items():
    C.render(loc, tgt, s, os.path.join(HERE, 'review', f'{a[1]}_{name}.png'), res=(700, 600), floor=False)
print('SHELL VIEWS', a[1])
