"""Viewer close-up specs for viewer_shots.mjs: a camera <dist> m from a joint's world position (glTF space, as the
viewer shows it) along a horizontal direction (front +Z rotated by <yaw> deg about +Y), aimed at the joint.
Args: <glb> <joint> <name>:<clip>:<t>[:<yaw>[:<dist>]] ...   Prints one spec per argument."""
import sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
import numpy as np
from glb_pose import Glb, Model

g = Glb(sys.argv[1]); m = Model(g)
ji = [n.get('name') for n in g.json['nodes']].index(sys.argv[2])
for spec in sys.argv[3:]:
    f = spec.split(':'); name, clip, t = f[0], f[1], float(f[2])
    yaw = np.radians(float(f[3]) if len(f) > 3 else 0.0); dist = float(f[4]) if len(f) > 4 else 0.35
    p = m.world(m.sample(clip, t))[ji][:3, 3]
    cam = p + dist * np.array([np.sin(yaw), 0.15, np.cos(yaw)])
    fmt = lambda v: ','.join(f'{x:.4f}' for x in v)  # noqa: E731
    print(f'{name}:{clip}:{t}:front:arms:{fmt(cam)}:{fmt(p)}')
