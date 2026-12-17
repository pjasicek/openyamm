"""Triangles per mesh and primitive of GLBs. Usage: tri_counts.py <glb> [...]"""
import json
import struct
import sys

for p in sys.argv[1:]:
    raw = open(p, 'rb').read()
    n = struct.unpack('<I', raw[12:16])[0]
    doc = json.loads(raw[20:20 + n])
    out = []
    for m in doc['meshes']:
        out.append(m['name'] + ' ' + '+'.join(str(doc['accessors'][pr['indices']]['count'] // 3)
                                             for pr in m['primitives']))
    print(p.split('/')[-1], ' | '.join(out))
