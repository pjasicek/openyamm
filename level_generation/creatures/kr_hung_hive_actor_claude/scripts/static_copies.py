#!/usr/bin/env python3
"""C-03 Hung Hive: static copies of the actor for lane P's D05 hive decorations (P_INVENTORY `kr_hung_hive`,
`kr_hung_hive_fallen`). No Blender, no credits: re-run after any new export.

    python3 level_generation/creatures/kr_hung_hive_actor_claude/scripts/static_copies.py

From export/kr_hung_hive_actor.glb, its one skin baked into the base colour (hh_overseer_claude's
tp_viewer_variants.py, the engine's ramp rule) and the region-mask extras dropped, the LOD0 body is posed with
claude_shared/floor/glb_pose.py, unskinned and written in game units (x 100, the actor's binding scale), as lane P's
decoration models are:

  export/kr_hung_hive.glb         the Standing clip's first frame, stalk included; origin at the bottom tip (the
                                  actor's origin): the stalk's ring is 160 above it, so hang it with the ring at the
                                  bough or ceiling.
  export/kr_hung_hive_fallen.glb  the Dead pose (split open on its side) without the stalk, which stays on the bough;
                                  origin on the floor under the middle of its footprint.

The amber glow (emissive texture, openyamm_pulse) is kept. The fault tag is lane P's own decoration, not in these.
"""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
sys.path.insert(0, str(REPO / 'tools'))
sys.path.insert(0, str(PROJECT.parent / 'claude_shared/floor'))
from build_actor_lods import accessor_bytes, read_glb, write_glb  # noqa: E402
import glb_pose  # noqa: E402

SCALE = 100.0
MESH = 'Hive_Mesh'
STALK = 'Stalk'
KEEP_ATTRIBUTES = ('POSITION', 'NORMAL', 'TANGENT', 'TEXCOORD_0')
TYPES = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def read(doc, binary, index):
    accessor = doc['accessors'][index]
    data = np.frombuffer(accessor_bytes(doc, binary, index), TYPES[accessor['componentType']])
    return data.reshape(accessor['count'], WIDTH[accessor['type']]) if WIDTH[accessor['type']] > 1 else data


class Writer:
    def __init__(self):
        self.doc = {'asset': {'version': '2.0', 'generator': 'kr_hung_hive_actor_claude/scripts/static_copies.py'},
                    'buffers': [{'byteLength': 0}], 'bufferViews': [], 'accessors': []}
        self.binary = bytearray()

    def view(self, raw, target=None):
        self.binary.extend(b'\0' * (-len(self.binary) % 4))
        view = {'buffer': 0, 'byteOffset': len(self.binary), 'byteLength': len(raw)}
        if target:
            view['target'] = target
        self.binary.extend(raw)
        self.doc['bufferViews'].append(view)
        return len(self.doc['bufferViews']) - 1

    def accessor(self, values, kind, component, target, minmax=False):
        values = np.ascontiguousarray(values, TYPES[component])
        accessor = {'bufferView': self.view(values.tobytes(), target), 'componentType': component,
                    'count': len(values), 'type': kind}
        if minmax:
            accessor['min'] = values.min(axis=0).tolist()
            accessor['max'] = values.max(axis=0).tolist()
        self.doc['accessors'].append(accessor)
        return len(self.doc['accessors']) - 1


def copy_materials(src, binary, writer, used):
    """The used materials with their textures, images and samplers, renumbered; region extras dropped."""
    doc = writer.doc
    texture_map, image_map, sampler_map, material_map = {}, {}, {}, {}
    doc.update(materials=[], textures=[], images=[], samplers=[])

    def texture(index):
        if index not in texture_map:
            entry = copy.deepcopy(src['textures'][index])
            image = entry['source']
            if image not in image_map:
                view = src['bufferViews'][src['images'][image]['bufferView']]
                start = view.get('byteOffset', 0)
                doc['images'].append({'bufferView': writer.view(bytes(binary[start:start + view['byteLength']])),
                                      'mimeType': src['images'][image]['mimeType']})
                image_map[image] = len(doc['images']) - 1
            entry['source'] = image_map[image]
            if 'sampler' in entry:
                if entry['sampler'] not in sampler_map:
                    doc['samplers'].append(copy.deepcopy(src['samplers'][entry['sampler']]))
                    sampler_map[entry['sampler']] = len(doc['samplers']) - 1
                entry['sampler'] = sampler_map[entry['sampler']]
            doc['textures'].append(entry)
            texture_map[index] = len(doc['textures']) - 1
        return texture_map[index]

    for index in used:
        material = copy.deepcopy(src['materials'][index])
        extras = material.get('extras', {})
        for key in ('openyamm_region_mask', 'openyamm_region_ramps'):
            extras.pop(key, None)
        pbr = material.get('pbrMetallicRoughness', {})
        for key in ('baseColorTexture', 'metallicRoughnessTexture'):
            if key in pbr:
                pbr[key]['index'] = texture(pbr[key]['index'])
        for key in ('normalTexture', 'emissiveTexture', 'occlusionTexture'):
            if key in material:
                material[key]['index'] = texture(material[key]['index'])
        material['name'] = material['name'].replace('Hive_Body', 'kr_hung_hive')
        doc['materials'].append(material)
        material_map[index] = len(doc['materials']) - 1
    for key in ('samplers', 'images', 'textures'):
        if not doc[key]:
            del doc[key]
    return material_map


