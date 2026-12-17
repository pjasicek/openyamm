"""Cross-section centres of the Body (part 1) in bands along an axis, inside a box: for reading limb centrelines.
Args: <blend> <axis x|y|z> <from> <to> <step> <box xmin,xmax,ymin,ymax,zmin,zmax>"""
import bpy, sys
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
me = bpy.data.objects['Body'].data
P = np.array([v.co[:] for v in me.vertices])
ax = 'xyz'.index(a[1]); lo, hi, st = float(a[2]), float(a[3]), float(a[4])
b = [float(x) for x in a[5].split(',')]
m = (P[:, 0] >= b[0]) & (P[:, 0] <= b[1]) & (P[:, 1] >= b[2]) & (P[:, 1] <= b[3]) & (P[:, 2] >= b[4]) & (P[:, 2] <= b[5])
Q = P[m]
for t in np.arange(lo, hi + 1e-9, st):
    s = Q[np.abs(Q[:, ax] - t) < st / 2]
    if len(s) < 4:
        continue
    c = s.mean(0)
    print('SLICE %s=%.2f n=%d centre %s min %s max %s' % (a[1], t, len(s), np.round(c, 3).tolist(),
                                                         np.round(s.min(0), 2).tolist(), np.round(s.max(0), 2).tolist()))
