"""Hand and hips paths of a donor GLB clip (mixamorig names): which hand strikes, when it is highest and lowest-forward.
Usage: donor_probe.py <glb> <clip> [step s]"""
import sys

import numpy as np

sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model  # noqa: E402

g = Glb(sys.argv[1])
m = Model(g)
clip = sys.argv[2]
step = float(sys.argv[3]) if len(sys.argv) > 3 else 0.1
names = [n.get('name') for n in g.json['nodes']]
ix = {n: i for i, n in enumerate(names)}
print('clips', m.clips, 'nodes', len(names), 'root scale', g.json['nodes'][0].get('scale'))
T = m.clip_times(clip)
for t in np.arange(0, T[-1] + 1e-9, step):
    W = m.world(m.sample(clip, float(t)))
    p = lambda n: np.round(W[ix['mixamorig:' + n], :3, 3], 3)
    print(f't {t:4.2f} hips {p("Hips")} Lhand {p("LeftHand")} Rhand {p("RightHand")} Lfoot {p("LeftFoot")} '
          f'Rfoot {p("RightFoot")}')
