"""Clay close-ups of both hands of 'Body' (front and from below the palm). Args: -- <blend> <tag>"""
import bpy, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a[0]))
for o in bpy.data.objects:
    if o.type == 'MESH':
        o.show_wire = True
scene = bpy.context.scene; common.workbench_clay(scene)
for side, x in (('L', 0.455), ('R', -0.457)):
    common.render_views(os.path.join(common.REVIEW, f'{a[1]}_{side}'), float(os.environ.get('HZ', '0.89')), 0.26, views=('front', 'back'), resolution=(500, 500), target=(x, float(os.environ.get('HY', '-0.127'))))
    cam = common.ortho_camera('top', (x, -0.06, 0.6), (0, 0, 0), 0.26); scene.camera = cam
    scene.render.filepath = os.path.join(common.REVIEW, f'{a[1]}_{side}_below.png'); bpy.ops.render.render(write_still=True)
print('HANDVIEWS done')
