#!/usr/bin/env python3
"""Lane L6: the parent chain of a node in a GLB (which bone carries a prop socket). Usage: l6_node_parent.py <glb> <node>"""
import json
import struct
import sys

raw = open(sys.argv[1], 'rb').read()
n = struct.unpack('<I', raw[12:16])[0]
doc = json.loads(raw[20:20 + n])
nodes = doc['nodes']
parent = {c: i for i, nd in enumerate(nodes) for c in nd.get('children', [])}
i = next(k for k, nd in enumerate(nodes) if nd.get('name') == sys.argv[2])
chain = []
while i is not None:
    chain.append(nodes[i].get('name'))
    i = parent.get(i)
print(' <- '.join(chain[:6]))
