"""Add the native open/close clips to a rigid chest part, in its assembled glTF coordinates."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'creatures/claude_shared/floor'))
from glb_pose import Glb, quaternion_matrix


def add_hinge(path, pivot, degrees, seconds=0.75):
    """Rotate around a line parallel to asset X through pivot; the supplied GLB is in its closed pose."""
    glb = Glb(path)
    node, = glb.json['nodes']
    assert node['mesh'] == 0 and not glb.json.get('animations')
    assert np.allclose(node.get('matrix', np.eye(4).reshape(-1)), np.eye(4).reshape(-1))
    assert np.allclose(node.get('rotation', [0, 0, 0, 1]), [0, 0, 0, 1])
    assert np.allclose(node.get('translation', [0, 0, 0]), 0) and np.allclose(node.get('scale', [1, 1, 1]), 1)
    node.pop('matrix', None)
    pivot = np.asarray(pivot, dtype=float)
    frames = np.linspace(0, 1, round(seconds * 30) + 1)
    timeline = glb.append_accessor((frames * seconds)[:, None], 'SCALAR')
    angles = np.radians(degrees) * frames**2 * (3 - 2 * frames)
    rotations = np.array([[math.sin(theta / 2), 0, 0, math.cos(theta / 2)] for theta in angles])
    translations = np.array([pivot - quaternion_matrix(q) @ pivot for q in rotations])
    clips = []
    for name, order in [('open', slice(None)), ('close', slice(None, None, -1))]:
        move = glb.append_accessor(translations[order], 'VEC3')
        turn = glb.append_accessor(rotations[order], 'VEC4')
        clips.append({
            'name': name,
            'samplers': [{'input': timeline, 'output': accessor, 'interpolation': 'LINEAR'} for accessor in (move, turn)],
            'channels': [{'sampler': i, 'target': {'node': 0, 'path': role}} for i, role in enumerate(('translation', 'rotation'))],
        })
    glb.json['animations'] = clips
    glb.write(path)
