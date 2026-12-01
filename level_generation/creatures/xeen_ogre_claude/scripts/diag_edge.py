"""Diagnostic: rest positions, weights and finger labels of the given vertices of Body. Args: -- <blend> v [v ...]"""
import bpy, sys, os
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a[0]))
body = bpy.data.objects['Body']; me = body.data; names = [g.name for g in body.vertex_groups]
lab = me.attributes.get('finger')
for s in a[1:]:
    v = me.vertices[int(s)]
    w = sorted(((e.weight, names[e.group]) for e in v.groups), reverse=True)[:3]
    nb = [e.vertices[0] if e.vertices[1] == v.index else e.vertices[1] for e in me.edges if v.index in e.vertices]
    print('EDGEDIAG', s, [round(x, 3) for x in body.matrix_world @ v.co], 'finger', lab.data[v.index].value if lab else None,
          [(round(x, 2), n) for x, n in w], 'nb', nb[:8])
