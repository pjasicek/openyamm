"""Limb centrelines on the symmetric body (right side, x < 0): leg per height band (part 2, tail excluded),
arm per band along its main axis (part 1, |x| > 0.25), hand extent. Args: <blend>"""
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
for z in np.arange(-1.368, -0.2, 0.04):
    m = (vp == 1) & (np.abs(P[:, 2] - z) < 0.015) & (P[:, 0] < -0.03) & (P[:, 0] > -0.4)
    if m.sum() < 4: continue
    Q = P[m]
    print('LEG z %.2f x %.3f..%.3f y %.3f..%.3f yc %.3f' % (z, Q[:, 0].min(), Q[:, 0].max(), Q[:, 1].min(), Q[:, 1].max(), 0.5 * (Q[:, 1].min() + Q[:, 1].max())))
m = (vp == 1) & (P[:, 0] < -0.24) & (P[:, 2] > -0.6)
A = P[m]
c = A.mean(0); u = np.linalg.svd(A - c)[2][0]
if u[2] > 0: u = -u
t = (A - c) @ u
print('ARMAXIS c', c.round(3), 'u', u.round(3), 't', t.min().round(3), t.max().round(3))
for tt in np.arange(t.min(), t.max(), 0.04):
    mm = np.abs(t - tt) < 0.02
    if mm.sum() < 4: continue
    Q = A[mm]; r = np.linalg.norm((Q - Q.mean(0)) - np.outer((Q - Q.mean(0)) @ u, u), axis=1)
    print('ARM t %.2f centre %s r %.3f n %d' % (tt, np.round(Q.mean(0), 3).tolist(), r.mean(), mm.sum()))
for z in np.arange(0.1, 0.9, 0.04):
    m = (vp == 1) & (np.abs(P[:, 2] - z) < 0.02) & (np.abs(P[:, 0]) < 0.12)
    if m.sum() < 4: continue
    Q = P[m]
    print('NECK z %.2f y %.3f..%.3f x %.3f..%.3f' % (z, Q[:, 1].min(), Q[:, 1].max(), Q[:, 0].min(), Q[:, 0].max()))
