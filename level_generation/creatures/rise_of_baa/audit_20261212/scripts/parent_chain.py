#!/usr/bin/env python3
"""Parent chain of a node in a GLB.   parent_chain.py <glb> <node>"""
import json
import struct
import sys

data = open(sys.argv[1], 'rb').read()
n = struct.unpack_from('<I', data, 12)[0]
doc = json.loads(data[20:20 + n])
nodes = doc['nodes']
par = {c: i for i, nd in enumerate(nodes) for c in nd.get('children', [])}
k = [i for i, nd in enumerate(nodes) if nd.get('name') == sys.argv[2]][0]
chain = []
while k in par:
    k = par[k]
    chain.append(nodes[k].get('name'))
print(' <- '.join(chain[:5]))
