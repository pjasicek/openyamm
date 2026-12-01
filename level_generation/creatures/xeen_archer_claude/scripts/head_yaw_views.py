"""Front renders of the head shell rotated by candidate yaws about the neck axis. Args: -- <parts blend> <out prefix> <deg...>"""
import bpy, sys, os, math
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a[0])); pre = a[1]
heads = [bpy.data.objects[n] for n in ('P00', 'P09', 'P30')]
for o in bpy.data.objects:
    if o.type == 'MESH' and o not in heads and o.name not in ('P03', 'P01'):
        o.hide_render = True
ax = Vector((0.0004, -0.0786, 0))
scene = bpy.context.scene; common.workbench_clay(scene)
base = {o.name: o.matrix_world.copy() for o in heads}
for d in a[2:]:
    R = Matrix.Translation(ax) @ Matrix.Rotation(math.radians(float(d)), 4, 'Z') @ Matrix.Translation(-ax)
    for o in heads:
        o.matrix_world = R @ base[o.name]
    common.render_views(f'{pre}_{d}', 1.6, 0.5, views=('front',), resolution=(360, 360))
print('VIEWS done')
