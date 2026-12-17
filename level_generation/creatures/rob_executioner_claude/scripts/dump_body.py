"""Dump a blend's Body vertex positions (world), face part labels per vertex and triangles to an npz. Args: <blend> <out npz>"""
import bpy, sys
import numpy as np
IN, OUT = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=IN)
b = bpy.data.objects['Body']; me = b.data
M = np.array(b.matrix_world)
P = np.array([v.co[:] for v in me.vertices]) @ M[:3, :3].T + M[:3, 3]
fp = np.zeros(len(me.polygons), int)
if 'part' in me.attributes: me.attributes['part'].data.foreach_get('value', fp)
vp = np.zeros(len(P), int)
for p in me.polygons:
    for v in p.vertices: vp[v] = fp[p.index]
np.savez(OUT, P=P, vp=vp)
print('DUMP', OUT, P.shape)
