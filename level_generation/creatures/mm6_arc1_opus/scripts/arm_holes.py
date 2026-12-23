"""Sees one through an arm? Every frame of Attack and Cast, 40 directions, a fine grid of rays round both shoulders and upper arms (within .20 m of the upper-arm bone): counts rays that meet a back face first with nothing in front
of it behind. Uses the reader and the poses of cover.py. blender -b -P arm_holes.py -- <glb> LOD2 [clip ...]"""
import sys, math, collections, numpy as np; from pathlib import Path; from mathutils.bvhtree import BVHTree
g_, lod, *clips = sys.argv[sys.argv.index('--') + 1:]; src = (Path(__file__).parent / 'cover.py').read_text(); sys.argv = ['x', '--', g_, 'find', lod]
src = src[:src.index('CA = {}; POSE =')]; exec(src); CA = {}; m = next(m for m in d['meshes'] if 'hadow' not in m['name'] and ('_LOD' in m['name'] and m['name'].endswith(lod) or lod == 'LOD0' and '_LOD' not in m['name'])); P, F, J, W, o = [], [], [], [], 0
for p in m['primitives']: q = p['attributes']; v = acc(q['POSITION']); P.append(v); F.append(acc(p['indices']).reshape(-1, 3).astype(int) + o); J.append(acc(q['JOINTS_0'])); w = acc(q['WEIGHTS_0']).astype(float); W.append(w / w.sum(1)[:, None]); o += len(v)
P, F, J, W = map(np.concatenate, (P, F, J, W)); X0 = np.c_[P, np.ones(len(P))]; nm = [d['nodes'][j]['name'] for j in sk['joints']]; REST = np.linalg.inv(IB)
for a_ in d['animations']:
    if a_['name'].split('_')[0] not in (clips or ('Attack', 'Cast')): continue
    end = max(acc(s['input'])[-1, 0] for s in a_['samplers']); total = hits = 0; worst = []; at = collections.Counter()
    for fr in range(int(round(end * 30)) + 1):
        M = pose(a_, fr / 30); X = np.einsum('vk,vkab,vb->va', W, M[J][:, :, :3], X0); tr = BVHTree.FromPolygons(X.tolist(), F.tolist()); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); n = 0
        for s in 'LR':
            c0, c1 = ((M[nm.index(f'B_{s}_{b}')] @ REST[nm.index(f'B_{s}_{b}')])[:3, 3] for b in ('UpperArm', 'Forearm')); mid = (c0 + c1) / 2
            for el in (-50, -20, 0, 20, 50):
                for az in range(0, 360, 45):
                    z, e = math.radians(az), math.radians(el); D = -np.array([math.sin(z) * math.cos(e), math.sin(e), math.cos(z) * math.cos(e)]); u = np.cross(D, [0, 1, 0]); u /= np.linalg.norm(u); w = np.cross(u, D)
                    for x in np.arange(-.2, .2, .012):
                        for y in np.arange(-.2, .2, .012):
                            O = mid + u * x + w * y - D * 3; h = tr.ray_cast(O, D)
                            if h[2] is None: continue
                            total += 1
                            if fn[h[2]] @ D <= 0 or any(fn[q[2]] @ D < 0 for q in tr.find_nearest_range(h[0], .001)): continue
                            p_ = np.array(h[0]); t_ = np.clip((p_ - c0) @ (c1 - c0) / ((c1 - c0) @ (c1 - c0)), 0, 1)
                            if np.linalg.norm(p_ - c0 - t_ * (c1 - c0)) > .13: continue
                            dist, d0, ok = h[3], h[3], False
                            for _ in range(8):
                                k = tr.ray_cast(O + D * (dist + 1e-4), D)
                                if k[2] is None: break
                                dist += k[3] + 1e-4
                                if fn[k[2]] @ D <= 0: ok = dist - d0 < .025; break
                            if not ok: n += 1; at[tuple(np.round(P[F[h[2]]].mean(0), 2))] += 1
        hits += n; worst.append((n, fr))
    print('ARM', lod, a_['name'], 'frames', len(worst), 'rays', total, 'through', hits, 'worst frames', sorted(worst)[::-1][:4], 'where at rest (x, height, front)', [([round(float(c), 2) for c in k], v) for k, v in at.most_common(5)], flush=True)
