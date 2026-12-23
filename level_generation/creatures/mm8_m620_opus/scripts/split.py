"""Step 3a: the head's skin becomes its own part 'Face' (own texture set), cut round the neck; smooth vertex normals are taken before the cut so the
seam does not show in the shading. work/rig.npz -> work/rig_split.npz (plus 'nrm'); prints triangles per set. python3 with numpy."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; g = dict(np.load(P / 'work/rig.npz')); PT = [str(x) for x in g['parts']]; v, f = g['v'], g['f']
sk = PT.index('Skin'); fp = g['part'][f[:, 0]]; e = v[f]; fn = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); nl = np.linalg.norm(fn, axis=1)
bad = nl < 1e-12; print('triangles without area removed:', int(bad.sum())); f, fp, fn, nl = f[~bad], fp[~bad], fn[~bad], nl[~bad]; g['mat'] = g['mat'][~bad]; e = v[f]
nrm = np.zeros_like(v)
for k in range(3):                                         # weighted by the corner's angle
    a, b = e[:, (k + 1) % 3] - e[:, k], e[:, (k + 2) % 3] - e[:, k]; w = np.arccos(np.clip((a * b).sum(1) / np.maximum(np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1), 1e-12), -1, 1)); np.add.at(nrm, f[:, k], fn / nl[:, None] * w[:, None])
key = np.unique(np.c_[np.round(v, 6), g['part']], axis=0, return_inverse=True)[1].ravel(); s = np.zeros((key.max() + 1, 3)); np.add.at(s, key, nrm); nrm = s[key]; l = np.linalg.norm(nrm, axis=1); print('normals without direction:', int((l < 1e-6).sum())); nrm = np.where(l[:, None] > 1e-6, nrm / np.maximum(l, 1e-9)[:, None], [0, 0, 1])
c = e.mean(1); NZ = 1.530; face = (fp == sk) & (c[:, 2] > NZ - .10 * np.clip(c[:, 1] + .05, -.12, .12)) & (np.abs(c[:, 0]) < .13)      # the cut rises towards the throat
u = np.unique(f[face]); new = np.full(len(v), -1); new[u] = np.arange(len(u)) + len(v); f = f.copy(); f[face] = new[f[face]]
for k in ('v', 'w', 'inner'): g[k] = np.concatenate([g[k], g[k][u]])
nrm = np.concatenate([nrm, nrm[u]]); g['part'] = np.concatenate([g['part'], np.full(len(u), len(PT))]); PT.append('Face')
used = np.zeros(len(g['v']), bool); used[f.ravel()] = True; nw = np.cumsum(used) - 1; g['f'] = nw[f]
for k in ('v', 'w', 'inner', 'part'): g[k] = g[k][used]
g['nrm'] = nrm[used]; g['parts'] = np.array(PT); np.savez_compressed(P / 'work/rig_split.npz', **g); fp = np.array(PT)[g['part'][g['f'][:, 0]]]; HEAD = ('Face', 'Hair', 'Eye.L', 'Eye.R'); print('SPLIT', len(g['f']), 'tris: head set', int(np.isin(fp, HEAD).sum()), {n: int((fp == n).sum()) for n in ('Face', 'Skin', 'Vest', 'Trousers', 'Hair')})
