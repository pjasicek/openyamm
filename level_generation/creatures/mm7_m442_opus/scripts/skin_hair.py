"""Skin seen through the hair in the rest pose: skin_hair.py. Rays from many sides; a hit on Skin with hair on both sides of it within 5 mm is a leak."""
import bpy; from pathlib import Path; import numpy as np; from mathutils import Vector; from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/low.blend')); V, F, N = [], [], []
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name in ('Skin', 'Hair', 'Tail', 'Ribbon_wrap', 'Ribbon_knot', 'Ribbon_up', 'Ribbon_side', 'Ribbon_end', 'Collar'):
        k = len(V); V += [v.co.copy() for v in o.data.vertices]
        for p in o.data.polygons: F.append([k + i for i in p.vertices]); N.append(o.name)
T = BVHTree.FromPolygons(V, F); C = Vector((0, .02, 1.49)); all_ = 0
for yaw in range(0, 360, 20):
    for el in (-15, 5, 30):
        a, e = np.radians(yaw), np.radians(el); d = Vector((np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), -np.sin(e))); r = d.cross(Vector((0, 0, 1))).normalized(); u = r.cross(d); g = {}; n = 160; st = .0015
        for i in range(n):
            for j in range(n):
                h = T.ray_cast(C + r * (i - n / 2) * st + u * (j - n / 2) * st - d, d); g[i, j] = (N[h[2]], h[0], h[3]) if h[0] is not None else (None, None, 0)
        q = [g[i, j][1] for i in range(4, n - 4) for j in range(4, n - 4) if g[i, j][0] == 'Skin' and any(any(g[i + x * k, j + y * k][0] == 'Hair' and abs(g[i + x * k, j + y * k][2] - g[i, j][2]) < .008 for k in (1, 2, 3)) and any(g[i - x * k, j - y * k][0] == 'Hair' and abs(g[i - x * k, j - y * k][2] - g[i, j][2]) < .008 for k in (1, 2, 3)) for x, y in ((1, 0), (0, 1)))]
        all_ += len(q)
        if len(q) > 2: print('LEAK yaw', yaw, 'el', el, len(q), 'at', tuple(round(c, 3) for c in sum(q, Vector()) / len(q)), 'x range', round(min(c.x for c in q), 3), round(max(c.x for c in q), 3))
print('LEAK total', all_)
