#!/usr/bin/env python3
"""Single-side part LOD0 -> work/<part>.npz: welded vertices (glTF vertices merged by position, the source normals
are Blender's angle-weighted smooth normals of this welded mesh), triangles, wedge UVs, connected component and bone
flag per face (kc_apply.plate_mask of the base colour at the face's UV corners and centre: bone spikes and horn).
    dump.py <part>...   (part = horns, pauldron, bracer, greave, scythe; reads work/before/export/pl_<part>.glb)"""
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyse import load, weld, kc_apply  # noqa: E402

for part in sys.argv[1:]:
    P, N, UV, T, base = load(HERE / f'work/before/export/pl_{part}.glb')
    first, inv = weld(P)
    V, F = P[first], inv[T]
    W = UV[T]                                   # (nf, 3, 2) wedge UVs
    nv = len(V)
    r = np.concatenate([F[:, 0], F[:, 1], F[:, 2]]); c = np.concatenate([F[:, 1], F[:, 2], F[:, 0]])
    _, lab = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(nv, nv)), directed=False)
    comp = lab[F[:, 0]]
    mask = kc_apply.plate_mask(base)
    h, w = mask.shape
    samples = np.concatenate([W, W.mean(1, keepdims=True)], 1)
    px = np.clip((samples[..., 0] % 1) * w, 0, w - 1).astype(int)
    py = np.clip((samples[..., 1] % 1) * h, 0, h - 1).astype(int)
    bone = mask[py, px].mean(1)                # 0 = bone, 1 = plate
    np.savez(HERE / f'work/{part}.npz', verts=V, faces=F, wuv=W, comp=comp, plate=bone)
    print('DUMP', part, len(F), 'faces', nv, 'verts', 'components', comp.max() + 1, 'bone faces',
          int((bone < 0.5).sum()), 'extent', np.ptp(V, 0).round(3))
