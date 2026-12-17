"""Body of a rig blend as arrays (mesh frame: Blender Z up, facing -Y): per-corner triangles, vertex positions,
weights (bone names), UVs if present. Usage: run_creature_blender.sh ... export_npz.py -- <blend> <out npz>"""
import bpy, sys
import numpy as np

blend, out = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=blend)
body = bpy.data.objects['Body']
me = body.data
co = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices], np.float64)
tris = np.array([tuple(p.vertices) for p in me.polygons], np.int64)
assert all(len(p.vertices) == 3 for p in me.polygons)
names = [vg.name for vg in body.vertex_groups]
W = np.zeros((len(co), len(names)), np.float32)
for v in me.vertices:
    for g in v.groups:
        W[v.index, g.group] = g.weight
data = {'co': co, 'tris': tris, 'W': W, 'names': np.array(names)}
if me.uv_layers:
    uv = me.uv_layers[0].data
    data['corner_uv'] = np.array([tuple(uv[li].uv) for p in me.polygons for li in p.loop_indices],
                                 np.float64).reshape(-1, 3, 2)
np.savez(out, **data)
print('NPZ', out, co.shape, tris.shape, len(names), 'uv' if me.uv_layers else 'no uv')
