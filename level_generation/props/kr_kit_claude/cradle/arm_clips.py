#!/usr/bin/env python3
"""Add the Cradle arm's clips to its part GLBs (export/kr_cradle_arm_upper.glb, _fore.glb, _fore_water.glb): `fold`
(water to folded, 1.5 s) and `water` (a 2.4 s loop in the water pose), each a translation + rotation track on the
part's one mesh node, the transform from the rest (folded) pose (DecorationModelSet::poseParts). No Blender.
Usage: arm_clips.py"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'creatures', 'claude_shared', 'floor'))
import arm_kin as K  # noqa: E402
from glb_pose import Glb, matrix_quaternion  # noqa: E402

EXPORT = os.path.join(HERE, '..', 'export')
# Blender (x, y, z) -> glTF (x, z, -y)
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)


def to_gltf(m):
    r = C @ m[:3, :3] @ C.T
    t = C @ m[:3, 3]
    return r, t


def add(path, which):
    glb = Glb(path)
    nodes = glb.json['nodes']
    assert len(nodes) == 1 and nodes[0].get('mesh') == 0, f'{path}: one mesh node expected'
    for key in ('rotation', 'translation', 'scale', 'matrix'):
        nodes[0].pop(key, None)
    clips = []
    for name in ('fold', 'water'):
        frames = K.clip_poses(name)
        times = np.array([[t] for t, _ in frames], np.float32)
        rots, moves = [], []
        for _, pose in frames:
            mu, mf = K.transforms(pose)
            r, t = to_gltf(mu if which == 'upper' else mf)
            q = matrix_quaternion(r)
            if rots and np.dot(q, rots[-1]) < 0:
                q = -q
            rots.append(q)
            moves.append(t)
        timeline = glb.append_accessor(times, 'SCALAR')
        move = glb.append_accessor(np.array(moves, np.float32), 'VEC3')
        turn = glb.append_accessor(np.array(rots, np.float32), 'VEC4')
        clips.append({'name': name,
                      'samplers': [{'input': timeline, 'output': a, 'interpolation': 'LINEAR'} for a in (move, turn)],
                      'channels': [{'sampler': i, 'target': {'node': 0, 'path': p}}
                                   for i, p in enumerate(('translation', 'rotation'))]})
    glb.json['animations'] = clips
    glb.write(path)
    print('CLIPS', os.path.basename(path), [c['name'] for c in clips])


add(os.path.join(EXPORT, 'kr_cradle_arm_upper.glb'), 'upper')
add(os.path.join(EXPORT, 'kr_cradle_arm_fore.glb'), 'fore')
add(os.path.join(EXPORT, 'kr_cradle_arm_fore_water.glb'), 'fore')
