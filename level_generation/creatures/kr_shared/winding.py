"""Closed parts that wind inward (lane C): the faces to turn so check_winding.py passes
(level_generation/decorations/mm8_3d/animated/scripts/check_winding.py: a closed part's signed volume must be positive).
Smart Topology chips and moss strands of 6-8 triangles, and reductions of them, come out inward with a volume of about
0. A numpy rig calls inward_faces(P, T, tri_comp) before writing and turns the faces (and their layout corners) with
T[flip] = T[flip][:, ::-1]."""
import numpy as np


def inward_faces(P, T, tri_comp):
    """Faces of the closed connected parts (positions welded at 1e-5) whose signed volume is negative."""
    key = np.round(P / 1e-5).astype(np.int64)
    _, weld = np.unique(key, axis=0, return_inverse=True)
    wt = weld.reshape(-1)[T]
    flip = np.zeros(len(T), bool)
    for k in np.unique(tri_comp):
        faces = np.flatnonzero(tri_comp == k)
        edges = np.sort(np.concatenate([wt[faces][:, [0, 1]], wt[faces][:, [1, 2]], wt[faces][:, [2, 0]]]), axis=1)
        _, counts = np.unique(edges, axis=0, return_counts=True)
        if not np.all(counts == 2):
            continue
        a, b, c = (P[T[faces, i]] for i in range(3))
        if np.einsum('ij,ij->i', a, np.cross(b, c)).sum() < 0:
            flip[faces] = True
    if flip.any():
        print(f'winding: {int(flip.sum())} faces of inward closed parts turned outward')
    return flip
