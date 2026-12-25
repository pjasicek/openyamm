"""clusters.py <pixels per metre> <name=glb:LOD> ...: holes as the player can meet them: 8 directions from eye height and 4 from above, all frames, pixels of the size the level is shown at; connected holes, the largest ones with place"""
import sys, numpy as np, bvh; from scipy import ndimage; from collections import Counter; from skin import *
import os; STEP = int(os.environ.get('STEP', 1)); ppm = float(sys.argv[1]); nrm = lambda a: a / max(np.linalg.norm(a), 1e-12); G = [(r, 5) for r in range(0, 360, 45)] + [(r, 40) for r in range(0, 360, 90)]; cell = 1 / ppm
for spec in sys.argv[2:]:
    nme, q = spec.split('='); path, l = q.rsplit(':', 1); d, B = load(path); m = next(m for m in d['meshes'] if m['name'] == 'Soldier' + ('' if l == 'LOD0' else '_' + l)); F, J, o = [], [], 0; names = [d['nodes'][j]['name'] for j in d['skins'][0]['joints']]
    for p in m['primitives']: a = p['attributes']; F.append(acc(d, B, p['indices']).reshape(-1, 3).astype(int) + o); o += d['accessors'][a['POSITION']]['count']; J.append(np.take_along_axis(acc(d, B, a['JOINTS_0']).astype(int), acc(d, B, a['WEIGHTS_0']).argmax(1)[:, None], 1)[:, 0])
    F = np.vstack(F); J = np.concatenate(J); size = Counter(); big = []; seen = 0
    for an in d['animations']:
        for s in np.unique(np.concatenate([acc(d, B, q['input'])[:, 0] for q in an['samplers']]).round(5))[::STEP]:
            X = np.vstack([x[0] for x in posed(d, B, m, pose(d, B, an['name'], float(s)))]).astype(float); T = bvh.Tree(X, F); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
            for az, el in G:
                z, e = np.radians(az), np.radians(el); D = -np.array([np.sin(z) * np.cos(e), np.sin(e), np.cos(z) * np.cos(e)]); u = nrm(np.cross(D, [0, 1, 0])); w = np.cross(u, D); U, V = X @ u, X @ w; gx, gy = np.meshgrid(np.arange(U.min(), U.max(), cell), np.arange(V.min(), V.max(), cell)); O = gx.reshape(-1, 1) * u + gy.reshape(-1, 1) * w + D * ((X @ D).min() - .1); t, h, _ = T.trace(O, np.tile(D, (len(O), 1)), 9., 0); seen += int((h >= 0).sum()); i = np.flatnonzero((h >= 0) & ((fn[h] @ D) > 0))
                if not len(i): continue
                _, h2, _ = T.trace(O[i] + D * (t[i] - .001)[:, None], np.tile(D, (len(i), 1)), .026, 1); b = i[h2 < 0]; I = np.zeros(gx.shape, bool); I.ravel()[b] = 1; lab, n = ndimage.label(I, np.ones((3, 3)))
                for k, c in enumerate(np.bincount(lab.ravel())[1:], 1): size[min(int(c), 9)] += 1; big.append((int(c), an['name'], round(float(s), 2), az, el, names[Counter(J[F[h[np.flatnonzero(lab.ravel() == k)], 0]].tolist()).most_common(1)[0][0]])) if c > 3 else None
    big.sort(reverse=True); print(nme, len(F), 'figure pixels', seen, 'holes of 1, 2, 3 ... 9+ pixels:', [size[k] for k in range(1, 10)], 'largest', big[:8], 'per joint (over 3 px)', dict(Counter(x[5] for x in big).most_common(8)), flush=True)
