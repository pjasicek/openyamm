"""H-66: write the repacked body UVs (work/h66_charts.npz, scripts/h66_repack.py) into the Gloamer mesh of
work/v1/uv.blend and save work/uv.blend (the Sac object keeps its v1 atlas UVs; its own 512 maps are unchanged).
Triangles are matched in loop_triangles order (scripts/post_uv.py dumped them in that order), checked against the
old UVs. Run through scripts/step.sh h66_apply_uv.py."""
import bpy, os
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = np.load(os.path.join(HERE, 'work', 'h66_charts.npz'))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'v1', 'uv.blend'))
mesh = bpy.data.objects['Gloamer']; me = mesh.data
me.calc_loop_triangles()
uv = me.uv_layers.active.data
assert len(me.loop_triangles) == len(C['uv_new']), (len(me.loop_triangles), len(C['uv_new']))
worst = 0.0
done = set()
for i, tri in enumerate(me.loop_triangles):
    for k, l in enumerate(tri.loops):
        worst = max(worst, float(np.abs(np.array(uv[l].uv) - C['uv_old'][i][k]).max()))
        uv[l].uv = tuple(C['uv_new'][i][k])
        done.add(l)
assert worst < 1e-5, worst
print('H66_UV loops', len(done), 'of', len(uv), 'old match', worst)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'uv.blend'))
print('SAVED uv.blend')
