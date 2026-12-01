"""Boundary loops of one piece of 'Body' (count, edges, centre, size). Args: -- <blend> <piece>"""
import bpy, bmesh, sys, os
import numpy as np
blend, piece = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
ob = bpy.data.objects['Body']; me = ob.data
pv = np.zeros(len(me.vertices), np.int32); me.attributes['piece'].data.foreach_get('value', pv)
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
edges = [e for e in bm.edges if e.is_boundary and pv[e.verts[0].index] == int(piece)]
seen = set(); loops = []
adj = {}
for e in edges:
    for v in e.verts:
        adj.setdefault(v.index, []).append(e)
for e in edges:
    if e.index in seen:
        continue
    stack = [e]; comp = []
    while stack:
        x = stack.pop()
        if x.index in seen:
            continue
        seen.add(x.index); comp.append(x)
        for v in x.verts:
            stack.extend(adj[v.index])
    vs = np.array([tuple(v.co) for x in comp for v in x.verts])
    loops.append((len(comp), vs.mean(0).round(3).tolist(), (vs.max(0) - vs.min(0)).round(3).tolist()))
for l in sorted(loops, key=lambda l: -l[0]):
    print('LOOP', l)
