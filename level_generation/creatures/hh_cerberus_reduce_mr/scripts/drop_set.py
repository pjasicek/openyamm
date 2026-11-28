#!/usr/bin/env python3
"""Buried faces that may go: hidden in the rest pose (hidden_faces.py) on rigid parts that move with the surface
around them (tooth roots inside the gums of their own Head/Jaw bone, the backs of the eyeballs inside the head), and
only where every face around them (one vertex ring) is hidden too, so the gum line and the visible eye stay untouched.
-> work/drop.npy"""
import collections
import numpy as np
m = np.load('work/mesh_in.npz'); f = m['faces']; hidden = np.load('work/hidden.npy')
kind = np.load('work/regions.npz')['kind']
vall = np.ones(len(m['verts']), bool)
for k in range(3):
    np.logical_and.at(vall, f[:, k], hidden)
drop = vall[f].all(1) & np.isin(kind, ['teeth', 'eye'])
np.save('work/drop.npy', drop)
print('DROP', int(drop.sum()), dict(collections.Counter(kind[drop].tolist())), 'hidden', int(hidden.sum()))
