"""
Blender side of seen_dropped.py: run as
    blender -b --factory-startup --python rays_blender.py -- <in.npz> <out.npy>
For each ray (starts, directions (n, 3), reach) the distance to the first triangle of tris (m, 3, 3), or the reach.
"""

import sys

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index("--") + 1:]
data = np.load(args[0], allow_pickle=False)
tris = data["tris"]
reach = float(data["reach"])
tree = BVHTree.FromPolygons(tris.reshape(-1, 3).tolist(), [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(tris))],
                            all_triangles=True, epsilon=0.0)
starts, directions = data["starts"].tolist(), data["directions"].tolist()
distances = np.full(len(starts), reach, np.float32)
for index, (start, direction) in enumerate(zip(starts, directions)):
    hit = tree.ray_cast(Vector(start), Vector(direction), reach)
    if hit[0] is not None:
        distances[index] = hit[3]
np.save(args[1], distances)
