#!/usr/bin/env python3
"""Composition of a LOD0 primitive: faces per dominant bone, per UV half (merged atlas: body set x<1024/2080, head set
right), connected pieces by size. Usage: analyse.py <glb> <node>"""
import sys
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bglbio as gb

doc, b = gb.read(sys.argv[1]); node = next(n for n in doc['nodes'] if n.get('name') == sys.argv[2] and 'mesh' in n)
names = [doc['nodes'][j]['name'] for j in doc['skins'][0]['joints']]
for pr in gb.prims(doc, b, node['mesh']):
    T = pr['T']; UV = pr['TEXCOORD_0'].astype(float); P = pr['POSITION'].astype(float)
    J = pr['JOINTS_0']; W = pr['WEIGHTS_0'].astype(float)
    dom = J[np.arange(len(J)), W.argmax(1)]
    fdom = np.array([Counter(dom[t]).most_common(1)[0][0] for t in T])
    print(pr['material'], 'tris', len(T), 'verts', len(P), 'uv x range', UV[:, 0].min().round(3), UV[:, 0].max().round(3))
    head = UV[T].mean(1)[:, 0] > 1024 / 2080
    print(' head-set faces', int(head.sum()))
    c = Counter(names[d] for d in fdom)
    print(' by bone', sorted(c.items(), key=lambda x: -x[1]))
    key = np.unique(np.round(P, 5), axis=0, return_inverse=True)[1].reshape(-1)
    TF = key[T]; n = key.max() + 1
    r = np.concatenate([TF[:, 0], TF[:, 1], TF[:, 2]]); cc = np.concatenate([TF[:, 1], TF[:, 2], TF[:, 0]])
    ncomp, lab = connected_components(coo_matrix((np.ones(len(r)), (r, cc)), shape=(n, n)), directed=False)
    fl = lab[TF[:, 0]]; sizes = Counter(fl)
    print(' pieces', ncomp, 'sizes', sorted(sizes.values(), reverse=True)[:40])
    for lbl, s in sorted(sizes.items(), key=lambda x: -x[1])[:40]:
        f = fl == lbl; bb = P[np.unique(T[f])]
        print('   piece', s, 'bone', Counter(names[d] for d in fdom[f]).most_common(2), 'head', int(head[f].sum()),
              'z', bb[:, 1].min().round(3), bb[:, 1].max().round(3))
