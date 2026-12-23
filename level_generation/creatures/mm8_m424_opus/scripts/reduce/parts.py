"""parts.py <glb>: triangles per part and level (m424)"""
import sys, numpy as np; sys.path[:0] = [str(__import__('pathlib').Path(__file__).resolve().parents[2] / 'scripts')]
import farparts as p; from glblib import Glb
from collections import Counter
g = Glb(sys.argv[1]); C = {}; Ln = {}
for i in range(8):
    if i >= len(g.d['meshes']): break
    c = Counter()
    for q in g.d['meshes'][i]['primitives']:
        X = g.acc(q['attributes']['POSITION']).astype(float); f = g.acc(q['indices']).reshape(-1, 3).astype(int); s = p.far(X, f) if i in (0, 1) and False else p.fp[p.label(X, f)]; c.update(map(str, s))
    C[i] = c
print('%-14s' % 'part', *('%6s' % g.d['meshes'][i]['name'][-10:] for i in C)); [print('%-14s' % k, *('%10d' % C[i][k] for i in C)) for k in sorted(C[0], key=lambda k: -C[0][k])]
