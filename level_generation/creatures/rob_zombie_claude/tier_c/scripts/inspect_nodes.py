"""Print node tree (name, TRS) of a GLB, the skin joints and the Sword socket. Usage: inspect_nodes.py <glb>"""
import json, struct, sys
d = open(sys.argv[1], 'rb').read()
n = struct.unpack_from('<I', d, 12)[0]
g = json.loads(d[20:20 + n])
nodes = g['nodes']
par = {}
for i, nd in enumerate(nodes):
    for c in nd.get('children', []):
        par[c] = i
joints = set(g['skins'][0]['joints']) if g.get('skins') else set()
def depth(i):
    k = 0
    while i in par:
        i = par[i]; k += 1
    return k
for i, nd in enumerate(nodes):
    print(i, '  ' * depth(i) + str(nd.get('name')), 'J' if i in joints else '-', 'mesh' if 'mesh' in nd else '',
          [round(x, 4) for x in nd.get('translation', [])], [round(x, 4) for x in nd.get('rotation', [])],
          [round(x, 4) for x in nd.get('scale', [])])
for m in g.get('meshes', []):
    print('mesh', m.get('name'), [ (p.get('material'), list(p['attributes'])) for p in m['primitives']])
print('materials', [m.get('name') for m in g.get('materials', [])])
