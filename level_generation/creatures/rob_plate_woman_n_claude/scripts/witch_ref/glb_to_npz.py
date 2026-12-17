"""GLB static mesh -> npz (co in Blender frame: x, -z, y of glTF; tri; lab 1) for clay_np.py. Args: <glb> <out npz>"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glbmesh
r = glbmesh.load(sys.argv[1])
V, F = (r[0], r[1]) if isinstance(r, tuple) else (r['co'], r['tri'])
V = np.asarray(V); co = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1)
np.savez(sys.argv[2], co=co, tri=np.asarray(F), lab=np.ones(len(co), int))
print('NPZ', len(co), len(F))
