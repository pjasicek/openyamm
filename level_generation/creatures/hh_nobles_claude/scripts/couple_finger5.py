"""V-C2b-court2: Ssekh's fists stretched the skin between Finger4 and Finger5 10.5x (the polish curled the two
fingers apart). Finger5's chain takes Finger4's solved deviation from the rest pose, bone by bone:
q5 = rest5 * (rest4^-1 * q4), so both outer fingers curl together.

    couple_finger5.py <body glb> <polish in.json> <polish out.json> [hand key ...]
"""
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
import glb_pose  # noqa: E402
from clip_edit import qmul  # noqa: E402


def inv(q):
    return np.array([-q[0], -q[1], -q[2], q[3]])


g = glb_pose.Glb(sys.argv[1]); rest = {n.get('name'): np.array(n.get('rotation', [0, 0, 0, 1.0])) for n in g.json['nodes']}
d = json.loads(Path(sys.argv[2]).read_text()); keys = sys.argv[4:] or list(d)
for k in keys:
    f = d[k]['fingers']; side = 'L' if k.endswith(' L') else 'R'
    for seg in ('', '1', '2'):
        b4, b5 = f'B_{side}_Finger4{seg}', f'B_{side}_Finger5{seg}'
        q = qmul(rest[b5], qmul(inv(rest[b4]), np.array(f[b4])))
        f[b5] = (q / np.linalg.norm(q)).tolist()
    d[k].setdefault('report', {})['finger5_coupled'] = True
Path(sys.argv[3]).write_text(json.dumps(d, indent=1))
print('WROTE', sys.argv[3], keys)
