"""Check the saved zip plan for polygons the master cannot take: repeated vertices, duplicate vertex sets.
Usage: python3 zip_plan_check.py"""
from collections import Counter
from pathlib import Path

import numpy as np

D = Path(__file__).resolve().parent.parent / 'work' / 'diag_v2'
Z = np.load(D / 'zip_plan.npz')
tot = Z['body_loop_tot']
off = np.concatenate([[0], np.cumsum(tot)])
polys = [Z['body_loop_verts'][off[i]:off[i + 1]] for i in range(len(tot))]
nz = len(Z['tris'])
print('polys', len(polys), 'zip tris', nz, 'sizes', Counter(tot.tolist()))
rep = [i for i, p in enumerate(polys) if len(set(p.tolist())) != len(p)]
print('repeated vertex', rep, [polys[i].tolist() for i in rep])
keys = Counter(tuple(sorted(p.tolist())) for p in polys)
dups = [k for k, c in keys.items() if c > 1]
print('duplicate vertex sets', len(dups))
for k in dups:
    ids = [i for i, p in enumerate(polys) if tuple(sorted(p.tolist())) == k]
    print('  ', k, 'poly ids', ids, 'zip' if any(i >= len(polys) - nz for i in ids) else 'orig')
# edges shared by more than two polys / one poly
ec = Counter()
for p in polys:
    for a, b in zip(p.tolist(), np.roll(p, -1).tolist()):
        ec[(min(a, b), max(a, b))] += 1
print('edge use', Counter(ec.values()))
