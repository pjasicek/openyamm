"""T2R goatee split helper: write the goatee and cap face ids of one LOD from a t2r_goatee_split.py meta npz.
Usage: t2r_chin_ids.py <meta npz> <level 0|1> <out goatee npy> <out cap npy> <tris after>"""
import sys

import numpy as np

m = np.load(sys.argv[1])
lv = sys.argv[2]
np.save(sys.argv[3], m[f'lod{lv}_G'])
start = int(m[f'lod{lv}_cap_face_start'])
np.save(sys.argv[4], np.arange(start, int(sys.argv[5])))
print('goatee', len(m[f'lod{lv}_G']), 'cap', int(sys.argv[5]) - start)
