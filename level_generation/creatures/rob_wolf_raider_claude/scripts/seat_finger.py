"""Seat the middle finger on the thinner prop. Rotation fitted against colour 0/1 and shadow 1 samples."""
from pathlib import Path
import sys
import numpy as np
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared/floor'))
from glb_pose import Glb

g = Glb(sys.argv[1])
d = g.json
joint = next(i for i, n in enumerate(d['nodes']) if n.get('name') == 'B_R_Finger2')
delta = Rotation.from_rotvec(np.array([-1.14875, .31446, -4.48922]) * .91, degrees=True)
for anim in d['animations']:
    sam, = [anim['samplers'][c['sampler']] for c in anim['channels']
            if c['target']['node'] == joint and c['target']['path'] == 'rotation']
    q = g.accessor(sam['output'])
    assert np.abs(q@q[0]).min() > .99999
    sam['output'] = g.append_accessor((Rotation.from_quat(q)*delta).as_quat(), 'VEC4')
g.write(sys.argv[2])
