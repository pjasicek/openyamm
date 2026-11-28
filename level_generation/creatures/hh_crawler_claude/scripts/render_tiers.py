"""Rest-pose tier sheet: opens work/uv.blend and runs claude_shared/render_tier_views.py with the baked tier textures
(review/tiers/*.png, claude_shared/tier_textures.py). Args: -- <mesh> <out.png> <distance> <target_z> <ortho> <tex...>"""
import bpy, os, sys, runpy
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'uv.blend'))
for o in bpy.data.objects:
    if o.type == 'ARMATURE':
        o.animation_data.action = None
        for b in o.pose.bones: b.matrix_basis.identity()
sys.argv = ['blender', '--'] + a
runpy.run_path(os.path.join(os.path.dirname(HERE), 'claude_shared', 'render_tier_views.py'), run_name='__main__')
