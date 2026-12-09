#!/usr/bin/env python3
"""Export a composed rigid part (lane C, C.md 6.3 step 4) as a static attachment GLB in its carrier's node space.
Plain python3; the layout comes from kr_shared/part_layout.py, the textures from compose_paint.py (dst = the part's
own folder).

    import part_export
    part_export.main(project, layout, textures, material, body_glb, node, paint_to_model, out, emission=None)

`paint_to_model` (4 x 4) carries the paint frame (glTF axes, as laid out and painted) into the carrier's model space
at its bind pose; the part is then written in the space of the carrier's node `node` (inverse of the node's bind
world matrix, as tools/split_attachment.py writes held items), because the engine draws an attachment with its node's
world matrix. Closed pieces that wind inward are turned outward (kr_shared/winding.py) with their UV corners. Then
claude_shared/region_variants.py writes the skins from <textures>/variants.json (the part keeps the names the binding
asks for) and check_winding.py checks the result. `deform` (optional) bends the corners in the paint frame first
(points (n, 3) -> (n, 3)). Writes `out`.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / 'claude_shared/floor'))
import glb_pose  # noqa: E402
from winding import inward_faces  # noqa: E402


def node_world(glb, name):
    """The bind world matrix of a node by name (TRS or matrix nodes)."""
    nodes = glb.json['nodes']
    parent = {c: i for i, n in enumerate(nodes) for c in n.get('children', [])}

    def local(n):
        if 'matrix' in n:
            return np.array(n['matrix'], float).reshape(4, 4).T
        return glb_pose.trs_matrix(n.get('translation', [0, 0, 0]), n.get('rotation', [0, 0, 0, 1]),
                                   n.get('scale', [1, 1, 1]))

    index = next(i for i, n in enumerate(nodes) if n.get('name') == name)
    world = local(nodes[index])
    while index in parent:
        index = parent[index]
        world = local(nodes[index]) @ world
    return world


def components(tri):
    """Connected pieces of the welded corner ids `tri` (faces x 3): a piece id per face."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    n = int(tri.max()) + 1
    edges = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]]])
    return connected_components(coo_matrix((np.ones(len(edges)), (edges[:, 0], edges[:, 1])), shape=(n, n)),
                                directed=False)[1][tri[:, 0]]


