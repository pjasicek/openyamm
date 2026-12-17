"""UV triangles (npz `uv`, M x 3 x 2, glTF v-down) of one named mesh of a GLB, for gutter_fill.py.
Usage: part_uv_npz.py <glb> <mesh name> <out npz>"""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import Glb

G = Glb(sys.argv[1])
d = G.doc
node = next(n for n in d['nodes'] if 'mesh' in n and d['meshes'][n['mesh']].get('name') == sys.argv[2])
p = d['meshes'][node['mesh']]['primitives'][0]
uv = G.accessor(p['attributes']['TEXCOORD_0'])
tri = G.accessor(p['indices']).reshape(-1, 3)
np.savez(sys.argv[3], uv=uv[tri])
print('UVNPZ', sys.argv[2], len(tri))
