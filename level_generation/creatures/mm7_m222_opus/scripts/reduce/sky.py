"""sky.py <pixels per metre> <name=glb:LOD> ...: true see-through as the game draws it (faces from behind are not drawn): pixels where the first face is seen from behind and no face from the front lies anywhere behind it. 8 directions from eye height; every STEP-th frame. Connected pixels, per clip and joint"""
import os, sys, numpy as np, bvh; from scipy import ndimage; from collections import Counter; from skin import *
STEP = int(os.environ.get('STEP', 1)); ppm = float(sys.argv[1]); cell = 1 / ppm; nrm = lambda a: a / max(np.linalg.norm(a), 1e-12)
for spec in sys.argv[2:]:
    nme, q = spec.split('='); path, l = q.rsplit(':', 1); d, B = load(path); m = next(m for m in d['meshes'] if m['name'] == 'Soldier_' + l); F, J, o = [], [], 0; names = [d['nodes'][j]['name'] for j in d['skins'][0]['joints']]
    for p in m['primitives']: a = p['attributes']; F.append(acc(d, B, p['indices']).reshape(-1, 3).astype(int) + o); o += d['accessors'][a['POSITION']]['count']; J.append(np.take_along_axis(acc(d, B, a['JOINTS_0']).astype(int), acc(d, B, a['WEIGHTS_0']).argmax(1)[:, None], 1)[:, 0])
    F = np.vstack(F); J = np.concatenate(J); tot = 0; inner = 0; clip = Counter(); joint = Counter(); sizes = Counter(); big = []; fr = set(); seen = 0; nf = 0
    for an in d['animations']:
        for s in np.unique(np.concatenate([acc(d, B, q['input'])[:, 0] for q in an['samplers']]).round(5))[::STEP]:
            nf += 1; X = np.vstack([x[0] for x in posed(d, B, m, pose(d, B, an['name'], float(s)))]).astype(float); T = bvh.Tree(X, F); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
            for az in range(0, 360, 45):
                z, e = np.radians(az), np.radians(5); D = -np.array([np.sin(z) * np.cos(e), np.sin(e), np.cos(z) * np.cos(e)]); u = nrm(np.cross(D, [0, 1, 0])); w = np.cross(u, D); U, V = X @ u, X @ w; gx, gy = np.meshgrid(np.arange(U.min() - 2 * cell, U.max() + 2 * cell, cell), np.arange(V.min() - 2 * cell, V.max() + 2 * cell, cell)); O = gx.reshape(-1, 1) * u + gy.reshape(-1, 1) * w + D * ((X @ D).min() - .1); n = len(O); first = np.full(n, -1); solid = np.zeros(n, bool); live = np.arange(n); off = np.zeros(n)
                for _ in range(40):
                    t, h, _x = T.trace(O[live] + D * off[live][:, None], np.tile(D, (len(live), 1)), 9., 0); k = h >= 0; live, t, h = live[k], t[k], h[k]
                    if not len(live): break
                    new = first[live] < 0; first[live[new]] = h[new]; front = (fn[h] @ D) <= 0; solid[live[front]] = 1; off[live] += t + 1e-4; live = live[~front]
                seen += int(solid.sum()); I = ((first >= 0) & ~solid).reshape(gx.shape); S = solid.reshape(gx.shape); lab, k = ndimage.label(I, np.ones((3, 3)))
                hull = ndimage.binary_fill_holes(S | I) & ~ndimage.binary_dilation(~ndimage.binary_fill_holes(S | I)); fl = first.reshape(gx.shape)
                for c in range(1, k + 1):
                    y, x = np.where(lab == c); ins = int(hull[y, x].sum()); tot += len(y)
                    if ins: inner += ins; j = names[Counter(J[F[fl[y, x], 0]].tolist()).most_common(1)[0][0]]; clip[an['name']] += ins; joint[j] += ins; sizes[min(ins, 6)] += 1; fr.add((an['name'], float(s))); big.append((ins, an['name'], round(float(s), 2), az, j))
    big.sort(reverse=True); print(nme, len(F), 'frames', nf, 'solid pixels', seen, '| sky pixels all', tot, 'inside the outline', inner, 'in', len(fr), 'frames', dict(clip), dict(joint.most_common(7)), 'spots by size', dict(sorted(sizes.items())), 'largest', big[:5], flush=True)
