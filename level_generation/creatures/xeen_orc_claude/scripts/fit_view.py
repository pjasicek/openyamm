"""Rest hand with the fit_fingers pieces coloured (thumb red, index orange, middle yellow, ring green, pinky blue) and
their centrelines as small spheres (base big). Args: -- <rig blend> <side> <out prefix>"""
import bpy, sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
blend, side, out = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
body = bpy.data.objects['Body']; me = body.data
F = json.load(open(os.path.join(common.WORK, 'fingers_fit.json')))[side]
cols = {'thumb': (1, 0.1, 0.1, 1), 'index': (1, 0.5, 0, 1), 'middle': (1, 0.9, 0, 1), 'ring': (0.1, 0.8, 0.1, 1), 'pinky': (0.1, 0.3, 1, 1)}
ca = me.color_attributes.new('fc', 'FLOAT_COLOR', 'POINT')
for i in range(len(me.vertices)):
    ca.data[i].color = (0.6, 0.6, 0.6, 1)
for n, vs in F['verts'].items():
    for v in vs:
        ca.data[v].color = cols[n]
for n, l in F.items():
    if n == 'verts': continue
    for k, p in enumerate(l):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.006 if k else 0.011, location=p)
        o = bpy.context.active_object; m = bpy.data.materials.new(n); m.diffuse_color = cols[n]; o.data.materials.append(m)
scene = bpy.context.scene; common.workbench_clay(scene); scene.display.shading.color_type = 'VERTEX'
wx = -0.47 if side == 'R' else 0.47
common.render_views(os.path.abspath(out), 0.72, 0.32, views=('front', 'back'), resolution=(500, 500), target=(wx, 0))
