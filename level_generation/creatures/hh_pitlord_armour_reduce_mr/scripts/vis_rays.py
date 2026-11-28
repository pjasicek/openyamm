"""Blender (mathutils BVH only): per add-on face, how many of 96 directions see it unoccluded (either side), per pose of
work/vis_scene.npz. Writes work/vis_counts.npz: counts[pose, global add-on face] (owner/face arrays alongside).
Usage: blender -b --factory-startup --python vis_rays.py -- <scene.npz> <out.npz>"""
import sys

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:]
d = np.load(args[0])
n_dirs = 96
i = np.arange(n_dirs) + 0.5
phi = np.arccos(1 - 2 * i / n_dirs)
theta = np.pi * (1 + 5 ** 0.5) * i
dirs = np.stack([np.cos(theta) * np.sin(phi), np.cos(phi), np.sin(theta) * np.sin(phi)], 1)
k = 0
out = {}
while f'tris{k}' in d:
    tris = d[f'tris{k}'].astype(np.float64)
    owner = d[f'owner{k}']
    verts = [Vector(v) for v in tris.reshape(-1, 3)]
    polys = [(3 * j, 3 * j + 1, 3 * j + 2) for j in range(len(tris))]
    tree = BVHTree.FromPolygons(verts, polys, all_triangles=True, epsilon=0.0)
    sel = np.where(owner >= 0)[0]
    c = tris[sel].mean(1)
    n = np.cross(tris[sel, 1] - tris[sel, 0], tris[sel, 2] - tris[sel, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-15)
    counts = np.zeros(len(sel), np.int16)
    dv = [Vector(x) for x in dirs]
    dots = n @ dirs.T
    for j in range(len(sel)):
        cnt = 0
        for side in (1.0, -1.0):
            o = Vector(c[j] + side * n[j] * 1e-3)
            for q in np.where(side * dots[j] > 0.05)[0]:
                if tree.ray_cast(o, dv[q])[0] is None:
                    cnt += 1
        counts[j] = cnt
    out[f'counts{k}'] = counts
    if k == 0:
        out['owner'] = owner[sel]
        out['face'] = d[f'face{k}'][sel]
    print('POSE', k, 'visible faces', int((counts > 0).sum()), 'of', len(sel), flush=True)
    k += 1
np.savez(args[1], **out)
