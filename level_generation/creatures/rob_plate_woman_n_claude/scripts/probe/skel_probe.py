"""Rest-pose probe of a GLB skeleton: joint names, world positions (glTF space), facing from the toes.
Args: <glb> [name filter]"""
import sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
import numpy as np
from glb_pose import Glb, Model
g = Glb(sys.argv[1]); m = Model(g)
W = m.world({})
flt = sys.argv[2] if len(sys.argv) > 2 else ''
for j in m.joints:
    n = g.json['nodes'][j].get('name')
    if flt in n:
        print(f'{n:28s}', np.round(W[j][:3, 3], 3), 'parent', g.json['nodes'][m.parent[j]].get('name') if m.parent[j] >= 0 else None)
print('clips', list(m.clips)[:40])
