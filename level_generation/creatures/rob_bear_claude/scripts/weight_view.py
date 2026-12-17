"""Colour every vertex by its dominant bone (and optionally show bones) and render front, right, left, top, back.

    weight_view.py <rig.blend> <out prefix>
"""
import bpy
import colorsys
import sys

from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index('--') + 1:]
src, out = argv
bpy.ops.wm.open_mainfile(filepath=src)
mesh = bpy.data.objects['Bear']
me = mesh.data
names = [g.name for g in mesh.vertex_groups]
pal = {}
for i, n in enumerate(sorted(names)):
    h = (i * 0.618) % 1.0
    pal[n] = colorsys.hsv_to_rgb(h, 0.75, 0.95)
if not me.color_attributes.get('dom'):
    me.color_attributes.new('dom', 'FLOAT_COLOR', 'POINT')
attr = me.color_attributes['dom']
for v in me.vertices:
    if v.groups:
        g = max(v.groups, key=lambda g: g.weight)
        c = pal[mesh.vertex_groups[g.group].name]
        a = 0.35 + 0.65 * g.weight
        attr.data[v.index].color = (c[0] * a, c[1] * a, c[2] * a, 1)
    else:
        attr.data[v.index].color = (0, 0, 0, 1)
me.color_attributes.active_color = attr
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'FLAT'
sh.color_type = 'VERTEX'
sh.background_type = 'VIEWPORT'
sh.background_color = (0.2, 0.2, 0.2)
sc.render.resolution_x, sc.render.resolution_y = 700, 520
views = {'front': (0, -1, 0), 'right': (-1, 0, 0), 'left': (1, 0, 0), 'top': (0, 0.001, 1), 'back': (0, 1, 0),
         'under': (0.001, 0.2, -1)}
t = Vector((0, 0, 0.33))
for name, d in views.items():
    cd = bpy.data.cameras.new(name)
    cd.type = 'ORTHO'
    cd.ortho_scale = 1.15
    cam = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(cam)
    loc = t + Vector(d).normalized() * 4
    cam.matrix_world = Matrix.Translation(loc) @ (t - loc).normalized().to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    sc.camera = cam
    sc.render.filepath = f'{out}_{name}.png'
    bpy.ops.render.render(write_still=True)
print('LEGEND', ' '.join(f'{n}=#{int(c[0]*255):02x}{int(c[1]*255):02x}{int(c[2]*255):02x}' for n, c in pal.items()))
