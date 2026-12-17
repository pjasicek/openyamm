#!/usr/bin/env python3
"""Lane B3: a head focus for the review viewer from the posed skeleton: the world position of a joint (and optional
second joint, the midpoint is used) in a clip's first frame, by forward kinematics over the node tree (the clip's
first key replaces each animated node's translation, rotation or scale). For bodies whose standing clip moves the head
far from its bind pose (the rearing dragon), where rob_review_viewer.focuses() guesses from bind-pose vertices.
Writes <project>/scripts/b3_viewer_focuses.json {"head": [x, y, z, distance]} (b3_viewer.py merges it).
Usage: b3_pose_focus.py <family> <glb> <clip> <joint> [<joint2>] --distance D"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
ap = argparse.ArgumentParser()
ap.add_argument('family')
ap.add_argument('glb')
ap.add_argument('clip')
ap.add_argument('joints', nargs='+')
ap.add_argument('--distance', type=float, required=True)
a = ap.parse_args()
sys.argv = [sys.argv[0], a.glb, '0']
from b3_prim_weights import acc, doc  # noqa: E402


def quat_mat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


trs = {i: {'translation': n.get('translation', [0, 0, 0]), 'rotation': n.get('rotation', [0, 0, 0, 1]),
           'scale': n.get('scale', [1, 1, 1])} for i, n in enumerate(doc['nodes'])}
clip = next(c for c in doc['animations'] if c['name'] == a.clip)
for ch in clip['channels']:
    path = ch['target']['path']
    if path in trs[ch['target']['node']]:
        trs[ch['target']['node']][path] = acc(clip['samplers'][ch['sampler']]['output'])[0].tolist()
parent = {c: i for i, n in enumerate(doc['nodes']) for c in n.get('children', [])}


def world(i):
    t = trs[i]
    m = np.eye(4)
    m[:3, :3] = quat_mat(t['rotation']) * np.array(t['scale'])
    m[:3, 3] = t['translation']
    return world(parent[i]) @ m if i in parent else m


names = {n.get('name'): i for i, n in enumerate(doc['nodes'])}
pts = [world(names[j])[:3, 3] for j in a.joints]
p = np.mean(pts, 0)
out = Path(__file__).resolve().parents[2] / f'rob_{a.family}_claude' / 'scripts' / 'b3_viewer_focuses.json'
json.dump({'head': [round(float(v), 4) for v in p] + [a.distance],
           'comment': f'b3_pose_focus.py: joints {a.joints} in {a.clip} frame 0 of {Path(a.glb).name}'}, open(out, 'w'),
          indent=1)
print('WROTE', out, p.round(3))
