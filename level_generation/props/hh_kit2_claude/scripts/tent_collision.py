#!/usr/bin/env python3
"""Write the brood tent's collision shell (OY-864: the party walked through its walls).

The tent is a tunnel: an arched door at glTF +Z, a wider arch at the back. The shell follows its membrane, inside and
outside, with both arches open; the ribs' feet stick out of it by up to 40. The profile is measured on the visible mesh
(hh_brood_tent.glb at its binding height of 480) in map units: for each station along Z the half width inside at
LEVELS over the ground, the ridge's height inside, and the same outside, where the wall stands upright: a wall that
leaned in as the membrane does carried the party up onto the roof. The burnt tent is the same mesh with
another paint and keeps the shell. No faces on the ground: the shell stands on it.

  python3 level_generation/props/hh_kit2_claude/scripts/tent_collision.py <out.gltf>
"""
import base64
import json
from pathlib import Path
import sys

import numpy as np

HEIGHT, MODEL_HEIGHT = 480.0, 6.0
LEVELS = (0, 100, 180, 240)
STATIONS = [  # z, inside half widths, inside ridge, outside half width, outside ridge
    (-450, (236, 234, 200, 140), 306, 284, 330),
    (-330, (240, 222, 175, 112), 300, 276, 352),
    (-150, (250, 238, 206, 166), 313, 274, 375),
    (50, (256, 242, 216, 176), 340, 278, 430),
    (240, (235, 212, 180, 125), 318, 282, 400),
    (330, (200, 184, 141, 60), 275, 224, 345),
    (400, (145, 118, 74, 25), 252, 192, 312),
    (445, (112, 104, 80, 10), 232, 162, 270),
]


def arch(z, widths, ridge):
    left = [(-w, y, z) for w, y in zip(widths, LEVELS)]
    return left + [(0, ridge, z)] + [(-x, y, z) for x, y, z in reversed(left)]


def shell():
    points, faces = [], []
    inside, outside = [], []
    for z, inner, low, outer, high in STATIONS:
        inside.append(range(len(points), len(points) + 9))
        points += arch(z, inner, low)
        outside.append(range(len(points), len(points) + 9))
        points += arch(z, (outer,) * len(LEVELS), high)

    def quad(a, b, c, d, away):
        """Two triangles wound so that their normal points along `away` (glTF: counter-clockwise from outside)."""
        for face in ((a, b, c), (a, c, d)):
            p, q, r = (np.array(points[i], float) for i in face)
            faces.append(face if np.dot(np.cross(q - p, r - p), away) > 0 else (face[0], face[2], face[1]))

    for k in range(len(STATIONS) - 1):
        for i in range(8):
            for ring, sign in ((outside, 1.0), (inside, -1.0)):
                a, b, c, d = ring[k][i], ring[k][i + 1], ring[k + 1][i + 1], ring[k + 1][i]
                middle = np.mean([points[j] for j in (a, b, c, d)], axis=0)
                quad(a, b, c, d, sign * np.array([middle[0], middle[1] - 60.0, 0.0]))
    for k, away in ((0, -1.0), (len(STATIONS) - 1, 1.0)):
        for i in range(8):
            quad(inside[k][i], inside[k][i + 1], outside[k][i + 1], outside[k][i], np.array([0.0, 0.0, away]))
    return np.array(points, float) * (MODEL_HEIGHT / HEIGHT), np.array(faces)


def main():
    points, faces = shell()
    points, indices = points.astype('<f4'), faces.astype('<u2').ravel()
    payload = points.tobytes() + indices.tobytes()
    document = {
        'asset': {'version': '2.0', 'generator': 'hh_kit2_claude/scripts/tent_collision.py'},
        'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0}],
        'meshes': [{'primitives': [{'attributes': {'POSITION': 0}, 'indices': 1}]}],
        'buffers': [{'byteLength': len(payload), 'uri': 'data:application/octet-stream;base64,'
                     + base64.b64encode(payload).decode('ascii')}],
        'bufferViews': [
            {'buffer': 0, 'byteOffset': 0, 'byteLength': points.nbytes, 'target': 34962},
            {'buffer': 0, 'byteOffset': points.nbytes, 'byteLength': indices.nbytes, 'target': 34963}],
        'accessors': [
            {'bufferView': 0, 'componentType': 5126, 'count': len(points), 'type': 'VEC3',
             'min': points.min(0).tolist(), 'max': points.max(0).tolist()},
            {'bufferView': 1, 'componentType': 5123, 'count': len(indices), 'type': 'SCALAR'}],
    }
    Path(sys.argv[1]).write_text(json.dumps(document, separators=(',', ':')) + '\n')
    print(f'{len(points)} points, {len(faces)} triangles')


if __name__ == '__main__':
    main()
