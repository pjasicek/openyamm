"""Dump the bear's rest vertices, bones (head, tail, parent) and piece mask (vertices off the largest loose part) to an
npz for weights_bear.py.

    dump_rig.py <rig.blend> <out.npz>
"""
import bmesh
import bpy
import numpy as np
import sys

argv = sys.argv[sys.argv.index('--') + 1:]
src, out = argv
bpy.ops.wm.open_mainfile(filepath=src)
mesh = bpy.data.objects['Bear']
rig = bpy.data.objects['Bear_Rig']
co = np.array([mesh.matrix_world @ v.co for v in mesh.data.vertices])
bm = bmesh.new()
bm.from_mesh(mesh.data)
bm.verts.ensure_lookup_table()
comp = np.full(len(bm.verts), -1)
cid = 0
for v in bm.verts:
    if comp[v.index] >= 0:
        continue
    stack = [v]
    comp[v.index] = cid
    while stack:
        c = stack.pop()
        for e in c.link_edges:
            w = e.other_vert(c)
            if comp[w.index] < 0:
                comp[w.index] = cid
                stack.append(w)
    cid += 1
edges = np.array([[e.verts[0].index, e.verts[1].index] for e in bm.edges])
bm.free()
main = np.bincount(comp).argmax()
names = [b.name for b in rig.data.bones]
heads = np.array([rig.matrix_world @ b.head_local for b in rig.data.bones])
tails = np.array([rig.matrix_world @ b.tail_local for b in rig.data.bones])
parents = [b.parent.name if b.parent else '' for b in rig.data.bones]
np.savez(out, co=co, piece=comp != main, comp=comp, edges=edges, names=np.array(names), heads=heads, tails=tails,
         parents=np.array(parents))
print('DUMPED', len(co), 'verts', len(names), 'bones', int((comp != main).sum()), 'piece verts')
