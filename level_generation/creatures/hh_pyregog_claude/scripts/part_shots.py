"""Clay shots of a parts blend: full body (square, 2.2 m) from front/three-quarter/left/back and close-ups of both
hands and both feet. Args: -- <blend> <out prefix>"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
src, out = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src))
scene = bpy.context.scene; common.workbench_clay(scene); scene.display.shading.color_type = 'MATERIAL'
common.render_views(out + '_full', 0.88, 2.0, views=('front', 'three_quarter', 'left', 'back'), resolution=(700, 700))
common.render_views(out + '_handR', 0.8, 0.55, views=('front', 'right'), resolution=(500, 500), target=(-0.8, 0.0))
common.render_views(out + '_handL', 0.8, 0.55, views=('front', 'left'), resolution=(500, 500), target=(0.8, 0.0))
common.render_views(out + '_feet', 0.15, 0.4, views=('front', 'left'), resolution=(800, 400))
common.render_views(out + '_head', 1.25, 0.8, views=('front', 'left'), resolution=(500, 500))
