"""T2R face graft: bind-pose world matrices of B_Head / B_Neck in the monk base and the donor (from the inverse bind
matrices), and the weight-type of the monk's LOD0 JOINTS/WEIGHTS accessors.
Usage: face_bones.py <monk glb> <donor glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

np.set_printoptions(suppress=True, precision=4)
for path in sys.argv[1:3]:
    g = Glb(path)
    d = g.doc
    s = d['skins'][0]
    names = [d['nodes'][j]['name'] for j in s['joints']]
    ibm = g.accessor(s['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    print('==', Path(path).name)
    for nm in ('B_Neck', 'B_Head'):
        k = names.index(nm)
        M = np.linalg.inv(ibm[k])
        print(nm, 'joint', k, '\n', M)
    pr = d['meshes'][0]['primitives'][0]
    for key in ('JOINTS_0', 'WEIGHTS_0', 'JOINTS_1', 'WEIGHTS_1', 'TEXCOORD_0', 'NORMAL', 'POSITION'):
        if key in pr['attributes']:
            a = d['accessors'][pr['attributes'][key]]
            print(' ', key, a['componentType'], a['type'], a.get('normalized'))
    print('  indices', d['accessors'][pr['indices']]['componentType'], 'targets' in pr, list(pr.keys()))
