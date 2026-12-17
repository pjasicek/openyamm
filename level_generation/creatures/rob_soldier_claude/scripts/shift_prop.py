#!/usr/bin/env python3
"""Re-seat an Xbase prop: translate every mesh's POSITION (all LODs) by a vector in Xbase/prop space, in place in the
binary (float32 VEC3, tightly packed or strided), accessor min/max updated. Normals, UVs, materials untouched.
Usage: shift_prop.py <in glb> <out glb> <tx> <ty> <tz>   (metres)"""
import sys

import numpy as np

from grip_audit_lib import Glb

src, dst = sys.argv[1], sys.argv[2]
t = np.array([float(v) for v in sys.argv[3:6]], np.float32)
g = Glb(src)
done = set()
for mesh in g.json['meshes']:
    for p in mesh['primitives']:
        ai = p['attributes']['POSITION']
        if ai in done:
            continue
        done.add(ai)
        a = g.json['accessors'][ai]
        assert a['componentType'] == 5126 and a['type'] == 'VEC3' and 'sparse' not in a
        view = g.json['bufferViews'][a['bufferView']]
        start = view.get('byteOffset', 0) + a.get('byteOffset', 0)
        stride = view.get('byteStride', 0) or 12
        arr = np.ndarray((a['count'], 3), np.float32, buffer=g.bin, offset=start, strides=(stride, 4))
        arr += t
        a['min'] = arr.min(0).tolist()
        a['max'] = arr.max(0).tolist()
for n in g.json['nodes']:
    assert 'translation' not in n and 'rotation' not in n and 'matrix' not in n, 'prop node has a transform'
g.write(dst)
print('shifted', len(done), 'position accessors by', t.tolist(), '->', dst)
