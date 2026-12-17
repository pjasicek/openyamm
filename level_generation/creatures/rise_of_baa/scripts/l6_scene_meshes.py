#!/usr/bin/env python3
"""Lane L6: list the mesh nodes reachable from a GLB's scene (what a viewer draws) and the others.
Usage: l6_scene_meshes.py <glb>"""
import json
import struct
import sys

raw = open(sys.argv[1], 'rb').read()
n = struct.unpack('<I', raw[12:16])[0]
doc = json.loads(raw[20:20 + n])
seen = set()
stack = list(doc['scenes'][doc.get('scene', 0)]['nodes'])
while stack:
    k = stack.pop()
    seen.add(k)
    stack.extend(doc['nodes'][k].get('children', []))
for k, nd in enumerate(doc['nodes']):
    if 'mesh' in nd:
        m = doc['meshes'][nd['mesh']]
        print('in scene' if k in seen else 'NOT in scene', k, nd.get('name'), m.get('name'),
              'extensions', list(nd.get('extensions', {})), 'extras', list(nd.get('extras', {})))
