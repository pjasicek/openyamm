"""Back profile of the base (rest pose, glTF frame): the top surface height (max y) of LOD0 vertices within |x| < 0.06
in 5 cm bands along z, with the dominant joint of the top vertex. Usage: back_profile.py <glb>"""
import sys
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from glb import Glb

g = Glb(sys.argv[1])
d = g.doc
names = [n.get('name') for n in d['nodes']]
jn = [names[i] for i in d['skins'][0]['joints']]
p = d['meshes'][0]['primitives'][0]['attributes']
P = g.accessor(p['POSITION'])
J = g.accessor(p['JOINTS_0'])
W = g.accessor(p['WEIGHTS_0'])
dom = J[np.arange(len(J)), W.argmax(1)]
mid = np.abs(P[:, 0]) < 0.06
for z in np.arange(-0.7, 1.0, 0.05):
    m = mid & (np.abs(P[:, 2] - z) < 0.025)
    if m.any():
        i = np.where(m)[0][P[m, 1].argmax()]
        print(f'z {z:+.2f} top y {P[i, 1]:.3f} joint {jn[dom[i]]}')
