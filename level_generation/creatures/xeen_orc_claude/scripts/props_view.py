"""Textured workbench renders of work/props.blend: every prop laid out in a row, front and side. Args: -- <out prefix>"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
out = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.open_mainfile(filepath=os.path.join(common.WORK, 'props.blend'))
scene = bpy.context.scene; common.workbench_clay(scene); scene.display.shading.color_type = 'TEXTURE'
lay = {'SpearMesh': (-0.9, 0, 0.0, (math.radians(90), 0, 0)), 'StaffMesh': (-0.5, 0, 0.0, (math.radians(90), 0, 0)),
       'SwordMesh': (-0.15, 0, 0.3, (math.radians(90), 0, 0)), 'ShieldMesh': (0.35, 0, 0.6, (math.radians(90), 0, 0)),
       'HelmMesh': (0.9, 0, 0.5, (0, 0, 0))}
for o in bpy.data.objects:
    if o.name in lay:
        x, y, z, r = lay[o.name]; o.location = (x, y, z); o.rotation_euler = r
        if o.name == 'HelmMesh': o.scale = (0.45, 0.45, 0.45)
common.render_views(os.path.abspath(out), 0.3, 2.3, views=('front', 'left', 'back'), resolution=(900, 900), target=(0, 0))
