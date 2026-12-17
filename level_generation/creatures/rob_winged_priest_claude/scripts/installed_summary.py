"""Summarise an installed GLB: meshes with triangle counts, joints, clips, images (a check that the cook kept them)."""
import json
import struct
import sys


def read_json(path):
    with open(path, 'rb') as f:
        data = f.read()
    length = struct.unpack_from('<I', data, 12)[0]
    return json.loads(data[20:20 + length])


for path in sys.argv[1:]:
    j = read_json(path)
    tris = []
    for mesh in j.get('meshes', []):
        count = 0
        for prim in mesh['primitives']:
            if 'indices' in prim:
                count += j['accessors'][prim['indices']]['count'] // 3
        tris.append((mesh.get('name', '?'), count))
    joints = len(j['skins'][0]['joints']) if j.get('skins') else 0
    clips = [a.get('name', '?') for a in j.get('animations', [])]
    print(path)
    print('  meshes', tris)
    print('  joints', joints, 'clips', len(clips), clips)
    print('  images', len(j.get('images', [])), 'materials', len(j.get('materials', [])))
