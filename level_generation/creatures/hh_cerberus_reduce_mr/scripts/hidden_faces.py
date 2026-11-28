"""Faces buried inside the surface in the rest pose (source.blend Body, mesh_in.npz face order): from the centroid,
rays along the face normal and 8 directions tilted 35 degrees from it; a ray that escapes (no hit within 0.5 m) or
first meets a surface facing it (front face) marks the face visible. Hidden = every ray meets a back face first
(the face is inside a closed part: tooth roots in the gums, eye backs). -> work/hidden.npy
Usage: blender -b -P hidden_faces.py"""
import os, bpy, math, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'source.blend'))
o = bpy.data.objects['Body']
m = np.load(os.path.join(HERE, 'work/mesh_in.npz')); v, f = m['verts'], m['faces']
tree = BVHTree.FromPolygons([Vector(x) for x in v], [tuple(int(i) for i in t) for t in f], all_triangles=True)
nrm = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
cen = v[f].mean(1)
hidden = np.zeros(len(f), bool)
dirs = []
for k in range(8):
    a = 2 * math.pi * k / 8
    dirs.append((math.sin(math.radians(35)) * math.cos(a), math.sin(math.radians(35)) * math.sin(a), math.cos(math.radians(35))))
dirs = [(0, 0, 1)] + dirs
for i in range(len(f)):
    n = Vector(nrm[i]); q = n.to_track_quat('Z', 'Y').to_matrix()
    start = Vector(cen[i]) + n * 1e-5
    vis = False
    for d in dirs:
        dd = q @ Vector(d)
        loc, hn, idx, dist = tree.ray_cast(start, dd, 0.5)
        if loc is None or idx == i or hn.dot(dd) < 0:
            vis = True; break
    hidden[i] = not vis
np.save(os.path.join(HERE, 'work/hidden.npy'), hidden)
kind = np.load(os.path.join(HERE, 'work/regions.npz'))['kind']
import collections
print('HIDDEN', int(hidden.sum()), dict(collections.Counter(kind[hidden].tolist())))
