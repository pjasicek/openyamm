"""Where is a prop vertex at a clip time? Its position on the held prop (distance from the butt along the shaft) and the
body vertices nearest it with their dominant joints. Usage: prop_contact_probe.py <body glb> <clip> <t> <prop glb>
<prop vertex index (mesh 0)>"""
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, __import__('os').path.dirname(__file__))
from glbtool import Glb, Model  # noqa: E402

BODY, CLIP, T, PROP, VI = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4], int(sys.argv[5])
g = Glb(BODY); m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
jn = [names[j] for j in m.joints]
w = m.world(m.sample(CLIP, T))
P = m.primitives
USE = [k for k, pr in enumerate(P) if pr['node'] == P[0]['node'] and pr['skinned']]
sp = m.skinned_positions(w)
X = np.concatenate([sp[k][0] for k in USE])
dom = np.concatenate([np.array([jn[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in range(len(pr['positions']))])
                      for pr in [P[k] for k in USE]])
pg = Glb(PROP); pm = Model(pg)
pp = pm.primitives[0]['positions'].astype(float)
p = pp[VI]
xb = w[names.index('Xbase')]
pw = xb[:3, :3] @ p + xb[:3, 3]
lo = pp[:, 2].min()
print(f'prop vertex {VI}: local {np.round(p, 3)} ({p[2] - lo:.3f} m from the butt end), world {np.round(pw, 3)}')
d, i = cKDTree(X).query(pw, k=8)
for dd, ii in zip(d, i):
    print(f'  {100 * dd:5.2f} cm  body vertex {ii} {dom[ii]}')
for side in ('L', 'R'):
    print(side, 'hand at', np.round(w[names.index(f'Bip01 {side} Hand')][:3, 3], 3))
