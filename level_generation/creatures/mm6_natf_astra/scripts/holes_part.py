"""holes_part.py <glb> [frame step]: see-through pixels (as in holes.py) listed by part, with direction groups, over every nth frame of all clips."""
import ctypes, sys, subprocess, runpy
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; P = H.parent; sys.path.insert(0, str(H)); from glblib import Glb
so = P / 'work/tmp/holes.so'
if not so.exists() or so.stat().st_mtime < (H / 'holes.c').stat().st_mtime: subprocess.run(['gcc', '-O3', '-fopenmp', '-shared', '-fPIC', str(H / 'holes.c'), '-o', str(so), '-lm'], check=True)
L = ctypes.CDLL(str(so)); L.holes.restype = ctypes.c_long; ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p); dirs = []; deg = []
for az, el in [(a, e) for e in (-25, 15) for a in range(0, 360, 60)] + [(0, -60), (0, 60)]:
    z, e = np.radians(az), np.radians(el); D = -np.array([np.sin(z) * np.cos(e), np.sin(e), np.cos(z) * np.cos(e)]); u = np.cross(D, [0, 1, 0]); u /= np.linalg.norm(u); dirs.append(np.concatenate([D, u, np.cross(u, D)])); deg.append((az, el))
g = Glb(sys.argv[1]); step = int(sys.argv[2]) if len(sys.argv) > 2 else 3; m = next(x for x in g.d['meshes'] if x['name'] == 'Natf'); X, F, J, W, part, o = [], [], [], [], [], 0; nm = [q['name'] for q in g.d['materials']]
for p in m['primitives']:
    a = p['attributes']; x = g.acc(a['POSITION']); f = g.acc(p['indices']).reshape(-1, 3).astype(np.int32); X.append(x); F.append(f + o); part += [nm[p['material']]] * len(f); J.append(g.acc(a['JOINTS_0']).astype(int)); W.append(g.acc(a['WEIGHTS_0']).astype(float) / (255 if g.d['accessors'][a['WEIGHTS_0']]['componentType'] == 5121 else 1)); o += len(x)
X, F, J, W = map(np.concatenate, (X, F, J, W)); part = np.array(part); X1 = np.c_[X.astype(float), np.ones(len(X))]; F = np.ascontiguousarray(F, np.int32); tot = {}; rays = 0; perf = np.zeros(len(F), int); by = {}
for an in g.d['animations']:
    times = max([g.acc(s['input'])[:, 0] for s in an['samplers']], key=len)
    for t in times[::step]:
        M = g.pose(g.frame(an['name'], float(t)))[0]; V = np.ascontiguousarray(np.einsum('vk,vkab,vb->va', W, M[J][:, :, :3], X1))
        for d, k in zip(dirs, deg):
            out = np.zeros(len(F), np.int32); r = ctypes.c_long(); bg = ctypes.c_long(); D = np.ascontiguousarray(d[None]); L.holes(ptr(V), ptr(F), len(F), ptr(D), 1, ctypes.c_double(.006), ctypes.c_double(.025), ptr(out), ctypes.byref(r), ctypes.byref(bg)); rays += r.value; perf += out
            for i in np.flatnonzero(out): tot.setdefault(part[i], {}); tot[part[i]][k] = tot[part[i]].get(k, 0) + int(out[i]); by.setdefault(part[i], {}); by[part[i]][an['name']] = by[part[i]].get(an['name'], 0) + int(out[i])
print('see-through', perf.sum(), 'of', rays, f'{1e6 * perf.sum() / rays:.0f} ppm'); C = X[F].mean(1)
for n, q in sorted(tot.items(), key=lambda x: -sum(x[1].values())):
    i = np.flatnonzero(part == n); w = perf[i]; top = i[np.argsort(-w)[:4]]; print(f'{n:14s} {sum(q.values()):6d}', dict(sorted(q.items(), key=lambda x: -x[1])[:4]), dict(sorted(by[n].items(), key=lambda x: -x[1])[:3]), [(C[k].round(2).tolist(), int(perf[k])) for k in top])