def main(project, layout, textures, material, body_glb, node, paint_to_model, out, emission=None, deform=None):
    project, textures, out = Path(project), Path(textures), Path(out)
    atlas = np.load(project / 'work' / layout / 'layout.npz')
    xyz = atlas['xyz'].astype(np.float64)                      # Blender axes, per face corner
    corners = np.stack((xyz[..., 0], xyz[..., 2], -xyz[..., 1]), axis=-1)  # -> glTF
    if deform is not None:                                     # a bend in the paint frame (the UVs stay)
        corners = deform(corners.reshape(-1, 3)).reshape(corners.shape)
    uv = atlas['uv'].astype(np.float32).copy()
    tri = atlas['tri'].astype(np.int64)
    carrier = glb_pose.Glb(body_glb)
    to_node = np.linalg.inv(node_world(carrier, node)) @ np.asarray(paint_to_model, float)
    corners = corners @ to_node[:3, :3].T + to_node[:3, 3]

    # One position per welded id; faces wound inward turn outward with their UV corners.
    P = np.zeros((int(tri.max()) + 1, 3))
    P[tri.reshape(-1)] = corners.reshape(-1, 3)
    # Judged on the float32 positions the GLB stores, as check_winding.py does: a near-flat closed card's volume sign
    # can differ between float64 and float32 (C-27's meadow, stint 8).
    flip = inward_faces(P.astype(np.float32).astype(np.float64), tri, components(tri))
    tri[flip] = tri[flip][:, ::-1]
    uv[flip] = uv[flip][:, ::-1]
    key = np.column_stack([tri.reshape(-1), np.round(uv.reshape(-1, 2) * 2 ** 20)])
    _, first, local = np.unique(key, axis=0, return_index=True, return_inverse=True)
    used = tri.reshape(-1)[first]
    positions = P[used].astype(np.float32)
    triangles = local.reshape(-1, 3).astype(np.uint32)
    face_n = np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]])
    vertex_n = np.zeros_like(P)
    for k in range(3):
        np.add.at(vertex_n, tri[:, k], face_n)
    vertex_n /= np.maximum(np.linalg.norm(vertex_n, axis=1, keepdims=True), 1e-12)
    normals = vertex_n[used].astype(np.float32)

    glb = glb_pose.Glb.__new__(glb_pose.Glb)
    glb.json = {'asset': {'version': '2.0', 'generator': 'level_generation/creatures/kr_shared/part_export.py'},
                'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'name': material, 'mesh': 0}],
                'accessors': [], 'bufferViews': [], 'buffers': [{'byteLength': 0}],
                'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}],
                'images': [], 'textures': []}
    glb.bin = bytearray()
    for i, name in enumerate(('base', 'orm', 'normal')):
        data = (textures / f'{name}.png').read_bytes()
        glb.bin += b'\0' * (-len(glb.bin) % 4)
        glb.json['bufferViews'].append({'buffer': 0, 'byteOffset': len(glb.bin), 'byteLength': len(data)})
        glb.bin += data
        glb.json['images'].append({'name': f'{material}_{name}', 'mimeType': 'image/png',
                                   'bufferView': len(glb.json['bufferViews']) - 1})
        glb.json['textures'].append({'sampler': 0, 'source': i})
    mat = {'name': material, 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0},
                                                      'metallicRoughnessTexture': {'index': 1},
                                                      'metallicFactor': 1.0, 'roughnessFactor': 1.0},
           'normalTexture': {'index': 2}, 'doubleSided': False}
    glb.json['materials'] = [mat]
    attributes = {'POSITION': glb.append_accessor(positions, 'VEC3'),
                  'NORMAL': glb.append_accessor(normals, 'VEC3'),
                  'TEXCOORD_0': glb.append_accessor(uv.reshape(-1, 2)[first], 'VEC2')}
    data = triangles.reshape(-1)
    glb.bin += b'\0' * (-len(glb.bin) % 4)
    glb.json['bufferViews'].append({'buffer': 0, 'byteOffset': len(glb.bin), 'byteLength': data.nbytes})
    glb.bin += data.tobytes()
    glb.json['accessors'].append({'bufferView': len(glb.json['bufferViews']) - 1, 'componentType': 5125,
                                  'count': len(data), 'type': 'SCALAR'})
    glb.json['meshes'] = [{'name': material, 'primitives': [
        {'attributes': attributes, 'indices': len(glb.json['accessors']) - 1, 'material': 0}]}]
    out.parent.mkdir(parents=True, exist_ok=True)
    raw = out.with_name(out.stem + '_raw.glb')
    glb.write(raw)
    subprocess.run([sys.executable, str(REPO / 'level_generation/creatures/claude_shared/region_variants.py'),
                    str(raw), str(out), str(textures / 'variants.json'),
                    '--extra', material, 'openyamm_specular=0'], check=True)
    raw.unlink()
    if emission:
        subprocess.run([sys.executable, str(REPO / 'level_generation/creatures/claude_shared/emission.py'),
                        str(out), str(out), *emission], check=True)
    subprocess.run([sys.executable, str(REPO / 'level_generation/decorations/mm8_3d/animated/scripts/check_winding.py'),
                    str(out)], check=True)
    extent = positions.max(0) - positions.min(0)
    print(f'PART {out.name}: {len(triangles)} triangles, {int(flip.sum())} faces turned outward, node {node}, '
          f'extent in node space {np.round(extent, 4).tolist()}')
    return out


if __name__ == '__main__':
    spec = json.loads(Path(sys.argv[1]).read_text())
    main(**spec)
