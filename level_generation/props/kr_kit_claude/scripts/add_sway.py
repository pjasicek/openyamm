#!/usr/bin/env python3
"""Add the looping `sway` clip to a rigid part (one mesh node, its LODs on it): the orchid bank's blooms rock about
a pivot (the middle of the tile bed's top, work/<prop>/pivot.json from bloom_split.py), two horizontal axes out of
phase, seamless at the loop (lane W's Pale Lady script plays it with evt.PlayDecorationClip(cog, 'sway', 'loop')
before she strikes; ANIMATED_DECORATIONS.md: parts and their clips). No Blender.
Usage: add_sway.py <part.glb> <pivot.json> [degrees 1.8] [seconds 3.0]"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'creatures/claude_shared/floor'))
from glb_pose import Glb, matrix_quaternion  # noqa: E402


def rot_x(a):
    return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])


def rot_z(a):
    return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])


def main(path, pivot_file, degrees=1.8, seconds=3.0):
    pivot = np.array(json.load(open(pivot_file))['pivot_gltf'], float)
    glb = Glb(path)
    nodes = glb.json['nodes']
    assert len(nodes) == 1 and nodes[0].get('mesh') == 0, 'one mesh node expected'
    for key in ('rotation', 'translation', 'scale', 'matrix'):
        nodes[0].pop(key, None)
    n = round(seconds * 30)
    times, rots, moves = [], [], []
    for k in range(n + 1):
        ph = 2 * math.pi * k / n
        r = rot_x(math.radians(degrees) * math.sin(ph)) @ rot_z(math.radians(degrees * 0.6) * math.sin(2 * ph + 0.7))
        q = matrix_quaternion(r)
        if rots and np.dot(q, rots[-1]) < 0:
            q = -q
        times.append([k / 30])
        rots.append(q)
        moves.append(pivot - r @ pivot)
    timeline = glb.append_accessor(np.array(times, np.float32), 'SCALAR')
    move = glb.append_accessor(np.array(moves, np.float32), 'VEC3')
    turn = glb.append_accessor(np.array(rots, np.float32), 'VEC4')
    anims = [a for a in glb.json.get('animations', []) if a.get('name') != 'sway']
    anims.append({'name': 'sway',
                  'samplers': [{'input': timeline, 'output': a, 'interpolation': 'LINEAR'} for a in (move, turn)],
                  'channels': [{'sampler': i, 'target': {'node': 0, 'path': p}}
                               for i, p in enumerate(('translation', 'rotation'))]})
    glb.json['animations'] = anims
    glb.write(path)
    print('SWAY', path, 'pivot', pivot.round(3).tolist(), degrees, 'deg', seconds, 's loop')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], *(float(a) for a in sys.argv[3:]))
