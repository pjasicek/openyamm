#!/usr/bin/env python3
"""Triangles per LOD (every primitive of each mesh) of part GLBs: count.py <glb>... ; prints a total of LOD0."""
import json
import struct
import sys
from pathlib import Path
tot = [0, 0, 0, 0]
for f in sys.argv[1:]:
    b = open(f, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    d = json.loads(b[20:20 + n])
    m0 = d['meshes'][d['nodes'][0]['mesh']]
    chain = [d['nodes'][0]['mesh']] + (m0.get('extras') or {}).get('openyamm_lods', [])
    c = [sum(d['accessors'][p['indices']]['count'] // 3 for p in d['meshes'][i]['primitives']) for i in chain]
    tot = [a + b for a, b in zip(tot, c + [0] * (4 - len(c)))]
    print(f'{Path(f).name:28s}', c)
print('TOTAL', tot)
