"""Rest-pose back profile of a body GLB in Blender axes (x right, y back, z up): per height band the largest y
(how far back the body or cape reaches) overall and per x band, plus head top and head back.
Usage: measure_back.py <glb> [prim index]"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

m = Model(Glb(Path(sys.argv[1])))
p = m.primitives[int(sys.argv[2]) if len(sys.argv) > 2 else 0]['positions']
B = np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)
print('verts', len(B), 'z top', B[:, 2].max().round(4), 'x range', B[:, 0].min().round(3), B[:, 0].max().round(3))
xb = [-0.6, -0.4, -0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3, 0.4, 0.6]
print('z band | max y all | max y per x band', xb)
for z in np.arange(0.1, 1.70, 0.1):
    s = B[(B[:, 2] >= z) & (B[:, 2] < z + 0.1)]
    if not len(s):
        continue
    row = []
    for a, b in zip(xb[:-1], xb[1:]):
        t = s[(s[:, 0] >= a) & (s[:, 0] < b)]
        row.append(round(float(t[:, 1].max()), 3) if len(t) else None)
    print(f'{z:.1f}', round(float(s[:, 1].max()), 3), 'xspan', round(float(s[:, 0].min()), 3),
          round(float(s[:, 0].max()), 3), row)
