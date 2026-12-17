"""Correct two small inward folds on the RoB Devotee over the F5 paint."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'rob_troll_claude/scripts'))
from glb import Glb

g = Glb(sys.argv[1])
body, head = g.doc['meshes'][0]['primitives']
for pr, i, centre in [(body, 1013, (.035, 1.433, .039)), (head, 138, (.046, 1.575, .046))]:
    a = pr['attributes']
    idx = pr['indices']
    t = g.accessor(idx).reshape(-1, 3).copy()
    xyz = g.accessor(a['POSITION'])[t[i]]
    normals = g.accessor(a['NORMAL'])[t[i]]
    assert np.allclose(xyz.mean(0), centre, atol=.001)
    assert np.cross(xyz[1]-xyz[0], xyz[2]-xyz[0]) @ normals.mean(0) < 0
    t[i] = t[i, [0,2,1]]
    acc = g.doc['accessors'][idx]
    assert not acc.get('byteOffset') and g.doc['bufferViews'][acc['bufferView']]['byteLength'] == t.nbytes
    g.views[acc['bufferView']] = t.tobytes()
g.save(sys.argv[2])
