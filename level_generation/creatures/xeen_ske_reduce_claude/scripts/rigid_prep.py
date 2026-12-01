#!/usr/bin/env python3
"""A rigid_qem.py result as rigid_blend_lods.py input (hh_tyrant_armour_reduce_mr/scripts/prep_q.py with a GLB and
primitive argument): welded positions, faces, corner UVs and the source's smooth normals, all exact source values.
    rigid_prep.py <glb> <prim> <q.npz | full> <out_b.npz>"""
import sys
import numpy as np
from rigid_qem import lod0, weld

glb, prim, q, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
PG, NG, UG, T = lod0(glb, prim)
first, w = weld(PG)
V = PG[first]
VN = NG[first]
faces = T if q == 'full' else np.load(q)['faces']
Fw = w[faces]
used, inv = np.unique(Fw, return_inverse=True)
np.savez(out, verts=V[used], faces=inv.reshape(-1, 3), wuv=UG[faces].reshape(-1, 2), vnormal=VN[used])
print('PREP', glb, prim, len(faces), 'faces', len(used), 'positions')
