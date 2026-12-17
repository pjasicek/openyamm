"""Print a GLB's nodes, meshes (primitive counts, triangles, material), materials, images, animations and extras.

Usage: python3 glb_info.py <file.glb>
"""
import json
import struct
import sys


def load(path):
    with open(path, 'rb') as f:
        data = f.read()
    magic, version, length = struct.unpack_from('<III', data, 0)
    assert magic == 0x46546C67
    clen, ctype = struct.unpack_from('<II', data, 12)
    return json.loads(data[20:20 + clen])


def main():
    g = load(sys.argv[1])
    acc = g.get('accessors', [])
    mats = g.get('materials', [])
    print('scene extras:', json.dumps(g.get('scenes', [{}])[0].get('extras', {}))[:600])
    print('asset extras:', json.dumps(g.get('asset', {}).get('extras', {}))[:600])
    for i, m in enumerate(g.get('meshes', [])):
        tris = 0
        pm = []
        for p in m['primitives']:
            if 'indices' in p:
                tris += acc[p['indices']]['count'] // 3
            pm.append(mats[p['material']]['name'] if 'material' in p else None)
            attrs = sorted(p['attributes'].keys())
        print(f'mesh {i} {m.get("name")}: tris {tris} materials {pm} attrs {attrs} extras {m.get("extras", "")}')
    for i, n in enumerate(g.get('nodes', [])):
        if 'mesh' in n or 'extras' in n or n.get('name', '').lower().startswith(('lod', 'socket', 'x')):
            print(f'node {i} {n.get("name")} mesh {n.get("mesh")} skin {n.get("skin")} extras {json.dumps(n.get("extras", {}))[:300]}')
    for i, m in enumerate(mats):
        pbr = m.get('pbrMetallicRoughness', {})
        print(f'material {i} {m.get("name")} base {pbr.get("baseColorTexture")} extras {json.dumps(m.get("extras", {}))[:400]} ext {list(m.get("extensions", {}).keys())}')
    for i, im in enumerate(g.get('images', [])):
        print(f'image {i} {im.get("name")} {im.get("mimeType")} {im.get("uri", "")}')
    for a in g.get('animations', []):
        print('anim', a.get('name'), len(a['channels']))
    print('skins', [(s.get('name'), len(s['joints'])) for s in g.get('skins', [])])
    print('extensionsUsed', g.get('extensionsUsed'))


if __name__ == '__main__':
    main()
