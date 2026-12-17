"""Largest difference between two GLBs' animation outputs per clip and channel group (wing / other), and in the
POSITION accessors: a no-op check for wing_scale.py. Usage: compare_keys.py <a glb> <b glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

A, B = Glb(sys.argv[1]), Glb(sys.argv[2])
names = [n.get('name', '') for n in A.doc['nodes']]
for aa, ab in zip(A.doc['animations'], B.doc['animations']):
    dw = do = 0.0
    for ca, cb in zip(aa['channels'], ab['channels']):
        x = A.accessor(aa['samplers'][ca['sampler']]['output'])
        y = B.accessor(ab['samplers'][cb['sampler']]['output'])
        diff = float(np.abs(np.abs(x) - np.abs(y)).max()) if x.shape == y.shape else 99.0
        if names[ca['target']['node']].startswith('Wing_'):
            dw = max(dw, diff)
        else:
            do = max(do, diff)
    print(f'{aa["name"]:10s} wing keys max diff {dw:.2e}  other channels {do:.2e}')
dp = 0.0
for ma, mb in zip(A.doc['meshes'], B.doc['meshes']):
    for pa, pb in zip(ma['primitives'], mb['primitives']):
        dp = max(dp, float(np.abs(A.accessor(pa['attributes']['POSITION']) - B.accessor(pb['attributes']['POSITION'])).max()))
print('positions max diff', dp)
ia = A.accessor(A.doc['skins'][0]['inverseBindMatrices'])
ib = B.accessor(B.doc['skins'][0]['inverseBindMatrices'])
print('inverse binds max diff', float(np.abs(ia - ib).max()))
