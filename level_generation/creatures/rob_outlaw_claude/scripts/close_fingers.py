"""Curl the four fingers about the knuckle line while each dagger is visible."""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared/floor'))
from glb_pose import Glb, Model

g = Glb(sys.argv[1])
m = Model(g)
names = [n.get('name', '') for n in g.json['nodes']]
pose = m.sample('Attack', .375)
world = m.world(pose)
for side, prop in [('R', 'Ybasesword'), ('L', 'Ybasedagger')]:
    prefix = 'Bip01 ' + side + ' '
    fingers = ['Index', 'Middle', 'Ring', 'Pinky']
    roots = np.array([world[names.index(prefix + f + '1')][:3, 3] for f in fingers])
    h = roots.mean(0) - world[names.index(prefix + 'Hand')][:3, 3]
    h /= np.linalg.norm(h)
    axis = roots[0] - roots[-1]
    axis -= h*(axis@h)
    axis /= np.linalg.norm(axis) * (1 if side == 'R' else -1)
    hold = {}
    # Degrees from the contact pose. The two hands have different spacing on the handles.
    angles = {
        'R': [(13, 38, -1), (11, 14, 8), (9, 10, 23), (17, 6, -1)],
        'L': [(17, 30, -7), (7, 24, 8), (10, 10, 23), (17, 42, 8)],
    }
    for f, curl in zip(fingers, angles[side], strict=True):
        for i, angle in enumerate(curl, 1):
            j = names.index(prefix + f + str(i))
            a = np.linalg.solve(world[m.parent[j]][:3, :3], axis)
            roll = Rotation.from_rotvec(a / np.linalg.norm(a) * np.radians(angle))
            hold[j] = roll * Rotation.from_quat(pose[j][1])

    for clip in ('Attack', 'Attack2', 'AttackRanged'):
        anim = g.json['animations'][m.clips[clip]]
        channels = {(c['target']['node'], c['target']['path']): anim['samplers'][c['sampler']]
                    for c in anim['channels']}
        scale = channels[names.index(prop), 'scale']
        t = g.accessor(scale['input']).ravel()
        visible = np.abs(g.accessor(scale['output'])).max(1) > .05
        first = t[visible].min()
        end = t[t > t[visible].max()].min()
        for j, target in hold.items():
            sam = channels[j, 'rotation']
            ts = g.accessor(sam['input']).ravel()
            q = g.accessor(sam['output'])
            a = ts[ts <= first + 1e-5][-1]
            b = ts[ts >= end - 1e-5][0]
            assert ts[0] < a <= b < ts[-1]
            weight = np.interp(ts, [ts[0], a, b, ts[-1]], [0, 1, 1, 0])
            r = Rotation.from_quat(q)
            delta = (r.inv()*target).as_rotvec()
            q1 = (r*Rotation.from_rotvec(delta*weight[:, None])).as_quat()
            for i in range(1, len(q1)):
                if q1[i]@q1[i-1] < 0:
                    q1[i] *= -1
            assert np.allclose(q1[[0, -1]], q[[0, -1]], atol=1e-5)
            sam['output'] = g.append_accessor(q1, 'VEC4')
g.write(sys.argv[2])
