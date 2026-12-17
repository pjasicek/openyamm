"""The held sword's tip in its own (Sword joint) space: the LOD0 vertex farthest from the origin, and the node
transforms in the file. Args: <sword glb>"""
import json
import struct
import sys

import numpy as np

data = open(sys.argv[1], 'rb').read()
jl = struct.unpack_from('<I', data, 12)[0]
g = json.loads(data[20:20 + jl])
b0 = 20 + jl + 8
for n in g['nodes']:
    print('NODE', n.get('name'), {k: n[k] for k in ('translation', 'rotation', 'scale', 'mesh') if k in n})
m = g['meshes'][0]
print('MESH', m.get('name'), len(g['meshes']), 'meshes')
pts = []
for p in m['primitives']:
    a = g['accessors'][p['attributes']['POSITION']]; bv = g['bufferViews'][a['bufferView']]
    off = b0 + bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    pts.append(np.frombuffer(data, np.float32, a['count'] * 3, off).reshape(-1, 3))
P = np.concatenate(pts)
d = np.linalg.norm(P, axis=1)
tip = P[d.argmax()]
print('TIP', tip.round(4).tolist(), 'len', round(float(d.max()), 4), 'bbox', P.min(0).round(3).tolist(), P.max(0).round(3).tolist())
