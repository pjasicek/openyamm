"""Step 3a: the skin above the choker becomes its own part 'Face' (own 1K texture set with hair and eyes), cut on the choker's middle plane, so the band hides the seam. The detailed normals
of rig_mesh.py stay. Every triangle gets a family (what it is painted as) and 'inner' (almost no open sky: linings and covered skin, small in the atlas).
work/rig.npz -> work/rig_split.npz. Blender (for the rays)."""
import math
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; g = dict(np.load(P / 'work/rig.npz')); PT = [str(x) for x in g['parts']]; MT = [str(x).split('.')[0] for x in g['mats']]; v, f = g['v'], g['f']; fp = g['part'][f[:, 0]]; assert (g['part'][f] == fp[:, None]).all()
ck = v[g['part'] == PT.index('Choker')]; c0 = ck.mean(0); n0 = np.linalg.svd(ck - c0, full_matrices=False)[2][2]; n0 *= np.sign(n0[2]); c = v[f].mean(1); face = (fp == PT.index('Skin')) & ((c - c0) @ n0 > 0) & (c[:, 2] > c0[2] - .05); print('cut plane', c0.round(3), n0.round(3))
u = np.unique(f[face]); new = np.full(len(v), -1); new[u] = np.arange(len(u)) + len(v); f = f.copy(); f[face] = new[f[face]]
for k in ('v', 'n', 'w'): g[k] = np.concatenate([g[k], g[k][u]])
g['part'] = np.concatenate([g['part'], np.full(len(u), len(PT))]); PT.append('Face'); used = np.zeros(len(g['v']), bool); used[f.ravel()] = True; nw = np.cumsum(used) - 1; f = nw[f]
for k in ('v', 'n', 'w', 'part'): g[k] = g[k][used]
v = g['v']; T = BVHTree.FromPolygons(v.tolist(), f.tolist()); e = v[f]; fn = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]; rng = np.random.default_rng(1); D = rng.normal(size=(48, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; op = np.zeros(len(f))
for i in range(len(f)):
    d = np.where((D @ fn[i])[:, None] < 0, -D, D); n = 0
    for b in ((.6, .2, .2), (.2, .6, .2), (.2, .2, .6)):
        o = Vector(b @ e[i] + fn[i] * .0008); n += sum(T.ray_cast(o, Vector(x), 1.2)[0] is None for x in d)
    op[i] = n / 144
pn = np.array(PT)[g['part'][f[:, 0]]]; mt = np.array(MT)[g['mat']]
def fam(p, m):
    b = p.split('.')[0].split('_')[0]
    if p == 'Skin' and m == 'sleeve' or b == 'Shirt': return 'Sleeve'
    if p.endswith(('_sole', '_heel')): return 'Sole'
    if b == 'Bodice' and m == 'trim': return 'Trim'
    return 'Skin' if b == 'Arm' else b
F = np.array([fam(a, b) for a, b in zip(pn, mt)]); g.update(f=f, parts=np.array(PT), fam=F, open=op, inner=(op < .03) & (F != 'Eye') & (F != 'String')); np.savez_compressed(P / 'work/rig_split.npz', **g)
HEAD = ('Face', 'Hair', 'Eye'); print('SPLIT', len(f), 'tris: head set', int(np.isin(F, HEAD).sum())); [print(f'  {x:9s} {(F == x).sum():5d} triangles, inner {int((g["inner"] & (F == x)).sum())}') for x in np.unique(F)]
