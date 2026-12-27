"""gaps.py <level> <glb> [<glb> ...]: gaps of a level against LOD0 on ALL frames of ALL clips from 26 directions, 4 mm grid: pixels more than two screen pixels of that level (12, 20, 40 mm) inside the outline of LOD0 through which one sees the ground, by clip and by part of LOD0 (what should have covered them)"""
import ctypes, subprocess, sys; from pathlib import Path; import numpy as np
H = Path(__file__).resolve().parent; P = H.parents[1]; sys.path.insert(0, str(H.parent)); from glblib import Glb
so = P / 'work/reduce/tmp/gaps.so'
if not so.exists() or so.stat().st_mtime < (H / 'gaps.c').stat().st_mtime: subprocess.run(['gcc', '-O3', '-march=native', '-fopenmp', '-shared', '-fPIC', str(H / 'gaps.c'), '-o', str(so), '-lm'], check=True)
L = ctypes.CDLL(str(so)); L.gaps.restype = ctypes.c_long; ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p); dirs = []
for az, el in [(a, e) for e in (-20, 10, 40) for a in range(0, 360, 45)] + [(0, -75), (0, 80)]:
    z, e = np.radians(az), np.radians(el); D = -np.array([np.sin(z) * np.cos(e), np.sin(e), np.cos(z) * np.cos(e)]); u = np.cross(D, [0, 1, 0]); u /= np.linalg.norm(u); dirs.append(np.concatenate([D, u, np.cross(u, D)]))
dirs = np.array(dirs); lv = sys.argv[1]
def mesh(g, name):
    m = next(x for x in g.d['meshes'] if x['name'] == name); X, F, J, W, o = [], [], [], [], 0
    for p in m['primitives']: a = p['attributes']; x = g.acc(a['POSITION']); X.append(x); F.append(g.acc(p['indices']).reshape(-1, 3).astype(np.int32) + o); J.append(g.acc(a['JOINTS_0']).astype(int)); W.append(g.acc(a['WEIGHTS_0']).astype(float)); o += len(x)
    X, F, J, W = map(np.concatenate, (X, F, J, W)); return np.c_[X.astype(float), np.ones(len(X))], np.ascontiguousarray(F, np.int32), J, W / W.sum(1, keepdims=True)
gz = np.load(P / 'work/frozen/rig.npz'); PN = np.array([str(x) for x in gz['parts']]); lab = np.concatenate([PN[np.load(P / f'work/frozen/geo_{q}.npz')['part']] for q in ('Body', 'Head')]).astype(str); S = None
for f in sys.argv[2:]:
    g = Glb(f); R = mesh(g, 'Barbarian'); Q = mesh(g, 'Barbarian' if lv == '0' else f'Barbarian_LOD{lv}'); assert len(R[1]) == len(lab)
    if S is None: S = [(an['name'], k, g.pose(g.frame(an['name'], k / 30))[0]) for an in g.d['animations'] if an['name'] != 'Dead' for k in range(int(round(g.end(an['name']) * 30)) + 1)]
    out = np.zeros(len(R[1]), np.int32); rays = 0; by = {}; worst = {}; pv = lambda m, M: np.ascontiguousarray(np.einsum('vk,vkab,vb->va', m[3], M[m[2]][:, :, :3], m[0]))
    for c, k, M in S:
        r = ctypes.c_long(); h = L.gaps(ptr(pv(R, M)), ptr(R[1]), len(R[1]), ptr(pv(Q, M)), ptr(Q[1]), len(Q[1]), ptr(dirs), len(dirs), ctypes.c_double(.004), {'0': 2, '1': 3, '2': 5, '3': 10}[lv], ptr(out), ctypes.byref(r)); rays += r.value; by[c] = by.get(c, 0) + h
        if h > worst.get(c, (0, 0))[0]: worst[c] = (h, k)
    n = sum(by.values()); print(f'LOD{lv} {Path(f).parent.name}/{Path(f).name}: {len(Q[1])} tris, {len(S)} frames, gaps {n} of {rays} inner pixels = {1e6 * n / rays:.1f} ppm', {c: (v, 'worst', *worst.get(c, (0, 0))) for c, v in by.items()}); print('    by part', dict(sorted(((str(p), int(out[lab == p].sum())) for p in np.unique(lab) if out[lab == p].any()), key=lambda q: -q[1])[:12]))
