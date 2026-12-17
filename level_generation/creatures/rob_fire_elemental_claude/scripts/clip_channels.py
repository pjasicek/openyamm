"""Which nodes each clip keys by path, and for translation/scale channels whether the keys stay at the node's rest.
Usage: clip_channels.py <glb>"""
import sys
import numpy as np
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_winged_priest_claude/scripts')
from glb import Glb

g = Glb(sys.argv[1])
nodes = g.doc['nodes']
for anim in g.doc['animations']:
    moving = {'translation': [], 'scale': []}
    count = {}
    for ch in anim['channels']:
        path = ch['target']['path']; ni = ch['target']['node']
        count[path] = count.get(path, 0) + 1
        if path in moving:
            out = g.accessor(anim['samplers'][ch['sampler']]['output'])
            rest = np.array(nodes[ni].get(path, [0, 0, 0] if path == 'translation' else [1, 1, 1]))
            dev = float(np.abs(out - rest).max())
            if dev > 1e-4:
                moving[path].append((nodes[ni]['name'], round(dev, 4)))
    print(anim['name'], count)
    for k, v in moving.items():
        print('  moving', k, v)
