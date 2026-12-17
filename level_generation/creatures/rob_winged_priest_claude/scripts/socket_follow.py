"""Checks that Socket_Back follows the torso: its parent chain, and per clip the angle between Socket_Back's up axis and
the chest bone's (Spine) up axis over every key (should stay at the rest offset). Also prints Socket_Back's world
up vector at Death keys. Usage: socket_follow.py <glb>"""
import sys
import numpy as np
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model

g = Glb(sys.argv[1]); g.doc = g.json
m = Model(g)
nodes = g.doc['nodes']
parent = {}
for i, n in enumerate(nodes):
    for c in n.get('children', []):
        parent[c] = i
sb = next(i for i, n in enumerate(nodes) if n.get('name') == 'Socket_Back')
chain = []
i = sb
while i in parent:
    i = parent[i]; chain.append(nodes[i].get('name'))
print('Socket_Back parents:', chain[:6])
sp = next(i for i, n in enumerate(nodes) if n.get('name') == 'Spine')
for clip in m.clips:
    ts = m.clip_times(clip)
    angs = []
    for t in ts:
        W = m.world(m.sample(clip, t))
        a, b = W[sb][:3, 1], W[sp][:3, 1]
        a = a / np.linalg.norm(a); b = b / np.linalg.norm(b)
        angs.append(np.degrees(np.arccos(np.clip(a @ b, -1, 1))))
    angs = np.array(angs)
    print(f'{clip:10s} socket-vs-chest up angle min {angs.min():6.1f} max {angs.max():6.1f}')
    if clip == 'Death':
        for t in ts[::6]:
            W = m.world(m.sample(clip, t))
            print('   t', round(float(t), 3), 'socket up', np.round(W[sb][:3, 1] / np.linalg.norm(W[sb][:3, 1]), 2),
                  'chest up', np.round(W[sp][:3, 1] / np.linalg.norm(W[sp][:3, 1]), 2))
