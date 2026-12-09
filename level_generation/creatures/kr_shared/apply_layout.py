#!/usr/bin/env python3
"""Put a frozen layout's UVs and the composed textures into a skinned GLB written by Blender (lane C; the numpy rigs
write theirs themselves): the layout came from this very GLB through kr_shared/glb_layout.py, so its faces are the
GLB's listed primitives' triangles in order. Vertices split where a vertex carries two UVs; positions, normals,
joints and weights follow; closed parts that wind inward are turned outward; the primitives' material gets base, ORM
(metallic-roughness) and normal textures from <textures>/{base,orm,normal}.png. Animations, skins and nodes are kept.

    apply_layout.py <rig glb> <layout.npz> <textures dir> <out glb> [--primitives 0,1] [--material NAME]
"""
import argparse
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'claude_shared/floor'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kr_arborist_claude/scripts'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import glb_pose  # noqa: E402
from parts import components  # noqa: E402
from winding import inward_faces  # noqa: E402

TYPES = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def raw(glb, index):
    """An accessor's values in their own component type (joints stay integers)."""
    accessor = glb.json['accessors'][index]
    dtype = np.dtype(TYPES[accessor['componentType']])
    width = WIDTH[accessor['type']]
    view = glb.json['bufferViews'][accessor['bufferView']]
    start = view.get('byteOffset', 0) + accessor.get('byteOffset', 0)
    stride = view.get('byteStride', 0) or dtype.itemsize * width
    return np.ndarray((accessor['count'], width), dtype=dtype, buffer=glb.bin, offset=start,
                      strides=(stride, dtype.itemsize)).copy()


def append(glb, values, kind, component, normalized=False, target=None):
    values = np.ascontiguousarray(values)
    glb.bin += b'\0' * (-len(glb.bin) % 4)
    view = {'buffer': 0, 'byteOffset': len(glb.bin), 'byteLength': values.nbytes}
    if target:
        view['target'] = target
    glb.json['bufferViews'].append(view)
    glb.bin += values.tobytes()
    accessor = {'bufferView': len(glb.json['bufferViews']) - 1, 'componentType': component,
                'count': len(values), 'type': kind}
    if normalized:
        accessor['normalized'] = True
    if kind == 'VEC3' and component == 5126:
        accessor['min'] = values.min(axis=0).tolist()
        accessor['max'] = values.max(axis=0).tolist()
    glb.json['accessors'].append(accessor)
    glb.json['buffers'][0]['byteLength'] = len(glb.bin)
    return len(glb.json['accessors']) - 1


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('rig', type=Path)
    parser.add_argument('layout', type=Path)
    parser.add_argument('textures', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--primitives', default='0')
    parser.add_argument('--material', help='the textured material (default: the first primitive\'s)')
    args = parser.parse_args()
    glb = glb_pose.Glb(args.rig)
    uv = np.load(args.layout)['uv']
    mesh = glb.json['meshes'][0]
    numbers = [int(n) for n in args.primitives.split(',')]
    offset = 0
    for number in numbers:
        primitive = mesh['primitives'][number]
        triangles = raw(glb, primitive['indices']).reshape(-1, 3).astype(np.int64)
        face_uv = uv[offset:offset + len(triangles)].copy()
        offset += len(triangles)
        # Closed parts that wind inward turn outward with their corners (kr_shared/winding.py), so check_winding passes.
        positions = raw(glb, primitive['attributes']['POSITION']).astype(np.float64)
        flip = inward_faces(positions, triangles, components(positions, triangles)[0])
        triangles[flip] = triangles[flip][:, ::-1]
        face_uv[flip] = face_uv[flip][:, ::-1]
        corners = face_uv.reshape(-1, 2)
        key = np.column_stack([triangles.reshape(-1), np.round(corners * 2 ** 20).astype(np.int64)])
        _, first, local = np.unique(key, axis=0, return_index=True, return_inverse=True)
        used = triangles.reshape(-1)[first]
        attributes = {}
        for name, index in primitive['attributes'].items():
            if name.startswith('TEXCOORD'):
                continue
            accessor = glb.json['accessors'][index]
            values = raw(glb, index)[used]
            attributes[name] = append(glb, values, accessor['type'], accessor['componentType'],
                                      accessor.get('normalized', False), 34962)
        attributes['TEXCOORD_0'] = append(glb, corners[first].astype(np.float32), 'VEC2', 5126, target=34962)
        primitive['attributes'] = attributes
        primitive['indices'] = append(glb, local.reshape(-1).astype(np.uint32), 'SCALAR', 5125, target=34963)
        print(f'primitive {number}: {len(triangles)} triangles, {len(used)} vertices with UVs')
    if offset != len(uv):
        raise ValueError(f'layout has {len(uv)} faces, the primitives {offset}')
    material_index = mesh['primitives'][numbers[0]]['material']
    if args.material:
        material_index = next(i for i, m in enumerate(glb.json['materials']) if m['name'] == args.material)
    material = glb.json['materials'][material_index]
    glb.json['samplers'] = [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}]
    glb.json['images'], glb.json['textures'] = [], []
    for i, name in enumerate(('base', 'orm', 'normal')):
        data = (args.textures / f'{name}.png').read_bytes()
        glb.bin += b'\0' * (-len(glb.bin) % 4)
        glb.json['bufferViews'].append({'buffer': 0, 'byteOffset': len(glb.bin), 'byteLength': len(data)})
        glb.bin += data
        glb.json['images'].append({'name': f'{material["name"]}_{name}', 'mimeType': 'image/png',
                                   'bufferView': len(glb.json['bufferViews']) - 1})
        glb.json['textures'].append({'sampler': 0, 'source': i})
    glb.json['buffers'][0]['byteLength'] = len(glb.bin)
    material['pbrMetallicRoughness'] = {'baseColorTexture': {'index': 0}, 'metallicRoughnessTexture': {'index': 1},
                                        'metallicFactor': 1.0, 'roughnessFactor': 1.0}
    material['normalTexture'] = {'index': 2}
    material.pop('occlusionTexture', None)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    glb.write(args.out)
    print('wrote', args.out)


if __name__ == '__main__':
    main()
