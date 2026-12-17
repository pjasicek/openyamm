"""Viewer focus points (three.js space: x, Blender z up, -Blender y) of rider and wolf joints in the Standing frame 0
pose. Prints JSON {name: [x, y, z]}."""
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.environ.setdefault('RIG_DUMP', str(HERE.parent / 'work' / 'rig_dump_v6.npz'))
import rider_fk as F  # noqa: E402

R = F.Rig()
P = R.wolf_pose('Standing', 0)
out = {}
for b in ('B_Head', 'B_R_Hand', 'B_L_Hand', 'B_Pelvis', 'B_L_Foot', 'B_R_Foot', 'Bone35', 'Bone26'):
    try:
        m = P[R.i(b)]
    except Exception as e:  # noqa: BLE001
        out[b] = str(e)
        continue
    x, y, z = m[:3, 3]
    out[b] = [round(float(x), 3), round(float(z), 3), round(float(-y), 3)]
print(json.dumps(out))
