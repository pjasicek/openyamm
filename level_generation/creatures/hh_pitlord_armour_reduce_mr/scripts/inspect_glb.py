#!/usr/bin/env python3
"""Print nodes, meshes (triangles per primitive, LOD extras), materials and images of GLBs: inspect_glb.py <glb>..."""
import json
import struct
import sys


def read(path):
    data = open(path, 'rb').read()
    n = struct.unpack_from('<I', data, 12)[0]
    return json.loads(data[20:20 + n])


for path in sys.argv[1:]:
    d = read(path)
    print('==', path)
    for i, n in enumerate(d['nodes']):
        print(' node', i, n.get('name'), {k: v for k, v in n.items() if k not in ('name',)})
    for i, m in enumerate(d['meshes']):
        tris = [d['accessors'][p['indices']]['count'] // 3 for p in m['primitives']]
        print(' mesh', i, m.get('name'), tris, sorted(m['primitives'][0]['attributes']), 'mat',
              [p.get('material') for p in m['primitives']], m.get('extras'))
    for i, mt in enumerate(d.get('materials', [])):
        print(' mat', i, mt.get('name'), json.dumps({k: v for k, v in mt.items() if k != 'name'})[:300])
    for i, im in enumerate(d.get('images', [])):
        print(' img', i, im.get('name'), d['bufferViews'][im['bufferView']]['byteLength'] if 'bufferView' in im else im.get('uri'))
    print(' ext', d.get('extensionsUsed'), list(d.get('extensions', {})), 'scenes', d.get('scenes'))
