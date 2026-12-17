"""Abdomen proportions in the bind pose (Blender axes: x side, y back, z up): bounding box and centre of the abdomen
piece, the pedicel pivot, and the hips / knees of the rear legs for clearance planning. Args: <glb>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

m = Model(Glb(sys.argv[1]))
names = [n.get('name') for n in m.glb.json['nodes']]
prim = m.primitives[0]
jn = np.array([names[j] for j in m.joints])
wmax = prim['weights'].max(1)
dom = jn[prim['joints'][np.arange(len(prim['joints'])), prim['weights'].argmax(1)]]
W = m.world({})
p = m.skinned_positions(W)[0][0]
b = np.c_[p[:, 0], -p[:, 2], p[:, 1]]          # glTF (x, y up, z fwd) -> Blender (x, y back, z up)
a = b[dom == 'Abdomen']
th = b[dom == 'Thorax']
ped = W[names.index('Abdomen')][:3, 3]; ped = np.array([ped[0], -ped[2], ped[1]])
print('ABDOMEN min', a.min(0).round(3), 'max', a.max(0).round(3), 'size', (a.max(0) - a.min(0)).round(3),
      'centre', a.mean(0).round(3))
print('THORAX  min', th.min(0).round(3), 'max', th.max(0).round(3), 'size', (th.max(0) - th.min(0)).round(3))
print('PEDICEL', ped.round(3))
for leg in ('L4', 'L3', 'R4'):
    for bone in ('Femur', 'Tibia', 'Tarsus'):
        q = W[names.index(f'{bone}_{leg}')][:3, 3]
        print(leg, bone, 'head', np.array([q[0], -q[2], q[1]]).round(3))
