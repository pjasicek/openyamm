"""Rest mesh of an export GLB as co/tri/lab in the Blender frame (z up, faces -Y, rig lift removed): body material lab 1,
head material lab 21, others 30+. Args: <glb> <out npz>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb

g = Glb(sys.argv[1]); J = g.json
lift = next(n for n in J['nodes'] if n.get('name') == 'MM9_Rig')['translation'][1]
mats = [m['name'] for m in J['materials']]
co, tri, lab, base = [], [], [], 0
for p in J['meshes'][0]['primitives']:
    P = g.accessor(p['attributes']['POSITION']); I = g.accessor(p['indices']).astype(int).reshape(-1, 3)
    nm = mats[p['material']]
    l = 21 if 'Head' in nm else (1 if nm.startswith('PlateWoman_') else 30)
    co.append(np.c_[P[:, 0], -P[:, 2], P[:, 1] - lift]); tri.append(I + base); lab.append(np.full(len(P), l)); base += len(P)
np.savez(sys.argv[2], co=np.vstack(co), tri=np.vstack(tri), lab=np.concatenate(lab))
print('NPZ', sys.argv[2], base)
