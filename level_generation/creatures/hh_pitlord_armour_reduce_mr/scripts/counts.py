#!/usr/bin/env python3
"""LOD0-3 triangle counts of GLB chains: counts.py <glb>...  (prints per file and the LOD0 sum)"""
import json, struct, sys
tot = 0
for p in sys.argv[1:]:
    b = open(p, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n])
    m0 = d['meshes'][d['nodes'][0]['mesh']] if 'mesh' in d['nodes'][0] else next(m for m in d['meshes'] if m.get('extras', {}).get('openyamm_lods'))
    chain = [m0] + [d['meshes'][i] for i in m0.get('extras', {}).get('openyamm_lods', [])]
    c = [sum(d['accessors'][q['indices']]['count'] // 3 for q in m['primitives']) for m in chain]
    tot += c[0]
    print(p.split('/')[-1], c)
print('LOD0 total', tot)
