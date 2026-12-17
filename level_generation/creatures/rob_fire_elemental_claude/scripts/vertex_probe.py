"""Where are given vertices of LOD0's concatenated primitives (the gates' vertex numbering): primitive, material,
rest position, top joints. Usage: vertex_probe.py <glb> <vertex> [<vertex> ...]"""
import sys
import numpy as np
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_winged_priest_claude/scripts')
from glb import Glb  # noqa: E402

g = Glb(sys.argv[1]); d = g.doc
skin = d['skins'][0]
names = [d['nodes'][j]['name'] for j in skin['joints']]
mesh = d['meshes'][next(n['mesh'] for n in d['nodes'] if 'mesh' in n)]
base = 0
spans = []
for pi, p in enumerate(mesh['primitives']):
    co = g.accessor(p['attributes']['POSITION'])
    spans.append((base, base + len(co), pi, p))
    base += len(co)
for v in map(int, sys.argv[2:]):
    for b0, b1, pi, p in spans:
        if b0 <= v < b1:
            k = v - b0
            co = g.accessor(p['attributes']['POSITION'])[k]
            J = g.accessor(p['attributes']['JOINTS_0'])[k]; W = g.accessor(p['attributes']['WEIGHTS_0'])[k]
            top = sorted(zip(W, J), reverse=True)[:3]
            print(v, 'prim', pi, d['materials'][p['material']]['name'], 'rest', np.round(co, 3),
                  [(names[int(j)], round(float(w), 2)) for w, j in top if w > 0])
