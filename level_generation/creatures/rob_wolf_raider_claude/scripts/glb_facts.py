"""Facts of a GLB without Blender: meshes, primitives, vertex and triangle counts, POSITION min/max, nodes, skins and
animations. Args: <glb>"""
import json
import struct
import sys

b = open(sys.argv[1], 'rb').read()
n = struct.unpack_from('<I', b, 12)[0]
j = json.loads(b[20:20 + n])
acc = j['accessors']
for mi, m in enumerate(j.get('meshes', [])):
    for pi, p in enumerate(m['primitives']):
        pos = acc[p['attributes']['POSITION']]
        tris = acc[p['indices']]['count'] // 3 if 'indices' in p else pos['count'] // 3
        print(f'mesh {mi} {m.get("name")} prim {pi}: verts {pos["count"]} tris {tris} min {pos.get("min")} '
              f'max {pos.get("max")} attrs {sorted(p["attributes"])}')
print('nodes', len(j.get('nodes', [])), 'skins', len(j.get('skins', [])),
      'animations', [a.get('name') for a in j.get('animations', [])])
