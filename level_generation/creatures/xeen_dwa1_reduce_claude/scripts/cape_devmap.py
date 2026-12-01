#!/usr/bin/env python3
"""Where a reduced cape deviates: max deviation (mm) per source outer grid vertex over the chosen clips, printed as the
34 x 41 grid (rows = v down the cape, columns = u across), with the kept outer vertices marked.
    cape_devmap.py <source glb> <steps.npz> <tag> [clip,...] [--fps 30]"""
import sys
import numpy as np
import cape_lib as cl
from cape_eval import locate

glb, steps, tag = sys.argv[1:4]
clips = sys.argv[4].split(',') if len(sys.argv) > 4 else None
model = cl.load(glb)
_, mi = cl.body_mesh(model)
ci = cl.cape_index(model, mi)
P, N, UV, J, W, I = cl.prim_arrays(model, model.doc['meshes'][mi]['primitives'][ci])
st = cl.structure(P, UV, J, W, I)
ng, nu, nv = st['ng'], st['nu'], st['nv']
F = np.load(steps)[tag]
outer = F[(F < ng).all(1)]
tri, bary = locate(UV[:ng], UV, outer)
worst = np.zeros(ng)
for clip in clips or model.clip_names():
    L = model.clip_length(clip)
    for t in np.append(np.arange(0, L, 1 / 30), L):
        mats, _ = cl.joint_mats(model, clip, t)
        cp = cl.skin(P[:ng], J[:ng], W[:ng], mats)
        pts = np.einsum('vk,vkc->vc', bary, cp[outer[tri]])
        worst = np.maximum(worst, np.linalg.norm(pts - cp, axis=1) * 1000)
kept = np.zeros(ng, bool); kept[np.unique(outer)] = True
seg = np.floor(UV[:ng, 1] * 6).astype(int)
for r in range(nv):
    row = ''.join(('#' if kept[r * nu + c] else ' 123456789X'[min(10, int(worst[r * nu + c] // 2) + (worst[r * nu + c] > 0.5))]) for c in range(nu))
    print('%2d seg%d %s  max %5.1f' % (r, seg[r * nu], row, worst[r * nu:(r + 1) * nu].max()))
print('legend: # kept vertex, digit = deviation in 2 mm steps (X >= 20 mm)')
