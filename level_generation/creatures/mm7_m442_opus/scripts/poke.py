"""What shows through the vest: rays from the front and the sides on the clay GLB's parts; first hit within 12 mm in front of the vest away from its rims."""
import bpy, numpy as np, math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); V, F, part, PT = g['v'], g['f'], g['part'], [str(x) for x in g['parts']]; T = BVHTree.FromPolygons(V.tolist(), F.tolist()); vf = F[part[F[:, 0]] == PT.index('Vest')]; TV = BVHTree.FromPolygons(V.tolist(), vf.tolist()); out = {}
for az in (0, 45, -45, 180, 140, -140):
    a = math.radians(az); d = Vector((-math.sin(a), math.cos(a), 0)); r = Vector((math.cos(a), math.sin(a), 0))
    for x in np.arange(-.2, .2, .004):
        for z in np.arange(1.0, 1.42, .004):
            o = r * x - d * 1.0 + Vector((0, 0, z)); h = T.ray_cast(o, d); q = TV.ray_cast(o, d)
            if h[0] is None or q[0] is None or q[3] - h[3] > .012: continue
            n = PT[part[F[h[2]][0]]]
            if n not in ('Vest', 'Trim') and not n.startswith('Toggle') and n != 'Collar' and h[1].dot(d) < 0 and q[3] - h[3] > 1e-5: out.setdefault((n, az), []).append((round((q[3] - h[3]) * 1000, 1), h[0][:]))
for k, l in out.items(): m = max(l); print('POKE', k, len(l), 'most mm', m[0], 'at', [round(c, 3) for c in m[1]], 'mean at', np.mean([q[1] for q in l], 0).round(3))

d = Vector((0, 1, 0)); q = {}
for x in np.arange(-.085, .085, .0007):
    for z in np.arange(1.225, 1.31, .0009):
        h = T.ray_cast(Vector((x, -1, z)), d)
        if h[0]: n = PT[part[F[h[2]][0]]]; f = h[2]; q.setdefault((n, f), []).append((x, z))
for (n, f), l in q.items():
    if n in ('Trim', 'Blouse', 'BlouseHem') and len(l) < 60: print('SLIVER', n, len(l), np.mean(l, 0).round(3), V[F[f]].round(3).tolist())
