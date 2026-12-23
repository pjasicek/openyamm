"""unseen.py <in.glb> [<out.glb>] [--levels 0,1] [--drop 0] [--px 420]: which triangles no picture ever shows (front faces only, as the game draws), over all clips (every third 24th of a second) and 60 directions; px pixels per metre.
With <out.glb> it takes them out of the colour meshes of the levels: those with at most --drop pixels in all pictures together that also have no neighbour (shared edge) that is seen more."""
import argparse, ctypes, math, os, subprocess, sys; from pathlib import Path; from concurrent.futures import ThreadPoolExecutor; import numpy as np
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import glb as G
a = argparse.ArgumentParser(); a.add_argument('src'); a.add_argument('dst', nargs='?'); a.add_argument('--levels', default='0,1,2,3'); a.add_argument('--drop', type=int, default=0); a.add_argument('--all', action='store_true', help='also those beside a triangle that is seen'); a.add_argument('--px', type=float, default=420); a.add_argument('--threads', type=int, default=6); a = a.parse_args()
so = H.parents[1] / 'work/reduce/ras.so'
if not so.exists(): subprocess.run(['gcc', '-O3', '-march=native', '-shared', '-fPIC', str(H / 'ras.c'), '-o', str(so)], check=True)
L = ctypes.CDLL(str(so)); ptr = lambda x: x.ctypes.data_as(ctypes.c_void_p); g = G.Glb(a.src); VIEW = [(z + 15 * k, e) for k, e in enumerate((-60, -35, -15, 5, 25, 50)) for z in range(0, 360, 40)] + [(0, 85), (0, -85), (90, 85), (90, -85), (45, 75), (225, -75)]
poses = [(x['name'], t) for x in g.d['animations'] for t in ([0.] if x['name'] == 'Dead' else np.append(np.arange(0, g.end(x['name']), .125), g.end(x['name'])))]; M = [g.pose(*x) for x in poses]
for k in map(int, a.levels.split(',')):
    m = g.lod(k); V, F, J, W, own = g.geo(m); F32 = np.ascontiguousarray(F.astype(np.int32)); X0 = np.c_[V, np.ones(len(V))]
    def one(q):
        X = np.einsum('vk,vkab,vb->va', W, q[J][:, :, :3], X0); cx = (X.min(0) + X.max(0)) / 2; n = np.zeros(len(F), np.int64); S = int(np.linalg.norm(np.ptp(X, axis=0)) * a.px) + 8; zb = np.empty((S, S), 'f4'); i = np.empty((S, S), 'i4')
        for az, el in VIEW:
            z, e = math.radians(az), math.radians(el); D = -np.array([math.sin(z) * math.cos(e), math.sin(e), math.cos(z) * math.cos(e)]); u = np.cross(D, [0, 1, 0]); u /= np.linalg.norm(u); w = np.cross(u, D); Q = np.ascontiguousarray(np.c_[(X - cx) @ u * a.px + S / 2, (X - cx) @ w * a.px + S / 2, X @ D]); L.ras(ptr(Q), ptr(F32), len(F), S, S, ptr(zb), ptr(i)); n += np.bincount(i[i >= 0], minlength=len(F))
        return n
    with ThreadPoolExecutor(a.threads) as ex: n = sum(ex.map(one, M))
    T = np.unique(np.round(V, 6), axis=0, return_inverse=True)[1].ravel()[F]; E = {}
    for f, t in enumerate(T): [E.setdefault((min(t[i], t[i - 1]), max(t[i], t[i - 1])), []).append(f) for i in range(3)]
    hid = n <= a.drop; near = np.zeros(len(F), bool)
    for fs in E.values():
        if not hid[fs].all(): near[fs] = 1
    out = hid if a.all else hid & ~near; print(m['name'], len(F), 'never shown', int((n == 0).sum()), f'at most {a.drop} px', int(hid.sum()), 'taken out', int(out.sum()), 'of', len(M) * len(VIEW), 'pictures', flush=True)
    if a.dst:
        for j, p in enumerate(m['primitives']): f = g.acc(p['indices']).reshape(-1, 3).astype(int)[~out[own[:, 0] == j]]; vs, inv = np.unique(f, return_inverse=True); p['attributes'] = {x: g.add(g.acc(i)[vs], g.d['accessors'][i]['type'], g.d['accessors'][i]['componentType'], 'min' in g.d['accessors'][i]) for x, i in p['attributes'].items()}; p['indices'] = g.add(inv.reshape(-1, 1), 'SCALAR', 5123)
if a.dst: g.compact(); g.save(a.dst)
