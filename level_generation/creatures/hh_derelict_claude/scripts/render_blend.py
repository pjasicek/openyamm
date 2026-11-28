"""Render a blend's rest pose from the standard views. -- <blend> <out_prefix> [views] [size] [clay]"""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from common import *
a = args()
bpy.ops.wm.open_mainfile(filepath=a[0])
for arm in (o for o in bpy.data.objects if o.type == 'ARMATURE'):
    if arm.animation_data:
        arm.animation_data.action = None
    for b in arm.pose.bones:
        b.matrix_basis.identity()
if len(a) > 4 and a[4] == 'clay':
    # host: pale neutral clay; glow/energy slots cold blue emitters
    for o in bpy.data.objects:
        if o.type != 'MESH':
            continue
        for i, m in enumerate(o.data.materials):
            glow = any(k in m.name for k in ('Glow', 'Lens', 'Energy', 'Thrust'))
            c = bpy.data.materials.new(m.name + '_clay')
            c.use_nodes = True
            b = c.node_tree.nodes['Principled BSDF']
            b.inputs['Base Color'].default_value = (0.3, 0.6, 1.0, 1) if glow else (0.55, 0.56, 0.58, 1)
            b.inputs['Roughness'].default_value = 0.5
            if glow:
                b.inputs['Emission Color'].default_value = (0.3, 0.6, 1.0, 1)
                b.inputs['Emission Strength'].default_value = 3.0
            o.data.materials[i] = c
    # graft faces coloured (flesh maroon, spur bone, nodule purple), host keeps its own material
    cols = {1: (0.32, 0.03, 0.04, 1), 2: (0.75, 0.68, 0.5, 1), 3: (0.16, 0.06, 0.22, 1)}
    for o in bpy.data.objects:
        if o.type != 'MESH' or 'graft' not in o.data.attributes:
            continue
        base = len(o.data.materials)
        for k, c in cols.items():
            m = bpy.data.materials.new(f'clay{k}')
            m.use_nodes = True
            bsdf = m.node_tree.nodes['Principled BSDF']
            bsdf.inputs['Base Color'].default_value = c
            bsdf.inputs['Roughness'].default_value = 0.35 if k == 1 else 0.6
            o.data.materials.append(m)
        g = o.data.attributes['graft'].data
        for p in o.data.polygons:
            v = g[p.index].value
            if v:
                p.material_index = base + v - 1
views = a[2].split(',') if len(a) > 2 else ['three_quarter', 'front', 'back', 'left', 'right']
s = int(a[3]) if len(a) > 3 else 768
render_views(a[1], views, (s, s), transparent=False)
