"""T2R face graft: duplicate triangles (same vertex set, by position) in a face npz (V, T): pairs, same or opposite
winding, and the neighbours of each vertex.
Usage: face_dup_tris.py <face npz>..."""
import sys

import numpy as np

for path in sys.argv[1:]:
    f = np.load(path)
    V, T = f['V'], f['T']
    _, inv = np.unique(V.round(7), axis=0, return_inverse=True)
    W = inv.reshape(-1)[T]
    key = np.sort(W, 1)
    seen = {}
    pairs = []
    for i, k in enumerate(map(tuple, key)):
        if k in seen:
            pairs.append((seen[k], i))
        else:
            seen[k] = i
    print(path, 'tris', len(T), 'duplicate pairs', len(pairs))
    for a, b in pairs:
        ra = list(W[a])
        rb = list(W[b])
        k = rb.index(ra[0])
        same = ra == rb[k:] + rb[:k]
        edges = {}
        for t in W:
            for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                edges.setdefault(tuple(sorted(e)), 0)
                edges[tuple(sorted(e))] += 1
        use = [edges[tuple(sorted((ra[i], ra[(i + 1) % 3])))] for i in range(3)]
        print(f'  {a} {b} {"same" if same else "opposite"} winding; edge use counts {use}')
