"""seen.py: which triangles of LOD0 are never the front one, in every second frame of all clips from 62 directions at 1.5 mm -> work/reduce/seen.npz, with a level work/frozen/seen_<level>.npz, which lods.py reads (pixels per triangle) and a list by part.
seen.py LOD2 | LOD3: the same without the parts that level leaves out (linings, small things): what shows through the open cloth then -> seen_<level>.npz, for the skin that lods.py may drop"""
import ctypes, subprocess; from pathlib import Path; import numpy as np, sys
H = Path(__file__).resolve().parent; P = H.parents[1]; sys.path.insert(0, str(H.parent)); from glblib import Glb
so = P / 'work/reduce/tmp/seen.so'; subprocess.run(['gcc', '-O3', '-march=native', '-fopenmp', '-shared', '-fPIC', str(H / 'seen.c'), '-o', str(so), '-lm'], check=True); L = ctypes.CDLL(str(so)); ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p); dirs = []
for az, el in [(a + (e % 2) * 15, e) for e in (-35, 0, 25, 51) for a in range(0, 360, 24)] + [(0, 88), (0, -80)]:
    z, e = np.radians(az), np.radians(el); D = -np.array([np.sin(z) * np.cos(e), np.sin(e), np.cos(z) * np.cos(e)]); u = np.cross(D, [0, 1, 0]); u /= np.linalg.norm(u); dirs.append(np.concatenate([D, u, np.cross(u, D)]))
dirs = np.array(dirs); g = Glb(P / 'work/before_reduce/mm6_natm.glb'); pr = next(m for m in g.d['meshes'] if m['name'] == 'Natm')['primitives']; X, F, J, W, o = [], [], [], [], 0
for p in pr: a = p['attributes']; x = g.acc(a['POSITION']); X.append(x); F.append(g.acc(p['indices']).reshape(-1, 3).astype(np.int32) + o); J.append(g.acc(a['JOINTS_0']).astype(int)); W.append(g.acc(a['WEIGHTS_0']).astype(float)); o += len(x)
X, F, J, W = map(np.concatenate, (X, F, J, W)); W /= W.sum(1, keepdims=True); X1 = np.c_[X.astype(float), np.ones(len(X))]; F = np.ascontiguousarray(F, np.int32); out = np.zeros(len(F), np.int32); lab = np.load(P / 'work/reduce/lab0.npy').astype(str); lv = sys.argv[1] if len(sys.argv) > 1 else ''; ix = np.arange(len(F))
GONE = dict(LOD2=('Necklace', 'NecklaceCord', 'HipBead'), LOD3=('Necklace', 'NecklaceCord', 'ArmBand', 'HipBead', 'HipCord', 'TasselA', 'TasselB')); fam = np.array([k.split('.')[0].split('+')[0] for k in lab])
if lv: ix = np.nonzero(~np.isin(fam, GONE[lv]) & (np.char.find(lab, '+back') < 0))[0]; F = np.ascontiguousarray(F[ix]); out = np.zeros(len(F), np.int32)
for an in g.d['animations']:
    if an['name'] == 'Dead': continue
    n = int(round(g.end(an['name']) * 30)) + 1
    for f in sorted({*range(0, n, 2), n - 1}): V = np.ascontiguousarray(np.einsum('vk,vkab,vb->va', W, g.pose(g.frame(an['name'], f / 30))[0][J][:, :, :3], X1)); L.seen(ptr(V), ptr(F), len(F), ptr(dirs), len(dirs), ctypes.c_double(.0015), ptr(out))
full = np.zeros(len(lab), np.int32); full[ix] = out; out = full; np.savez(P / (f'work/frozen/seen_{lv}.npz' if lv else 'work/reduce/seen.npz'), n=out)
print('never seen', int((out == 0).sum()), 'of', len(out), {k: (int((out[lab == k] == 0).sum()), int((lab == k).sum())) for k in np.unique(lab) if (out[lab == k] == 0).any()}); print('seen in fewer than 20 pixels', int((out < 20).sum()))
