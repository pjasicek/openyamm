"""Apply the constant thumb pose fitted against both LOD1 meshes in work/fingers/fit_thumb.py."""
import sys
import numpy as np
from glb import Glb

body, accepted, out = sys.argv[1:]
src = Glb(body)
fit = Glb(accepted)


for name in ('Bip01 R Finger0', 'Bip01 R Finger0.001', 'Bip01 R Finger0.002'):
    i, = [j for j, node in enumerate(src.doc['nodes']) if node.get('name') == name]
    assert all(c['target']['node'] != i for a in src.doc['animations'] for c in a['channels'])
    node = fit.doc['nodes'][i]
    assert node['name'] == name and np.isclose(np.linalg.norm(node['rotation']), 1.0)
    src.doc['nodes'][i]['rotation'] = node['rotation']
src.save(out)
