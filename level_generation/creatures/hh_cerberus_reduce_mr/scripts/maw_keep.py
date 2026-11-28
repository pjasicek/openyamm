#!/usr/bin/env python3
"""Faces of each head's lower jaw, shell and tongue lying within R (default 6 mm, rest pose) of its MawGlow surface,
kept exactly: about half of every MawGlow surface (174 of 360 faces) sits just under the jaw skin, and a collapse of
that skin let the glow show through under the jaw in Bite (ladder b). -> work/keep_maw.npy"""
import os
import numpy as np
from scipy.spatial import cKDTree
R = float(os.environ.get('R', '0.006'))
m = np.load('work/mesh_in.npz'); v, f = m['verts'], m['faces']; kind = np.load('work/regions.npz')['kind']
maw = np.unique(f[kind == 'maw']); tree = cKDTree(v[maw])
d, _ = tree.query(v)
near = (d[f] < R).any(1) & np.isin(kind, ['shell', 'tongue'])
np.save('work/keep_maw.npy', near)
print('KEEP_MAW', int(near.sum()), {k: int((near & (kind == k)).sum()) for k in ('shell', 'tongue', 'teeth')})
