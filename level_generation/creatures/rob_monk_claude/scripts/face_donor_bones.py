"""T2R face graft: which bones weight the donor's head-region vertices (y > 1.44, |x| < 0.1): per bone the vertex
count with that bone dominant. Usage: face_donor_bones.py <donor glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

g = Glb(sys.argv[1])
d = g.doc
pr = d['meshes'][0]['primitives'][0]
at = pr['attributes']
V = g.accessor(at['POSITION'])
J = np.concatenate([g.accessor(at['JOINTS_0']), g.accessor(at['JOINTS_1'])], 1).astype(int)
W = np.concatenate([g.accessor(at['WEIGHTS_0']), g.accessor(at['WEIGHTS_1'])], 1).astype(float)
names = [d['nodes'][j]['name'] for j in d['skins'][0]['joints']]
sel = (V[:, 1] > 1.44) & (np.abs(V[:, 0]) < 0.1)
dom = J[np.arange(len(J)), W.argmax(1)]
ids, cnt = np.unique(dom[sel], return_counts=True)
for i, c in sorted(zip(ids, cnt), key=lambda x: -x[1]):
    print(names[i], c)
