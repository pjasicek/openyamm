#!/usr/bin/env python3
"""LOD0 normals for a reduction: every output vertex takes the source's smooth normal interpolated at its closest
point on the source LOD0 surface (kept vertices sit on source vertices and get them exactly).
    prep_build.py <part> <tag>   -> work/<part>_<tag>_b.npz (verts, faces, wuv, vnormal)"""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from analyse import lod0, weld
from meshdist import closest
W = HERE.parent / 'work'
part, tag = sys.argv[1:3]
Pv, N, U, T = lod0(HERE.parent / 'work/before' / f'{part}.glb')
first, inv = weld(Pv)
V, F = Pv[first], inv[T]
VN = np.zeros_like(V)
np.add.at(VN, inv, N)
VN /= np.linalg.norm(VN, axis=1, keepdims=True)
d = np.load(W / f'{part}_{tag}.npz')
nv, nf = d['verts'], d['faces']
dist, tri, bary = closest(nv, V, F)
n = (VN[F[tri]] * bary[:, :, None]).sum(1)
n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
np.savez(W / f'{part}_{tag}_b.npz', verts=nv, faces=nf, wuv=d['wuv'], vnormal=n)
print('PREP', part, tag, len(nf), 'faces; vertices on the source', int((dist < 1e-7).sum()), 'of', len(nv))
