#!/usr/bin/env python3
"""A qem.py result as blend_lods.py input: welded positions, faces, corner UVs and the source's smooth normals, all
exact source values (qem.py keeps source glTF vertices).  prep_q.py <part> <tag>  -> work/<part>_<tag>_b.npz"""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from analyse import lod0, weld
W = HERE.parent / 'work'
part, tag = sys.argv[1:3]
PG, NG, UG, T = lod0(HERE.parent / 'work/before' / f'{part}.glb')
first, w = weld(PG)
V = PG[first]
VN = NG[first]
out = np.load(W / f'{part}_{tag}_q.npz')['faces']
Fw = w[out]
used, inv = np.unique(Fw, return_inverse=True)
np.savez(W / f'{part}_{tag}_b.npz', verts=V[used], faces=inv.reshape(-1, 3), wuv=UG[out].reshape(-1, 2),
         vnormal=VN[used])
print('PREPQ', part, tag, len(out), 'faces', len(used), 'positions')
