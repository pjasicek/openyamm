"""hairdots.py <LOD level> <views, degrees, 180 = from behind> <name=glb> ...: every frame (15 a second) of every clip at 2.5 mm a pixel; counts pixels where something else than hair is in front, hair lies up to 25 mm behind it and most pixels around are hair (dots in the hair). After mm8_m428_opus/scripts/reduce/hairdots.py; part names by the nearest LOD0 triangle of the same material."""
import ctypes, subprocess, sys, numpy as np; from pathlib import Path; from collections import Counter; from scipy.ndimage import uniform_filter; from scipy.spatial import cKDTree; sys.path.insert(0, str(Path(__file__).resolve().parent)); from glblib import Glb; P = Path(__file__).resolve().parents[2]
SO = P / 'work/reduce/build/ras.so'; SO.exists() or subprocess.run(['gcc', '-O2', '-shared', '-fPIC', '-o', str(SO), str(Path(__file__).with_name('ras.c')), '-lm'], check=True); R = ctypes.CDLL(str(SO)); pt = lambda a: a.ctypes.data_as(ctypes.c_void_p); S = 400.; W = 480
PN = np.array([str(x) for x in np.load(P / 'work/frozen/rig.npz')['parts']]); LB = [np.array([n.split('.')[0] for n in PN[np.load(P / f'work/frozen/geo_{w}.npz')['part']]]) for w in ('Body', 'Head')]
un = lambda n: n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12); key = lambda t: np.c_[t.mean(1), .05 * un(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]))]
def prep(f, l):
    g = Glb(f); I = {m['name']: i for i, m in enumerate(g.d['meshes'])}; k = I[f'Mercenary_LOD{l}']; F = []; L = []; n = 0; tri = lambda p: (g.acc(p['attributes']['POSITION']).astype(float), g.acc(p['indices']).reshape(-1, 3).astype(int))
    for i, p in enumerate(g.d['meshes'][k]['primitives']):
        x, t = tri(p); x0, t0 = tri(g.d['meshes'][I['Mercenary']]['primitives'][i]); assert len(t0) == len(LB[i]); L.append(LB[i][cKDTree(key(x0[t0])).query(key(x[t]))[1]]); F.append(t + n); n += len(x)
    return g, k, np.concatenate(F), np.concatenate(L)
def draw(q, z, F):
    D = np.full((W, W), -9, 'f4'); I = np.full((W, W), -1, 'i4'); t = np.ascontiguousarray(q[F].reshape(-1, 6), float); y = np.ascontiguousarray(z[F], float); R.ras(len(F), pt(t), pt(y), W, W, pt(D), pt(I)); return D, I
l, views = sys.argv[1], [float(x) for x in sys.argv[2].split(',')]
for a_ in sys.argv[3:]:
    n, f = a_.split('='); g, k, F, L = prep(f, l); hair = np.isin(L, ['Hair', 'Locks']); H = F[hair]; O = F[~hair]; io = np.flatnonzero(~hair); by = Counter(); what = Counter(); worst = (0,); seen = 0
    for c in sorted(x['name'] for x in g.d['animations'] if not x['name'].startswith('P_')):
        for s in np.arange(0, g.end(c) + 1e-6, 1 / 15):
            V = g.verts(k, g.pose(g.frame(c, s))[0]); m = V[np.unique(H)].mean(0)
            for a in views:
                w = np.radians(a); d = np.array([np.sin(w), 0, np.cos(w)]); u = np.array([d[2], 0, -d[0]]); q = np.stack([(V - m) @ u, (V - m)[:, 1]], 1) * S + W / 2; z = V @ d; Dh, Ih = draw(q, z, H); Do, Io = draw(q, z, O); vis = (Ih >= 0) & (Dh >= Do); seen += int(vis.sum()); dot = (Io >= 0) & (Ih >= 0) & (Do > Dh) & (Do < Dh + .025) & (uniform_filter(vis.astype(float), 21) > .6)
                if dot.any(): by[c] += int(dot.sum()); what.update(L[io[Io[dot]]].tolist()); worst = max(worst, (int(dot.sum()), c, round(float(s), 3), a))
    print(f'LOD{l} {n}: {hair.sum()} hair triangles, hair pixels {seen}, dot pixels {sum(by.values())} ({100 * sum(by.values()) / max(seen, 1):.3f} %)', dict(by), 'worst', worst, dict(what.most_common(5)), flush=True)
