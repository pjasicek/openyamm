"""Skin weights of the face vertices (nose, lips, chin, cheeks) at rest: which bones move them. Diagnostic.
Args: <blend>"""
import bpy, sys
import numpy as np
argv = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
body = bpy.data.objects['Body']
M = np.array(body.matrix_world)
names = {g.index: g.name for g in body.vertex_groups}
spots = {'nose tip': (0, 0.003, 0.913), 'under nose': (0, 0.012, 0.9), 'upper lip': (0, 0.008, 0.889),
         'lower lip': (0, 0.011, 0.869), 'chin': (0, 0.02, 0.85), 'cheek R': (-0.045, 0.03, 0.9),
         'cheek L': (0.045, 0.03, 0.9), 'nostril R': (-0.012, 0.012, 0.905)}
co = np.array([tuple(v.co) for v in body.data.vertices]) @ M[:3, :3].T + M[:3, 3]
for label, p in spots.items():
    i = int(np.argmin(np.linalg.norm(co - np.array(p), axis=1)))
    w = sorted(((g.weight, names[g.group]) for g in body.data.vertices[i].groups), reverse=True)[:4]
    print('FACEW', label, i, co[i].round(4).tolist(), [(n, round(x, 2)) for x, n in w])
