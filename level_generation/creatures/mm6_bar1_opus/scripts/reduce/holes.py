"""holes.py <level> <glb> [<glb> ...]: see-through pixels of one level on ALL frames of ALL clips (30 a second) from 14 directions, 6 mm grid, on the drawn mesh (front faces only); every file beside the others, with the place of the rest."""
import ctypes, subprocess, sys; from pathlib import Path; import numpy as np
H = Path(__file__).resolve().parent; P = H.parents[1]; sys.path.insert(0, str(H.parent)); from glblib import Glb
so = P / 'work/reduce/tmp/holes.so'
if not so.exists() or so.stat().st_mtime < (H / 'holes.c').stat().st_mtime: subprocess.run(['gcc', '-O3', '-march=native', '-fopenmp', '-shared', '-fPIC', str(H / 'holes.c'), '-o', str(so), '-lm'], check=True)
L = ctypes.CDLL(str(so)); L.holes.restype = ctypes.c_long; ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)
dirs = []
for az, el in [(a, e) for e in (-25, 15) for a in range(0, 360, 60)] + [(0, -60), (0, 60)]:
    z, e = np.radians(az), np.radians(el); D = -np.array([np.sin(z) * np.cos(e), np.sin(e), np.cos(z) * np.cos(e)]); u = np.cross(D, [0, 1, 0]); u /= np.linalg.norm(u); dirs.append(np.concatenate([D, u, np.cross(u, D)]))
dirs = np.array(dirs); lv = sys.argv[1]; _p = {}
def poses(g, src):
    if src in _p: return _p[src]
    out = []
    for an in g.d['animations']:
        if an['name'] == 'Dead': continue
        end = g.end(an['name'])
        for f in range(int(round(end * 30)) + 1): out.append((an['name'], f, g.pose(g.frame(an['name'], f / 30))[0]))
    _p[src] = out; return out
base = None
for f in sys.argv[2:]:
    g = Glb(f); S = poses(g, 'x'); m = next(x for x in g.d['meshes'] if x['name'] == ('Barbarian' if lv == '0' else f'Barbarian_LOD{lv}')); X, F, J, W, o = [], [], [], [], 0
    for p in m['primitives']: a = p['attributes']; x = g.acc(a['POSITION']); X.append(x); F.append(g.acc(p['indices']).reshape(-1, 3).astype(np.int32) + o); J.append(g.acc(a['JOINTS_0']).astype(int)); W.append(g.acc(a['WEIGHTS_0']).astype(float) / (255 if g.d['accessors'][a['WEIGHTS_0']]['componentType'] == 5121 else 1)); o += len(x)
    X, F, J, W = map(np.concatenate, (X, F, J, W)); X1 = np.c_[X.astype(float), np.ones(len(X))]; F = np.ascontiguousarray(F, np.int32); out = np.zeros(len(F), np.int32); by = {}; worst = {}; rays = 0; opens = 0
    for c, k, M in S:
        V = np.ascontiguousarray(np.einsum('vk,vkab,vb->va', W, M[J][:, :, :3], X1)); r = ctypes.c_long(); bg = ctypes.c_long(); b4 = out.copy(); h = L.holes(ptr(V), ptr(F), len(F), ptr(dirs), len(dirs), ctypes.c_double(.006), ctypes.c_double(.025), ptr(out), ctypes.byref(r), ctypes.byref(bg)); opens += bg.value; rays += r.value; by[c] = by.get(c, 0) + h
        if h > worst.get(c, (0, 0))[0]: worst[c] = (h, k)
    print(f'LOD{lv} {Path(f).parent.name}/{Path(f).name}: {len(F)} tris, {len(S)} frames, see-through {sum(by.values())} of {rays} pixels = {1e6 * sum(by.values()) / rays:.0f} ppm, of these the ground behind her shows in {opens} = {1e6 * opens / rays:.0f} ppm; by clip', {c: (n, 'worst', worst.get(c)) for c, n in by.items()})
    import os
    ld = Path(f).parent / 'lod' if 'before' in f else Path(f).with_suffix('')
    if lv != '0' and (ld / f'LOD{lv}.npz').exists():
        z = np.load(ld / f'LOD{lv}.npz'); T = z[z.files[0]]; gz = np.load(P / 'work/frozen/rig.npz'); PN = np.array([str(x) for x in gz['parts']]); lb = [PN[np.load(P / f'work/frozen/geo_{q}.npz')['part']] for q in ('Body', 'Head')]; fm = np.concatenate([[lb[i][k].split('.')[0].rstrip('0123') for k in T[T[:, 0] == i][:, 4]] for i in (0, 1)]); print('    by part', dict(sorted(((n, int(out[fm == n].sum())) for n in np.unique(fm)), key=lambda q: -q[1])[:9]) if len(fm) == len(F) else 'triangle order differs')
    C = X[F].mean(1); t = np.argsort(-out)[:8]; print('    places (x left, y up, z front), pixels:', [(C[i].round(2).tolist(), int(out[i])) for i in t if out[i]])
