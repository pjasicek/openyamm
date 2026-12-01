"""Probe: per garment, which bones carry weight; worst leg-bone weights on the leotard. Args: -- <blend>"""
import bpy, sys
import numpy as np
blend = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.open_mainfile(filepath=blend)
b = bpy.data.objects['Body']; me = b.data; names = [g.name for g in b.vertex_groups]
gv = np.zeros(len(me.vertices), np.int32); me.attributes['garment'].data.foreach_get('value', gv)
co = np.array([tuple(v.co) for v in me.vertices])
for g in (0, 1, 3):
    acc = {}
    for v in me.vertices:
        if gv[v.index] != g: continue
        for e in v.groups:
            n = names[e.group]
            if any(k in n for k in ('Calf', 'Foot', 'Toe')) and e.weight > 0.05:
                acc.setdefault(n, []).append((round(e.weight, 2), round(co[v.index, 2], 3)))
    print('PROBE garment', g, {k: (len(v), max(v)) for k, v in acc.items()}, 'min z with calf', min([z for v in acc.values() for w, z in v] or [0]), 'max z with calf', max([z for v in acc.values() for w, z in v] or [0]))
