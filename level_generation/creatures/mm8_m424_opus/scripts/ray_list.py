"""What lies along the see-through rays: blender -b -P ray_list.py -- clip:frame:az,el:cx,cy,cz[:half size] : every hit in order, part, F(ront) or b(ack), triangle."""
import sys, math, numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; r = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); pn = [str(x) for x in r['parts']]; F = r['f']
for s in sys.argv[sys.argv.index('--') + 1:]:
    q = s.split(':'); R, p = c[q[0] + '|R'], c[q[0] + '|p']; f = int(q[1]); A = R[f] @ r['R'].transpose(0, 2, 1); t = p[f] - np.einsum('jab,jb->ja', A, r['pos']); X = np.einsum('vj,jab,vb->va', r['w'], A, r['v'], optimize=True) + r['w'] @ t; T = BVHTree.FromPolygons(X.tolist(), F.tolist())
    az, el = (math.radians(float(x)) for x in q[2].split(',')); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); u = Vector((math.cos(az), math.sin(az), 0)); w = d.cross(u); C = Vector([float(x) for x in q[3].split(',')]); h = float(q[4]) if len(q) > 4 else .04; seen = {}
    for a in np.arange(-h, h, .003):
        for b in np.arange(-h, h, .003):
            o = C + u * a + w * b + d * 2; hits = []; z0 = 0
            while len(hits) < 8:
                g = T.ray_cast(o, -d)
                if g[0] is None: break
                z0 += g[3]; hits.append((pn[r['part'][F[g[2], 0]]], 'F' if g[1].dot(d) > 0 else 'b', round(2 - z0, 3), g[2])); o = g[0] - d * 1e-5; z0 += 1e-5
            if hits and hits[0][1] == 'b' and not (len(hits) > 1 and hits[1][1] == 'F' and hits[0][2] - hits[1][2] < .025): seen.setdefault(tuple(x[:2] for x in hits[:4]), []).append((round(a, 3), round(b, 3), hits[:5]))
    print('RAYS', s); [print('   ', len(v), k, v[len(v) // 2]) for k, v in sorted(seen.items(), key=lambda x: -len(x[1]))[:6]]
e = np.isin(r['part'], [i for i, n in enumerate(pn) if n.startswith('Eye')])[F[:, 0]]; V = r['v']; n = np.cross(V[F[e, 1]] - V[F[e, 0]], V[F[e, 2]] - V[F[e, 0]]); print('eye triangles', e.sum(), 'facing back', int((n[:, 1] > 0).sum()), 'areas mm2', np.round(np.linalg.norm(n[n[:, 1] > 0], axis=1) * 5e5, 1).tolist())
