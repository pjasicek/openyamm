"""Measure the Smart Topology head's yaw against the body (the 3/4 master turned the head toward his left):
mirror-symmetry search of the head shell P00 about vertical planes through its neck axis. Prints HEADYAW deg and the
axis. Args: -- <parts blend>"""
import bpy, sys, os, json, math
import numpy as np
from mathutils.kdtree import KDTree


def cKDTree(pts):
    t = KDTree(len(pts))
    for i, x in enumerate(pts):
        t.insert(x.tolist(), i)
    t.balance()
    class Q:
        def query(self, m):
            return np.array([t.find(x.tolist())[2] for x in m]), None
    return Q()
blend = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
ob = bpy.data.objects['P00']
co = np.array([tuple(ob.matrix_world @ v.co) for v in ob.data.vertices])
neck = co[(co[:, 2] > 1.46) & (co[:, 2] < 1.52)]
ax = neck[:, :2].mean(0)
face = co[co[:, 2] > 1.55][::3]
best = None
curve = {}
for deg in np.arange(-60, 61, 2.0):
    a = math.radians(deg)
    p = face.copy(); p[:, :2] -= ax
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    q = p.copy(); q[:, :2] = p[:, :2] @ R.T      # rotate by deg
    for off in np.arange(-0.05, 0.051, 0.005):
        m = q.copy(); m[:, 0] = 2 * off - m[:, 0]
        d, _ = cKDTree(q).query(m)
        s = float(np.mean(d))
        curve[deg] = min(curve.get(deg, 9), s)
        if best is None or s < best[0]:
            best = (s, deg, off)
print('CURVE', {int(k): round(v * 1000, 1) for k, v in curve.items() if int(k) % 6 == 0})
print('HEADYAW', json.dumps({'yaw_deg': best[1], 'offset_x': best[2], 'err_m': round(best[0], 5), 'axis_xy': ax.round(4).tolist()}))
# face direction after the correction: the nose = the most forward (-Y) point
a = math.radians(best[1]); p = face.copy(); p[:, :2] -= ax
R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); q = p[:, :2] @ R.T
i = np.argmin(q[:, 1]); print('NOSE', q[i].round(3).tolist(), 'z', round(float(face[i, 2]), 3))
