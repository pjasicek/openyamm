"""Clay guides of a machine's rest pose in the five master views. -- <layout> <out_dir> [glow r,g,b]"""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from common import args, render_views
from machines import PROJECT
a = args()
bpy.ops.wm.open_mainfile(filepath=str(PROJECT / 'work' / a[0] / 'rigged.blend'))
glow_rgb = tuple(float(x) for x in a[2].split(',')) if len(a) > 2 else (0.35, 1.0, 0.25)
for arm in (o for o in bpy.data.objects if o.type == 'ARMATURE'):
    if arm.animation_data:
        arm.animation_data.action = None
    for b in arm.pose.bones:
        b.matrix_basis.identity()
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    if o.name.startswith('Icosphere') or o.name.startswith('Bulwark_Cables'):
        o.hide_render = True
        continue
    for i, m in enumerate(o.data.materials):
        glow = any(k in m.name for k in ('Glow', 'Lens', 'Energy', 'Hot'))
        c = bpy.data.materials.new(m.name + '_clay')
        c.use_nodes = True
        b = c.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*glow_rgb, 1) if glow else (0.55, 0.56, 0.58, 1)
        b.inputs['Roughness'].default_value = 0.55
        if glow:
            b.inputs['Emission Color'].default_value = (*glow_rgb, 1)
            b.inputs['Emission Strength'].default_value = 2.0
        o.data.materials[i] = c
os.makedirs(a[1], exist_ok=True)
render_views(os.path.join(a[1], 'clay'), ['three_quarter', 'front', 'back', 'left', 'right'], (1024, 1024),
             transparent=True)
