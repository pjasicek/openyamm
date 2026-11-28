"""Region survey of the Cerberus LOD0 hide primitive: triangles per dominant bone group, UV seams, coincident pairs."""
import sys
from collections import Counter
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared/floor'))
from glb_pose import Glb

g = Glb(sys.argv[1])
d = g.json
skin = d['skins'][0]
names = [d['nodes'][j]['name'] for j in skin['joints']]
print('joints', names)
mesh = d['meshes'][0]
for prim in mesh['primitives']:
    mat = d['materials'][prim['material']]['name']
    a = prim['attributes']
    pos = g.accessor(a['POSITION']); idx = g.accessor(prim['indices']).astype(int).reshape(-1, 3)
    J = g.accessor(a['JOINTS_0']).astype(int); W = g.accessor(a['WEIGHTS_0'])
    print(mat, 'verts', len(pos), 'tris', len(idx), 'bbox', pos.min(0).round(3), pos.max(0).round(3))
    dom = J[np.arange(len(J)), W.argmax(1)]
    fdom = Counter()
    for f in idx:
        b = Counter(dom[f]).most_common(1)[0][0]
        fdom[names[b]] += 1
    print(sorted(fdom.items(), key=lambda x: -x[1]))
    # unique positions
    up, inv = np.unique(pos.round(6), axis=0, return_inverse=True)
    print('unique positions', len(up))
