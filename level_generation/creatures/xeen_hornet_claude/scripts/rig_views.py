"""Bones over the mesh (x-ray) and dominant-bone colours: review/rig_<view>.png. Args: -- <blend>"""
import bpy, os, sys, colorsys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', a[0]))
m = bpy.data.objects['Hornet']
names = [g.name for g in m.vertex_groups]
col = m.data.color_attributes.new('dom', 'BYTE_COLOR', 'POINT')
for v in m.data.vertices:
    g = max(v.groups, key=lambda x: x.weight).group if v.groups else 0
    h = (g * 0.618) % 1.0
    r, gg, b = colorsys.hsv_to_rgb(h, 0.7, 0.95)
    col.data[v.index].color = (r, gg, b, 1)
V = {'front': ((0, -3, 0.45), (0, 0, 0.45)), 'side': ((-3, 0.0, 0.45), (0, 0, 0.45)), 'top': ((0, 0.0, 3), (0, 0, 0))}
for v, (loc, tgt) in V.items():
    C.render(loc, tgt, 1.9, os.path.join(HERE, 'review', f'rig_{v}.png'), res=(700, 560), bones=True)
    sc = bpy.context.scene
    C.setup(False, False); sc.display.shading.color_type = 'VERTEX'
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = 1.9
    cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); cam.matrix_world = C.look(loc, tgt); sc.camera = cam
    for o in bpy.data.objects:
        if o.type == 'MESH': o.hide_render = o.name != 'Hornet'
    sc.render.filepath = os.path.join(HERE, 'review', f'weights_{v}.png'); bpy.ops.render.render(write_still=True)
print('RIGVIEWS')
