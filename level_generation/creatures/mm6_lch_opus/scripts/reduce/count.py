"""count.py <glb>: triangles per part and LOD."""
import sys, re, collections; sys.path.insert(0, __file__.rsplit('/', 2)[0])
from glbio import *
T_ = {}
for L in range(4):
    for p in M['Lich' + (f'_LOD{L}' if L else '')]['primitives']:
        F = acc(p['indices']).reshape(-1, 3).astype(int); n = parts(acc(p['attributes']['POSITION']), F)
        for x, k in collections.Counter(re.sub(r'(\.v?\d+)?(\.[LR])?$', '', re.sub(r'\.f\d\d', '.f', x)) for x in n).items(): T_.setdefault(x, [0] * 4)[L] += k
for x, r in sorted(T_.items(), key=lambda t: -t[1][0]): print(f'{x:18s}', *(f'{i:6d}' for i in r))
print('sum               ', *(f'{sum(r[i] for r in T_.values()):6d}' for i in range(4)))
