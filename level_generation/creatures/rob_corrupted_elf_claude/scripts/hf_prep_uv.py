"""Head-fix lane: the welded LOD0 meshes hf_uv.py lays out: <out>/head_w.npz (the head shell welded, triangle order
kept, plus weld map 'weld' from the head.npz vertices) and <out>/hairears_w.npz (hair + ears, part per triangle:
0 hair, 1 ears). Usage: hf_prep_uv.py <head npz> <hair npz> <ears npz> <out dir>"""
import sys
from pathlib import Path

import numpy as np

head, hair, ears, out = sys.argv[1:5]
out = Path(out)
h = np.load(head)
P, T = h['P'].astype(float), h['T'].astype(int)
_, first, inv = np.unique(np.round(P / 1e-5).astype(np.int64), axis=0, return_index=True, return_inverse=True)
inv = inv.reshape(-1)
TW = inv[T]
assert ((TW[:, 0] != TW[:, 1]) & (TW[:, 1] != TW[:, 2]) & (TW[:, 2] != TW[:, 0])).all(), 'degenerate after weld'
np.savez(out / 'head_w.npz', P=P[first], T=TW, weld=inv)
r, e = np.load(hair), np.load(ears)
RP, RT = r['P'].astype(float), r['T'].astype(int)
EP, ET = e['P'].astype(float), e['T'].astype(int)
np.savez(out / 'hairears_w.npz', P=np.concatenate([RP, EP]), T=np.concatenate([RT, ET + len(RP)]),
         part=np.r_[np.zeros(len(RT), int), np.ones(len(ET), int)],
         kind=np.r_[r['kind'], np.full(len(ET), 4)])
print('head', len(first), 'verts', len(TW), 'tris; hair+ears', len(RP) + len(EP), 'verts', len(RT) + len(ET), 'tris')
