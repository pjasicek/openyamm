"""see_where.py: rest places of the holes see_through.py finds, as a list of part names (runs its ray test on the standing pose only). blender -b -P"""
import sys, bpy, numpy as np, math
from pathlib import Path
from mathutils import Vector; from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); V, F, part, pn = g['v'], g['f'], g['part'], [str(x) for x in g['parts']]; T = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(map(int, f)) for f in F]); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); c = V.mean(0); D = {}; REACH = float(sys.argv[-1]) if sys.argv[-1][0].isdigit() else .025
for az in range(0, 360, 60):
    for el in (-25, 15, 60):
        a, e = math.radians(az), math.radians(el); d = -np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.cross(d, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, d)
        for x in np.arange(-.6, .6, .008):
            for y in np.arange(-1.0, 1.0, .008):
                o = c - d * 3 + r * x + u * y; h = T.ray_cast(Vector(o), Vector(d))
                if h[0] is None or n[h[2]] @ d < 0: continue
                p = h[0]; q = h; ok = False
                for _ in range(6):
                    q = T.ray_cast(q[0] + Vector(d) * 1e-5, Vector(d))
                    if q[0] is None or (q[0] - p).length > REACH: break
                    if n[q[2]] @ d < 0: ok = True; break
                if not ok: D.setdefault((pn[part[F[h[2]][0]]], az, el), []).append(np.array(p))
for k, v in sorted(D.items(), key=lambda t: -len(t[1])): print(k, len(v), np.mean(v, 0).round(3), np.std(v, 0).round(3))
