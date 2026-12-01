#!/usr/bin/env python3
"""Inventory of a LOD0 node: connected pieces (welded by position), dominant joint per face, open edges, UV seams.
python3 analyze.py <glb> <node>  -> work/analyze.npz (piece, dom per face) + printout"""
import sys
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bglbio as gb
glb, node = sys.argv[1:3]
doc, binary = gb.read(glb)
nd = next(n for n in doc['nodes'] if n.get('name') == node and 'mesh' in n)
jn = [doc['nodes'][j]['name'] for j in doc['skins'][nd['skin']]['joints']]
for pr in gb.prims(doc, binary, nd['mesh']):
    P = pr['POSITION'].astype(np.float64); T = pr['T']; J = pr['JOINTS_0']; W = pr['WEIGHTS_0'].astype(float)
    _, topo = np.unique(np.round(P, 6), axis=0, return_inverse=True); topo = topo.reshape(-1); nt = topo.max() + 1
    TF = topo[T]
    r = np.r_[TF[:, 0], TF[:, 1], TF[:, 2]]; c = np.r_[TF[:, 1], TF[:, 2], TF[:, 0]]
    n, lab = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(nt, nt)), directed=False)
    piece = lab[TF[:, 0]]
    sizes = Counter(piece.tolist())
    print(pr['material'], 'faces', len(T), 'verts', len(P), 'topo', nt, 'pieces', len(sizes))
    hist = Counter()
    for p, s in sizes.items():
        hist[min(s, 1000) // 50 * 50 if s < 1000 else 1000] += 1
    print(' piece size hist (bin 50):', sorted(hist.items()))
    # dominant joint per vertex -> per face
    domv = J[np.arange(len(J)), W.argmax(1)]
    domf = np.array([Counter(domv[t].tolist()).most_common(1)[0][0] for t in T])
    cnt = Counter(domf.tolist())
    print(' faces by dominant joint:', ', '.join(f'{jn[j]} {k}' for j, k in cnt.most_common()))
    lo = P.min(0); hi = P.max(0); print(' bounds', lo.round(3), hi.round(3))
    big = sorted(sizes.items(), key=lambda kv: -kv[1])[:25]
    for p, s in big:
        m = piece == p; v = P[np.unique(T[m])]
        dj = Counter(domf[m].tolist()).most_common(2)
        print(f'  piece {p}: {s} faces, lo {v.min(0).round(3)} hi {v.max(0).round(3)} dom {[(jn[j], k) for j, k in dj]}')
    np.savez(Path(glb).resolve().parents[1] / f"analyze_{pr['material']}.npz", piece=piece, domf=domf, topo=topo)
print('joints', jn)
