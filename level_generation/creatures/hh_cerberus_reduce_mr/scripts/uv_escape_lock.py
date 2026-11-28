#!/usr/bin/env python3
"""Chart-escape lock (reduction_uv_audit.py JSON of a candidate): the source faces within R (default 1 cm, rest pose)
of each escaping LOD0 face, in the same group, are added to the exact-keep set for the next ladder. Prints where the escapes are.
Usage: uv_escape_lock.py <audit.json> <base keep .npy> <out keep .npy>"""
import collections, json, os, sys
import numpy as np
from scipy.spatial import cKDTree
audit, base, out = sys.argv[1:4]
R = float(os.environ.get('R', '0.01'))
a = json.load(open(audit))
m = np.load('work/mesh_in.npz'); kind = np.load('work/regions.npz')['kind']; g = np.load('work/groups.npy')
cen = m['verts'][m['faces']].mean(1); tree = cKDTree(cen)
keep = np.load(base).copy(); where = collections.Counter(); n = 0
for prim in a['nodes']['Cerberus'][0]:          # LOD0 primitives
    for f in prim.get('faces_list', []):
        c = np.array(f['centroid']); cb = np.array([c[0], -c[2], c[1]])   # glTF Y-up -> blend Z-up
        _, i = tree.query(cb); where[(str(kind[i]), int(g[i]))] += 1; n += 1
        near = np.array(tree.query_ball_point(cb, R), int)
        keep[near[g[near] == g[i]]] = True   # same group only (the teeth sit close together)
np.save(out, keep)
print('ESCAPES', n, dict(where), 'keep', int(np.load(base).sum()), '->', int(keep.sum()))
