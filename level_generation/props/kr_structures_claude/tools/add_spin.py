#!/usr/bin/env python3
"""Add a looping `spin` clip to a decoration model with one rigid mesh node (devdocs/ANIMATED_DECORATIONS.md, "a
binding model with clips"; the binding's `idle: spin`): one whole turn about an axis through a pivot, in glTF axes.
No Blender. Uses the shared GLB helper of claude_shared/floor (imported, not copied).
Usage: add_spin.py <model.glb> <pivot x y z (glTF)> <axis x y z (glTF)> [seconds 4.0]"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2].parent / 'creatures/claude_shared/floor'))
from glb_pose import Glb, matrix_quaternion  # noqa: E402


def axis_angle(axis, a):
    x, y, z = axis
    c, s, t = math.cos(a), math.sin(a), 1 - math.cos(a)
    return np.array([[t * x * x + c, t * x * y - s * z, t * x * z + s * y],
                     [t * x * y + s * z, t * y * y + c, t * y * z - s * x],
                     [t * x * z - s * y, t * y * z + s * x, t * z * z + c]])


def main(path, pivot, axis, seconds=4.0):
    pivot = np.array(pivot, float)
    axis = np.array(axis, float) / np.linalg.norm(axis)
    glb = Glb(path)
    nodes = glb.json['nodes']
    assert len([n for n in nodes if 'mesh' in n]) == 1, 'one mesh node expected'
    node = next(i for i, n in enumerate(nodes) if 'mesh' in n)
    for key in ('rotation', 'translation', 'scale', 'matrix'):
        nodes[node].pop(key, None)
    n = round(seconds * 30)
    times, rots, moves = [], [], []
    for k in range(n + 1):
        r = axis_angle(axis, 2 * math.pi * k / n)
        q = matrix_quaternion(r)
        if rots and np.dot(q, rots[-1]) < 0:
            q = -q
        times.append([k / 30])
        rots.append(q)
        moves.append(pivot - r @ pivot)
    timeline = glb.append_accessor(np.array(times, np.float32), 'SCALAR')
    move = glb.append_accessor(np.array(moves, np.float32), 'VEC3')
    turn = glb.append_accessor(np.array(rots, np.float32), 'VEC4')
    anims = [a for a in glb.json.get('animations', []) if a.get('name') != 'spin']
    anims.append({'name': 'spin',
                  'samplers': [{'input': timeline, 'output': a, 'interpolation': 'LINEAR'} for a in (move, turn)],
                  'channels': [{'sampler': i, 'target': {'node': node, 'path': p}}
                               for i, p in enumerate(('translation', 'rotation'))]})
    glb.json['animations'] = anims
    glb.write(path)
    print('SPIN', path, 'pivot', pivot.tolist(), 'axis', axis.round(3).tolist(), seconds, 's loop')


if __name__ == '__main__':
    a = [float(v) for v in sys.argv[2:]]
    main(sys.argv[1], a[0:3], a[3:6], *(a[6:7] or [4.0]))
