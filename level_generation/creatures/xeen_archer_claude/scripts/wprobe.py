"""Weights near a joint: mean weight per group of 'Body' vertices within R of the rest head of a bone, per piece.
Args: -- <blend> <bone> <radius m>"""
import bpy, sys, os
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a[0]))
rig = bpy.data.objects['Rig']; body = bpy.data.objects['Body']; me = body.data
c = rig.matrix_world @ rig.data.bones[a[1]].head_local; R = float(a[2])
pv = np.zeros(len(me.vertices), np.int32); me.attributes['piece'].data.foreach_get('value', pv)
vg = [g.name for g in body.vertex_groups]
acc = {}
for v in me.vertices:
    if (body.matrix_world @ v.co - c).length < R:
        d = acc.setdefault(int(pv[v.index]), {'n': 0})
        d['n'] += 1
        for e in v.groups:
            d[vg[e.group]] = d.get(vg[e.group], 0) + e.weight
for p, d in acc.items():
    n = d.pop('n')
    print('WP piece', p, 'n', n, sorted(((k, round(w / n, 2)) for k, w in d.items() if w / n > 0.02), key=lambda x: -x[1]))
print('WP bones', [b.name for b in rig.data.bones if 'R_' in b.name and ('Twist' in b.name or 'Forearm' in b.name)])
for b in rig.data.bones:
    if b.name.startswith('B_R_') and ('Twist' in b.name or b.name in ('B_R_Forearm', 'B_R_Hand')):
        print('WP bone', b.name, [round(x, 3) for x in rig.matrix_world @ b.head_local], 'parent', b.parent.name if b.parent else None, 'deform', b.use_deform)
