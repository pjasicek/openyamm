"""Joint tree of a skinned GLB with world positions at a clip time (glTF frame: y up), and which joints each clip
animates (rotation/translation channel counts). Args: <glb> [clip] [time]"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1]))
nodes = m.glb.json['nodes']
clip = sys.argv[2] if len(sys.argv) > 2 else None
t = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
W = m.world(m.sample(clip, t) if clip else {})
joints = set(m.joints)


def depth(i):
    d = 0
    while m.parent[i] >= 0:
        i = m.parent[i]; d += 1
    return d


for i in m.order:
    if i not in joints:
        continue
    p = W[i][:3, 3]
    print('TREE', '  ' * depth(i) + nodes[i].get('name', str(i)), np.round(p, 3).tolist())
for name, k in m.clips.items():
    a = m.glb.json['animations'][k]
    rot = {c['target']['node'] for c in a['channels'] if c['target']['path'] == 'rotation'}
    tra = {c['target']['node'] for c in a['channels'] if c['target']['path'] == 'translation'}
    miss = [nodes[j].get('name') for j in m.joints if j not in rot]
    print('CHANNELS', name, 'rot', len(rot), 'trans', len(tra), 'joints', len(m.joints), 'no rot:', miss[:8])
