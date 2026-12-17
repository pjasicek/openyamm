"""Replace the bear's vertex groups with the weights from weights_bear.py.

    apply_weights.py <rig.blend> <weights.npz> <out.blend>
"""
import bpy
import numpy as np
import sys

argv = sys.argv[sys.argv.index('--') + 1:]
src, wfile, out = argv
bpy.ops.wm.open_mainfile(filepath=src)
mesh = bpy.data.objects['Bear']
d = np.load(wfile)
names = [str(n) for n in d['names']]
top, w = d['top'], d['w']
for vg in list(mesh.vertex_groups):
    mesh.vertex_groups.remove(vg)
groups = [mesh.vertex_groups.new(name=n) for n in names]
for v in range(len(mesh.data.vertices)):
    for b, wt in zip(top[v], w[v]):
        if wt > 0:
            groups[b].add([v], float(wt), 'REPLACE')
empty = sum(1 for v in mesh.data.vertices if not v.groups)
print('APPLIED groups', len(groups), 'unweighted', empty)
bpy.ops.wm.save_as_mainfile(filepath=out)
