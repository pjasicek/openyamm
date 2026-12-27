"""seen.py: blender -b -P seen.py -- <glb> <mesh name> <out.npz>: triangles whose front nobody can see: from points of each triangle rays to every side of its front, in frames of every clip; a ray that leaves the body without meeting
another FRONT face (the game draws front faces only) makes the triangle seen. Views from steeply below are left out (the floor)."""
import sys, math, time, numpy as np; from pathlib import Path; from mathutils.bvhtree import BVHTree; from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; sys.path.insert(0, str(Path(__file__).resolve().parent)); from glblib import Glb
g = Glb(a[0]); m = next(q for q in g.d['meshes'] if q['name'] == a[1]); P, F, J, W, o = [], [], [], [], 0; sizes = []
for p in m['primitives']:
    q = p['attributes']; v = g.acc(q['POSITION']).astype(float); P.append(v); F.append(g.acc(p['indices']).reshape(-1, 3).astype(int) + o); o += len(v); sizes.append(len(F[-1])); s = [k for k in ('', '1') if f'JOINTS_{k or 0}' in q]
    j = np.concatenate([g.acc(q[f'JOINTS_{k or 0}']) for k in s], 1).astype(int); w = np.concatenate([g.acc(q[f'WEIGHTS_{k or 0}']) for k in s], 1).astype(float); w /= w.sum(1, keepdims=True); n = 8 - j.shape[1]; J.append(np.pad(j, ((0, 0), (0, n)))); W.append(np.pad(w, ((0, 0), (0, n))))
P, F, J, W = map(np.concatenate, (P, F, J, W)); bar = np.array([[1, 1, 1], [8, 1, 1], [1, 8, 1], [1, 1, 8], [5, 5, 1], [5, 1, 5], [1, 5, 5]], float); bar /= bar.sum(1, keepdims=True); k = np.arange(90) + .5; ph = np.arccos(1 - 2 * k / 90); th = math.pi * (1 + 5 ** .5) * k; D = np.c_[np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)]; D = D[D[:, 1] > -.5]
seen = np.zeros(len(F), int); t0 = time.time(); fr = [('', None)]
for an in g.d['animations']:
    if an['name'].startswith('F_'): continue
    e = g.end(an['name']); fr += [(an['name'], e * z) for z in ((.0, .25, .5, .75) if any(s in an['name'] for s in ('Stand', 'Walk', 'Run')) else (.1, .25, .4, .55, .7, .85, 1))]
for name, t in fr:
    S, _ = g.pose(g.frame(name, t) if name else {}); X = np.einsum('vk,vkab,vb->va', W, S[J][:, :, :3], np.c_[P, np.ones(len(P))]); T = X[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(n, axis=1); n /= np.maximum(L, 1e-12)[:, None]; tree = BVHTree.FromPolygons(X.tolist(), F.tolist()); N = [Vector(x) for x in n]; new = 0
    for i in np.flatnonzero(seen == 0):
        if L[i] < 1e-12: continue
        ds = D[D @ n[i] > .05]; hit = False
        for b in bar:
            p0 = Vector(b @ T[i])
            for d in ds:
                d = Vector(d); p = p0 + N[i] * 2e-5 + d * 1e-5
                for _ in range(12):
                    h = tree.ray_cast(p, d)
                    if h[2] is None: hit = True; break
                    if N[h[2]].dot(d) > 0: break
                    p = h[0] + d * 2e-5
                if hit: break
            if hit: break
        if hit: seen[i] = len(name) + 1; new += 1
    print('SEEN', name or 'bind', '' if t is None else round(t, 2), 'new', new, 'unseen left', int((seen == 0).sum()), 'of', len(F), round(time.time() - t0), 's', flush=True)
np.savez(a[2], seen=seen > 0, sizes=sizes)