def static_copy(baked, clip, time, drop_stalk, origin, out):
    src, binary = read_glb(baked)
    model = glb_pose.Model(glb_pose.Glb(baked))
    world = model.world(model.sample(clip, time))
    palette = world[model.joints] @ model.inverse_binds
    node = next(n for n in src['nodes'] if n.get('name') == MESH)
    mesh = src['meshes'][node['mesh']]
    stalk_joint = [src['nodes'][j].get('name') for j in model.joints].index(STALK)
    posed = []
    for primitive in mesh['primitives']:
        attributes = primitive['attributes']
        joints = read(src, binary, attributes['JOINTS_0']).astype(np.int64)
        weights = read(src, binary, attributes['WEIGHTS_0']).astype(np.float64)
        weights /= np.maximum(weights.sum(axis=1, keepdims=True), 1e-12)
        blend = np.einsum('vk,vkij->vij', weights, palette[joints])
        position = read(src, binary, attributes['POSITION']).astype(np.float64)
        position = np.einsum('vij,vj->vi', blend, np.c_[position, np.ones(len(position))])[:, :3]
        linear = blend[:, :3, :3]
        data = {'POSITION': position}
        normal = np.einsum('vij,vj->vi', np.linalg.inv(linear).transpose(0, 2, 1),
                           read(src, binary, attributes['NORMAL']).astype(np.float64))
        data['NORMAL'] = normal / np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
        if 'TANGENT' in attributes:
            tangent = read(src, binary, attributes['TANGENT']).astype(np.float64)
            xyz = np.einsum('vij,vj->vi', linear, tangent[:, :3])
            data['TANGENT'] = np.c_[xyz / np.maximum(np.linalg.norm(xyz, axis=1, keepdims=True), 1e-12), tangent[:, 3]]
        data['TEXCOORD_0'] = read(src, binary, attributes['TEXCOORD_0'])
        triangles = read(src, binary, primitive['indices']).astype(np.int64).reshape(-1, 3)
        if drop_stalk:
            on_stalk = weights[np.arange(len(weights)), np.argmax(weights, axis=1)] > 0.5
            on_stalk &= joints[np.arange(len(joints)), np.argmax(weights, axis=1)] == stalk_joint
            triangles = triangles[~on_stalk[triangles].any(axis=1)]
            keep = np.unique(triangles)
            remap = np.full(len(position), -1)
            remap[keep] = np.arange(len(keep))
            triangles = remap[triangles]
            data = {key: value[keep] for key, value in data.items()}
        posed.append((primitive, data, triangles))
    low = np.min([d['POSITION'].min(axis=0) for _, d, _ in posed], axis=0)
    high = np.max([d['POSITION'].max(axis=0) for _, d, _ in posed], axis=0)
    shift = np.zeros(3) if origin == 'model' else -np.array([(low[0] + high[0]) / 2, low[1], (low[2] + high[2]) / 2])
    writer = Writer()
    used = sorted({p['material'] for p, _, _ in posed})
    material_map = copy_materials(src, binary, writer, used)
    primitives, count = [], 0
    for primitive, data, triangles in posed:
        data['POSITION'] = (data['POSITION'] + shift) * SCALE
        attributes = {}
        for key in KEEP_ATTRIBUTES:
            if key in data:
                kind = {2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}[data[key].shape[1]]
                attributes[key] = writer.accessor(data[key], kind, 5126, 34962, minmax=key == 'POSITION')
        component = 5123 if triangles.max() < 65535 else 5125
        indices = writer.accessor(triangles.reshape(-1), 'SCALAR', component, 34963)
        primitives.append({'attributes': attributes, 'indices': indices, 'material': material_map[primitive['material']]})
        count += len(triangles)
    name = out.stem
    writer.doc['meshes'] = [{'name': name, 'primitives': primitives}]
    writer.doc['nodes'] = [{'name': name, 'mesh': 0}]
    writer.doc['scenes'] = [{'nodes': [0]}]
    writer.doc['scene'] = 0
    extensions = sorted({key for m in writer.doc['materials'] for key in m.get('extensions', {})})
    if extensions:
        writer.doc['extensionsUsed'] = extensions
    write_glb(out, writer.doc, bytes(writer.binary))
    size = (high - low) * SCALE
    print(f'{out.name}: {count} triangles, {size[0]:.0f} x {size[1]:.0f} (up) x {size[2]:.0f} game units, '
          f'origin {origin}')
    return {'file': out.name, 'triangles': count, 'size_xyz': [round(v, 1) for v in size.tolist()],
            'clip': clip, 'time': time, 'origin': origin}


def main():
    export = PROJECT / 'export/kr_hung_hive_actor.glb'
    with tempfile.TemporaryDirectory(dir=PROJECT / 'work') as scratch:
        subprocess.run([sys.executable, PROJECT.parent / 'hh_overseer_claude/scripts/tp_viewer_variants.py', export,
                        'static', '--directory', scratch], check=True, stdout=subprocess.DEVNULL)
        baked = next(Path(scratch).glob('*_static.glb'))
        dead_end = max(glb_pose.Model(glb_pose.Glb(baked)).clip_times('Dead'))
        report = [static_copy(baked, 'Standing', 0.0, False, 'model', PROJECT / 'export/kr_hung_hive.glb'),
                  static_copy(baked, 'Dead', dead_end, True, 'floor', PROJECT / 'export/kr_hung_hive_fallen.glb')]
    (PROJECT / 'work/static_copies.json').write_text(json.dumps(report, indent=1) + '\n')


if __name__ == '__main__':
    main()
