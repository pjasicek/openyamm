"""shadows.py [out folder]: the four shadow meshes, S0 to S3 (work/lod/shadow<N>.npz: X rest positions, W weights, f, part). Outline only: belt, buckle, knobs, stud, strap and eyes are left out. Each part is a collapse of LOD0's part over poses of all clips
(lods.build: every kept vertex is one of LOD0, with its weights); then every point that lies outside LOD0's surface of the same part (a chord over a hollow) is drawn back in, so that the shadow never sticks out of the body. Run with lod_repair_claude/venv/bin/python."""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
A = sys.argv[1:]; sys.argv = sys.argv[:1]
import lods as L
from lods import G, NM, P, V, W, closest_on_triangles, normalize, poses, cKDTree
OUT = Path(A[0]) if A else P / 'work/lod'
B = {'Skin': (230, 140, 60, 30), 'Tunic': (500, 380, 190, 100), 'Boot': (190, 140, 66, 38), 'Sole': (20, 12, 8, 8), 'Thighs': (60, 36, 18, 12), 'Gorget': (140, 96, 40, 20), 'Hand': (120, 90, 44, 22), 'Cuff': (40, 30, 18, 12), 'Helmet': (90, 64, 40, 26), 'Mail': (80, 60, 30, 18), 'Coif': (70, 50, 28, 16),
     'Pauldron': (60, 44, 26, 14), 'Quiver': (72, 60, 36, 20), 'Arrows': (45, 45, 32, 20), 'Fletching': (36, 36, 36, 36), 'Horn': (52, 40, 26, 16), 'Socket': (8, 8, 0, 0), 'Spike': (14, 12, 8, 6), 'SpikeBase': (8, 0, 0, 0), 'String': (12, 12, 12, 12)}
CAP = [float(x) / 1000 for x in __import__('os').environ.get('SHADOW_CAP', '3,4,3,3').split(',')]; THIN = ('Fletching', 'String', 'Arrows'); BC = np.array([(a, b, 5 - a - b) for a in range(6) for b in range(6 - a)]) / 5.


def lod0(name): return G[name]['ri']


def out_of(name, x, f, v0):
    """how far sample points of the shadow part (corners x, triangles f) lie in front of LOD0's part in the same pose; and the direction back"""
    t0 = v0[lod0(name)]; n0 = np.cross(t0[:, 1] - t0[:, 0], t0[:, 2] - t0[:, 0]); ok = np.linalg.norm(n0, axis=1) > 1e-12; t0, n0 = t0[ok], normalize(n0[ok]); tr = cKDTree(t0.mean(1)); T = x[f]; fn = normalize(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); pt = np.einsum('kb,fbc->fkc', BC, T).reshape(-1, 3); nn = np.repeat(fn, len(BC), 0)
    near = tr.query(pt, k=min(48, len(t0)))[1]; d, _ = closest_on_triangles(pt, *(t0[near][:, :, e] for e in range(3))); d = d + .05 * ((n0[near] * nn[:, None]).sum(2) < .3); i = near[np.arange(len(pt)), d.argmin(1)]; s = ((pt - t0[i][:, 0]) * n0[i]).sum(1); s[d.min(1) > .04] = 0; return s.reshape(len(f), -1), n0[i].reshape(len(f), -1, 3)


def part(a):
    name, l = a; k = name.split('.')[0]
    if k not in B or not B[k][l]: return name, l, None
    L.BUDGET[k] = (0, B[k][l], 0); r = L.build((name, 1))[1]; x, w, f = r['X'].copy(), r['W'], r['f']; ps = [(0, None)]
    if k not in THIN:
        for it in range(14):
            s, n = out_of(name, x, f, V); s = np.maximum(s + .0004, 0) * (s > -.0002); mv = np.zeros_like(x); wt = np.zeros(len(x)); q = BC[None] * (s > 0)[..., None]
            for c in range(3): np.add.at(mv, f[:, c], -(q[..., c, None] * s[..., None] * n).sum(1)); np.add.at(wt, f[:, c], (q[..., c] ** 1).sum(1))
            st = mv / np.maximum(wt, 1e-9)[:, None]; x += np.where(wt[:, None] > 0, st * 1.3, 0); d = x - r['X']; e = np.linalg.norm(d, axis=1, keepdims=True); x = r['X'] + d * np.minimum(1, CAP[l] / np.maximum(e, 1e-9))      # near a hem the nearest surface can be the lining: never further than CAP
    u = np.unique(f); m = np.full(len(x), -1); m[u] = np.arange(len(u)); return name, l, dict(X=x[u], W=w[u], f=m[f], moved=np.linalg.norm(x[u] - r['X'][u], axis=1).max() * 1000)


if __name__ == '__main__':
    with Pool(6) as pool: res = pool.map(part, [(n, l) for l in range(4) for n in G], chunksize=1)
    for l in range(4):
        X, WW, f, pid, o, cnt, worst = [], [], [], [], 0, {}, {}
        for n, k, r in res:
            if k != l or r is None: continue
            X.append(r['X']); WW.append(r['W']); f.append(r['f'] + o); o += len(r['X']); pid.append(np.full(len(r['f']), NM.index(n))); cnt[n] = len(r['f'])
            if n.split('.')[0] not in THIN:
                P0, P1 = poses(V, W.astype(float)), poses(r['X'], r['W']); worst[n] = max((round(float(out_of(n, P1[i], r['f'], P0[i])[0].max()) * 1000, 1), i) for i in range(0, len(P0), 3))
        X, WW, f, pid = map(np.concatenate, (X, WW, f, pid)); np.savez(OUT / f'shadow{l}.npz', X=X, W=WW, f=f, part=pid); print(f'S{l}', len(f), cnt, '\n   moved in at most', round(max(r['moved'] for _, k, r in res if k == l and r), 1), 'mm; furthest out of the body in poses, mm:', dict(sorted(worst.items(), key=lambda y: -y[1][0])[:8]), flush=True)
