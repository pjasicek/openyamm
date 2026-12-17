"""Lane B2: joint names of a GLB's first skin, with the share of LOD0 (mesh 0) vertices each one dominates.
Usage: joints.py <glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'rob_soldier_claude' / 'scripts'))
from glb import Glb  # noqa: E402

g = Glb(sys.argv[1])
doc = g.doc
names = [doc['nodes'][j]['name'] for j in doc['skins'][0]['joints']]
count = np.zeros(len(names))
for pr in doc['meshes'][0]['primitives']:
    j = g.accessor(pr['attributes']['JOINTS_0']).astype(int)
    w = np.asarray(g.accessor(pr['attributes']['WEIGHTS_0']), dtype=np.float64)
    if w.max() > 1.5:
        w = w / (255 if w.max() <= 255 else 65535)
    dom = j[np.arange(len(j)), np.argmax(w, 1)]
    count += np.bincount(dom, minlength=len(names))
print(' '.join(f'{n}:{int(c)}' for n, c in zip(names, count)))
