"""Holes as the game shows them (it draws front faces only). Rays from 14 directions, several frames of every clip: a ray that meets a BACK
face first and then no front face within 25 mm looks through the model. blender -b -P see_through.py -- <glb> [LOD0..LOD3] [clip ...]. Reads the GLB alone.
Shared version for the wave (opus_wave/see_through.py), 2026-12-22. Moments: loops (Standing, Walk, Run, Jog, Sprint) at 1/4 and 3/4; one-shots at
0, .2, .35, .5, .65, .8 and the last frame, because raised arms, the blow and the corpse open other gaps than the stand (Astra review). A front face
within 1 mm of the back face counts as covering it: a lining that lies on its outer cloth is no hole. Run the LODs and clips side by side."""
import sys, json, struct, math, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; lods = [x for x in a[1:] if x.startswith('LOD')]; a = [x for x in a if x not in lods]; b = open(a[0], 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); B = b[28 + n:]
T = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def acc(i):
    q = d['accessors'][i]; v = d['bufferViews'][q['bufferView']]; t = np.dtype(T[q['componentType']]); k = K[q['type']]
    return np.ndarray((q['count'], k), t, B, v.get('byteOffset', 0) + q.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k), t.itemsize)).copy()
def qm(q):
    x, y, z, w = (q / np.linalg.norm(q)); return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
par = {c: i for i, x in enumerate(d['nodes']) for c in x.get('children', [])}; sk = d['skins'][0]; IB = acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
def pose(an, t):
    L = {}
    for i, x in enumerate(d['nodes']): L[i] = [np.array(x.get('translation', [0, 0, 0]), float), np.array(x.get('rotation', [0, 0, 0, 1]), float)]
    for c in an['channels']:
        s = an['samplers'][c['sampler']]; ti = acc(s['input'])[:, 0]; v = acc(s['output']); k = min(np.searchsorted(ti, t - 1e-4), len(ti) - 1); p = c['target']['path']
        if p in ('translation', 'rotation'): L[c['target']['node']][p == 'rotation'] = v[k].astype(float)
    M = {}
    def w(i):
        if i not in M:
            m = np.eye(4); m[:3, :3] = qm(L[i][1]); m[:3, 3] = L[i][0]; M[i] = w(par[i]) @ m if i in par else m
        return M[i]
    return np.array([w(j) for j in sk['joints']]) @ IB
g = [(r, e) for e in (-25, 15) for r in range(0, 360, 60)] + [(0, -60), (0, 60)]; STEP = .014
bone = [d['nodes'][j]['name'] for j in sk['joints']]; clips = [x for x in d['animations'] if not a[1:] or x['name'] in a[1:]]
for m in d['meshes']:
    if 'hadow' in m['name'] or (lods and (m['name'].split('_')[-1] if '_LOD' in m['name'] else 'LOD0') not in lods): continue
    P, F, J, W, o = [], [], [], [], 0
    for p in m['primitives']:
        q = p['attributes']; v = acc(q['POSITION']); P.append(v); F.append(acc(p['indices']).reshape(-1, 3).astype(int) + o); J.append(acc(q['JOINTS_0'])); W.append(acc(q['WEIGHTS_0']) / (255 if d['accessors'][q['WEIGHTS_0']]['componentType'] == 5121 else 1)); o += len(v)
    P, F, J, W = map(np.concatenate, (P, F, J, W)); tot = {}; rays = 0
    for an in clips:
        end = max(acc(s['input'])[-1, 0] for s in an['samplers'])
        for t in ([end * .25, end * .75] if any(k in an['name'] for k in ('Stand', 'Walk', 'Run', 'Jog', 'Sprint')) else [end * k for k in (0, .2, .35, .5, .65, .8, 1)]):
            X = np.einsum('vk,vkab,vb->va', W, pose(an, t)[J][:, :, :3], np.c_[P, np.ones(len(P))]); tr = BVHTree.FromPolygons(X.tolist(), F.tolist()); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
            for az, el in g:
                z, e = math.radians(az), math.radians(el); D = -np.array([math.sin(z) * math.cos(e), math.sin(e), math.cos(z) * math.cos(e)]); u = np.cross(D, [0, 1, 0]); u /= np.linalg.norm(u); w = np.cross(u, D); U, V = X @ u, X @ w; s0 = X @ D
                for x in np.arange(U.min(), U.max(), STEP):
                    for y in np.arange(V.min(), V.max(), STEP):
                        O = u * x + w * y + D * (s0.min() - .1); h = tr.ray_cast(O, D); rays += 1
                        if h[2] is None or fn[h[2]] @ D <= 0: continue
                        d0 = h[3]; dist = d0; f0 = h[2]; ok = any(fn[q[2]] @ D < 0 for q in tr.find_nearest_range(h[0], .001))
                        for _ in range(0 if ok else 8):
                            h = tr.ray_cast(O + D * (dist + 1e-4), D)
                            if h[2] is None: break
                            dist += h[3] + 1e-4
                            if fn[h[2]] @ D <= 0: ok = dist - d0 < .025; break
                        if not ok: k = bone[J[F[f0, 0]][W[F[f0, 0]].argmax()]]; r = tot.setdefault(k, [0, {}, [], {}]); r[0] += 1; r[1][an['name']] = r[1].get(an['name'], 0) + 1; r[2].append(P[F[f0]].mean(0)); r[3][(az, el)] = r[3].get((az, el), 0) + 1
    print('SEE', m['name'], 'rays', rays, 'holes', sum(r[0] for r in tot.values()))
    if __import__('os').environ.get('RIG'):                # which part shows its back, and where: grouped by part and rest place (3 cm)
        z = np.load(__import__('os').environ['RIG']); pn = np.array([str(x) for x in z['parts']])[z['part']]; from mathutils.kdtree import KDTree; kd = KDTree(len(z['v'])); [kd.insert(v, i) for i, v in enumerate(z['v'])]; kd.balance(); cnt = {}
        for r in tot.values():
            for q in r[2]: x = (q[0], -q[2], q[1]); i = kd.find(x)[1]; c_ = cnt.setdefault((str(pn[i]), tuple((np.round(np.array(x) / .03) * .03).round(2))), [0]); c_[0] += 1
        pt = {}; [pt.__setitem__(k[0], pt.get(k[0], 0) + c[0]) for k, c in cnt.items()]; print('TRACE parts', dict(sorted(pt.items(), key=lambda x: -x[1])))
        for k, c in sorted(cnt.items(), key=lambda x: -x[1][0])[:24]: print('TRACE  ', k, c[0])
    for k, r in sorted(tot.items(), key=lambda x: -x[1][0]): q = np.array(r[2]); print(f'SEE    {k:18s} {r[0]:5d} rest place {np.median(q, 0).round(2)} spread {q.std(0).round(2)}', dict(sorted(r[1].items(), key=lambda x: -x[1])[:4]), 'from', dict(sorted(r[3].items(), key=lambda x: -x[1])[:4]))
