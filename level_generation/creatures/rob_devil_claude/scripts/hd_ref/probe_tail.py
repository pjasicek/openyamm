"""Tail and torso probe on the clean blend: tail centre x and width per y band (part 2, behind the legs), torso centre y
per height. Args: <clean blend>"""
import bpy, sys
import numpy as np
SRC = sys.argv[sys.argv.index('--') + 1:][0]
bpy.ops.wm.open_mainfile(filepath=SRC)
me = bpy.data.objects['Body'].data
P = np.array([v.co[:] for v in me.vertices])
fp = np.zeros(len(me.polygons), int); me.attributes['part'].data.foreach_get('value', fp)
vp = np.zeros(len(P), int)
for p in me.polygons:
    for v in p.vertices: vp[v] = fp[p.index]
for z in np.arange(-1.2, 0.2, 0.08):
    m = (vp == 2) & (np.abs(P[:, 2] - z) < 0.03) & (P[:, 1] > 0.12)
    if m.sum() > 3:
        Q = P[m]
        print('TAIL z %.2f n %d x %.3f..%.3f y %.3f..%.3f' % (z, m.sum(), Q[:, 0].min(), Q[:, 0].max(), Q[:, 1].min(), Q[:, 1].max()))
for z in np.arange(-0.2, 1.3, 0.1):
    m = (vp == 1) & (np.abs(P[:, 2] - z) < 0.03) & (np.abs(P[:, 0]) < 0.15)
    if m.sum() > 3:
        Q = P[m]
        print('TORSO z %.2f y %.3f..%.3f x %.3f..%.3f' % (z, Q[:, 1].min(), Q[:, 1].max(), Q[:, 0].min(), Q[:, 0].max()))
for s in (1, -1):
    for z in np.arange(-0.4, 0.8, 0.08):
        m = (vp == 1) & (np.abs(P[:, 2] - z) < 0.03) & (P[:, 0] * s > 0.3)
        if m.sum() > 3:
            Q = P[m]
            print('ARM %s z %.2f x %.3f..%.3f y %.3f..%.3f' % ('L' if s > 0 else 'R', z, Q[:, 0].min(), Q[:, 0].max(), Q[:, 1].min(), Q[:, 1].max()))
