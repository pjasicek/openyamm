"""holes.py <old.glb> <new.glb> [LOD0 LOD1 ...]: the rule of opus_wave/see_through.py (a back face in front and no front face within 25 mm behind it) on EVERY frame of every clip, 14 directions, a ray per 14 mm; old against new, per clip and joint, and the worst frame"""
import sys, time, numpy as np, bvh; from collections import Counter; from skin import *
gl = [(r, e) for e in (-25, 15) for r in range(0, 360, 60)] + [(0, -60), (0, 60)]; nrm = lambda a: a / max(np.linalg.norm(a), 1e-12); lv = sys.argv[3:] or ['LOD0', 'LOD1', 'LOD2', 'LOD3']; fr_ = 0
for l in lv:
    for tag, path in (('old', sys.argv[1]), ('new', sys.argv[2])):
        d, B = load(path); m = next(m for m in d['meshes'] if m['name'] == 'Soldier' + ('' if l == 'LOD0' else '_' + l)); by, jn, dr, worst, rays, nf, t0 = Counter(), Counter(), Counter(), [], 0, 0, time.time(); names = [d['nodes'][j]['name'] for j in d['skins'][0]['joints']]; F, J, o = [], [], 0
        for p in m['primitives']: a = p['attributes']; F.append(acc(d, B, p['indices']).reshape(-1, 3).astype(int) + o); o += d['accessors'][a['POSITION']]['count']; J.append(np.take_along_axis(acc(d, B, a['JOINTS_0']).astype(int), acc(d, B, a['WEIGHTS_0']).argmax(1)[:, None], 1)[:, 0])
        F = np.vstack(F); J = np.concatenate(J)
        for an in d['animations']:
            for s in np.unique(np.concatenate([acc(d, B, q['input'])[:, 0] for q in an['samplers']]).round(5)):
                X = np.vstack([x[0] for x in posed(d, B, m, pose(d, B, an['name'], float(s)))]).astype(float); T = bvh.Tree(X, F); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); nf += 1; tot = 0
                for az, el in gl:
                    z, e = np.radians(az), np.radians(el); D = -np.array([np.sin(z) * np.cos(e), np.sin(e), np.cos(z) * np.cos(e)]); u = nrm(np.cross(D, [0, 1, 0])); w = np.cross(u, D); U, V = X @ u, X @ w; q = np.stack(np.meshgrid(np.arange(U.min(), U.max(), .014), np.arange(V.min(), V.max(), .014)), -1).reshape(-1, 2); O = q[:, :1] * u + q[:, 1:] * w + D * ((X @ D).min() - .1); rays += len(O); t, h, _ = T.trace(O, np.tile(D, (len(O), 1)), 9., 0); i = np.flatnonzero((h >= 0) & ((fn[h] @ D) > 0))
                    if len(i): _, h2, _ = T.trace(O[i] + D * (t[i] - .001)[:, None], np.tile(D, (len(i), 1)), .026, 1); b = i[h2 < 0]; tot += len(b); dr[(az, el)] += len(b); jn.update(J[F[h[b], 0]].tolist())
                by[an['name']] += tot; worst.append((tot, an['name'], round(float(s), 2)))
        print(l, tag, len(F), 'triangles', nf, 'frames, rays %.1f M, holes %d = %.2f per thousand' % (rays / 1e6, sum(by.values()), 1e3 * sum(by.values()) / rays), dict(by), 'worst frames', sorted(worst, reverse=True)[:3], {names[j]: n for j, n in jn.most_common(6)}, 'from', dict(dr.most_common(4)), '%.0f s' % (time.time() - t0), flush=True)
