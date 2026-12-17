#!/usr/bin/env python3
"""Lane L6: full-size close-ups of the neck seam (head set against body) from a review viewer, as grip_shots.py does
for hands: the camera targets the midpoint of B_Neck and B_Head (posed with glb_pose from the viewer GLB at the
moment) from the model's front (+Z), front quarter, its left side (+X), and back, at --dist metres (default 0.30).
Shots are the viewer page itself (viewer_shots.mjs, headless Chrome, review server 127.0.0.1:8912), 1440 x 1060.

    l6_neck_shots.py <viewer dir> <model id> <out dir> [--clip Standing] [--t 0] [--dist 0.30]
Writes <out dir>/<model id>_neck_<view>.png."""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

SCRIPT = REPO / 'level_generation/creatures/mm8_m424_claude/scripts/viewer_shots.mjs'
VIEWS = {'front': [0.0, 0.1, 1.0], 'quarter': [0.7, 0.1, 0.7], 'left': [1.0, 0.1, 0.0], 'back': [0.0, 0.1, -1.0]}

ap = argparse.ArgumentParser()
ap.add_argument('viewer')
ap.add_argument('model')
ap.add_argument('out')
ap.add_argument('--clip', default='Standing')
ap.add_argument('--t', type=float, default=0.0)
ap.add_argument('--dist', type=float, default=0.30)
a = ap.parse_args()
viewer, out = Path(a.viewer).resolve(), Path(a.out).resolve()
out.mkdir(parents=True, exist_ok=True)
glb = Glb(viewer / f'{a.model}.glb')
m = Model(glb)
ni = {n.get('name'): i for i, n in enumerate(glb.json['nodes'])}
W = m.world(m.sample(a.clip, a.t))
target = 0.5 * (W[ni['B_Neck']][:3, 3] + W[ni['B_Head']][:3, 3])
f = lambda v: ','.join(f'{x:.4f}' for x in v)  # noqa: E731
specs = []
for view, d in VIEWS.items():
    d = np.array(d) / np.linalg.norm(d)
    specs.append(f'{a.model}_neck_{view}:{a.clip}:{a.t:.4f}:front:head:{f(target + d * a.dist)}:{f(target)}')
url = f'http://127.0.0.1:8912/{viewer.relative_to(REPO).as_posix()}/?model={a.model}'
res = subprocess.run(['node', str(SCRIPT), url, str(out), *specs], cwd=REPO, text=True, capture_output=True,
                     timeout=900)
print(res.stdout.strip()[-600:], res.stderr.strip()[-400:])
if res.returncode:
    raise SystemExit(res.returncode)
for view in VIEWS:
    print('NECK', out / f'{a.model}_neck_{view}.png')
