#!/usr/bin/env python3
"""Lowest point of every primitive of mesh 0 over a clip sampled finely (240 Hz), between the baked keys too:
fine_floor.py <glb> <clip> [<clip> ...]"""
import sys
import numpy as np
import scene_lib as sl
import cloth_clearance as cc
m = sl.Model(sys.argv[1])
skin = m.doc['skins'][0]
ibm = m.acc(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
prims = m.doc['meshes'][0]['primitives']
for clip in sys.argv[2:]:
    L = m.clip_length(clip)
    low = [9.0] * len(prims)
    for t in np.linspace(0, L, int(L * 240) + 1):
        W = m.worlds(clip, t)
        J = np.stack([W[j] @ ibm[k] for k, j in enumerate(skin['joints'])])
        for i, p in enumerate(prims):
            low[i] = min(low[i], cc.skinned(m, W, J, p)[0][:, 1].min())
    print(clip, 'lowest per primitive (body..., cape):', ' '.join('%.3f' % x for x in low))
