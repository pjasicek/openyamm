"""Dump the objects of a .blend to npz for quick pictures: dump.py <blend in work/claude> <npz>"""
import bpy, sys, numpy as np
from pathlib import Path
Q = Path(__file__).resolve().parents[2] / 'work/claude'; A = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=str(Q / A[0])); d = {}
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    me = o.data; me.calc_loop_triangles(); d[o.name + '|v'] = np.array([v.co[:] for v in me.vertices], 'f4'); d[o.name + '|f'] = np.array([t.vertices[:] for t in me.loop_triangles], 'i4'); c = [m.diffuse_color[:3] for m in me.materials] or [(.6, .6, .6)]; d[o.name + '|c'] = np.array([c[min(t.material_index, len(c) - 1)] for t in me.loop_triangles], 'f4')
np.savez(Q / A[1], **d); print('DUMP', {k[:-2]: len(d[k]) for k in d if k.endswith('|f')})
