"""Probe of the humanoid set's sword attacks: duration, right hand height over the head at its top, hand height
at the end of the swing, forward reach. Args: <glb> <clip prefix>..."""
import sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
import numpy as np
from glb_pose import Glb, Model
g = Glb(sys.argv[1]); m = Model(g)
N = {n.get('name'): i for i, n in enumerate(g.json['nodes'])}
for clip in [c for c in m.clips if any(c.startswith(p) for p in sys.argv[2:])]:
    ts = m.clip_times(clip); T = np.linspace(ts[0], ts[-1], 60)
    rows = []
    for t in T:
        W = m.world(m.sample(clip, t))
        p = lambda n: W[N[n]][:3, 3]
        rows.append([p('B_R_Hand'), p('B_L_Hand'), p('B_Head'), p('B_Pelvis')])
    R = np.array(rows)
    hr = R[:, 0, 1] - R[:, 2, 1]; hl = R[:, 1, 1] - R[:, 2, 1]
    fw = R[:, 0, 2] - R[:, 3, 2]
    k = int(hr.argmax())
    print(f'{clip:16s} {ts[-1]:.2f}s  Rhand-head max {hr.max():+.2f} at {T[k]:.2f}  end {hr[-1]:+.2f}  Lhand-head max {hl.max():+.2f}'
          f'  reach z {fw.min():+.2f}..{fw.max():+.2f}  pelvis travel {np.linalg.norm(R[-1,3]-R[0,3]):.2f}')
