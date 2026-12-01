import bpy, sys
import numpy as np
blend = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.open_mainfile(filepath=blend)
b = bpy.data.objects['Body']; me = b.data; names = [g.name for g in b.vertex_groups]
gv = np.zeros(len(me.vertices), np.int32); me.attributes['garment'].data.foreach_get('value', gv)
co = np.array([tuple(v.co) for v in me.vertices])
m = (gv == 0) & (co[:, 2] < 0.45) & (co[:, 0] > 0)
dom = {}
for i in np.where(m)[0]:
    g = max(me.vertices[i].groups, key=lambda e: e.weight, default=None)
    n = names[g.group] if g else 'none'; dom[n] = dom.get(n, 0) + 1
print('PROBE2 left shin skin verts', int(m.sum()), 'dominant', dom)
