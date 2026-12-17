"""Debug: in one mesh of a GLB, the vertices fully on a joint inside a box, and the components they belong to.
Usage: probe_fin_lod.py <glb> <mesh index> <joint> <xmin> <xmax> <ymin> <ymax> <zmin> <zmax>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
from fluke_parts import components  # noqa: E402

G = Glb(sys.argv[1])
mi, jn = int(sys.argv[2]), sys.argv[3]
b = list(map(float, sys.argv[4:10]))
gd = G.doc
names = [nd.get('name') for nd in gd['nodes']]
joints = [names[j] for j in gd['skins'][0]['joints']]
ji = joints.index(jn)
for pi, p in enumerate(gd['meshes'][mi]['primitives']):
    a = p['attributes']
    P = G.accessor(a['POSITION'])
    T = G.accessor(p['indices']).reshape(-1, 3)
    J = G.accessor(a['JOINTS_0']).astype(int)
    W = G.accessor(a['WEIGHTS_0']).astype(float)
    if W.max() > 1.5:
        W = W / 255.0 if W.max() <= 255 else W / 65535.0
    w = (W * (J == ji)).sum(1) / W.sum(1)
    inb = (P[:, 0] >= b[0]) & (P[:, 0] <= b[1]) & (P[:, 1] >= b[2]) & (P[:, 1] <= b[3]) & (P[:, 2] >= b[4]) & \
        (P[:, 2] <= b[5])
    sel = np.nonzero(inb & (w > float(sys.argv[10]) if len(sys.argv) > 10 else inb & (w > 0.999)))[0]
    k, lab = components(P, T)
    sizes = np.bincount(lab)
    print('prim', pi, 'verts', len(P), 'in box fully on', jn, len(sel), 'components', sorted(set(lab[sel].tolist())),
          'sizes', [int(sizes[c]) for c in sorted(set(lab[sel].tolist()))])
