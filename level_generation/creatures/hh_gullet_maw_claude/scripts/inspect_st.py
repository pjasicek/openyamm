"""Inspect a Meshy Smart Topology return: objects, triangles, components, bounds; clay renders.
Args: <glb> <out prefix>"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from common import args, out, reset, import_glb, mesh_objects, tri_count, components, verts, clay_render

glb, prefix = args()[:2]
reset()
import_glb(glb)
for o in mesh_objects():
    co = np.array([o.matrix_world @ v.co for v in o.data.vertices])
    comps = components(o)
    out(o.name, 'tris', tri_count(o), 'verts', len(o.data.vertices), 'components', len(comps),
        'sizes', [len(c) for c in comps[:12]])
    out('  bounds lo', co.min(0).round(3), 'hi', co.max(0).round(3))
    for i, c in enumerate(comps[:12]):
        p = co[c]
        out(f'  comp{i}', len(c), 'centre', p.mean(0).round(3), 'lo', p.min(0).round(3), 'hi', p.max(0).round(3))
clay_render(prefix, mesh_objects(), views=('front', 'side', 'tq', 'back', 'top'))
out('rendered', prefix)
