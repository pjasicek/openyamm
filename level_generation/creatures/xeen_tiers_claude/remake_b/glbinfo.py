#!/usr/bin/env python3
"""Short GLB summary: variants, animations, materials with ramp counts, nodes named like sockets.

python3 glbinfo.py <model.glb> [--nodes]"""
import json
import struct
import sys


def read_doc(path):
    data = open(path, 'rb').read()
    n = struct.unpack_from('<I', data, 12)[0]
    return json.loads(data[20:20 + n])


def main():
    path = sys.argv[1]
    doc = read_doc(path)
    ext = doc.get('extensions', {}).get('KHR_materials_variants', {})
    print('variants:', [v['name'] for v in ext.get('variants', [])])
    print('animations:', [a.get('name') for a in doc.get('animations', [])])
    print('meshes:', len(doc.get('meshes', [])), 'materials:', len(doc.get('materials', [])),
          'images:', len(doc.get('images', [])))
    for i, m in enumerate(doc.get('materials', [])):
        extras = m.get('extras', {})
        keys = {k: (len(v) if isinstance(v, list) else v) for k, v in extras.items() if not isinstance(v, dict)}
        print(f'  mat {i} {m.get("name")} extras={keys} ext={list(m.get("extensions", {}))}')
    if '--nodes' in sys.argv:
        print('nodes:', [n.get('name') for n in doc.get('nodes', [])])


if __name__ == '__main__':
    main()
