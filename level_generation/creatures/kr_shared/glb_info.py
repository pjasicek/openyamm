#!/usr/bin/env python3
"""What the game reads from a model file without loading it (lane C, Kore): the bind pose's height range and the clip
lengths, computed as Engine::readGltfModelSummary does (engine/models/GltfModelLoader.cpp, gltfBindPoseHeightRange and
gltfClipDurations), plus node and animation names.

A skinned mesh ignores its own node: its bind pose is its first joint's world matrix times that joint's inverse bind
matrix. Each POSITION accessor's box goes through that matrix by its eight corners; the height is glTF +Y.

    python3 glb_info.py <model.glb> [...]      prints height range, clips and node count per file
"""
import json
import struct
import sys
from pathlib import Path


def read_glb(path):
    """(json dict, bin bytes or b'') of a .glb file."""
    data = Path(path).read_bytes()
    magic, _version, length = struct.unpack_from('<III', data, 0)
    if magic != 0x46546C67:
        raise ValueError(f'{path}: not a GLB')
    offset = 12
    gltf, binary = None, b''
    while offset < length:
        chunk_length, chunk_type = struct.unpack_from('<II', data, offset)
        chunk = data[offset + 8:offset + 8 + chunk_length]
        if chunk_type == 0x4E4F534A:
            gltf = json.loads(chunk.decode('utf-8'))
        elif chunk_type == 0x004E4942:
            binary = chunk
        offset += 8 + chunk_length
    if gltf is None:
        raise ValueError(f'{path}: no JSON chunk')
    return gltf, binary


def _mat_mul(a, b):
    """Column-major 4x4 product a * b."""
    out = [0.0] * 16
    for column in range(4):
        for row in range(4):
            out[column * 4 + row] = sum(a[k * 4 + row] * b[column * 4 + k] for k in range(4))
    return out


def _local_matrix(node):
    if 'matrix' in node:
        return [float(v) for v in node['matrix']]
    tx, ty, tz = node.get('translation', [0.0, 0.0, 0.0])
    qx, qy, qz, qw = node.get('rotation', [0.0, 0.0, 0.0, 1.0])
    sx, sy, sz = node.get('scale', [1.0, 1.0, 1.0])
    r = [1 - 2 * (qy * qy + qz * qz), 2 * (qx * qy + qz * qw), 2 * (qx * qz - qy * qw),
         2 * (qx * qy - qz * qw), 1 - 2 * (qx * qx + qz * qz), 2 * (qy * qz + qx * qw),
         2 * (qx * qz + qy * qw), 2 * (qy * qz - qx * qw), 1 - 2 * (qx * qx + qy * qy)]
    return [r[0] * sx, r[1] * sx, r[2] * sx, 0.0,
            r[3] * sy, r[4] * sy, r[5] * sy, 0.0,
            r[6] * sz, r[7] * sz, r[8] * sz, 0.0,
            tx, ty, tz, 1.0]


def world_matrices(gltf):
    """{node index: column-major world matrix}."""
    nodes = gltf.get('nodes', [])
    parent = {}
    for index, node in enumerate(nodes):
        for child in node.get('children', []):
            parent[child] = index
    cache = {}

    def world(index):
        if index not in cache:
            local = _local_matrix(nodes[index])
            cache[index] = _mat_mul(world(parent[index]), local) if index in parent else local
        return cache[index]

    return {index: world(index) for index in range(len(nodes))}


def bind_pose_height_range(path):
    """(min y, max y) of the bind pose in model units, or None (the engine's gltfBindPoseHeightRange)."""
    gltf, binary = read_glb(path)
    worlds = world_matrices(gltf)
    accessors = gltf.get('accessors', [])
    views = gltf.get('bufferViews', [])
    low, high = float('inf'), float('-inf')
    for index, node in enumerate(gltf.get('nodes', [])):
        if 'mesh' not in node:
            continue
        matrix = worlds[index]
        if 'skin' in node:
            skin = gltf['skins'][node['skin']]
            if skin.get('joints') and 'inverseBindMatrices' in skin and binary:
                accessor = accessors[skin['inverseBindMatrices']]
                view = views[accessor['bufferView']]
                start = view.get('byteOffset', 0) + accessor.get('byteOffset', 0)
                inverse_bind = list(struct.unpack_from('<16f', binary, start))
                matrix = _mat_mul(worlds[skin['joints'][0]], inverse_bind)
        for primitive in gltf['meshes'][node['mesh']].get('primitives', []):
            position = primitive.get('attributes', {}).get('POSITION')
            if position is None:
                continue
            accessor = accessors[position]
            if 'min' not in accessor or 'max' not in accessor:
                continue
            lo, hi = accessor['min'], accessor['max']
            for corner in range(8):
                x = hi[0] if corner & 1 else lo[0]
                y = hi[1] if corner & 2 else lo[1]
                z = hi[2] if corner & 4 else lo[2]
                world_y = matrix[1] * x + matrix[5] * y + matrix[9] * z + matrix[13]
                low, high = min(low, world_y), max(high, world_y)
    if not high > low:
        return None
    return low, high


def clip_durations(path):
    """{clip name: seconds} (the engine's gltfClipDurations: the largest sampler input max)."""
    gltf, _ = read_glb(path)
    accessors = gltf.get('accessors', [])
    out = {}
    for index, animation in enumerate(gltf.get('animations', [])):
        duration = 0.0
        for sampler in animation.get('samplers', []):
            accessor = accessors[sampler['input']]
            if accessor.get('max'):
                duration = max(duration, float(accessor['max'][0]))
        out[animation.get('name') or f'clip_{index}'] = duration
    return out


def node_names(path):
    gltf, _ = read_glb(path)
    return [node.get('name', '') for node in gltf.get('nodes', [])]


def main():
    for path in sys.argv[1:]:
        heights = bind_pose_height_range(path)
        clips = clip_durations(path)
        print(f'{path}: height {heights}, {len(node_names(path))} nodes')
        for name, seconds in clips.items():
            print(f'  {name}: {seconds:.3f} s')


if __name__ == '__main__':
    main()
