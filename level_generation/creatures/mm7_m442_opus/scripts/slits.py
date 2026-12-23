"""Where a sleeve's lining or its own fold comes through the cloth, in the rest pose: slits.py. For every triangle of the outer cloth (rings above the hem) points inside it are tested:
does another sheet of the same sleeve lie within 12 mm outside of it, facing the other way (lining) or the same way (fold over fold)?"""
import bpy, sys; from pathlib import Path; import numpy as np; from mathutils import Vector; from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; bpy.ops.wm.open_mainfile(filepath=str(P / 'work/low.blend'))
for s in 'LR':
    o = bpy.data.objects['Sleeve.' + s]; me = o.data; V = [v.co.copy() for v in me.vertices]; F = [tuple(p.vertices) for p in me.polygons]; T = BVHTree.FromPolygons(V, F); N2 = len(np.load(P / f'work/sleeve_cols_{s}.npy')); m = N2 // 2; up = 5 * m; ring = lambda i: ('up', i // m, i % m) if i < up else ('dn', (i - up) // N2, (i - up) % N2) if i < up + 11 * N2 else ('close', 0, i - up - 11 * N2); bad = {}
    for k, f in enumerate(F):
        r = [ring(i) for i in f]
        if not all(x[0] == 'up' or x[0] == 'dn' and x[1] <= 7 for x in r): continue
        n = me.polygons[k].normal
        for w in ((.34, .33, .33), (.7, .15, .15), (.15, .7, .15), (.15, .15, .7), (.45, .45, .1), (.1, .45, .45), (.45, .1, .45)):
            p = sum((V[i] * x for i, x in zip(f, w)), Vector()); h, hn, j, d = T.ray_cast(p + n * 1e-4, n, .012)
            if h is not None and j != k and not set(F[j]) & set(f): bad.setdefault((k, j), []).append((round(d * 1000, 1), round(hn.dot(n), 2)))
    print('SLIT', s, 'triangles', len(bad))
    for (k, j), x in sorted(bad.items())[:14]: print('   face', [ring(i) for i in F[k]], 'under', [ring(i) for i in F[j]], x[:2], tuple(round(c, 3) for c in me.polygons[k].center))
