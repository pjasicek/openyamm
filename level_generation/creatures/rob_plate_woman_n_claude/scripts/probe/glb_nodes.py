"""Socket/Sword nodes (name, parent joint), animations (name, length) and extras of a GLB. Args: <glb>"""
import json
import struct
import sys

import numpy as np

data = open(sys.argv[1], 'rb').read()
jl = struct.unpack_from('<I', data, 12)[0]
g = json.loads(data[20:20 + jl])
parent = {}
for i, n in enumerate(g['nodes']):
    for c in n.get('children', []): parent[c] = i
for i, n in enumerate(g['nodes']):
    nm = n.get('name', '')
    if nm.startswith('Socket') or nm in ('Sword',) or 'socket' in nm.lower():
        print('NODE', nm, '<-', g['nodes'][parent[i]].get('name') if i in parent else None, 'T', n.get('translation'))
bin_off = 20 + jl + 8
for a in g.get('animations', []):
    tmax = 0
    for s in a['samplers']:
        acc = g['accessors'][s['input']]; tmax = max(tmax, acc.get('max', [0])[0])
    print('ANIM', a['name'], round(tmax, 3))
print('EXTRAS', json.dumps(g.get('extras', {}))[:400])
print('SCENE EXTRAS', json.dumps(g['scenes'][0].get('extras', {}))[:400])
