"""Dump the head faces of a blend's Body (rest pose, Blender world, Z up) to an npz: vertex positions P, triangles T
(vertex indices into P, head faces only), the Xhead weight per vertex. Args: <blend> <out npz>"""
import bpy, sys
import numpy as np
IN, OUT = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=IN)
b = bpy.data.objects['Body']; me = b.data; rig = b.parent
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones: pb.matrix_basis.identity()
bpy.context.view_layer.update()
M = np.array(b.matrix_world)
P = np.array([v.co[:] for v in me.vertices]) @ M[:3, :3].T + M[:3, 3]
head = np.zeros(len(me.polygons), int); me.attributes['head'].data.foreach_get('value', head)
T = []
for p in me.polygons:
    if head[p.index]:
        vs = list(p.vertices)
        for k in range(1, len(vs) - 1): T.append((vs[0], vs[k], vs[k + 1]))
hg = b.vertex_groups['Xhead'].index
wh = np.zeros(len(P))
for v in me.vertices:
    for g in v.groups:
        if g.group == hg: wh[v.index] = g.weight
np.savez(OUT, P=P, T=np.array(T), wh=wh, M=M)
print('HEADDUMP', OUT, P.shape, len(T), 'head faces', int(head.sum()))
