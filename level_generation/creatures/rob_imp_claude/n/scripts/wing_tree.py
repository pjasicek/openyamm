"""Print the wing bone hierarchy (nodes starting with X) of a GLB with each bone's parent and children."""
import json, struct, sys
raw = open(sys.argv[1], 'rb').read()
jl = struct.unpack_from('<I', raw, 12)[0]
doc = json.loads(raw[20:20 + jl])
nodes = doc['nodes']; parent = {}
for i, n in enumerate(nodes):
    for c in n.get('children', []): parent[c] = i
for i, n in enumerate(nodes):
    nm = n.get('name', '')
    if nm.startswith('X'):
        print(nm, '<-', nodes[parent[i]].get('name') if i in parent else None, '->',
              [nodes[c].get('name') for c in n.get('children', [])])
