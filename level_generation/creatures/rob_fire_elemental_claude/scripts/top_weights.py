"""Joint weights of the LOD0 body vertices above a height (bind pose): count of vertices per leading joint and a few
samples. Usage: top_weights.py <glb> <min y>"""
import sys
from collections import Counter
import numpy as np
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_winged_priest_claude/scripts')
from glb import Glb  # noqa: E402

g = Glb(sys.argv[1]); d = g.doc
node = next(n for n in d['nodes'] if 'skin' in n and 'mesh' in n)
jn = [d['nodes'][j]['name'] for j in d['skins'][node['skin']]['joints']]
p = d['meshes'][node['mesh']]['primitives'][0]
P = g.accessor(p['attributes']['POSITION']); J = g.accessor(p['attributes']['JOINTS_0']).astype(int)
W = g.accessor(p['attributes']['WEIGHTS_0'])
m = np.flatnonzero(P[:, 1] > float(sys.argv[2]))
print(len(m), 'vertices; leading joints', Counter(jn[J[i, W[i].argmax()]] for i in m).most_common(6))
for i in m[::max(1, len(m) // 6)]:
    print(np.round(P[i], 3), [(jn[j], round(float(w), 2)) for j, w in zip(J[i], W[i]) if w > 0])
